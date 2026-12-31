"""The plugin loads in a real Kaleido worker process (L0.2 completion criterion).

Uses Kaleido's own installer (runtime profile, manifest, configuration defaults)
and its real spawned worker, pinned in ``pyproject.toml``.
"""

import json
import subprocess
import sys
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import pytest
from kaleido.adapters.postgres import migrations_from
from kaleido.core.plugins import PluginSpec, install
from kaleido.core.work_process import Request, Worker
from kaleido.host.security import Redactor
from kaleido_sdk import Context, Document, FieldValue, Manifest, Resource
from pydantic import JsonValue

ROOT = Path(__file__).parents[2]


@pytest.fixture
def source(tmp_path: Path) -> Path:
    """Only what a release ships: no tests, no caches, no repository files."""
    target = tmp_path / "source"
    target.mkdir()
    for folder in ("first", "second"):
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/build_plugin.py"),
                str(tmp_path / folder),
            ],
            check=True,
        )
    package = tmp_path / "first/luma.kaleido"
    assert package.read_bytes() == (tmp_path / "second/luma.kaleido").read_bytes()
    with zipfile.ZipFile(package) as archive:
        assert all(entry.create_system == 3 for entry in archive.infolist())
        metadata = json.loads(archive.read("kaleido.json"))
        assert metadata["name"] == "Luma" and metadata["changes"]
        assert metadata["repository"] == "Levtos/luma"
        assert archive.read("ui/view.mjs") == (ROOT / "ui/view.mjs").read_bytes()
        assert (
            archive.read("assets/logo.png") == (ROOT / "assets/logo.png").read_bytes()
        )
        assert all(
            "__pycache__" not in name and not name.startswith("tests/")
            for name in archive.namelist()
        )
        archive.extractall(target)
    return target


async def test_kaleido_installs_and_a_real_worker_evaluates(
    source: Path, tmp_path: Path, manifest: Manifest
) -> None:
    spec = PluginSpec(manifest.id, str(source), manifest.version, {})
    plugin = install(tmp_path / "installed", spec)
    assert plugin.manifest == manifest
    # Kaleido fills in the schema defaults for an empty configuration.
    properties = manifest.config_schema["properties"]
    assert isinstance(properties, dict)
    assert plugin.configuration == {
        name: descriptor["default"]
        for name, descriptor in properties.items()
        if isinstance(descriptor, dict)
    }
    assert plugin.configuration["setup_complete"] is False
    assert plugin.configuration["unknown_presence"] == "present"
    assert set(migrations_from(plugin.directory / "migrations")) == {
        "001_state.sql",
        "005_thumbnail.sql",
        "004_titles.sql",  # LH §9
        "003_evenings.sql",  # LH §5.6 R17
        "002_sequences.sql",
    }  # LH T2

    worker = Worker(plugin.directory, manifest.entrypoint, timeout=10)
    try:
        await worker.ready()
        # A fresh installation is in setup mode: active, but without a desired state.
        fresh = await worker.evaluate(
            Request(
                inputs={},
                configuration=plugin.configuration,
                state={},
                now=datetime(2030, 1, 1, 12, 0, tzinfo=UTC),
                feedback=(),
            )
        )
        assert fresh.desired == {} and fresh.due_at is None
        assert [reason.rule_id for reason in fresh.reasons] == ["setup_open"]
        request = Request(
            inputs={},
            configuration={**plugin.configuration, "setup_complete": True},
            state={},
            now=datetime(2030, 1, 1, 12, 0, tzinfo=UTC),
            feedback=(),
        )
        first = await worker.evaluate(request)
        second = await worker.evaluate(
            request.model_copy(update={"state": first.state})
        )
        single = one_lamp_in_one_group(plugin.configuration)
        assert single.context is not None
        lit = await worker.evaluate(single)
        for state in (None, False, True):
            lamp = single.context.resources["lamp_01"]
            fields = dict(lamp.fields)
            if state is None:
                fields.pop("reachable")
            else:
                fields["reachable"] = FieldValue(status="valid", value=state)
            context = Context(
                resources={"lamp_01": lamp.model_copy(update={"fields": fields})}
            )
            result = await worker.evaluate(
                single.model_copy(update={"context": context})
            )
            overview = next(
                r.need["overview"]
                for r in result.reasons
                if isinstance(r.need, dict) and "overview" in r.need
            )
            assert isinstance(overview, dict)
            actual = overview["actual"]
            assert isinstance(actual, dict)
            item = actual["lamp_01"]
            assert isinstance(item, dict) and item["reachable"] is state
    finally:
        await worker.close()
    assert first.desired == {} and first.once == () and first.due_at is None
    assert [reason.rule_id for reason in first.reasons] == ["idle"]
    assert first.state == {"revision": 1}
    assert second == first
    # Inputs, the resource snapshot and the result all cross the process boundary.
    assert lit.desired["lamp_01"].value == {
        "on": True,
        "brightness_percent": 86,
        "kelvin": 4000,
    }
    action = lit.desired["lamp_01"].action
    assert action is not None and action.service == "light.turn_on"
    assert action.data == {"brightness": 219, "color_temp_kelvin": 4000}
    assert worker.failure is None


def one_lamp_in_one_group(configuration: Document) -> Request:
    seen = datetime(2030, 1, 1, 18, 0, tzinfo=UTC)

    def valid(value: JsonValue) -> FieldValue:
        return FieldValue(value=value, status="valid")

    lamp = Resource(
        binding_ref="binding_01",
        observation_ref="observation_01",
        observed_at=seen,
        fields={
            "actual": valid({"power": False, "modes": ["color_temp"]}),
            "origin": valid("automatic"),
            "producer_id": valid("kaleido.luma"),
            "reachable": valid(True),
        },
    )
    return Request(
        inputs={
            "day.phase": {"value": valid("evening")},
            "lightgroup.slot_01": {"members": valid({"lamp_01": False})},
            "presence.location": {"value": valid("home")},
            "room.dark_living": {"value": valid(True)},
        },
        configuration={
            **configuration,
            "setup_complete": True,
            "resources": [{"template": "light", "resource": "lamp_01"}],
            "groups": [{"contract": "lightgroup.slot_01"}],
        },
        context=Context(resources={"lamp_01": lamp}),
        state={},
        now=seen,
        feedback=(),
    )


def test_state_keys_survive_kaleido_redaction() -> None:
    # Protected words in a state key make Kaleido refuse to save it (design D9).
    from kaleido_luma.observations import Phase
    from kaleido_luma.state import (
        Attempt,
        Calibration,
        DarkMemory,
        Departure,
        Evening,
        Goal,
        Hallway,
        LampReading,
        LiveMemory,
        ManualException,
        MediaHold,
        MediaOverride,
        NightPath,
        RoomCommand,
        SimulationRun,
        SleepEpisode,
        SourceMemory,
        State,
        TrialRun,
        WakeLight,
        load_state,
    )

    moment = datetime(2030, 1, 1, tzinfo=UTC)
    state = State(
        last_phase=Phase("evening", "evening", moment),
        members={"lightgroup.slot_01": frozenset({"lamp_01"})},
        departure=Departure(moment, elsewhere=True),
        sleep=SleepEpisode("episode_01", True, frozenset({"lamp_01"})),
        burn=moment,
        darkness=DarkMemory(True, "activation_01", moment),
        exceptions={"lamp_01": ManualException(moment, "observation_01")},
        reset_at=moment,
        execution={"lamp_01": Attempt(Goal(True, 86, 4000), 1, 1, moment)},
        bathroom={"lamp_01": moment},
        media=MediaHold("appletv", True, moment),
        media_daylight_off=True,
        rooms={"room": RoomCommand(moment, "off", "press_01")},
        modes={"work_light": moment},
        hallway=Hallway(moment, False),
        night=NightPath(moment, "back", moment, frozenset({"lamp_01"}), moment, moment),
        waking=WakeLight(moment, frozenset({"lamp_01"})),
        calibration=Calibration(
            "event_01",
            "living",
            "running",
            moment,
            moment,
            (("lamp_01", False),),
            1,
            moment,
            {"primary": 2.0},
            (LampReading("lamp_01", 255, {"primary": 102.0}, True),),
            {"lamp_02": "nicht erreichbar"},
            "",
        ),
        sources={
            "folder_1": SourceMemory({0: (255, 0, 0), 1: None}, moment),
            "screen": SourceMemory(
                {0: (255, 0, 0)},
                live=LiveMemory(
                    votes={"m0_0": (1.0, 0, 255)},
                    chosen={0: 0},
                    frame={"m0_0": (0, 255, 255), "level": (223, 72, 0)},
                    sequence=1,
                    captured=moment,
                    pending=None,
                    smoothed=92.5,
                    brightness=93,
                ),
            ),
        },
        override=MediaOverride("tv", "immersive"),
        week={
            "1": "2030-01-01",
            "cursor": 2,
            "take": {"activation": "test", "page": 0},
        },  # LH R17/R32
        evenings={
            "2030-01-01": Evening(moment, ("lamp_01",), ((5, 0, True),), ((9, None),))
        },
        simulation=SimulationRun("2030-01-02", moment, "2030-01-01"),
        trial=TrialRun(
            "simulation",
            moment,
            moment,
            moment,
            ("lamp_01",),
            "red",
            {"private": True, "where": "away", "dark": True, "call": False},
            {"revision": 1},
        ),
    )
    document = state.to_document()
    # Every key of the state is covered here, and reading it back loses nothing.
    # Bathroom and hallway share the key "areas".
    assert len(document) == len(vars(state)) - 1
    assert Redactor().clean(document) == document
    assert load_state(document) == state
