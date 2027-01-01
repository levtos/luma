"""Colour test and simulation through the whole plugin (LH §7.2, §7.3, §13 no. 4)."""

from datetime import timedelta
from typing import Any

from kaleido_sdk import Evaluation, Event
from test_colouring import WHITE, Room, configuration, grid, sent, wished

from kaleido_luma.design.colour import rgb_to_xy


class Panel(Room):
    """The test room with the test buttons of the view."""

    def __init__(self, **extra: Any) -> None:
        super().__init__(configuration(**extra))
        self.payload: dict[str, Any] | None = None
        self.pressed_count = 0

    def _events(self) -> tuple[Event, ...]:
        if self.payload is None:
            return ()
        return (
            Event(
                source="view",
                stream="test",
                epoch="epoch_1",
                sequence=self.pressed_count,
                order=self.pressed_count,
                event_id=f"test_{self.pressed_count}",
                kind="test",
                payload=self.payload,
                occurred_at=self.now,
                valid_until=self.now + timedelta(seconds=30),
            ),
        )

    def press(self, **payload: Any) -> Evaluation:
        self.payload, self.pressed_count = payload, self.pressed_count + 1
        result = self.run(1)
        self.payload = None
        return result

    def real(self) -> dict[str, Any]:
        return {key: value for key, value in self.state.items() if key != "trial"}


def lit(result: Evaluation) -> bool:
    return "lamp_01" in result.desired and bool(wished(result, "lamp_01")["on"])


def test_a_colour_test_shows_the_colour_until_it_is_stopped() -> None:
    room = Panel()
    result = room.press(action="colour", lamps=["lamp_01", "lamp_02"], colour="red")
    assert sent(result, "lamp_01")["xy_color"] == list(rgb_to_xy((255, 0, 0)))
    assert sent(result, "lamp_01")["transition"] == 0
    assert "color_temp_kelvin" in sent(result, "lamp_02")  # it cannot show colour
    assert result.reasons[0].message.startswith("Luma-Test.")
    assert result.due_at is not None
    room.pictures["folder_2"] = grid(WHITE)  # LH R18/R20: neutral picture after stop
    after = room.press(action="stop")
    assert "color_temp_kelvin" in sent(after, "lamp_01")
    assert "trial" not in room.state


def test_another_colour_of_an_already_lit_lamp_has_no_fade() -> None:
    room = Panel()
    room.on = {"lamp_01": True}
    room.press(action="colour", lamps=["lamp_01"], colour="red")
    result = room.press(action="colour", lamps=["lamp_01"], colour="blue")
    assert sent(result, "lamp_01")["xy_color"] == list(rgb_to_xy((0, 90, 255)))
    assert sent(result, "lamp_01")["transition"] == 0


def test_a_test_ends_after_an_hour_and_after_a_restart() -> None:
    room = Panel()
    room.press(action="colour", lamps=["lamp_01"], colour="blue")
    for _ in range(59):
        room.run(60)
    assert "trial" in room.state
    room.run(60)
    assert "trial" not in room.state
    room.press(action="colour", lamps=["lamp_01"], colour="blue")
    room.run(600)  # nothing for ten minutes: Kaleido was down
    assert "trial" not in room.state


def test_a_colour_test_does_not_come_back_after_luma_was_off() -> None:
    room = Panel()
    room.activation = "first"
    result = room.press(action="colour", lamps=["lamp_01"], colour="blue")
    assert result.reasons[0].need == {
        "test": "Luma-Test",
        "kind": "colour",
        "folder": False,
    }
    room.run(60)
    assert "trial" in room.state  # saving settings keeps the activation
    room.activation = "second"  # off and on again, well within the silence limit
    room.run(60)
    assert "trial" not in room.state


def test_a_simulation_changes_no_real_deadline_or_memory() -> None:
    room = Panel()
    room.run()
    before = room.real()
    result = room.press(action="simulate", values={"where": "away"})
    assert not lit(result)
    room.run(60)
    result = room.press(action="simulate", values={"sleep": "sleep"})
    assert not lit(result)
    assert room.real() == before
    after = room.press(action="stop")
    assert lit(after) and sent(after, "lamp_01")


def test_immersive_in_the_live_simulation_can_request_its_picture() -> None:
    room = Panel(sources={"tv": {"standard": "immersive"}})
    assert room.run().color_demand == ()
    result = room.press(
        action="simulate", values={"media": "tv", "playback": "playing"}
    )
    assert result.color_demand == ("screen",)
    assert room.press(action="stop").color_demand == ()


def test_every_rule_of_chapter_five_can_be_played() -> None:
    # Night path, hallway, bathroom and room buttons answer to real presses.
    cases: list[tuple[dict[str, Any], str]] = [
        ({"dark": False}, "dark_gate"),
        ({"sleep": "sleep"}, "sleep_off"),
        ({"where": "away"}, "away_off"),
        ({"where": "parents"}, "away_off"),
        ({"media": "tv", "playback": "playing"}, "media_choice"),
        ({"work": True}, "work_light"),
        ({"call": True}, "day_phase_wish"),  # LH D2/S32: obsolete input is inert
        ({"private": True}, "private_time"),
        ({"homeoffice": True}, "homeoffice"),
        ({"sleep": "waking"}, "waking"),
        ({"phase": "night"}, "day_phase_wish"),
    ]
    for values, rule in cases:
        room = Panel(
            sources={"tv": {"standard": "theater"}}, waking={"lamps": ["lamp_01"]}
        )
        room.run()
        result = room.press(action="simulate", values=values)
        rules = {reason.rule_id for reason in result.reasons}
        assert {rule, "test_mode"} <= rules, (values, rules)


def test_nothing_is_recorded_while_testing() -> None:
    room = Panel()
    room.press(action="colour", lamps=["lamp_01"], colour="red")
    room.on = {"lamp_01": True}
    room.run(60)
    assert not any(key.startswith("evening_") for key in room.state)


def test_the_colour_test_works_during_setup() -> None:
    room = Panel()
    room.config = configuration(setup_complete=False)
    result = room.press(action="colour", lamps=["lamp_01"], colour="green")
    assert sent(result, "lamp_01")["xy_color"] == list(rgb_to_xy((0, 200, 60)))
