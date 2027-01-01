"""Switch-on times and auto-off for hallway and bathroom (LH §5.7)."""

from datetime import UTC, datetime, timedelta

import pytest

from kaleido_luma.observations import Lamp, Motion
from kaleido_luma.rules import areas
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.settings import Settings
from kaleido_luma.state import State, load_state

START = datetime(2030, 3, 1, 18, 0, tzinfo=UTC)
LATER = START + timedelta(minutes=90)
HOME = Presence(Whereabouts.HOME)
SETTINGS = Settings(bathroom_lamps=("lamp_01",), hallway_lamps=("lamp_01",))


def bath(lamp: Lamp, started: datetime | None) -> areas.Bathroom:
    previous = {} if started is None else {"lamp_01": started}
    return areas.bathroom({}, SETTINGS, HOME, (lamp,), previous, LATER)


def lamp(**changes: object) -> Lamp:
    values: dict[str, object] = {"on": True, "reachable": True} | changes
    return Lamp("lamp_01", "switch", **values)  # type: ignore[arg-type]


def test_an_unclear_lamp_keeps_its_time_and_gets_no_command() -> None:
    for unclear in (lamp(on=None), lamp(reachable=False)):
        result = bath(unclear, START)
        assert result.since == {"lamp_01": START} and result.off == {}


def test_off_and_on_again_after_the_limit_starts_a_new_deadline() -> None:
    switched = LATER - timedelta(minutes=1)
    result = bath(lamp(origin_at=switched), START)
    assert result.since == {"lamp_01": switched} and result.off == {}
    assert result.deadline == switched + timedelta(hours=1)


def test_a_lamp_that_already_burned_long_enough_goes_off_at_once() -> None:
    result = bath(lamp(origin_at=START), None)
    assert result.off == {"lamp_01": areas.BathCause.LIMIT}


def test_an_off_lamp_and_other_lamps_hold_no_time() -> None:
    assert bath(lamp(on=False), START).since == {}
    other = Lamp("lamp_02", "switch", on=True, reachable=True)
    assert bath(other, None).since == {}


@pytest.mark.parametrize("origin_at", [None, START])
def test_bathroom_keeps_the_time_until_the_lamp_reports_off(
    origin_at: datetime | None,
) -> None:
    limit = timedelta(seconds=SETTINGS.bathroom_limit_s)
    burning = lamp(origin_at=origin_at)
    state = load_state(
        State(
            bathroom=areas.bathroom({}, SETTINGS, HOME, [burning], {}, START).since
        ).to_document()
    )
    for now in (START + limit / 2, START + limit + limit / 4, START + 2 * limit):
        result = areas.bathroom({}, SETTINGS, HOME, [burning], state.bathroom, now)
        assert result.since == {"lamp_01": START}
        expired = now >= START + limit
        assert result.deadline == (None if expired else START + limit)
        assert result.off == ({"lamp_01": areas.BathCause.LIMIT} if expired else {})
        state = State(bathroom=result.since)

    off = areas.bathroom({}, SETTINGS, HOME, [lamp(on=False)], state.bathroom, now)
    assert not off.since and not off.off
    on = areas.bathroom({}, SETTINGS, HOME, [lamp()], off.since, now)
    assert on.since == {"lamp_01": now}
    assert on.deadline == now + limit and not on.off


@pytest.mark.parametrize("origin_at", [None, START])
def test_hallway_keeps_the_time_until_the_lamp_reports_off(
    origin_at: datetime | None,
) -> None:
    limit = timedelta(seconds=SETTINGS.hallway_off_s)
    burning = lamp(origin_at=origin_at)
    first = areas.hallway({}, SETTINGS, [], [burning], None, {}, None, START)
    assert first.deadline == START + limit
    # A new motion postpones off to the end of the movement plus the limit.
    stop = START + limit / 2
    motions = [Motion(True, stop - timedelta(seconds=1)), Motion(False, stop)]
    moving = areas.hallway(
        {}, SETTINGS, motions, [burning], first.state, {}, None, stop
    )
    restarted = load_state(State(hallway=moving.state).to_document())
    deadline = stop + limit
    assert moving.deadline == deadline
    previous = restarted.hallway
    for now in (START + limit, deadline + timedelta(seconds=1), deadline + limit):
        result = areas.hallway({}, SETTINGS, [], [burning], previous, {}, None, now)
        assert result.state is not None
        assert result.state.since == {"lamp_01": START}
        expired = now >= deadline
        assert result.deadline == (None if expired else deadline)
        assert result.expired == ({"lamp_01"} if expired else set())
        previous = result.state

    off = areas.hallway({}, SETTINGS, [], [lamp(on=False)], previous, {}, None, now)
    assert off.state is None and not off.expired
    on = areas.hallway({}, SETTINGS, [], [lamp()], off.state, {}, None, now)
    assert on.state is not None and on.state.since == {"lamp_01": now}
    assert on.deadline == now + limit and not on.expired


def test_hallway_restarts_an_expired_timer_on_a_real_new_switch_on() -> None:
    first = areas.hallway({}, SETTINGS, [], [lamp()], None, {}, None, START)
    switched = START + timedelta(seconds=SETTINGS.hallway_off_s + 1)
    later = switched + timedelta(seconds=1)
    new = areas.hallway(
        {}, SETTINGS, [], [lamp(origin_at=switched)], first.state, {}, None, later
    )
    assert new.state is not None and new.state.since == {"lamp_01": switched}
    assert new.deadline == switched + timedelta(seconds=SETTINGS.hallway_off_s)
    assert not new.expired
