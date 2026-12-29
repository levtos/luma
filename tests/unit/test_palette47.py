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
