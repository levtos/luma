"""The shipped image folders arrive as colours, not as white (#34, E2)."""

import colorsys
import runpy
import zipfile
from pathlib import Path
from typing import Any

from kaleido_luma.design import picture

SCRIPT: dict[str, Any] = runpy.run_path(
    str(Path(__file__).parents[2] / "scripts" / "build_images.py")
)


def test_every_field_of_every_season_picture_has_a_colour() -> None:
    for name, colours in SCRIPT["SEASONS"].items():
        for number in range(5):
            found = picture.read(SCRIPT["season_frame"](colours, number, 32, 18))
            assert None not in found.values(), (name, number)
            assert set(found) == {0, 1, 2, 3, 4, 5}


def test_the_sunrise_goes_from_red_over_orange_to_white() -> None:
    def hue(number: int) -> float | None:
        found = picture.read(SCRIPT["sunrise_frame"](number, 32, 18))[picture.WHOLE]
        if found is None:
            return None
        return colorsys.rgb_to_hsv(*(c / 255 for c in found))[0] * 360

    first, middle = hue(0), hue(15)
    assert first is not None and first < 10
    assert middle is not None and 10 < middle < 40
    assert hue(SCRIPT["SUNRISE_FRAMES"] - 1) is None


def test_each_folder_is_a_zip_of_numbered_pictures(tmp_path: Path) -> None:
    written = SCRIPT["build"](tmp_path)
    assert [path.name for path in written] == [
        f"luma-{name}.zip" for name in (*SCRIPT["SEASONS"], "sonnenaufgang")
    ]
    with zipfile.ZipFile(written[0]) as archive:
        assert archive.namelist() == [f"{n}.png" for n in range(1, 6)]
        assert archive.read("1.png").startswith(b"\x89PNG")


def test_occasion_frames_and_existing_assignments() -> None:
    from kaleido_luma.design.precomputed import BUILTIN
    from kaleido_luma.settings import read_settings

    defaults = read_settings({}).colour_sources.occasions
    assert len(defaults) == 17
    for _, key in defaults:
        assert len(BUILTIN[key]) == 5
        for i, frame in enumerate(BUILTIN[key]):
            values = picture.read(
                SCRIPT["season_frame"](SCRIPT["SEASONS"][key], i, 32, 18)
            )
            assert frame == {
                f"f{field}": value
                for field, value in values.items()
                if value is not None
            }
    custom = read_settings(
        {
            "light_sources": {
                "occasions": [
                    {"name": "Ostern", "source": "folder_2"},
                    {"name": "Pride", "source": ""},
                ]
            }
        }
    )
    assert custom.colour_sources.occasions == (("Ostern", "folder_2"), ("Pride", ""))
