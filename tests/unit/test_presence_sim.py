"""Presence simulation through the whole plugin (LH §5.6, §15 R16, R17; luma#20)."""

from datetime import datetime, timedelta
from typing import Any, cast

from kaleido_sdk import Evaluation, FieldValue
from test_colouring import NOW, Room, configuration, fact, wished


class House(Room):
    """The test room with Prisma's simulation frame; it turns dark at NOW."""

    def __init__(self, **extra: Any) -> None:
        super().__init__(configuration(**extra))
        self.actual = {"color": {"xy": [0.41, 0.33]}}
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
    house.sleep = "sleep"
    house.at(minutes(181))
    house.sleep = "awake"
    return house


def away_the_next_day(house: House, after_dark: int) -> Evaluation:
    house.where = "away"
    house.dark_since = minutes(0, 1)
    return house.at(minutes(after_dark, 1))


def lit(result: Evaluation) -> list[bool]:
    return [wished(result, name)["on"] for name in ("lamp_01", "lamp_02")]


def test_an_evening_at_home_is_noted_from_darkness_on() -> None:
    house = evening_at_home()
    # LH R17/D7. Actual values and milliseconds, empty map means all off.
    assert "evening_2030-12-24" not in house.state
    assert stored(house, "week")["1"] == "2030-12-24"
    assert house.data["evenings"]["2030-12-24:0"]["frames"] == [
        [60000, {"lamp_01": [0.41, 0.33], "lamp_02": True}],
        [10800000, {}],
    ]


def test_a_later_departure_joins_at_the_current_moment() -> None:
    house = evening_at_home()
    first = away_the_next_day(house, 30)
    assert lit(first) == [True, True] and wished(first, "lamp_01")["xy"] == [0.41, 0.33]
    result = house.run(
        1
    )  # LH R17: confirm actual power before asserting the next change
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
    restarted.state, restarted.now, restarted.data = house.state, house.now, house.data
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


def test_the_first_departure_has_day_phase_light_until_local_end() -> None:
    house = House()
    house.where = "away"
    assert lit(house.at(minutes(60))) == [True, True]
    house.phase, house.phase_start = "early_night", minutes(240)
    assert lit(house.at(minutes(241))) == [True, True]
    house.phase = "night"
    assert lit(house.at(minutes(245))) == [True, True]
    assert lit(house.at(minutes(500))) == [False, False]


def test_an_unclear_frame_starts_nothing_and_morning_ends_it() -> None:
    house = evening_at_home()
    house.where, house.dark_since = "away", None
    assert lit(house.at(minutes(30, 1))) == [False, False]
    assert "simulation" not in house.state


def test_theater_disqualifies_the_whole_evening() -> None:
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
    assert "1" not in stored(house, "week")  # D7 excludes theater altogether
    assert house.data["evenings"]["2030-12-24"] == {}
    assert lit(away_the_next_day(house, 50)) == [True, True]


def test_switched_off_nothing_is_noted_or_played() -> None:
    house = House(presence_simulation=False)
    house.on = {"lamp_01": True}
    house.at(minutes(1))
    assert not any(key.startswith("evening_") for key in house.state)
    assert lit(away_the_next_day(house, 30)) == [False, False]


def test_pages_late_start_restart_and_morning() -> None:
    # LH S30 R17. More than forty changes, restart with the same database.
    house = House()
    for i in range(63):
        house.on = {"lamp_01": True}
        house.actual = {"color": {"xy": [0.31 + i / 1000, 0.32]}}
        house.at(minutes(i))
    house.sleep = "sleep"
    house.at(minutes(65))
    assert len(house.data["evenings"]) == 7
    house.where = "parents"
    for week in (1, 2):
        house.dark_since = minutes(0, 7 * week)
        result = house.at(minutes(56, 7 * week))
        if "lamp_01" not in result.desired:
            result = house.run(0.1)
        assert wished(result, "lamp_01")["xy"] == [0.31 + 56 / 1000, 0.32]
        assert stored(house, "simulation")["evening"] == "2030-12-24"
        assert lit(house.at(minutes(66, 7 * week))) == [False, False]
    house.phase = "early_morning"
    house.run(1)
    assert "simulation" not in house.state


def test_invalid_candidate_and_replacement() -> None:
    # LH D7 R17. Replacement becomes visible only after a complete evening.
    from kaleido_sdk import Event

    class Controls(House):
        action = ""

        def _events(self) -> tuple[Event, ...]:
            if not self.action:
                return ()
            return (
                Event(
                    source="view",
                    stream="evening",
                    epoch="test",
                    sequence=1,
                    order=1,
                    event_id="update",
                    kind="evening",
                    payload={"action": self.action, "weekday": 1},
                    occurred_at=self.now,
                    valid_until=self.now + timedelta(seconds=30),
                ),
            )

    h = Controls()
    original = evening_at_home()
    h.state, h.data = original.state, original.data
    h.on = {"lamp_01": True}
    h.dark_since = minutes(0, 7)
    h.at(minutes(1, 7))
    assert "take" not in stored(h, "week")
    h.action = "replace"
    h.at(minutes(2, 7))
    h.action = ""
    assert stored(h, "week")["1"] == "2030-12-24"
    h.actual = {}
    h.at(minutes(5, 7))
    assert "take" not in stored(h, "week") and stored(h, "week")["1"] == "2030-12-24"
    h.actual = {"color": {"xy": [0.55, 0.22]}}
    h.dark_since = minutes(0, 14)
    h.at(minutes(1, 14))
    assert stored(h, "week")["1"] == "2030-12-24"
    h.sleep = "sleep"
    h.at(minutes(60, 14))
    assert stored(h, "week")["1"] == "2031-01-07"
    h.action = "clear"
    h.run(1)
    assert "1" not in stored(h, "week")


def test_nearest_and_spread() -> None:
    # LH R17, §5.6. Sunday is adjacent to Monday. Both signs occur.
    from kaleido_luma.rules.presence_sim import Frame, nearest, play

    assert nearest({"6": "2030-01-06", "2": "2030-01-02"}, "2030-01-07") == "2030-01-06"
    offsets = []
    for d in range(42):
        dark = minutes(0, d)
        from kaleido_luma.rules.presence_sim import local_end

        early = local_end(dark, "01:00")
        frame = Frame(True, dark, dark.date().isoformat(), early)
        result = play(
            {},
            {},
            frame,
            None,
            frozenset({"l"}),
            frozenset({"l"}),
            "evening",
            None,
            dark,
            15,
        )
        assert result.deadline
        offsets.append((result.deadline - early).total_seconds())
    assert -900 <= min(offsets) < 0 < max(offsets) <= 900


def test_restart_during_recording_cannot_qualify() -> None:
    # LH R17: a gap in actual observations invalidates the candidate only.
    h = House()
    h.activation = "first"
    h.on = {"lamp_01": True}
    h.at(minutes(1))
    h.activation = "second"
    h.at(minutes(2))
    h.sleep = "sleep"
    h.at(minutes(60))
    assert "1" not in stored(h, "week")
    assert h.data["evenings"]["2030-12-24"] == {}


def test_local_end_in_both_seasons() -> None:
    import os
    import time
    from datetime import UTC

    from kaleido_luma.rules.presence_sim import local_end

    old = os.environ.get("TZ")
    try:
        os.environ["TZ"] = "Europe/Berlin"
        time.tzset()
        for month, hour in [(1, 0), (7, 23)]:
            dark = datetime(2030, month, 1, 18, tzinfo=UTC)
            assert local_end(dark, "01:00") == datetime(
                2030, month, 2 if hour == 0 else 1, hour, tzinfo=UTC
            )
    finally:
        if old is None:
            del os.environ["TZ"]
        else:
            os.environ["TZ"] = old
        time.tzset()


def test_partial_and_total_colour_outage() -> None:
    from kaleido_sdk import Resource

    class Outage(House):
        missing = "lamp_02"

        def _resource(self, name: str) -> Resource:
            item = super()._resource(name)
            if name == self.missing:
                item.fields["reachable"] = fact(False)
            return item

    house = Outage()
    house.on = {"lamp_01": True, "lamp_02": True}
    house.at(minutes(1))
    assert house.data["evenings"]["2030-12-24:0"]["frames"] == [
        [60000, {"lamp_01": [0.41, 0.33]}]
    ]
    house.missing = ""
    house.at(minutes(2))
    house.sleep = "sleep"
    house.at(minutes(3))
    assert stored(house, "week")["1"] == "2030-12-24"
    house = Outage()
    house.missing = "lamp_01"
    house.at(minutes(1))
    assert "Farblampe" in stored(house, "week")["reason1"]
