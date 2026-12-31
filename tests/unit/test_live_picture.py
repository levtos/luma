import colorsys
from datetime import UTC, datetime, timedelta

import pytest

from kaleido_luma.design import live_picture, picture
from kaleido_luma.design.colour import RGB
from kaleido_luma.state import LiveMemory

NOW = datetime(2030, 1, 1, tzinfo=UTC)
AREAS = {0: (0.0, 0.0, 1.0, 1.0), **picture.FIELDS}
PURPLE, RED, AZURE = (116, 10, 126), (48, 0, 0), (12, 144, 220)


def raster(colours: list[tuple[int, RGB]]) -> bytes:
    row = b"".join(bytes(colour) * count for count, colour in colours)
    assert len(row) == picture.COLUMNS * 3
    return row * picture.ROWS


DIM = raster([(3, (75, 38, 0)), (29, (22, 22, 22))])
VIOLET = raster([(10, PURPLE), (22, (34, 34, 34))])
RED_ROOM = raster([(10, (30, 30, 30)), (22, RED)])
STREET = raster([(16, AZURE), (16, (100, 100, 100))])
SNOW = raster([(32, (244, 244, 244))])
GREY = raster([(32, (89, 89, 89))])


def choose(
    grid: bytes,
    time: int = 0,
    previous: LiveMemory | None = None,
    minimum: int = 15,
    factor: float = 1.0,
) -> live_picture.Look:
    return live_picture.choose(
        live_picture.measure(grid, AREAS),
        time,
        NOW + timedelta(seconds=time),
        previous,
        minimum,
        factor,
    )


@pytest.mark.parametrize(
    ("grid", "target", "family"),
    [
        (DIM, 36, 1),
        (VIOLET, 55, 10),
        (RED_ROOM, 44, 0),
        (STREET, 87, 7),
        (SNOW, 100, None),
        (GREY, 65, None),
    ],
)
def test_synthetic_comparison(grid: bytes, target: int, family: int | None) -> None:
    result = choose(grid)
    assert result.memory.brightness == pytest.approx(target, abs=2)
    assert result.memory.chosen.get(0) == family
    for selected in result.colours.values():
        if family is None:
            assert selected is None
        elif selected is not None:
            assert colorsys.rgb_to_hsv(*selected)[1] >= 0.8
    if grid == RED_ROOM:
        assert set(result.memory.chosen.values()) == {0}
        assert all(result.colours.values())


def test_dim_cuts_keep_the_purple_mood() -> None:
    first = choose(VIOLET)
    memory = first.memory
    for time in range(1, 14):
        look = choose(DIM if time % 2 else VIOLET, time, memory)
        assert look.colours == first.colours
        memory = look.memory
    assert choose(GREY, 14, memory).colours == dict.fromkeys(range(6))


@pytest.mark.parametrize("colour", [(140, 160, 200), (0, 100, 255)])
def test_saturation_floor_preserves_hue(colour: RGB) -> None:
    selected = choose(raster([(32, colour)])).colours[0]
    assert selected is not None
    before_hue, before_saturation, _ = colorsys.rgb_to_hsv(*colour)
    hue, saturation, _ = colorsys.rgb_to_hsv(*selected)
    assert hue == pytest.approx(before_hue, abs=1 / 255)
    assert saturation == pytest.approx(max(0.8, before_saturation), abs=1 / 255)


@pytest.mark.parametrize("interval", [1, 2])
def test_back_and_forth_cut_with_two_confirming_images(interval: int) -> None:
    first = choose(VIOLET)
    tentative = choose(RED_ROOM, interval, first.memory)
    assert tentative.colours == first.colours
    repeated = choose(RED_ROOM, interval, tentative.memory)
    assert not repeated.memory.cut
    cut = choose(RED_ROOM, 2 * interval, repeated.memory)
    assert cut.memory.cut
    assert cut.memory.chosen[0] == 0
    back = choose(VIOLET, 3 * interval, cut.memory)
    assert not back.memory.cut
    again = choose(VIOLET, 4 * interval, back.memory)
    assert again.memory.cut
    assert again.colours == first.colours


def test_minimum_factor_smoothing_and_deadband() -> None:
    start = choose(DIM, minimum=42, factor=0.25)
    assert start.memory.brightness == 42
    gradual = choose(STREET, 1, start.memory)
    assert 42 < gradual.memory.brightness < 87
    within_deadband = choose(raster([(32, (93, 93, 93))]), 1, choose(GREY).memory)
    assert within_deadband.memory.brightness == choose(GREY).memory.brightness
