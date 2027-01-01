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
    linked: set[str] = set()
    for reason in result.reasons:
        if reason.message in approved.get(reason.rule_id, []):
            assert isinstance(reason.need, dict)
            names = reason.need["lamps"]
            assert isinstance(names, list)
            linked.update(name for name in names if isinstance(name, str))
    assert set(result.desired) == linked
    assert "light_source" not in approved
