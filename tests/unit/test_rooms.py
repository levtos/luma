"""Room buttons: what a press holds and what ends it (LH §5.4, R30)."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from kaleido_luma.observations import Press
from kaleido_luma.rules import manual
from kaleido_luma.state import RoomCommand

PRESSED = datetime(2030, 3, 1, 20, 0, tzinfo=UTC)
BEFORE = PRESSED - timedelta(minutes=1)
AFTER = PRESSED + timedelta(minutes=1)
AREAS = {"room": frozenset({"lamp_01"}), "kitchen": frozenset({"lamp_02"})}
QUIET: dict[str, Any] = {
    "asleep": False,
    "slept_at": None,
    "away_at": None,
    "parents_at": None,
    "left_at": None,
    "expired": frozenset(),
}


def press(on: bool, *, long: bool = False, at: datetime = PRESSED) -> Press:
    return Press("room", on, long, at, "press_01")


def run(
    previous: dict[str, RoomCommand], *presses: Press, **ends: object
) -> manual.Rooms:
    return manual.buttons(previous, presses, AREAS, **(QUIET | ends))


ON = {"room": RoomCommand(PRESSED, "on")}
OFF = {"room": RoomCommand(PRESSED, "off")}


@pytest.mark.parametrize(
    "ends",
    [
        {"asleep": True},
        {"slept_at": AFTER},
        {"away_at": AFTER},
        {"parents_at": AFTER},
        {"left_at": AFTER},
        {"expired": frozenset({"lamp_01"})},
    ],
)
def test_on_ends_but_the_press_stays_answered(ends: dict[str, object]) -> None:
    result = run(ON, **ends)
    assert result.on == frozenset() and result.off == frozenset()
    assert result.answered == {"lamp_01": PRESSED}


@pytest.mark.parametrize(
    "ends",
    [{"asleep": True}, {"slept_at": BEFORE}, {"parents_at": AFTER}, {"left_at": AFTER}],
)
def test_off_survives_the_parents_leaving_and_the_night(
    ends: dict[str, object],
) -> None:
    assert run(OFF, **ends).off == {"lamp_01"}


@pytest.mark.parametrize("ends", [{"slept_at": AFTER}, {"away_at": AFTER}])
def test_off_ends_at_sleep_start_and_really_away(ends: dict[str, object]) -> None:
    assert run(OFF, **ends).off == frozenset()


def test_older_bounds_do_not_end_a_newer_press() -> None:
    result = run({}, press(True), slept_at=BEFORE, away_at=BEFORE, left_at=BEFORE)
    assert result.on == {"lamp_01"} and result.pressed == {"lamp_01"}


def test_on_during_sleep_is_the_night_path_and_holds_nothing() -> None:
    result = run({}, press(True), asleep=True)
    assert result.commands == {} and result.pressed == frozenset()


def test_off_during_sleep_still_counts() -> None:
    assert run({}, press(False), asleep=True).off == {"lamp_01"}


def test_long_on_lifts_an_off_but_holds_nothing() -> None:
    result = run(OFF, press(True, long=True, at=AFTER))
    assert result.on == result.off == frozenset()
    assert result.answered == {"lamp_01": AFTER}


def test_long_on_keeps_a_held_light() -> None:
    assert run(ON, press(True, long=True, at=AFTER)).on == {"lamp_01"}


def test_off_replaces_on_and_other_areas_stay() -> None:
    kitchen = {"kitchen": RoomCommand(BEFORE, "on")}
    result = run(ON | kitchen, press(False, at=AFTER))
    assert result.on == {"lamp_02"} and result.off == {"lamp_01"}


def test_the_newest_press_decides_for_a_shared_lamp() -> None:
    areas = {"room": AREAS["room"], "bed": AREAS["room"]}
    previous = {"bed": RoomCommand(BEFORE, "on"), "room": RoomCommand(PRESSED, "off")}
    result = manual.buttons(previous, (), areas, **QUIET)
    assert not result.on and result.off == {"lamp_01"}


def test_a_source_that_is_not_configured_is_dropped() -> None:
    result = run({"attic": RoomCommand(PRESSED, "on")})
    assert result.commands == {} and result.on == frozenset()


def test_prisma_buttons_without_settings_and_existing_routes() -> None:
    from kaleido_luma.settings import read_settings

    a, b = "lightgroup.slot_01", "lightgroup.slot_02"
    members = {a: frozenset({"lamp_01"}), b: frozenset({"lamp_02"})}
    for legacy in (False, True):
        cfg = read_settings(
            {
                "groups": [{"contract": a, "living": True}, {"contract": b}],
                "room_controls": [{"source": "room", "groups": [b]}] if legacy else [],
            }
        )
        areas = manual.button_areas(cfg, members, {"room"})
        expected = members[b if legacy else a]
        assert manual.buttons({}, (press(True),), areas, **QUIET).on == expected
        assert manual.buttons({}, (press(False),), areas, **QUIET).off == expected
