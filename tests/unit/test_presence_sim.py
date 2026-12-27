"""Presence simulation through the whole plugin (LH §5.6, §15 R16, R17; luma#20)."""

from datetime import datetime, timedelta
from typing import Any, cast

from kaleido_sdk import Evaluation, FieldValue
from test_colouring import NOW, Room, configuration, fact, wished


class House(Room):
    """The test room with Prisma's simulation frame; it turns dark at NOW."""

    def __init__(self, **extra: Any) -> None:
        super().__init__(configuration(**extra))
        self.where = "home"
        self.dark_since: datetime | None = NOW
        self.phase = "evening"
        self.phase_start = NOW

    def _inputs(self) -> dict[str, dict[str, FieldValue]]:
        away = self.where != "home"
        dark = self.dark_since is not None
        return super()._inputs() | {
            "day.phase": {
                "value": fact(self.phase),
                "main": fact("night" if "night" in self.phase else "evening"),
                "start": fact(self.phase_start.isoformat()),
            },
            "presence.location": {"value": fact(self.where, NOW - timedelta(days=2))},
            "presence.simulation": {
                "value": fact(away and dark),
                "dark_since": fact((self.dark_since or self.now).isoformat()),
                "dark_evening": fact(dark),
            },
        }

    def at(self, moment: datetime) -> Evaluation:
        return self.run((moment - self.now).total_seconds())


def stored(house: Room, key: str) -> dict[str, Any]:
    return cast(dict[str, Any], house.state[key])


def minutes(count: int, day: int = 0) -> datetime:
    return NOW + timedelta(days=day, minutes=count)


def evening_at_home() -> House:
    """Lamps on a minute after dark, off three hours later."""
    house = House()
    house.on = {"lamp_01": True, "lamp_02": True}
    house.at(minutes(1))
    house.on = {"lamp_01": False, "lamp_02": False}
    house.at(minutes(180))
    return house


def away_the_next_day(house: House, after_dark: int) -> Evaluation:
    house.where = "away"
    house.dark_since = minutes(0, 1)
    return house.at(minutes(after_dark, 1))


def lit(result: Evaluation) -> list[bool]:
    return [wished(result, name)["on"] for name in ("lamp_01", "lamp_02")]


def test_an_evening_at_home_is_noted_from_darkness_on() -> None:
    house = evening_at_home()
    noted = stored(house, "evening_2030-12-24")
    assert noted["lamps"] == ["lamp_01", "lamp_02"]
    assert noted["changes"] == [[1, 0, 1], [1, 1, 1], [180, 0, 0], [180, 1, 0]]


def test_a_later_departure_joins_at_the_current_moment() -> None:
    result = away_the_next_day(evening_at_home(), 30)
    assert lit(result) == [True, True]
    assert "24.12." in " ".join(r.message for r in result.reasons)
    assert result.due_at == minutes(180, 1)


def test_the_replayed_evening_ends_as_it_did() -> None:
    house = evening_at_home()
    away_the_next_day(house, 30)
    assert lit(house.at(minutes(181, 1))) == [False, False]
    assert lit(house.at(minutes(600, 1))) == [False, False]  # no second round


def test_a_restart_keeps_the_chosen_evening() -> None:
    house = evening_at_home()
    away_the_next_day(house, 30)
    restarted = House()
    restarted.state, restarted.now = house.state, house.now
    restarted.where, restarted.dark_since = "away", house.dark_since
    result = restarted.at(minutes(60, 1))
    assert stored(restarted, "simulation")["evening"] == "2030-12-24"
    assert lit(result) == [True, True]


def test_coming_home_ends_it_at_once() -> None:
    house = evening_at_home()
    away_the_next_day(house, 30)
    house.where = "home"
    result = house.at(minutes(200, 1))
    assert "simulation" not in house.state
    assert lit(result) == [True, True]  # the dark room, not the recording


def test_the_first_departure_has_day_phase_light_until_early_night() -> None:
    house = House()
    house.where = "away"
    assert lit(house.at(minutes(60))) == [True, True]
    house.phase, house.phase_start = "early_night", minutes(240)
    spread = house.now.date().toordinal() % 31
    assert lit(house.at(minutes(240 + spread + 1))) == [False, False]
    house.phase = "night"
    assert lit(house.at(minutes(400))) == [False, False]


def test_an_unclear_frame_starts_nothing_and_morning_ends_it() -> None:
    house = evening_at_home()
    house.where, house.dark_since = "away", None
    assert lit(house.at(minutes(30, 1))) == [False, False]
    assert "simulation" not in house.state


def test_theater_times_are_played_with_day_phase_light() -> None:
    house = House(sources={"tv": {"standard": "theater"}})
    house.on = {"lamp_01": True, "lamp_02": True}
    house.at(minutes(1))
    house.lead = "tv"
    house.at(minutes(10))
    house.on = {"lamp_01": False, "lamp_02": False}
    house.at(minutes(11))
    house.playback = "idle"
    house.on = {"lamp_01": True, "lamp_02": True}
    house.at(minutes(100))
    assert stored(house, "evening_2030-12-24")["theater"] == [[10, 100]]
    assert lit(away_the_next_day(house, 50)) == [True, True]


def test_switched_off_nothing_is_noted_or_played() -> None:
    house = House(presence_simulation=False)
    house.on = {"lamp_01": True}
    house.at(minutes(1))
    assert not any(key.startswith("evening_") for key in house.state)
    assert lit(away_the_next_day(house, 30)) == [False, False]
