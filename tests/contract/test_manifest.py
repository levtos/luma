"""Manifest check: valid against the SDK schema and consistent with code and package."""

import json
import tomllib
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from kaleido.core.settings import configuration_for
from kaleido_sdk import SDK_VERSION, Document, Manifest

from kaleido_luma import evaluate
from kaleido_luma.contracts import INPUT_REFS
from kaleido_luma.settings import (
    BRIGHTNESS_PERCENT_RANGE,
    DEFAULT_BRIGHTNESS,
    DEFAULT_IMMERSIVE_CAP,
    DEFAULT_KELVIN,
    DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT,
    DEFAULT_NEUTRAL_KELVIN,
    DEFAULT_SETUP_COMPLETE,
    DEFAULT_UNKNOWN_PRESENCE,
    KELVIN_RANGE,
    TEMPLATES,
    TIMING,
    UNKNOWN_PRESENCE_VALUES,
    read_settings,
)

ROOT = Path(__file__).parents[2]


def test_manifest_matches_the_sdk_schema() -> None:
    payload = (ROOT / "manifest.json").read_bytes()
    schema = Manifest.model_json_schema()
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(json.loads(payload))


def test_identity_and_package_agree(manifest: Manifest) -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]
    assert manifest.id == "luma"
    assert manifest.producer_id == "kaleido.luma"
    assert manifest.version == project["version"]
    assert manifest.sdk_version == SDK_VERSION
    # Kaleido's runtime profile accepts only the SDK, pinned exactly.
    assert project["dependencies"] == [f"kaleido-sdk=={SDK_VERSION}"]
    module, name = manifest.entrypoint.split(":")
    assert (module, name) == ("kaleido_luma", "evaluate")
    assert (ROOT / "src" / module / "__init__.py").is_file()
    assert evaluate.__name__ == name


def test_inputs_are_the_contracts_the_code_reads(manifest: Manifest) -> None:
    assert manifest.inputs == INPUT_REFS
    assert all(r.display_name and r.contract_type for r in manifest.inputs)
    assert set(manifest.color_info) == set(manifest.color_sources)
    assert all(i.display_name and not i.required for i in manifest.color_info.values())
    assert len({(ref.contract, ref.field) for ref in manifest.inputs}) == len(
        manifest.inputs
    )
    # Never an entity ID as input: only Kaleido resolves lamps (design K8).
    assert not any(
        ref.field in {"entity_id", "resource_binding"} for ref in manifest.inputs
    )


def test_lamps_are_selected_resources_with_the_services_luma_needs(
    manifest: Manifest,
) -> None:
    assert manifest.resources == {}
    assert set(manifest.resource_templates) == set(TEMPLATES)
    for name, template in manifest.resource_templates.items():
        assert template.services == (f"{name}.turn_on", f"{name}.turn_off")
        # Kaleido only opens a channel with these two fields.
        assert {"actual", "origin"} <= set(template.fields)
    assert manifest.liefert is None


def test_no_placeholder_contract_in_a_shipped_manifest(manifest: Manifest) -> None:
    assert not any(ref.contract.startswith("tbd.") for ref in manifest.inputs)
    assert not any(key.startswith("tbd.") for key in manifest.resources)


def _schema() -> dict[str, Any]:
    document: dict[str, Any] = json.loads((ROOT / "manifest.json").read_bytes())
    schema: dict[str, Any] = document["config_schema"]
    return schema


def test_configuration_schema_is_closed_and_has_titles_and_defaults() -> None:
    schema = _schema()
    assert schema["additionalProperties"] is False
    properties = schema["properties"]
    assert set(properties) == {
        "setup_steps",
        "setup_complete",
        "unknown_presence",
        "presence_simulation",
        "screens",  # LH §9
        "evening_end",
        "evening_spread_min",  # LH R17
        "neutral_wish",
        "resources",
        "groups",
        "brightness",
        "immersive_cap",
        "kelvin",
        "timing",
        "bathroom_lamps",
        "sources",
        "look_effects",
        "pause_light",
        "bias_switch",  # LH R13
        "room_controls",
        "modes",
        "hallway_lamps",
        "hallway",
        "night_path",
        "waking",
        "calibration",
        "light_sources",
        "lamp_colour",
        "colour_profiles",
        "catalogue",
        "tones",
        "tone_choices",  # LH §4.1/4.4
    }
    for descriptor in properties.values():
        assert descriptor["title"] and "default" in descriptor


def test_schema_defaults_equal_the_code_defaults() -> None:
    properties = _schema()["properties"]
    assert properties["setup_steps"]["default"] == []
    assert properties["setup_complete"]["default"] is DEFAULT_SETUP_COMPLETE
    assert properties["unknown_presence"]["default"] == DEFAULT_UNKNOWN_PRESENCE
    assert tuple(properties["unknown_presence"]["enum"]) == UNKNOWN_PRESENCE_VALUES
    neutral = properties["neutral_wish"]
    assert neutral["default"] == {
        "kelvin": DEFAULT_NEUTRAL_KELVIN,
        "brightness_percent": DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT,
    }
    assert neutral["properties"]["kelvin"]["default"] == DEFAULT_NEUTRAL_KELVIN
    assert neutral["properties"]["brightness_percent"]["default"] == (
        DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT
    )
    assert (
        neutral["properties"]["kelvin"]["minimum"],
        neutral["properties"]["kelvin"]["maximum"],
    ) == KELVIN_RANGE
    assert (
        neutral["properties"]["brightness_percent"]["minimum"],
        neutral["properties"]["brightness_percent"]["maximum"],
    ) == BRIGHTNESS_PERCENT_RANGE


def test_section_defaults_equal_the_code_defaults() -> None:
    properties = _schema()["properties"]
    assert properties["resources"]["default"] == []
    assert properties["groups"]["default"] == []
    assert properties["brightness"]["default"]["phases"] == dict(DEFAULT_BRIGHTNESS)
    assert properties["immersive_cap"]["default"]["phases"] == dict(
        DEFAULT_IMMERSIVE_CAP
    )
    assert properties["kelvin"]["default"]["phases"] == {
        phase: {"kind": "static", "kelvin": kelvin}
        for phase, kelvin in DEFAULT_KELVIN.items()
    }
    assert properties["timing"]["default"] == {
        name: default for name, (default, _) in TIMING.items()
    }
    # The defaults the schema fills in give exactly the settings of an empty one.
    filled = {name: value["default"] for name, value in properties.items()}
    assert read_settings(filled) == read_settings({})


def test_kaleido_accepts_the_defaults_and_a_full_configuration(
    manifest: Manifest,
) -> None:
    configuration_for(manifest, {}, schema_version=manifest.config_revision)
    full: Document = {
        "setup_complete": True,
        "resources": [{"template": "light", "resource": "lamp_01"}],
        "groups": [
            {
                "contract": "lightgroup.slot_01",
                "release": {"phases": {"day": False}},
                "nudge_percent": -10,
            }
        ],
        "kelvin": {
            "details": {
                "early_morning": {
                    "kind": "ramp",
                    "from_kelvin": 2700,
                    "to_kelvin": 6500,
                    "duration_s": 1200,
                }
            }
        },
    }
    accepted = configuration_for(manifest, full, schema_version=1)
    assert read_settings(accepted).groups[0].nudge_percent == -10


@pytest.mark.parametrize(
    "configuration",
    [
        {"kelvin": {"phases": {"night": {"kind": "ramp", "kelvin": 2700}}}},
        {"groups": [{"contract": "lightgroup.slot_99"}]},
        {"resources": [{"template": "fan", "resource": "lamp_01"}]},
        {"brightness": {"phases": {"night": 0}}},
        {"timing": {"glow_s": 301}},
        {"setup_steps": ["lamps", "lamps"]},
        {"setup_steps": ["unknown"]},
    ],
)
def test_kaleido_rejects_invalid_sections(
    manifest: Manifest, configuration: dict[str, Any]
) -> None:
    with pytest.raises(ValueError):
        configuration_for(manifest, configuration, schema_version=1)


def test_storage_for_sequences_and_compatible_config(manifest: Manifest) -> None:
    assert manifest.storage_revision == 5  # LH §9  # LH §5.6 R17  # LH R34
    assert manifest.config_revision == 1


def test_view_uses_host_device_kind_for_lamp_template() -> None:
    view = (ROOT / "ui/view.mjs").read_text(encoding="utf-8")
    assert "template:d.kind" in view
    offered = ["light", "switch"]
    template = _schema()["properties"]["resources"]["items"]["properties"]["template"]
    assert offered == template["enum"]


def test_beta13_stored_defaults_are_preserved(manifest: Manifest) -> None:
    """Original public schema defaults from fc23786, no installation data."""
    import json
    from pathlib import Path

    original = json.loads(Path(__file__).with_name("beta13-defaults.json").read_bytes())
    original["light_sources"]["occasions"][0]["source"] = "folder_3"
    upgraded = configuration_for(manifest, original, schema_version=1)
    for key, value in original.items():
        assert upgraded[key] == value
    assert read_settings(upgraded).colour_sources.occasions[0][1] == "folder_3"
