"""Light sources through the whole plugin (LH §4.3, §15 R18, R20; #15, #19)."""

from datetime import UTC, datetime, timedelta
from typing import Any

from kaleido_sdk import (
    ColorGrid,
    ColorSample,
    Context,
    Document,
    Evaluation,
    FieldValue,
    Resource,
    snapshot,
)

from kaleido_luma import evaluate, measure_colors
from kaleido_luma.design import sources
from kaleido_luma.design.colour import RGB, rgb_to_xy
from kaleido_luma.settings import read_settings

NOW = datetime(2030, 12, 24, 19, 0, tzinfo=UTC)
RED, GREEN, BLUE = (255, 0, 0), (0, 255, 0), (0, 0, 255)
BLACK, WHITE = (0, 0, 0), (240, 240, 240)
FOLDERS = tuple(f"folder_{number}" for number in range(1, 7))


def grid(colour: RGB, state: Any = "ready") -> ColorGrid:
    return ColorGrid(
        sample=ColorSample(state=state, sequence=1, captured_at=NOW),
        pixels=bytes(colour) * (32 * 18),
    )


def fact(value: Any, since: datetime | None = None) -> Any:
    return FieldValue(value=value, status="valid", since=since)


def configuration(**extra: Any) -> Document:
    base: Document = {
        "setup_complete": True,
        "resources": [
            {"template": "light", "resource": "lamp_01"},
            {"template": "light", "resource": "lamp_02"},
            {"template": "switch", "resource": "switch_1"},
            {"template": "switch", "resource": "switch_4"},
        ],
        "groups": [{"contract": "lightgroup.slot_01"}],
        "light_sources": {
            "roles": {
                "winter": "folder_1",
                "standard": "folder_2",
                "sunrise": "folder_3",
            },
            "occasions": [{"name": "Weihnachten", "source": "folder_4"}],
            "switches": {"folder_1": "switch_1", "folder_4": "switch_4"},
        },
    }
    return base | extra


class Room:
    """lamp_01 can show colour, lamp_02 only white."""

    def __init__(self, config: Document | None = None) -> None:
        self.config = configuration() if config is None else config
        self.now = NOW
        self.state: Document = {}
        self.dark = True
        self.sleep = "awake"
        self.season = "winter"
        self.occasions = ""
        self.pictures: dict[str, ColorGrid] = {}
        self.on: dict[str, bool] = {}

    def _inputs(self) -> dict[str, dict[str, FieldValue]]:
        return {
            "day.phase": {"value": fact("evening"), "main": fact("evening")},
            "presence.location": {"value": fact("home", NOW - timedelta(hours=3))},
            "sleep.state_view": {
                "value": fact(self.sleep, NOW),
                "last_sleep_entered_at": fact((NOW - timedelta(days=1)).isoformat()),
                "last_sleep_episode_id": fact("episode_1"),
            },
            "room.dark_living": {"value": fact(self.dark)},
            "season.meteorological": {"value": fact(self.season)},
            "day.occasions": {"occasions": fact(self.occasions)},
            "lightgroup.slot_01": {
                "members": fact({"lamp_01": False, "lamp_02": False})
            },
        }

    def _resource(self, name: str) -> Resource:
        on = self.on.get(name, False)
        actual: Document = {"power": on}
        if name == "lamp_01":
            actual["modes"] = ["color_temp", "xy"]
        elif name == "lamp_02":
            actual["modes"] = ["color_temp"]
        return Resource(
            binding_ref="binding",
            observation_ref=f"observation_{name}",
            observed_at=self.now,
            fields={
                "actual": fact(actual),
                "reachable": fact(True),
                "origin": fact("automatic"),
                "producer_id": fact("kaleido.luma"),
                "observed_at": fact((NOW - timedelta(hours=2)).isoformat()),
                "observation_id": fact("change_0"),
            },
        )

    def run(self, after: float = 0) -> Evaluation:
        self.now += timedelta(seconds=after)
        inputs = self._inputs()
        entries: Any = self.config["resources"]
        names = [item["resource"] for item in entries]
        resources = {str(name): self._resource(str(name)) for name in names}
        colors = {}
        for source in FOLDERS:
            picture = self.pictures.get(source)
            if picture is None:
                colors[source] = ColorSample()
                continue
            found = measure_colors(
                source,
                picture,
                snapshot(inputs, Context(resources=resources)),
                self.config,
                self.state,
            )
            colors[source] = picture.sample.model_copy(update={"colors": found})
        context = Context(resources=resources, colors=colors)
        result = evaluate(
            snapshot(inputs, context), self.config, self.state, self.now, ()
        )
        self.state = result.state
        for name, desired in result.desired.items():
            if desired.action is not None:
                self.on[name] = desired.action.service.endswith("turn_on")
        return result


def sent(result: Evaluation, name: str) -> dict[str, Any]:
    action = result.desired[name].action
    assert action is not None
    return dict(action.data)


def wished(result: Evaluation, name: str) -> Any:
    return result.desired[name].value


def reason(result: Evaluation) -> str:
    return next(r.message for r in result.reasons if r.rule_id == "light_source")


def xy(colour: RGB) -> list[float]:
    return [*rgb_to_xy(colour)]


def test_without_sources_every_lamp_stays_white() -> None:
    result = Room(configuration(light_sources={})).run()
    assert "color_temp_kelvin" in sent(result, "lamp_01")
    assert not any(r.rule_id == "light_source" for r in result.reasons)


def test_colour_lamps_take_the_picture_and_white_lamps_do_not() -> None:
    room = Room()
    room.pictures["folder_1"] = grid(RED)
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy(RED)
    assert "color_temp_kelvin" not in sent(result, "lamp_01")
    assert (
        sent(result, "lamp_01")["brightness"] == sent(result, "lamp_02")["brightness"]
    )
    assert "xy_color" not in sent(result, "lamp_02")
    assert result.desired["switch_1"].action is not None
    assert result.desired["switch_1"].action.service == "switch.turn_on"
    assert reason(result) == "Farben aus dem Jahreszeit-Ordner."


def test_an_occasion_goes_before_the_season() -> None:
    room = Room()
    room.occasions = "Advent 4, Weihnachten"
    room.pictures |= {"folder_1": grid(RED), "folder_4": grid(GREEN)}
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy(GREEN)
    assert reason(result) == "Farben aus dem Ordner für Weihnachten."
    assert wished(result, "switch_4")["on"] is True


def test_a_broken_folder_hands_over_to_the_next_and_at_last_to_white() -> None:
    room = Room()
    room.pictures["folder_2"] = grid(BLUE)
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy(BLUE)
    assert "liefert nichts" in reason(result)
    nothing = Room().run()
    assert "color_temp_kelvin" in sent(nothing, "lamp_01")
    assert reason(nothing) == "Keine Lichtquelle liefert Farben: Luma zeigt Weiß."


def test_black_holds_the_colours_for_thirty_seconds() -> None:
    room = Room()
    room.pictures = {"folder_1": grid(RED), "folder_2": grid(BLUE)}
    room.run()
    room.pictures["folder_1"] = grid(BLACK, "black")
    held = room.run(20)
    assert wished(held, "lamp_01")["xy"] == xy(RED)
    assert held.due_at is not None
    later = room.run(31)
    assert wished(later, "lamp_01")["xy"] == xy(BLUE)
    room.pictures["folder_1"] = grid(RED)
    assert wished(room.run(5), "lamp_01")["xy"] == xy(RED)


def test_a_colourless_picture_is_white() -> None:
    room = Room()
    room.pictures["folder_1"] = grid(WHITE)
    result = room.run()
    assert "color_temp_kelvin" in sent(result, "lamp_01")
    assert "farblos" in reason(result)


def test_the_same_picture_is_sent_once_and_a_new_one_fades() -> None:
    room = Room()
    room.pictures["folder_1"] = grid(RED)
    room.run()
    assert room.run(30).desired["lamp_01"].action is None
    room.pictures["folder_1"] = grid(GREEN)
    changed = sent(room.run(15), "lamp_01")
    assert changed["xy_color"] == xy(GREEN)
    assert changed.get("transition", 5) == 5


def test_the_source_switch_goes_off_with_the_light() -> None:
    room = Room()
    room.pictures["folder_1"] = grid(RED)
    room.run()
    room.sleep = "sleep"
    result = room.run(60)
    source_switch = result.desired["switch_1"]
    assert wished(result, "switch_1")["on"] is False
    assert source_switch.action is not None
    assert source_switch.action.service == "switch.turn_off"


def test_waking_plays_the_sunrise_folder() -> None:
    room = Room(configuration(waking={"lamps": ["lamp_01"]}))
    room.sleep = "waking"
    room.dark = False
    room.pictures["folder_3"] = grid((255, 80, 0))
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy((255, 80, 0))
    assert reason(result) == "Farben aus dem Sonnenaufgangs-Ordner."


def test_a_lamp_can_stay_white_or_refuse_a_colour() -> None:
    white = Room(configuration(lamp_colour={"white_lamps": ["lamp_01"]}))
    white.pictures["folder_1"] = grid(RED)
    assert "color_temp_kelvin" in sent(white.run(), "lamp_01")
    locked = Room(
        configuration(
            colour_profiles=[
                {"name": "Stehlampe", "lamps": ["lamp_01"], "locked": ["green"]}
            ]
        )
    )
    locked.pictures["folder_1"] = grid(GREEN)
    result = locked.run()
    assert sent(result, "lamp_01")["xy_color"] != xy(GREEN)


def test_a_lamp_reads_its_measuring_field() -> None:
    cells = bytearray(bytes(RED) * (32 * 18))
    for row in range(18):
        cells[row * 96 : row * 96 + 33] = bytes(BLUE) * 11  # the left third
    room = Room(
        configuration(lamp_colour={"fields": [{"lamp": "lamp_01", "field": 5}]})
    )
    room.pictures["folder_1"] = ColorGrid(
        sample=ColorSample(state="ready", sequence=1, captured_at=NOW),
        pixels=bytes(cells),
    )
    x, y = sent(room.run(), "lamp_01")["xy_color"]
    assert abs(x - xy(BLUE)[0]) < 0.02 and abs(y - xy(BLUE)[1]) < 0.02


def test_each_folder_stands_once_in_the_chain() -> None:
    setup = read_settings(
        configuration(
            light_sources={"roles": {"winter": "folder_1", "standard": "folder_1"}}
        )
    ).colour_sources
    assert [c.role for c in sources.candidates(setup, "winter", ())] == ["season"]
    assert sources.candidates(setup, None, (), sunrise=True)[0].role == "standard"
