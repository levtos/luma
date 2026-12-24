"""Winner per lamp, protection and Kelvin definitions (LH §4.4, §5.1, §15 R4)."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from kaleido_luma.design.kelvin import tone_at
from kaleido_luma.design.wish import (
    DayPhase,
    Groups,
    Plan,
    WishBasis,
    nudged,
    plan,
)
from kaleido_luma.observations import Lamp, Phase
from kaleido_luma.rules.chain import Cause, Decision, Light
from kaleido_luma.rules.manual import Protection
from kaleido_luma.settings import Settings, Tone, read_settings

NOW = datetime(2030, 3, 1, 18, 0, tzinfo=UTC)
EVENING = DayPhase(WishBasis.PHASE, Phase("evening", "evening"))
ONE, TWO = "lightgroup.slot_01", "lightgroup.slot_02"


def lamp(name: str, **changes: object) -> Lamp:
    values: dict[str, object] = {
        "on": False,
        "reachable": True,
        "modes": frozenset({"color_temp"}),
    } | changes
    return Lamp(name, "light", **values)  # type: ignore[arg-type]


def settings(*groups: dict[str, Any]) -> Settings:
    configuration: dict[str, Any] = {"groups": list(groups)}
    return read_settings(configuration)


def groups(**members: set[str]) -> Groups:
    healthy = {
        f"lightgroup.slot_{name[1:]}": frozenset(lamps)
        for name, lamps in members.items()
    }
    return Groups(healthy, {}, healthy)


def released(configured: Settings, healthy: Groups, lamps: dict[str, Lamp]) -> Plan:
    """The plan while the chain lets light burn and nothing is protected."""
    dark = Decision(Light.ON, Cause.DARK)
    return plan(configured, EVENING, healthy, lamps, NOW, dark, {}, frozenset())


@pytest.mark.parametrize(
    ("first", "second", "expected"), [(ONE, TWO, 81), (TWO, ONE, 77)]
)
def test_equal_size_groups_follow_the_configured_order(
    first: str, second: str, expected: int
) -> None:
    nudges = {ONE: -6, TWO: -10}
    configured = settings(
        *({"contract": slot, "nudge_percent": nudges[slot]} for slot in (first, second))
    )
    result = released(
        configured,
        groups(g01={"lamp_01"}, g02={"lamp_01"}),
        {"lamp_01": lamp("lamp_01")},
    )
    assert result.targets["lamp_01"].brightness_percent == expected
    assert result.ties == ((first, second),)


def test_nudge_stays_in_range_and_never_switches_off() -> None:
    assert nudged(86, -10) == 77
    assert nudged(100, 50) == 100
    assert nudged(1, -50) == 1


def test_a_released_colour_group_never_switches_the_white_ceiling_lamp() -> None:
    configured = settings(
        {"contract": ONE},
        {"contract": TWO, "release": {"phases": {"evening": False}}},
    )
    result = released(
        configured,
        groups(g01={"lamp_colour"}, g02={"lamp_ceiling"}),
        {
            "lamp_colour": lamp("lamp_colour", modes=frozenset({"xy"})),
            "lamp_ceiling": lamp("lamp_ceiling", on=True),
        },
    )
    assert result.targets["lamp_colour"].on
    # Not released and nothing else needs it: off, no stranded lamp.
    assert not result.targets["lamp_ceiling"].on


@pytest.mark.parametrize(
    ("changes", "cause"),
    [
        ({"reachable": False}, Protection.UNCLEAR),
        ({"on": None}, Protection.UNCLEAR),
        ({"modes": None}, Protection.CAPABILITY),
    ],
)
def test_unclear_lamps_have_no_desired_state(
    changes: dict[str, object], cause: Protection
) -> None:
    result = released(
        settings({"contract": ONE}),
        groups(g01={"lamp_01"}),
        {"lamp_01": lamp("lamp_01", **changes)},
    )
    assert result.targets == {} and result.protected == {"lamp_01": cause}


def test_members_luma_was_not_given_are_reported() -> None:
    result = released(
        settings({"contract": ONE}),
        groups(g01={"lamp_01", "lamp_99"}),
        {"lamp_01": lamp("lamp_01")},
    )
    assert result.unselected == ("lamp_99",)


def test_ramp_is_deterministic_and_stops_at_its_target() -> None:
    ramp = Tone("ramp", from_kelvin=6500, to_kelvin=2700, duration_s=600)
    values = [tone_at(ramp, NOW, NOW + timedelta(seconds=s)) for s in (0, 29, 30, 600)]
    assert [value.kelvin for value in values] == [6500, 6500, 6310, 2700]
    assert values[0].next_change == NOW + timedelta(seconds=30)
    assert values[-1].next_change is None
    # Without a known start a definition does not move and needs no deadline.
    assert tone_at(ramp, None, NOW).kelvin == 2700


def test_every_deadline_lies_after_now() -> None:
    swing = Tone(
        "swing", from_kelvin=2700, to_kelvin=4000, interval_s=60, transition_s=10
    )
    for seconds in range(0, 200):
        moment = NOW + timedelta(seconds=seconds, milliseconds=999)
        change = tone_at(swing, NOW, moment).next_change
        assert change is not None and change > moment


@pytest.mark.parametrize(
    "configuration",
    [
        {"kelvin": {"phases": {"night": {"kind": "swing", "from_kelvin": 2700}}}},
        {"kelvin": {"phases": {"noon": {"kind": "static", "kelvin": 2700}}}},
        {"groups": [{"contract": "lightgroup.slot_13"}]},
        {"resources": [{"template": "light", "resource": "lamp_01"}] * 2},
    ],
)
def test_invalid_settings_are_refused(configuration: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        read_settings(configuration)  # type: ignore[arg-type]


def test_detail_phases_inherit_their_main_phase() -> None:
    values = read_settings({"brightness": {"details": {"early_night": 50}}})
    assert values.brightness.at("early_night", "evening") == 50
    assert values.brightness.at("late_evening", "evening") == 86
    assert values.kelvin.at("early_morning", "morning").kelvin == 6500
