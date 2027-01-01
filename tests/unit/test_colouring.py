"""Light sources through the whole plugin (LH §4.3, §15 R18, R20; #15, #19)."""

import colorsys
import json
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from kaleido_sdk import (
    ColorGrid,
    ColorSample,
    Context,
    Document,
    Evaluation,
    Event,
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
SOURCES = (*(f"folder_{number}" for number in range(1, 7)), "screen", "pc")


def grid(colour: RGB, state: Any = "ready", *, second: int = 0) -> ColorGrid:
    return ColorGrid(
        sample=ColorSample(
            state=state,
            sequence=1 + second,
            captured_at=NOW + timedelta(seconds=second),
        ),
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
        self.data: dict[str, dict[str, Document]] = {}  # LH §5.6 R17
        self.state: Document = {}
        self.activation: str | None = None  # LH R22
        self.dark = True
        self.outside: bool | None = None
        self.phase = "evening"
        self.arrival: datetime | None = None
        self.origin_at = NOW - timedelta(hours=2)
        self.sleep = "awake"
        self.season = "winter"
        self.occasions = ""
        self.pictures: dict[str, ColorGrid] = {}
        self.actual: Document = {}
        self.on: dict[str, bool] = {}
        self.lead: str | None = None
        self.playback = "playing"
        self.playback_available = True
        self.session: str | None = None
        self.pressed: str | None = None
        self.private: str | None = None

    def _inputs(self) -> dict[str, dict[str, FieldValue]]:
        media = {
            f"media.{mode}": {"value": fact(self.private == mode, NOW)}
            for mode in ("private_time", "date_time")
        }
        if self.lead is not None:
            media["media.lead_device"] = {
                "value": fact(self.lead),
                "playback": fact(self.playback, NOW)
                if self.playback_available
                else FieldValue(status="unavailable"),
            }
            if self.session is not None:
                media["media.lead_device"]["session_id"] = fact(self.session)
        outside = (
            {}
            if self.outside is None
            else {"room.dark_outside": {"value": fact(self.outside)}}
        )
        return (
            media
            | outside
            | {
                "day.phase": {
                    "value": fact("afternoon" if self.phase == "day" else self.phase),
                    "main": fact(self.phase),
                },
                "presence.location": {
                    "value": fact("home", self.arrival or NOW - timedelta(hours=3))
                },
                "sleep.state_view": {
                    "value": fact(self.sleep, NOW),
                    "last_sleep_entered_at": fact(
                        (NOW - timedelta(days=1)).isoformat()
                    ),
                    "last_sleep_episode_id": fact("episode_1"),
                },
                "room.dark_living": {"value": fact(self.dark)},
                "season.meteorological": {"value": fact(self.season)},
                "day.occasions": {"occasions": fact(self.occasions)},
                "lightgroup.slot_01": {
                    "members": fact({"lamp_01": False, "lamp_02": False})
                },
            }
        )

    def _resource(self, name: str) -> Resource:
        on = self.on.get(name, False)
        actual: Document = {"power": on}
        if name == "lamp_01":
            actual |= self.actual
            actual |= {"modes": ["color_temp", "xy"], "transition": True}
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
                "observed_at": fact(self.origin_at.isoformat()),
                "observation_id": fact("change_0"),
            },
        )

    def _events(self) -> tuple[Event, ...]:
        if self.pressed is None:
            return ()
        return (
            Event(
                source="view",
                stream="light_choice",
                epoch="epoch_1",
                sequence=1,
                order=1,
                event_id=f"press_{self.pressed}",
                kind="light_choice",
                payload={"choice": self.pressed},
                occurred_at=self.now,
                valid_until=self.now + timedelta(seconds=30),
            ),
        )

    def run(self, after: float = 0) -> Evaluation:
        self.now += timedelta(seconds=after)
        inputs = self._inputs()
        entries: Any = self.config["resources"]
        names = [item["resource"] for item in entries]
        resources = {str(name): self._resource(str(name)) for name in names}
        colors = {}
        for source in SOURCES:
            picture = self.pictures.get(source)
            if picture is None:
                colors[source] = ColorSample()
                continue
            found = measure_colors(
                source,
                picture,
                snapshot(
                    inputs,
                    Context(
                        activation=self.activation, resources=resources, data=self.data
                    ),
                ),
                self.config,
                self.state,
            )
            colors[source] = picture.sample.model_copy(update={"colors": found})
        context = Context(
            activation=self.activation,
            resources=resources,
            colors=colors,
            events=self._events(),
        )
        from kaleido_luma import select_data

        query = select_data(
            snapshot(inputs, context), self.config, self.state, self.now, ()
        )
        loaded = {
            name: {k: self.data[name][k] for k in keys if k in self.data.get(name, {})}
            for name, keys in query.tables.items()
        }
        context = context.model_copy(update={"data": loaded})
        result = evaluate(
            snapshot(inputs, context), self.config, self.state, self.now, ()
        )
        for table, rows in result.writes.items():
            self.data.setdefault(table, {}).update(rows)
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


def test_without_external_sources_bundled_season_is_used() -> None:
    result = Room(configuration(light_sources={})).run()
    assert "xy_color" in sent(result, "lamp_01")  # LH §4.3
    assert reason(result).startswith("Farben aus dem Jahreszeit-Ordner. Schritt ")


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
    assert "switch_1" not in result.desired  # LH R34: no external folder switch
    assert reason(result) == "Farben aus dem Jahreszeit-Ordner."


def test_an_occasion_goes_before_the_season() -> None:
    room = Room()
    room.occasions = "Advent 4, Weihnachten"
    room.pictures |= {"folder_1": grid(RED), "folder_4": grid(GREEN)}
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy(GREEN)
    assert reason(result) == "Farben aus dem Ordner für Weihnachten."
    assert "switch_4" not in result.desired  # LH R34


def test_a_broken_folder_hands_over_to_the_next_and_at_last_to_emergency() -> None:
    room = Room()
    room.pictures["folder_2"] = grid(BLUE)
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy(BLUE)
    assert "liefert nichts" in reason(result)
    nothing = Room().run()
    assert sent(nothing, "lamp_01")["xy_color"] == xy((255, 128, 34))  # LH R18
    assert "Notfallbild" in reason(nothing)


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


def test_color_demand_ends_when_lamps_must_go_out() -> None:
    room = watching()
    assert room.run().color_demand == ("screen",)
    room.sleep = "sleep"
    result = room.run(60)
    assert result.color_demand == ()
    assert "switch_1" not in result.desired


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


def watching(choice: str = "immersive", lead: str = "tv") -> Room:
    room = Room(
        configuration(
            sources={lead: {"standard": choice}},
            light_sources={
                "roles": {"standard": "folder_2"},
                "switches": {"screen": "switch_1"},
            },
        )
    )
    room.lead = lead
    room.pictures = {
        "screen": grid(RED),
        "pc": grid(GREEN),
        "folder_2": grid(BLUE),
    }
    return room


def test_immersive_takes_the_screen_and_reports_demand() -> None:
    room = watching()
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy(RED)
    assert result.color_demand == ("screen",)
    assert "switch_1" not in result.desired
    assert (
        reason(result)
        == "Farben vom Bildschirm. Bild wäre 100 %, in dieser Tagesphase höchstens 80 %."
    )
    assert "color_temp_kelvin" in sent(result, "lamp_02")
    room.lead = "homepods"
    assert room.run(5).color_demand == ()


@pytest.mark.parametrize(
    ("phase", "limit"), (("morning", 100), ("day", 100), ("evening", 80), ("night", 50))
)
def test_immersive_caps_bright_scenes_by_phase(phase: str, limit: int) -> None:
    room = watching()
    room.phase = phase
    room.pictures["screen"] = grid((255, 255, 255))
    result = room.run()
    assert wished(result, "lamp_01")["brightness_percent"] == limit
    if limit < 100:
        assert f"höchstens {limit} %" in reason(result)


def test_immersive_detail_limit_and_dark_scene() -> None:
    room = watching()
    room.phase = "day"
    room.config["immersive_cap"] = {"details": {"afternoon": 35}}
    room.pictures["screen"] = grid((255, 255, 255))
    assert wished(room.run(), "lamp_01")["brightness_percent"] == 35
    dark = watching()
    dark.phase = "day"
    dark.config["immersive_cap"] = room.config["immersive_cap"]
    dark.pictures["screen"] = grid((6, 6, 6))
    assert wished(dark.run(), "lamp_01")["brightness_percent"] == 17


def test_private_template_is_red_and_applies_to_existing_settings() -> None:
    sample = sources.prepared("private-time", 0)
    assert sample is not None
    fields = [sample.colors[f"f{i}"] for i in range(1, 6)]
    assert len(set(fields)) == 5
    for r, g, b in fields:
        hue = 360 * colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[0]
        assert hue >= 330 or hue <= 15
    room = Room()
    room.private = "date_time"
    result = room.run()
    assert "xy_color" in sent(result, "lamp_01")
    assert wished(result, "lamp_01")["brightness_percent"] == 31
    assert "color_temp_kelvin" in sent(result, "lamp_02")
    assert result.color_demand == ()
    assert any(
        reason.rule_id == "private_light" and "Date" in reason.message
        for reason in result.reasons
    )


def test_private_source_never_falls_back_to_seasons() -> None:
    room = Room(configuration(modes={"private_source": "missing_folder"}))
    room.private = "private_time"
    room.pictures["folder_1"] = grid(GREEN)
    result = room.run()
    assert result.color_demand == ("pc",)
    assert "color_temp_kelvin" in sent(result, "lamp_01")
    assert wished(result, "lamp_01")["brightness_percent"] == 31
    room.pictures["pc"] = grid(BLUE, second=2)
    assert sent(room.run(2), "lamp_01")["xy_color"] == xy(BLUE)
    room.private = None
    assert room.run(2).color_demand == ()


@pytest.mark.parametrize(
    ("selection", "field"), (("white", "color_temp_kelvin"), ("folder_1", "xy_color"))
)
def test_private_uses_the_selected_appearance(selection: str, field: str) -> None:
    room = Room(configuration(modes={"private_source": selection}))
    room.private = "private_time"
    room.pictures["folder_1"] = grid(RED)
    result = room.run()
    assert field in sent(result, "lamp_01")
    assert result.color_demand == ()


def test_changed_cap_fades_and_unknown_phase_keeps_the_last_limit() -> None:
    room = watching()
    room.phase = "day"
    room.pictures["screen"] = grid((255, 255, 255))
    assert wished(room.run(), "lamp_01")["brightness_percent"] == 100
    room.phase = "night"
    room.pictures["screen"] = grid((255, 255, 255), second=2)
    after = room.run(2)
    assert wished(after, "lamp_01")["brightness_percent"] == 50
    assert sent(after, "lamp_01")["transition"] > 0
    room.phase = "unknown"
    room.pictures["screen"] = grid((255, 255, 255), second=4)
    held = room.run(2)
    assert "lamp_01" not in held.desired
    last_phase = held.state["last_phase"]
    assert isinstance(last_phase, dict)
    assert last_phase["main"] == "night"


def test_the_pc_has_its_own_screen() -> None:
    result = watching(lead="pc").run()
    assert sent(result, "lamp_01")["xy_color"] == xy(GREEN)
    assert result.color_demand == ("pc",)


def test_a_chosen_folder_stays_for_the_playback() -> None:
    result = watching("folder_2").run()
    assert sent(result, "lamp_01")["xy_color"] == xy(BLUE)
    assert reason(result) == "Farben aus dem gewählten Ordner."
    assert result.color_demand == ()


def test_without_a_screen_picture_the_folder_takes_over() -> None:
    room = watching()
    del room.pictures["screen"]
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy(BLUE)
    assert "liefert nichts" in reason(result)
    assert result.color_demand == ("screen",)


@pytest.mark.parametrize("choice", ("standard", "theater"))
def test_playback_without_immersive_has_no_live_demand(choice: str) -> None:
    assert watching(choice).run().color_demand == ()


def test_neutral_live_field_uses_live_transition_in_both_directions() -> None:
    room = watching()
    first = sent(room.run(), "lamp_01")
    assert first["xy_color"] == xy(RED)
    room.pictures["screen"] = grid((245, 245, 245), second=2)
    assert room.run(2).desired["lamp_01"].action is None
    room.pictures["screen"] = grid((245, 245, 245), second=4)
    white = sent(room.run(2), "lamp_01")
    assert white["xy_color"] == xy((255, 255, 255))
    assert 0 < white["transition"] <= 3
    room.pictures["screen"] = grid(BLUE, second=6)
    assert room.run(2).desired["lamp_01"].action is None
    room.pictures["screen"] = grid(BLUE, second=8)
    back = sent(room.run(2), "lamp_01")
    assert back["xy_color"] == xy(BLUE)
    assert 0 < back["transition"] <= 3


def test_small_changes_are_left_out_and_a_cut_comes_fast() -> None:
    room = watching()
    room.run()
    room.pictures["screen"] = grid((255, 8, 0), second=2)
    assert room.run(2).desired["lamp_01"].action is None
    room.pictures["screen"] = grid(BLUE, second=4)
    assert room.run(2).desired["lamp_01"].action is None
    room.pictures["screen"] = grid(BLUE, second=6)
    action = sent(room.run(2), "lamp_01")
    assert action["transition"] == 1
    assert action["xy_color"] == xy(BLUE)


def test_daytime_darkness_has_to_last_without_a_gap() -> None:
    room = Room()
    room.phase, room.outside = "day", False
    room.run()
    room.outside = True
    waiting = room.run(1)
    assert any("Licht ab 10" in item.message for item in waiting.reasons)
    assert not room.on.get("lamp_01")
    room.run(590)
    room.outside = False
    room.run(1)
    room.outside = True
    room.run(1)
    room.run(599)
    assert not room.on.get("lamp_01")
    room.run(1)
    assert room.on["lamp_01"]


@pytest.mark.parametrize("command", ["evening", "arrival", "restart"])
def test_darkness_can_skip_the_day_wait(command: str) -> None:
    room = Room()
    room.phase, room.outside, room.activation = "day", False, "first"
    room.run()
    room.outside = True
    room.run(1)
    assert not room.on.get("lamp_01")
    if command == "evening":
        room.phase = "evening"
    elif command == "arrival":
        room.arrival = room.now
    else:
        room.activation = "second"
    room.run(1)
    assert room.on["lamp_01"]


def test_outside_fallback_and_ordinary_minimum_burn() -> None:
    room = Room()
    room.phase = "day"
    room.origin_at = NOW
    room.run()
    assert room.on["lamp_01"]
    room.outside = False
    room.run(2)
    assert room.on["lamp_01"]
    room.run(900)
    assert room.on["lamp_01"] is False


def test_media_end_outdoors_bright_ignores_test_switch_hold_and_minimum_burn() -> None:
    room = watching()
    room.phase, room.outside = "day", False
    room.origin_at = NOW
    assert not room.run().color_demand
    room.config["light_sources"] = {"screen_bright_test": True}
    during = room.run(1)
    assert during.color_demand == ("screen",)
    assert room.on["lamp_01"]
    assert any("Helligkeit" in reason.message for reason in during.reasons)
    room.playback = "idle"
    ended = room.run(1)
    assert ended.color_demand == ()
    off = ended.desired["lamp_01"].action
    assert off is not None and off.service.endswith("turn_off")
    assert room.on["lamp_01"] is False


@pytest.mark.parametrize(("stop", "resume"), [("idle", "playback"), ("none", "dark")])
def test_bright_media_end_stays_off_with_delayed_and_partial_feedback(
    stop: str, resume: str
) -> None:
    room = watching()
    room.phase, room.outside, room.activation = "day", False, "first"
    room.origin_at = NOW
    room.config["light_sources"] = {"screen_bright_test": True}
    room.run()
    assert room.on == {"lamp_01": True, "lamp_02": True}

    if stop == "idle":
        room.playback = "idle"
    else:
        room.lead = "none"
    off = room.run(1)
    for lamp in ("lamp_01", "lamp_02"):
        action = off.desired[lamp].action
        assert action is not None and action.service.endswith("turn_off")

    observations = ((True, True), (False, True), (False, False), (True, False))
    for index, observed in enumerate(observations):
        if index == 1:
            # A fresh worker reads the journal state before observations have caught up.
            room.activation = "second"
            room.state = json.loads(json.dumps(room.state))
        room.on = dict(zip(("lamp_01", "lamp_02"), observed, strict=True))
        waiting = room.run(1)
        assert all(
            wished(waiting, lamp)["on"] is False for lamp in ("lamp_01", "lamp_02")
        )
        assert all(
            desired.action is None or desired.action.service.endswith("turn_off")
            for desired in waiting.desired.values()
        )

    room.on = {"lamp_01": False, "lamp_02": False}
    room.run(1)
    if resume == "playback":
        room.playback, room.lead = "playing", "tv"
        assert room.run(1).color_demand == ("screen",)
    else:
        room.outside = True
        room.run(1)
        assert room.on["lamp_01"] is False
        room.run(600)
    assert room.on["lamp_01"]


def test_bright_picture_test_holds_during_unconfirmed_playback_gap() -> None:
    room = watching()
    room.phase, room.outside, room.session = "day", False, "fixture-session"
    room.config["light_sources"] = {"screen_bright_test": True}
    room.run()
    assert room.on["lamp_01"]

    room.playback_available = False
    gap = room.run(1)
    assert all(desired.action is None for desired in gap.desired.values())
    assert room.on["lamp_01"]

    room.playback_available = True
    assert room.run(1).color_demand == ("screen",)
    assert room.on["lamp_01"]


def test_the_switch_in_the_view_holds_for_this_playback_only() -> None:
    room = watching("theater")
    room.on = {"lamp_01": True}
    assert wished(room.run(), "lamp_01")["on"] is False
    room.pressed = "immersive"
    switched = room.run(2)
    assert wished(switched, "lamp_01")["xy"] == xy(RED)
    assert any("umgeschaltet" in r.message for r in switched.reasons)
    room.pressed = None
    assert wished(room.run(60), "lamp_01")["xy"] == xy(RED)  # it is remembered
    room.playback = "idle"
    room.run(2)
    room.playback = "playing"
    assert wished(room.run(2), "lamp_01")["on"] is False  # theater again


def test_the_switch_also_goes_back_to_theater() -> None:
    room = watching()
    room.run()
    room.pressed = "theater"
    assert wished(room.run(2), "lamp_01")["on"] is False


def test_music_has_no_picture() -> None:
    with pytest.raises(ValueError, match="homepods"):
        read_settings(configuration(sources={"homepods": {"standard": "immersive"}}))


def test_pause_keeps_the_choice_and_another_device_ends_it() -> None:
    room = watching("theater")
    room.config = configuration(
        sources={"tv": {"standard": "theater"}, "ps5": {"standard": "theater"}},
        light_sources={"roles": {"standard": "folder_2"}},
    )
    room.run()
    room.pressed = "immersive"
    room.run(2)
    room.pressed = None
    room.playback = "paused"
    assert wished(room.run(60), "lamp_01")["xy"] == xy(RED)
    room.lead = "ps5"
    room.playback = "playing"
    assert wished(room.run(2), "lamp_01")["on"] is False
    room.lead = "tv"
    assert wished(room.run(2), "lamp_01")["on"] is False


def test_white_is_sent_again_after_a_colour() -> None:
    room = Room()
    room.pictures = {"folder_2": grid(BLUE)}
    assert "xy_color" in sent(room.run(), "lamp_01")
    room.pictures = {
        "folder_2": grid(WHITE)
    }  # LH R20 neutral image gives white, missing image uses R18
    # Same brightness, and a coloured lamp reports no white tone.
    assert "color_temp_kelvin" in sent(room.run(60), "lamp_01")


def test_an_occasion_that_ends_gives_back_to_the_season() -> None:
    room = Room()
    room.pictures = {"folder_1": grid(RED), "folder_4": grid(GREEN)}
    room.occasions = "Weihnachten"
    assert sent(room.run(), "lamp_01")["xy_color"] == xy(GREEN)
    room.occasions = ""
    assert sent(room.run(60), "lamp_01")["xy_color"] == xy(RED)


def test_the_sunrise_survives_a_restart_and_ends_when_awake() -> None:
    config = configuration(waking={"lamps": ["lamp_01"]})
    room = Room(config)
    room.sleep = "waking"
    room.pictures = {"folder_1": grid(RED), "folder_3": grid(GREEN)}
    assert wished(room.run(), "lamp_01")["xy"] == xy(GREEN)
    restarted = Room(config)
    restarted.state, restarted.sleep = room.state, "waking"
    restarted.pictures, restarted.on = room.pictures, dict(room.on)
    restarted.now = room.now
    assert wished(restarted.run(120), "lamp_01")["xy"] == xy(GREEN)
    restarted.sleep = "awake"
    assert wished(restarted.run(60), "lamp_01")["xy"] == xy(RED)


def test_wandering_fields_and_restart() -> None:
    from kaleido_luma.design import sources

    colors = {0: (1, 1, 1), 1: (2, 2, 2), 5: (3, 3, 3)}
    assert sources.rotation(colors, 1) == {0: (1, 1, 1), 2: (2, 2, 2), 1: (3, 3, 3)}
    for k, n in [("standard", 5), ("spring", 25)]:
        for i in range(n * 2):
            ms = i * 15000 + 900
            sample = sources.prepared(k, ms // 5)
            assert sample and sample.frame and sample.frame.index == i % n // 5
            assert sources.progress(sample, ms, True) == (
                i % 5,
                f"Schritt {i % n + 1} von {n} · {15 * n} s",
                14100,
            )


@pytest.mark.parametrize("choice", ["theater", "folder_2", "immersive"])
def test_s10_s37_no_new_lamp_action_during_end_and_restart(choice: str) -> None:
    room = watching(choice, lead="ps5")
    room.run()
    room.playback = "stopped"
    room.pictures["folder_2"] = grid(GREEN)
    room.pictures["screen"] = grid(BLUE)
    held = room.run(1)
    assert not held.desired
    assert held.due_at == NOW + timedelta(seconds=31)
    assert any("Wiedergabe beendet" in r.message for r in held.reasons)
    # A new worker receives just the persisted document.
    restarted = watching(choice, lead="ps5")
    restarted.playback = "idle"
    restarted.state = held.state
    restarted.on = room.on.copy()
    again = restarted.run(30)
    assert again.due_at == held.due_at
    assert "lamp_01" not in again.desired
    normal = restarted.run(1)
    assert "media" not in normal.state
    assert wished(normal, "lamp_01")["on"] is True
    if choice == "theater":
        assert sent(normal, "lamp_01")["transition"] == 5


def test_s38_theater_to_theater_keeps_lights_off() -> None:
    room = watching("theater", lead="ps5")
    room.config["sources"] = {key: {"standard": "theater"} for key in ("tv", "ps5")}
    room.run()
    room.lead = "none"
    assert "lamp_01" not in room.run(1).desired
    room.lead = "tv"
    result = room.run(10)
    assert wished(result, "lamp_01")["on"] is False
    assert result.desired["lamp_01"].action is None


def test_s37_tv_off_overrides_the_folder_wait() -> None:
    room = watching("folder_2", lead="ps5")
    room.run()
    room.playback = "stopped"
    assert "lamp_01" not in room.run(1).desired
    before = room._inputs
    room._inputs = lambda: before() | {"device.tv.power": {"value": fact(False)}}  # type: ignore[method-assign]
    normal = room.run(1)
    assert "media" not in normal.state
    assert wished(normal, "lamp_01")["on"] is True


def test_manual_light_request_emits_once_and_keeps_the_manual_exception() -> None:
    room = watching()
    command = Event(
        source="view",
        stream="luma",
        epoch="fixture",
        sequence=1,
        order=1,
        event_id="mcp_test",
        kind="mcp_manual_light",
        payload={"resource": "lamp_01", "on": True},
        occurred_at=NOW,
        valid_until=NOW + timedelta(seconds=15),
    )

    class RequestedRoom(Room):
        def _events(self) -> tuple[Event, ...]:
            return (command,) if self.now == NOW else ()

    house = RequestedRoom(room.config)
    house.lead = room.lead
    house.pictures = room.pictures
    first = house.run()
    assert [action.id for action in first.once] == [command.event_id]
    assert first.once[0].action.service == "light.turn_on"
    assert "lamp_01" not in first.desired
    after = house.run(20)
    assert not after.once
    assert "lamp_01" not in after.desired


@pytest.mark.parametrize(
    ("kind", "picture_rgb", "light_rgb", "setting", "brightness"),
    [
        ("white", (255, 255, 255), (128, 180, 255), "#80b4ff", 77),
        ("black", BLACK, (255, 180, 128), "#ffb480", 16),
    ],
)
def test_configured_screen_tone_preserves_phase_cap(
    kind: str, picture_rgb: RGB, light_rgb: RGB, setting: str, brightness: int
) -> None:
    room = watching()
    room.phase = "evening"
    room.config["immersive_cap"] = {"phases": {"evening": 50}}
    room.config["light_sources"] = {
        "screen_tones": {kind: {"color": setting, "brightness": brightness}}
    }
    room.pictures["screen"] = grid(picture_rgb)
    result = room.run()
    assert sent(result, "lamp_01")["xy_color"] == xy(light_rgb)
    assert wished(result, "lamp_01")["brightness_percent"] == min(brightness, 50)
    assert wished(result, "lamp_02")["brightness_percent"] == min(brightness, 50)
