"""The bathroom limit: unclear lamps and a new switch-on (LH §5.7, R43)."""

from datetime import UTC, datetime, timedelta

from kaleido_luma.observations import Lamp
from kaleido_luma.rules import areas
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.settings import Settings

START = datetime(2030, 3, 1, 18, 0, tzinfo=UTC)
LATER = START + timedelta(minutes=90)
HOME = Presence(Whereabouts.HOME)
SETTINGS = Settings(bathroom_lamps=("lamp_01",))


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
