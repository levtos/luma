"""The plugin loads in a real Kaleido worker process (L0.2 completion criterion).

Uses Kaleido's own installer (runtime profile, manifest, configuration defaults)
and its real spawned worker, pinned in ``pyproject.toml``.
"""

import shutil
from datetime import UTC, datetime
from pathlib import Path

import pytest
from kaleido.adapters.postgres import migrations_from
from kaleido.core.plugins import PluginSpec, install
from kaleido.core.work_process import Request, Worker
from kaleido.host.security import Redactor
from kaleido_sdk import Manifest

ROOT = Path(__file__).parents[2]
SHIPPED = ("manifest.json", "pyproject.toml", "migrations", "src")


@pytest.fixture
def source(tmp_path: Path) -> Path:
    """Only what a release ships: no tests, no caches, no repository files."""
    target = tmp_path / "source"
    target.mkdir()
    for name in SHIPPED:
        origin = ROOT / name
        if origin.is_dir():
            shutil.copytree(
                origin, target / name, ignore=shutil.ignore_patterns("__pycache__")
            )
        else:
            shutil.copy2(origin, target / name)
    return target


async def test_kaleido_installs_and_a_real_worker_evaluates(
    source: Path, tmp_path: Path, manifest: Manifest
) -> None:
    spec = PluginSpec(manifest.id, str(source), manifest.version, {})
    plugin = install(tmp_path / "installed", spec)
    assert plugin.manifest == manifest
    # Kaleido fills in the schema defaults for an empty configuration.
    assert plugin.configuration == {
        "setup_complete": False,
        "unknown_presence": "present",
        "neutral_wish": {"kelvin": 4000, "brightness_percent": 50},
    }
    assert set(migrations_from(plugin.directory / "migrations")) == {"001_state.sql"}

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
    finally:
        await worker.close()
    assert first.desired == {} and first.once == () and first.due_at is None
    assert [reason.rule_id for reason in first.reasons] == ["idle"]
    assert first.state == {"revision": 1}
    assert second == first
    assert worker.failure is None


def test_state_keys_survive_kaleido_redaction() -> None:
    # Protected words in a state key make Kaleido refuse to save it (design D9).
    from kaleido_luma.state import State

    document = State().to_document()
    assert Redactor().clean(document) == document
