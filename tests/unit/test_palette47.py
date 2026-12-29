"""LH §4.1–4.4, §7.2, §9, T3, S29, R22–23."""

from datetime import timedelta

import pytest
from test_colouring import (
    BLUE,
    NOW,
    RED,
    Room,
    configuration,
    grid,
    sent,
    watching,
    wished,
    xy,
)
from test_testmode import Panel

from kaleido_luma.design import sources
from kaleido_luma.design.colour import rgb_to_xy
from kaleido_luma.settings import read_settings


@pytest.mark.parametrize("level", [60, 10])
def test_corrections_never_change_level(level: int) -> None:
    room = Room(
        configuration(
            colour_profiles=[
                {"name": "p", "lamps": ["lamp_01"], "xy": {"red": [0.4, 0.3]}}
            ],
            brightness={"phases": {"evening": level}},
        )
    )
    room.pictures["folder_1"] = grid(RED)
    assert wished(room.run(), "lamp_01") == {
        "on": True,
        "xy": [0.4, 0.3],
        "brightness_percent": level,
    }
    room.config["lamp_colour"] = {"xy": {"lamp_01": {"red": [0.55, 0.35]}}}
    assert wished(room.run(1), "lamp_01") == {
        "on": True,
        "xy": [0.55, 0.35],
        "brightness_percent": level,
    }


def test_blend_and_white() -> None:
    setup = read_settings(
        {"lamp_colour": {"xy": {"a": {"red": [0.4, 0.3]}}}}
    ).colour_sources
    for rgb in [(255, 55, 0), (255, 0, 20)]:
        assert 0.4 < sources.calibrated(rgb, "a", setup)[0] < rgb_to_xy(rgb)[0]
    assert sources.calibrated((255, 255, 255), "a", setup) == rgb_to_xy((255, 255, 255))


def test_manual_and_test() -> None:
    room = Panel(
        catalogue={
            "base": {"custom": [230, 20, 10]},
            "manual": {"custom.1": [130, 30, 1]},
            "disabled": ["custom.2"],
        },
        colour_profiles=[{"name": "p", "lamps": ["lamp_01"]}],
    )
    palette = sources.palette(read_settings(room.config).colour_sources)
    assert palette["custom.1"] == (130, 30, 1) and "custom.2" not in palette
    result = room.press(action="colour", profile="p", colour="custom.1", xy=[0.4, 0.4])
    assert wished(result, "lamp_01")["xy"] == [0.4, 0.4]
    assert "Vorher" in result.reasons[0].message
    assert "Nachher" in room.run(1).reasons[0].message


def test_capture_timing_and_loss() -> None:
    room = watching()
    room.run()
    drift = grid((255, 90, 0))
    room.pictures["screen"] = drift.model_copy(
        update={
            "sample": drift.sample.model_copy(
                update={"captured_at": NOW + timedelta(seconds=1)}
            )
        }
    )
    result = room.run(1)
    assert sent(result, "lamp_01")["transition"] == 1
    del room.pictures["screen"]
    assert wished(room.run(1), "lamp_01") == wished(result, "lamp_01")
    assert wished(room.run(1), "lamp_01")["xy"] == xy(BLUE)


def test_tones() -> None:
    s = read_settings(
        {
            "tones": {"mild": {"kind": "static", "kelvin": 3412}},
            "tone_choices": {"early_night": "mild"},
        }
    )
    assert s.kelvin.at("early_night", "evening").kelvin == 3412


def test_gap_and_activation() -> None:
    # LH §9 R22. A ten-minute interruption does not set the cadence.
    room = watching()
    room.activation = "one"
    room.run()
    for seconds in (1, 601):
        pic = grid(RED)
        room.pictures["screen"] = pic.model_copy(
            update={
                "sample": pic.sample.model_copy(
                    update={"captured_at": NOW + timedelta(seconds=seconds)}
                )
            }
        )
        room.run(1 if seconds == 1 else 600)
    del room.pictures["screen"]
    assert wished(room.run(1), "lamp_01")["xy"] == xy(RED)
    assert wished(room.run(1), "lamp_01")["xy"] == xy(BLUE)
    room.pictures["screen"] = grid(RED)
    room.run(1)
    room.activation = "two"
    del room.pictures["screen"]
    assert wished(room.run(1), "lamp_01")["xy"] == xy(BLUE)


def test_separate_preview_and_sunrise() -> None:
    # LH R7, §7.2. Playback duration is independent of brightness.
    from kaleido_sdk import ColorSample, SequenceInfo

    info = SequenceInfo(
        index=0, count=2, remaining_ms=1000, revision=1, fade_ms=500, interval_ms=1000
    )
    preview = ColorSample(state="ready", frame=info, colors={"f0": RED})
    original = ColorSample(state="ready", frame=info, colors={"f0": BLUE})
    samples = {"selected": original, "preview": preview}
    assert (
        sources.folder_sample(sources.Choice("other", "title"), samples, NOW)
        == original
    )
    assert (
        sources.folder_sample(sources.Choice("other", "sunrise"), samples, NOW) is None
    )
    assert (
        sources.folder_sample(sources.Choice("chosen", "preview"), samples, NOW)
        == preview
    )
    room = Room(
        configuration(
            light_sources={},
            waking={"lamps": ["lamp_01"], "duration_s": 1800, "sunrise_s": 600},
        )
    )
    room.sleep = "waking"
    assert "xy" in wished(room.run(), "lamp_01")
    assert wished(room.run(420), "lamp_01")["xy"] != [0.3127, 0.329]
    end = room.run(180)
    assert wished(end, "lamp_01")["xy"] == [0.3127, 0.329]
    assert wished(room.run(300), "lamp_01")["xy"] == [0.3127, 0.329]
