"""Observed lighting, real phase history and approved explanations."""

import json
from pathlib import Path

from test_colouring import Room, configuration

from kaleido_luma.explain import CAUSE_MESSAGES


def test_observed_lights_are_independent_of_targets() -> None:
    result = Room(configuration()).run()
    assert result.desired
    assert result.dashboard["lights"].progress == 0
    assert result.dashboard["phase"].headline == "Abend"
    assert not result.dashboard["phase"].events
    assert (
        result.dashboard["light_rule"].detail == "Dunkler Raum, Licht der Tagesphase."
    )


def test_only_approved_explanations_link_to_targets() -> None:
    manifest = json.loads((Path(__file__).parents[2] / "manifest.json").read_bytes())
    approved = manifest["mcp_reason_messages"]
    for rule, message in CAUSE_MESSAGES.values():
        assert message in approved[rule]
    result = Room(configuration()).run()
    assert set(result.dashboard) <= set(manifest["dashboard"])
    need = result.reasons[0].need
    assert isinstance(need, dict)
    linked = need["resource_reasons"]
    assert isinstance(linked, dict)
    for name in result.desired:
        row = linked[name]
        assert isinstance(row, dict)
        assert row["message"] in approved[row["rule"]]
    assert "light_source" not in approved


def test_media_uses_confirmed_source_and_drops_stale_playback() -> None:
    room = Room(configuration())
    room.lead = "pc"
    assert room.run().dashboard["playback"].headline == "PC · Wiedergabe"
    room.playback_available = False
    assert room.run(1).dashboard["playback"].headline == "Keine bestätigte Wiedergabe"
