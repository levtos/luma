"""The picture chain with made-up pictures (LH §9, §15 R20, R23; #14)."""

import colorsys

import pytest

from kaleido_luma.design import picture
from kaleido_luma.design.colour import RGB, delta_e

BLACK, WHITE, GREY = (0, 0, 0), (245, 245, 245), (150, 150, 150)
RED, BLUE, PINK = (220, 30, 30), (20, 40, 200), (240, 20, 140)
DARK_BROWN, BEIGE = (90, 55, 30), (225, 205, 175)


def grid(colour: RGB, *patches: tuple[int, int, int, int, RGB]) -> bytes:
    """A plain picture with rectangles (column, row, width, height, colour)."""
    cells = [[colour] * picture.COLUMNS for _ in range(picture.ROWS)]
    for left, top, width, height, patch in patches:
        for row in range(top, top + height):
            for column in range(left, left + width):
                cells[row][column] = patch
    return bytes(channel for row in cells for cell in row for channel in cell)


def hue(colour: RGB | None) -> float:
    assert colour is not None
    return colorsys.rgb_to_hsv(*(c / 255 for c in colour))[0] * 360


def test_only_hue_and_saturation_count() -> None:
    found = picture.read(grid((20, 30, 90)))
    assert set(found) == {0, 1, 2, 3, 4, 5}
    assert max(found[0] or ()) == 255
    assert hue(found[0]) == pytest.approx(hue((20, 30, 90)), abs=1)


def test_a_strong_colour_on_a_small_area_beats_white_and_black() -> None:
    mixed = grid(WHITE, (0, 0, 32, 8, BLACK), (4, 8, 10, 6, PINK))
    assert hue(picture.read(mixed)[0]) == pytest.approx(hue(PINK), abs=2)


def test_a_single_dot_does_not_win() -> None:
    assert picture.read(grid(WHITE, (10, 10, 2, 2, RED)))[0] is None


def test_black_hair_in_front_does_not_dull_the_colour() -> None:
    found = picture.read(grid(BLUE, (8, 0, 16, 12, BLACK)))
    assert found[0] is not None
    assert hue(found[0]) == pytest.approx(hue(BLUE), abs=2)


def test_white_silver_and_light_grey_give_the_phase_white() -> None:
    for plain in (WHITE, GREY):
        assert picture.read(grid(plain)) == dict.fromkeys(range(6), None)


def test_a_brown_scene_becomes_warm_orange() -> None:
    found = picture.read(grid(DARK_BROWN))
    assert found[0] is not None and max(found[0]) == 255
    assert 15 <= hue(found[0]) <= 45


def test_brown_stands_back_behind_another_colour() -> None:
    assert hue(picture.read(grid(DARK_BROWN, (0, 0, 32, 4, BLUE)))[0]) == (
        pytest.approx(hue(BLUE), abs=2)
    )


def test_beige_is_allowed() -> None:
    assert picture.read(grid(BEIGE))[0] is not None


def test_a_black_field_takes_the_neighbour_slightly_turned() -> None:
    # The left third is black, the rest red: field 5 has nothing of its own.
    found = picture.read(grid(RED, (0, 0, 11, 18, BLACK)))
    assert found[5] is not None and found[1] is not None
    assert found[5] != found[1]
    assert delta_e(found[5], found[1]) < 25


def test_bars_at_four_to_three_change_almost_nothing() -> None:
    plain = grid(RED, (16, 0, 16, 18, BLUE))
    framed = grid(
        RED, (16, 0, 16, 18, BLUE), (0, 0, 4, 18, BLACK), (28, 0, 4, 18, BLACK)
    )
    with_bars, without = picture.read(framed), picture.read(plain)
    for number in range(1, 6):
        first, second = with_bars[number], without[number]
        assert first is not None and second is not None
        assert max(abs(a - b) for a, b in zip(first, second, strict=True)) <= 5


def test_the_previous_colour_stays_after_a_cut_while_still_strong() -> None:
    first = picture.read(grid(BLUE))
    cut = grid(BLUE, (0, 0, 32, 10, RED))
    assert picture.read(cut)[0] != first[0]  # red is stronger on its own
    assert picture.read(cut, previous=first)[0] == first[0]
    gone = grid(RED, (0, 0, 32, 2, BLUE))
    assert hue(picture.read(gone, previous=first)[0]) == pytest.approx(0, abs=2)


def test_a_black_picture_gives_nothing_and_counts_as_black() -> None:
    assert picture.black(grid(BLACK))
    assert picture.read(grid(BLACK)) == {}
    dim = grid(BLACK, (0, 0, 8, 4, (60, 0, 0)))
    assert not picture.black(dim)


def test_fields_that_look_alike_take_nuances_only_when_both_are_used() -> None:
    found = picture.read(grid(RED))
    both = picture.varied(found, (1, 2, 2))
    assert both[1] == found[1]
    assert both[2] is not None and found[1] is not None
    assert delta_e(both[2], found[1]) >= 5
    assert picture.varied(found, (2, 2)) == found


def test_the_grid_has_to_be_complete() -> None:
    with pytest.raises(ValueError, match="32 by 18"):
        picture.read(bytes(12))


def test_a_fade_never_outlasts_the_next_picture() -> None:
    assert picture.fade_s(5, 1) == 1
    assert picture.fade_s(2, 30) == 2


def test_circle_and_triangle_change_the_measured_cells() -> None:
    pixels = bytes(
        channel
        for y in range(18)
        for x in range(32)
        for channel in ((255, 0, 0) if 8 <= x < 24 and 4 <= y < 14 else (0, 0, 255))
    )
    full = picture._cells(pixels, (0, 0, 1, 1))
    circle = picture._cells(pixels, (0, 0, 1, 1, "circle"))
    triangle = picture._cells(pixels, (0, 0, 1, 1, "triangle"))
    assert len(full) == 32 * 18
    assert len(circle) < len(full)
    assert len(triangle) < len(full)
    assert circle.count((255, 0, 0)) != triangle.count((255, 0, 0))


def test_screen_format_crops_the_measured_picture() -> None:
    from kaleido_sdk import Document

    from kaleido_luma.design import framing

    screen: Document = {"width_cm": 160.0, "height_cm": 90.0, "cm": [0, 0, 0, 0]}
    full = framing.areas({}, {"screens": {"screen": screen}}, "screen")[0]
    assert full == (0, 0, 1, 1)
    format_43: Document = {**screen, "format": "4:3", "shapes": ["circle"] * 5}
    areas = framing.areas({}, {"screens": {"screen": format_43}}, "screen")
    assert areas[0] == (0.125, 0, 0.875, 1)
    assert len(areas[1]) == 5 and areas[1][4] == "circle"
