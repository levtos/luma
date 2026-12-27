"""Night path and waking light over time (LH §5.4, §5.5, R2, R6, R7).

A small house: the lamps take every command at once and report it back.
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

START = datetime(2030, 3, 1, 3, 0, tzinfo=UTC)
CONFIGURATION: Document = {
    "setup_complete": True,
    "resources": [
        {"template": "light", "resource": "lamp_01"},
        {"template": "light", "resource": "lamp_02"},
        {"template": "light", "resource": "lamp_03"},
    ],
    "groups": [{"contract": "lightgroup.slot_01"}],
    "room_controls": [{"source": "bed_button", "groups": ["lightgroup.slot_01"]}],
    "night_path": {"lamps": ["lamp_01"]},
    "waking": {"lamps": ["lamp_01", "lamp_03"]},
}


def fact(value: Any, since: datetime | None = None, status: str = "valid") -> Any:
    return FieldValue(value=value, status=status, since=since)


class House:
    def __init__(self, sleep: str = "sleep") -> None:
        self.now = START
        self.sleep = sleep
        self.sleep_since = START - timedelta(hours=1)
        self.sleep_status = "valid"
        self.place = "home"
        self.dark = True
        self.state: Document = {}
        self.count = 0
        self.lamps: dict[str, dict[str, Any]] = {
            name: {
                "on": False,
                "brightness": None,
                "kelvin": None,
                "origin": "automatic",
                "seen": START - timedelta(hours=2),
                "change": "change_0",
            }
            for name in ("lamp_01", "lamp_02", "lamp_03")
        }

    def _inputs(self) -> dict[str, dict[str, FieldValue]]:
        since = self.sleep_since
        return {
            "day.phase": {"value": fact("morning"), "main": fact("morning")},
            "presence.location": {
                "value": fact(self.place, START - timedelta(hours=3))
            },
            "sleep.state_view": {
                "value": fact(self.sleep, since, self.sleep_status),
                "last_sleep_entered_at": fact((START - timedelta(hours=1)).isoformat()),
                "last_sleep_episode_id": fact("episode_1"),
            },
            "room.dark_living": {"value": fact(self.dark)},
            "lightgroup.slot_01": {
                "members": fact({"lamp_01": False, "lamp_02": False})
            },
        }

    def _resource(self, name: str) -> Resource:
        lamp = self.lamps[name]
        actual: Document = {"power": lamp["on"], "modes": ["color_temp"]}
        if lamp["on"]:
            actual |= {"brightness": lamp["brightness"], "kelvin": lamp["kelvin"]}
        return Resource(
            binding_ref="binding",
            observation_ref=f"observation_{self.count}",
            observed_at=self.now,
            fields={
                "actual": fact(actual),
                "reachable": fact(True),
                "origin": fact(lamp["origin"]),
                "producer_id": fact("kaleido.luma"),
                "observed_at": fact(lamp["seen"].isoformat()),
                "observation_id": fact(lamp["change"]),
            },
        )

    def _event(self, kind: str, payload: Document) -> Event:
        self.count += 1
        return Event(
            source="prisma",
            stream="button" if kind == "room_button" else "motion.presence.hallway",
            epoch="epoch_1",
            sequence=self.count,
            order=self.count,
            event_id=f"event_{self.count}",
            kind=kind,
            payload=payload,
            occurred_at=self.now,
            valid_until=self.now + timedelta(seconds=30),
        )

    def run(
        self,
        after: float = 0,
        *,
        press: str | None = None,
        gesture: str = "short",
        motion: bool = False,
    ) -> Evaluation:
        self.now += timedelta(seconds=after)
        self.count += 1
        events = []
        if press is not None:
            events.append(
                self._event(
                    "room_button",
                    {
                        "source": "bed_button",
                        "button": f"{press}_key",
                        "gesture": gesture,
                    },
                )
            )
        if motion:
            events.append(self._event("hall_motion", {"active": True}))
        context = Context(
            events=tuple(events),
            resources={name: self._resource(name) for name in self.lamps},
        )
        result = evaluate(
            snapshot(self._inputs(), context),
            CONFIGURATION,
            self.state,
            self.now,
            (),
        )
        self.state = result.state
        for name, desired in result.desired.items():
            if desired.action is None:
                continue
            lamp = self.lamps[name]
            data = desired.action.data
            lamp["on"] = desired.action.service.endswith("turn_on")
            lamp["brightness"] = data.get("brightness", lamp["brightness"])
            lamp["kelvin"] = data.get("color_temp_kelvin", lamp["kelvin"])
            lamp["origin"], lamp["seen"] = "automatic", self.now
            lamp["change"] = f"change_{self.count}"
        return result

    def by_hand(self, name: str, on: bool) -> None:
        self.count += 1
        self.lamps[name] |= {
            "on": on,
            "brightness": 200 if on else None,
            "kelvin": 3000 if on else None,
            "origin": "manual",
            "seen": self.now,
            "change": f"change_{self.count}",
        }

    def lit(self) -> set[str]:
        return {name for name, lamp in self.lamps.items() if lamp["on"]}


def stored(house: House, key: str) -> Any:
    return house.state[key]


def value(result: Evaluation, lamp: str) -> Any:
    return result.desired[lamp].value


def rules(result: Evaluation) -> list[str]:
    return [reason.rule_id for reason in result.reasons]


def due(house: House, result: Evaluation) -> float | None:
    if result.due_at is None:
        return None
    return (result.due_at - house.now).total_seconds()


# --- night path ----------------------------------------------------------------


def test_night_path_there_and_back() -> None:
    house = House()
    house.run()
    result = house.run(1, press="on")
    assert house.lit() == {"lamp_01"}
    assert result.desired["lamp_01"].value == {
        "on": True,
        "brightness_percent": 5,
        "kelvin": 2200,
    }
    assert "night_path" in rules(result)

    house.run(10, motion=True)  # the way there
    assert house.lit() == {"lamp_01"}
    house.run(20)
    assert house.lit() == set()

    house.run(120, motion=True)  # the way back
    assert house.lit() == {"lamp_01"}
    house.run(59)
    assert house.lit() == {"lamp_01"}
    house.run(1)
    assert house.lit() == set()

    house.run(30)
    assert "night" not in house.state
    house.run(60, motion=True)  # the path is over, motion lights nothing
    assert house.lit() == set()


def test_night_path_without_any_motion_ends_after_its_timer() -> None:
    house = House()
    house.run()
    result = house.run(1, press="on")
    assert due(house, result) == 10  # the send wait comes first
    house.run(179)
    assert house.lit() == {"lamp_01"}
    house.run(1)
    assert house.lit() == set()


def test_night_path_without_a_way_back_ends_silently() -> None:
    house = House()
    house.run()
    house.run(1, press="on")
    house.run(10, motion=True)
    house.run(20)
    house.run(15)
    assert stored(house, "night")
    result = house.run(1800)
    assert house.lit() == set() and "night" not in house.state
    assert result.due_at is None
    house.run(10, motion=True)
    assert house.lit() == set()


def test_night_path_off_ends_it_at_once_and_holds_nothing() -> None:
    house = House()
    house.run()
    house.run(1, press="on")
    house.run(5, press="off")
    assert house.lit() == set()
    assert stored(house, "room_overrides")["bed_button"]["mode"] is None
    house.run(30, motion=True)
    assert house.lit() == set()


def test_night_path_does_not_catch_up_after_a_restart() -> None:
    house = House()
    house.run()
    house.run(1, press="on")
    house.run(900)  # nothing ran in between
    assert house.lit() == set()
    house.run(30)
    assert "night" not in house.state


def test_night_path_leaves_a_lamp_changed_by_hand_alone() -> None:
    house = House()
    house.run()
    house.run(1, press="on")
    house.run(5)
    house.by_hand("lamp_01", True)
    house.run(600)
    assert house.lit() == {"lamp_01"}
    assert house.lamps["lamp_01"]["brightness"] == 200


def test_a_long_on_and_a_press_while_awake_start_no_night_path() -> None:
    house = House()
    house.run()
    house.run(1, press="on", gesture="long")
    assert house.lit() == set() and "night" not in house.state
    awake = House("awake")
    awake.run(press="on")
    assert "night" not in awake.state


def test_the_night_path_ends_with_sleep() -> None:
    house = House()
    house.run()
    house.run(1, press="on")
    house.sleep, house.sleep_since = "awake", house.now
    house.dark = False
    house.run(30)
    house.run(30)
    assert house.lit() == set() and "night" not in house.state


# --- waking --------------------------------------------------------------------


def wake(house: House) -> Evaluation:
    house.run()
    house.sleep, house.sleep_since = "waking", house.now + timedelta(seconds=60)
    house.dark = False  # a bright summer morning: waking ignores it
    return house.run(60)


def test_waking_lights_its_lamps_even_in_a_bright_room() -> None:
    house = House()
    result = wake(house)
    assert house.lit() == {"lamp_01", "lamp_03"}
    assert result.desired["lamp_01"].value == {
        "on": True,
        "brightness_percent": 1,
        "kelvin": 2000,
    }
    assert "waking" in rules(result)


def test_waking_rises_and_resumes_at_its_position_after_a_restart() -> None:
    house = House()
    wake(house)
    result = house.run(900)  # nothing ran in between
    assert result.desired["lamp_01"].value == {
        "on": True,
        "brightness_percent": 50,
        "kelvin": 3000,
    }
    result = house.run(900)
    assert result.desired["lamp_03"].value == {
        "on": True,
        "brightness_percent": 100,
        "kelvin": 4000,
    }


def test_awake_takes_over_directly_and_switches_the_rest_off() -> None:
    house = House()
    wake(house)
    house.run(300)
    house.sleep, house.sleep_since = "awake", house.now
    house.dark = True
    result = house.run(60)
    # lamp_01 belongs to a light group: changed in place, never off in between.
    action = result.desired["lamp_01"].action
    assert action is not None and action.service == "light.turn_on"
    off = result.desired["lamp_03"].action
    assert off is not None and off.service == "light.turn_off"
    assert house.lit() == {"lamp_01", "lamp_02"}
    house.run(30)
    assert "waking" not in house.state


def test_awake_in_a_bright_room_ends_the_waking_light() -> None:
    house = House()
    wake(house)
    house.sleep, house.sleep_since = "awake", house.now
    house.run(600)
    assert house.lit() == set()
    house.run(30)
    assert "waking" not in house.state


def test_waking_only_at_home() -> None:
    house = House()
    house.place = "away"
    wake(house)
    assert house.lit() == set()


def test_waking_respects_a_lamp_switched_off_by_hand() -> None:
    house = House()
    wake(house)
    house.run(30)
    house.by_hand("lamp_03", False)
    house.run(600)
    assert house.lit() == {"lamp_01"}


def test_an_unclear_sleep_state_keeps_the_waking_light() -> None:
    house = House()
    wake(house)
    house.sleep_status = "stale"
    result = house.run(900)
    assert value(result, "lamp_01")["brightness_percent"] == 50


def test_snoozing_back_to_sleep_turns_the_waking_light_off() -> None:
    house = House()
    wake(house)
    house.sleep, house.sleep_since = "sleep", house.now
    house.run(120)
    assert house.lit() == set()


def test_setup_names_the_missing_prisma_contracts() -> None:
    inputs = {"day.phase": {"value": fact("day")}}
    result = evaluate(inputs, {}, {}, datetime(2030, 1, 1, tzinfo=UTC), ())
    (reason,) = result.reasons
    assert reason.rule_id == "setup_open"
    assert "sleep.state_view" in reason.message and "day.phase" not in reason.message
    need: Any = reason.need
    missing = need["missing_contracts"]
    assert "presence.location" in missing
    assert "lightgroup.slot_01" not in missing
    assert "room.dark_hallway" not in missing
    nothing = evaluate({}, {}, {}, datetime(2030, 1, 1, tzinfo=UTC), ())
    assert "noch keine Daten" in nothing.reasons[0].message
