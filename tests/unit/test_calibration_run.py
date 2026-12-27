"""A calibration run over time (LH §5.2, §7.1).

A small dark room: the lamps take every command at once and the two meters see
what the burning lamps add to them.
"""

from datetime import UTC, datetime, timedelta
from typing import Any

from kaleido_sdk import (
    Context,
    Document,
    Evaluation,
    Event,
    FieldValue,
    Resource,
    snapshot,
)

from kaleido_luma import evaluate

START = datetime(2030, 3, 1, 23, 0, tzinfo=UTC)
CONFIGURATION: Document = {
    "setup_complete": True,
    "resources": [
        {"template": "light", "resource": "lamp_01"},
        {"template": "switch", "resource": "lamp_02"},
        {"template": "light", "resource": "hall_01"},
        {"template": "light", "resource": "bath_01"},
    ],
    "hallway_lamps": ["hall_01"],
    "bathroom_lamps": ["bath_01"],
    "calibration": {"settle_s": 20},
}
DARK = {"primary": 2.0, "secondary": 1.0}
# What a lamp adds at full brightness.
FULL = {"lamp_01": (100.0, 50.0), "lamp_02": (10.0, 5.0), "hall_01": (20.0, 0.0)}


def fact(value: Any, since: datetime | None = None, status: str = "valid") -> Any:
    return FieldValue(value=value, status=status, since=since)


class Room:
    def __init__(self, configuration: Document = CONFIGURATION) -> None:
        self.configuration = configuration
        self.now = START
        self.sleep = "awake"
        self.place = "home"
        self.raw = True  # Prisma publishes the raw readings
        self.state: Document = {}
        self.count = 0
        self.follows = {name: True for name in (*FULL, "bath_01")}
        self.reachable = {name: True for name in self.follows}
        self.lamps: dict[str, dict[str, Any]] = {
            name: {
                "on": False,
                "brightness": 255,
                "kelvin": 2700,
                "origin": "automatic",
                "seen": START - timedelta(hours=2),
            }
            for name in self.follows
        }
        self.sent: list[tuple[str, bool]] = []

    def lux(self, meter: int) -> float:
        added = sum(
            FULL.get(name, (0.0, 0.0))[meter]
            * (1 if name == "lamp_02" else lamp["brightness"] / 255)
            for name, lamp in self.lamps.items()
            if lamp["on"]
        )
        return (DARK["primary"], DARK["secondary"])[meter] + added

    def _inputs(self) -> dict[str, dict[str, FieldValue]]:
        living = {"value": fact(True)}
        hall = {"value": fact(True)}
        if self.raw:
            living["raw_primary"] = fact(self.lux(0), self.now)
            living["raw_secondary"] = fact(self.lux(1), self.now)
            hall["raw_primary"] = fact(self.lux(0), self.now)
        return {
            "day.phase": {"value": fact("night"), "main": fact("night")},
            "presence.location": {"value": fact(self.place)},
            "sleep.state_view": {"value": fact(self.sleep)},
            "room.dark_living": living,
            "room.dark_hallway": hall,
        }

    def _resource(self, name: str) -> Resource:
        lamp = self.lamps[name]
        actual: Document = {"power": lamp["on"]}
        if name == "lamp_02":
            actual["modes"] = ["onoff"]
        else:
            actual["modes"] = ["color_temp"]
            if lamp["on"]:
                actual |= {
                    "brightness": lamp["brightness"],
                    "kelvin": lamp["kelvin"],
                }
        return Resource(
            binding_ref="binding",
            observation_ref=f"observation_{self.count}",
            observed_at=self.now,
            fields={
                "actual": fact(actual),
                "reachable": fact(self.reachable[name]),
                "origin": fact(lamp["origin"]),
                "observed_at": fact(lamp["seen"].isoformat()),
            },
        )

    def press(self, kind: str, payload: Document) -> Event:
        self.count += 1
        return Event(
            source="view" if kind == "calibrate" else "prisma",
            stream="view" if kind == "calibrate" else "button",
            epoch="epoch_1",
            sequence=self.count,
            order=self.count,
            event_id=f"event_{self.count}",
            kind=kind,
            payload=payload,
            occurred_at=self.now,
            valid_until=self.now + timedelta(seconds=30),
        )

    def evaluate(self, *events: Event) -> Evaluation:
        context = Context(
            resources={name: self._resource(name) for name in self.lamps},
            events=events,
        )
        result = evaluate(
            snapshot(self._inputs(), context),
            self.configuration,
            self.state,
            self.now,
            (),
        )
        self.state = dict(result.state)
        for name, desired in result.desired.items():
            if desired.action is None:
                continue
            on = desired.action.service.endswith("turn_on")
            self.sent.append((name, on))
            if not self.follows[name]:
                continue
            lamp = self.lamps[name]
            lamp["on"] = on
            data = desired.action.data
            lamp["brightness"] = data.get("brightness", lamp["brightness"])
            lamp["kelvin"] = data.get("color_temp_kelvin", lamp["kelvin"])
            lamp["origin"], lamp["seen"] = "automatic", self.now
        return result

    def start(self, room: str = "living", **more: Any) -> Evaluation:
        payload = {"action": "start", "room": room, **more}
        return self.evaluate(self.press("calibrate", payload))

    def run(self, seconds: int = 1, limit: int = 2000) -> Evaluation:
        """Let time pass until the run is over."""
        for _ in range(limit):
            self.now += timedelta(seconds=seconds)
            result = self.evaluate()
            if need(result)["status"] in ("done", "aborted"):
                return result
        raise AssertionError("the run did not end")


def need(result: Evaluation) -> Any:
    return next(r.need for r in result.reasons if r.rule_id == "calibration")


def test_a_run_measures_every_lamp_of_the_living_area_and_exports_curves() -> None:
    room = Room()
    room.lamps["hall_01"]["on"] = True
    room.lamps["lamp_01"]["on"] = True
    first = room.start()
    assert need(first)["status"] == "running"
    assert need(first)["step"] == 1
    assert need(first)["steps"] == 7  # dark, five levels and one switch

    result = room.run(seconds=5)
    assert need(result)["status"] == "done"
    assert need(result)["export"] == {
        "room": "living",
        "primary": {
            "calibration": [
                {
                    "lamps": ["lamp_01"],
                    "points": [
                        {"level": 1, "lux": 0.4},
                        {"level": 64, "lux": 25.1},
                        {"level": 128, "lux": 50.2},
                        {"level": 191, "lux": 74.9},
                        {"level": 255, "lux": 100.0},
                    ],
                },
                {"lamps": ["lamp_02"], "points": [{"level": 255, "lux": 10.0}]},
            ]
        },
        "secondary": {
            "calibration": [
                {
                    "lamps": ["lamp_01"],
                    "points": [
                        {"level": 1, "lux": 0.2},
                        {"level": 64, "lux": 12.5},
                        {"level": 128, "lux": 25.1},
                        {"level": 191, "lux": 37.5},
                        {"level": 255, "lux": 50.0},
                    ],
                },
                {"lamps": ["lamp_02"], "points": [{"level": 255, "lux": 5.0}]},
            ]
        },
    }
    assert not any(lamp["on"] for lamp in room.lamps.values())
    assert not any(name == "bath_01" for name, _ in room.sent)


def test_the_hallway_is_measured_with_its_own_meter() -> None:
    room = Room()
    room.start("hall")
    export = need(room.run(seconds=5))["export"]
    assert export["room"] == "hall"
    assert [curve["lamps"] for curve in export["hall"]["calibration"]] == [["hall_01"]]


def test_a_run_works_while_the_setup_is_still_open() -> None:
    room = Room({**CONFIGURATION, "setup_complete": False})
    room.start()
    assert need(room.run(seconds=5))["status"] == "done"
    room.sent.clear()
    room.now += timedelta(minutes=5)
    assert room.evaluate().desired == {}


def test_nothing_starts_without_raw_readings() -> None:
    room = Room()
    room.raw = False
    result = room.start()
    assert need(result)["status"] == "aborted"
    assert "Rohwert" in need(result)["note"]


def test_nothing_starts_while_asleep_or_away() -> None:
    room = Room()
    room.sleep = "sleep"
    assert need(room.start())["note"] == "Du schläfst oder wachst gerade auf"
    room.sleep, room.place = "awake", "away"
    assert need(room.start())["note"] == "Du bist nicht zuhause"


def test_stop_switches_the_measured_lamp_off_again() -> None:
    room = Room()
    room.start()
    for _ in range(6):
        room.now += timedelta(seconds=5)
        room.evaluate()
    assert room.lamps["lamp_01"]["on"]
    result = room.evaluate(room.press("calibrate", {"action": "stop"}))
    assert not room.lamps["lamp_01"]["on"]
    room.now += timedelta(seconds=1)
    result = room.evaluate()
    assert need(result)["status"] == "aborted"
    assert need(result)["note"] == "Von dir gestoppt"


def test_a_lamp_switched_by_hand_ends_the_run_and_stays_as_it_is() -> None:
    room = Room()
    room.start()
    room.now += timedelta(seconds=5)
    room.lamps["hall_01"] |= {"on": True, "origin": "manual", "seen": room.now}
    result = room.evaluate()
    assert need(result)["note"] == "Eine Lampe wurde von Hand geschaltet"
    room.run()
    assert room.lamps["hall_01"]["on"]


def test_a_lamp_that_does_not_follow_at_the_start_ends_the_run() -> None:
    room = Room()
    room.follows["lamp_01"] = False
    room.start()
    result = room.run(seconds=10)
    assert need(result)["status"] == "aborted"
    assert "Schalten" in need(result)["note"]


def test_a_later_lamp_that_does_not_follow_is_left_out() -> None:
    room = Room()
    room.follows["lamp_02"] = False
    room.start()
    result = room.run(seconds=10)
    assert need(result)["status"] == "done"
    assert need(result)["skipped"] == {"lamp_02": "folgt nicht"}
    curves = need(result)["export"]["primary"]["calibration"]
    assert [curve["lamps"] for curve in curves] == [["lamp_01"]]


def test_an_unreachable_lamp_is_not_measured() -> None:
    room = Room()
    room.reachable["lamp_02"] = False
    room.start()
    result = room.run(seconds=5)
    assert need(result)["skipped"] == {"lamp_02": "nicht erreichbar"}
    assert need(result)["steps"] == 6


def test_a_selection_narrows_the_run_and_discard_forgets_it() -> None:
    room = Room()
    assert need(room.start(lamps=["lamp_02"]))["steps"] == 2
    room.run(seconds=5)
    result = room.evaluate(room.press("calibrate", {"action": "discard"}))
    assert "calibration" not in result.state
    assert not [r for r in result.reasons if r.rule_id == "calibration"]
