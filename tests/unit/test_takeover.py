"""Takeover from the old integrations (LH §10, §13 no. 3 and 7; luma#22)."""

import importlib.util
from pathlib import Path
from typing import Any

from test_colouring import Room, configuration, fact, grid, sent, wished

from kaleido_luma.design.colour import rgb_to_xy

ROOT = Path(__file__).resolve().parents[2]


def importer() -> Any:
    spec = importlib.util.spec_from_file_location(
        "import_light_policy", ROOT / "scripts" / "import_light_policy.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_old_brightness_profile_is_taken_with_proof() -> None:
    old = importer()
    document = {
        "data": {
            "options": {
                "brightness_profile": {
                    "late_night": 100,
                    "early_night": 150,
                    "work_home": 220,
                    "waking": 255,
                    "guest": 90,
                }
            }
        }
    }
    fragment, proof = old.convert(old.find_profile(document))
    assert fragment == {
        "brightness": {"details": {"early_night": 59, "night": 39}},
        "modes": {"homeoffice_percent": 86},
    }
    assert len(proof) == 5 and "kein Feld" in " ".join(proof)
    complete, _ = old.convert(old.OLD_DEFAULTS)
    assert complete["brightness"]["details"]["early_night"] == 59
    assert complete["modes"] == {"homeoffice_percent": 86, "private_time_percent": 31}
    # What it prints is accepted by Luma's settings.
    Room(configuration(**fragment)).run()


def test_only_confirmed_sleep_switches_off() -> None:
    for state in ("provisional_sleep", "pre_sleep"):
        room = Room()
        room.on = {"lamp_01": True, "lamp_02": True}
        room.sleep = state
        assert wished(room.run(), "lamp_01")["on"] is True, state


def test_black_has_a_colour_point() -> None:
    assert rgb_to_xy((0, 0, 0)) == rgb_to_xy((255, 255, 255))  # D65, no division


class Lamps(Room):
    """The two lamps with the capabilities of one test."""

    def __init__(self, modes: list[str], extra: dict[str, Any]) -> None:
        super().__init__()
        self.modes, self.extra = modes, extra

    def _resource(self, name: str) -> Any:
        resource = super()._resource(name)
        if name != "lamp_01":
            return resource
        actual = {"power": self.on.get(name, False), "modes": self.modes} | self.extra
        return resource.model_copy(
            update={"fields": resource.fields | {"actual": fact(actual)}}
        )


def test_white_stays_inside_the_limits_of_the_lamp() -> None:
    room = Lamps(["color_temp"], {"minimum_kelvin": 2000, "maximum_kelvin": 3000})
    assert sent(room.run(), "lamp_01")["color_temp_kelvin"] == 3000


def test_an_rgbww_lamp_shows_colour() -> None:
    room = Lamps(["rgbww"], {})
    room.pictures = {"folder_2": grid((0, 0, 255))}
    assert "xy_color" in sent(room.run(), "lamp_01")


def test_a_lamp_without_a_state_does_not_stop_the_others() -> None:
    class Silent(Room):
        def _resource(self, name: str) -> Any:
            resource = Room._resource(self, name)
            if name != "lamp_02":
                return resource
            return resource.model_copy(
                update={"fields": resource.fields | {"reachable": fact(False)}}
            )

    room = Silent()
    assert sent(room.run(), "lamp_01")


def test_the_bathroom_light_from_before_the_start_still_goes_off() -> None:
    room = Room(configuration(bathroom_lamps=["lamp_02"]))
    room.on = {"lamp_02": True}  # switched on two hours ago, before this start
    first = room.run()  # no memory at all
    assert wished(first, "lamp_02")["on"] is False
    assert first.desired["lamp_02"].action is not None


def test_music_leaves_the_light_on() -> None:
    room = Room()
    room.lead, room.playback = "homepods", "playing"
    assert wished(room.run(), "lamp_01")["on"] is True
