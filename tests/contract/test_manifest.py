"""Manifest check: valid against the SDK schema and consistent with code and package."""

import json
import tomllib
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from kaleido_sdk import SDK_VERSION, Manifest

from kaleido_luma import evaluate
from kaleido_luma.settings import (
    DEFAULT_SETUP_COMPLETE,
    DEFAULT_UNKNOWN_PRESENCE,
    UNKNOWN_PRESENCE_VALUES,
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


def test_l02_declares_no_inputs_and_no_resources(manifest: Manifest) -> None:
    assert manifest.inputs == ()
    assert manifest.resources == {}
    assert manifest.view is None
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
    assert set(properties) == {"setup_complete", "unknown_presence"}
    for descriptor in properties.values():
        assert descriptor["title"] and "default" in descriptor


def test_schema_defaults_equal_the_code_defaults() -> None:
    properties = _schema()["properties"]
    assert properties["setup_complete"]["default"] is DEFAULT_SETUP_COMPLETE
    assert properties["unknown_presence"]["default"] == DEFAULT_UNKNOWN_PRESENCE
    assert tuple(properties["unknown_presence"]["enum"]) == UNKNOWN_PRESENCE_VALUES


def test_storage_and_config_revisions_start_at_one(manifest: Manifest) -> None:
    assert manifest.storage_revision == 1
    assert manifest.config_revision == 1
