"""From a picture to calm lamp colours (LH §9, §15 R20, R23; #14 of 23.12.2026).

The input is image-colors' grid of 32 x 18 cells. Each measuring field gives its
most striking colour, not its average. Only hue and saturation count: brightness
always comes from the day phase. ``None`` stands for the white of the day phase.
All numbers are start values (G3).
"""

import colorsys
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final, Literal

from kaleido_luma.design import catalogue
from kaleido_luma.design.colour import RGB, delta_e

COLUMNS: Final = 32
ROWS: Final = 18
# Left, top, right, bottom as shares of the picture.
type Shape = Literal["rectangle", "circle", "triangle"]
type Area = tuple[float, float, float, float] | tuple[float, float, float, float, Shape]
# Seen from the viewer, clockwise: front, right front, right back, back, left.
FIELDS: Final[Mapping[int, Area]] = {
    1: (0.2, 0.0, 0.8, 0.34),
    2: (0.66, 0.0, 1.0, 0.5),
    3: (0.66, 0.5, 1.0, 1.0),
    4: (0.2, 0.66, 0.8, 1.0),
    5: (0.0, 0.0, 0.34, 1.0),
}
WHOLE: Final = 0  # lamps without a field read the whole picture
_WHOLE_AREA: Final[Area] = (0.0, 0.0, 1.0, 1.0)


@dataclass(frozen=True)
class Tuning:
    black_value: float = 0.12  # darker cells are ignored
    neutral_saturation: float = 0.2
    bright_value: float = 0.5  # a brighter neutral cell means white
    brown_hues: tuple[float, float] = (15.0, 45.0)
    brown_value: float = 0.65  # warm hues darker than this are brown
    share: float = 0.08  # a colour family, white or brown has to fill this much
    keep: float = 0.6  # the previous colour stays while it is this strong
    black_picture: float = 0.98  # share of black cells that makes a black picture
    neighbour_turn: float = 15.0  # degrees, for a field without any colour
    live_share: float = 0.04
    live_min_cells: int = 3
    live_min_strength: float = 0.005
    live_neutral_weight: float = 0.2
    live_neighbour_weight: float = 0.5
    live_muted_hues: tuple[float, float] = (15.0, 55.0)
    live_muted_saturation: float = 0.6
    live_muted_weight: float = 0.35
    live_decay_s: float = 4.0
    live_scene_strength: float = 0.02
    live_saturation: float = 0.8
    live_brightness_gain: float = 1.1
    live_brightness_decay_s: float = 2.5
    live_brightness_change: int = 3


@dataclass(frozen=True)
class _Field:
    families: Mapping[int, tuple[float, RGB]]  # hue family -> strength, colour
    white: bool = False
    brown: RGB | None = None


def _cells(pixels: bytes, area: Area) -> list[RGB]:
    if len(pixels) != COLUMNS * ROWS * 3:
        raise ValueError("The colour grid has 32 by 18 cells of three bytes")
    left, top, right, bottom = area[:4]
    shape = area[4] if len(area) == 5 else "rectangle"
    radius = min((right - left) * COLUMNS, (bottom - top) * ROWS) / 2
    center_x, center_y = (left + right) / 2, (top + bottom) / 2
    found: list[RGB] = []
    for row in range(ROWS):
        y = (row + 0.5) / ROWS
        if not top <= y < bottom:
            continue
        for column in range(COLUMNS):
            x = (column + 0.5) / COLUMNS
            if not left <= x < right:
                continue
            if shape == "circle" and (
                ((x - center_x) * COLUMNS) ** 2 + ((y - center_y) * ROWS) ** 2
                > radius**2
            ):
                continue
            if shape == "triangle" and abs(x - center_x) * (bottom - top) > (
                (y - top) * (right - left) / 2
            ):
                continue
            at = (row * COLUMNS + column) * 3
            found.append((pixels[at], pixels[at + 1], pixels[at + 2]))
    return found


def _full(cells: list[tuple[float, RGB]]) -> RGB:
    """Weighted mean, brought to full brightness."""
    total = sum(weight for weight, _ in cells)
    mean = [sum(weight * cell[i] for weight, cell in cells) / total for i in range(3)]
    top = max(mean)
    r, g, b = (round(channel * 255 / top) for channel in mean)
    return r, g, b


def black(pixels: bytes, tuning: Tuning = Tuning()) -> bool:
    cells = _cells(pixels, _WHOLE_AREA)
    dark = sum(max(cell) / 255 < tuning.black_value for cell in cells)
    return dark > tuning.black_picture * len(cells)


def _field(pixels: bytes, area: Area, tuning: Tuning) -> _Field:
    cells = _cells(pixels, area)
    families: dict[int, list[tuple[float, RGB]]] = {}
    brown: list[tuple[float, RGB]] = []
    white = 0
    for cell in cells:
        hue, saturation, value = colorsys.rgb_to_hsv(*(c / 255 for c in cell))
        if value < tuning.black_value:
            continue
        if saturation < tuning.neutral_saturation:
            white += value >= tuning.bright_value
            continue
        low, high = tuning.brown_hues
        weighted = (saturation * value, cell)
        if low <= hue * 360 <= high and value < tuning.brown_value:
            brown.append(weighted)
        else:
            families.setdefault(int(hue * 12 + 0.5) % 12, []).append(weighted)
    needed = tuning.share * len(cells)
    return _Field(
        {
            family: (sum(weight for weight, _ in found), _full(found))
            for family, found in families.items()
            if len(found) >= needed
        },
        bool(cells) and white >= needed,
        _full(brown) if brown and len(brown) >= needed else None,
    )


def _family(colour: RGB) -> int:
    return int(colorsys.rgb_to_hsv(*(c / 255 for c in colour))[0] * 12 + 0.5) % 12


def _pick(
    found: _Field, previous: RGB | None, tuning: Tuning
) -> tuple[bool, RGB | None]:
    """Whether the field says anything, and what."""
    if found.families:
        best = max(found.families.values())
        if previous is not None and (held := found.families.get(_family(previous))):
            if held[0] >= tuning.keep * best[0]:
                return True, previous
        return True, best[1]
    if found.white:
        return True, None
    return found.brown is not None, found.brown


def read(
    pixels: bytes,
    fields: Mapping[int, Area] = FIELDS,
    previous: Mapping[int, RGB | None] | None = None,
    tuning: Tuning = Tuning(),
) -> dict[int, RGB | None]:
    """The colour of every field and of the whole picture (field 0).

    A field without anything takes the colour of the next field, slightly turned.
    A picture in which no field says anything gives no result at all.
    """
    before = previous or {}
    areas = {WHOLE: _WHOLE_AREA, **fields}
    picked = {
        number: _pick(_field(pixels, area, tuning), before.get(number), tuning)
        for number, area in areas.items()
    }
    result = {number: colour for number, (said, colour) in picked.items() if said}
    order = sorted(fields)
    for index, number in enumerate(order):
        if number in result:
            continue
        for step in range(1, len(order)):
            # Nearest neighbour first, clockwise before counterclockwise.
            offset = (step + 1) // 2 * (1 if step % 2 else -1)
            neighbour = order[(index + offset) % len(order)]
            said, colour = picked[neighbour]
            if said:
                result[number] = (
                    None
                    if colour is None
                    else catalogue.turned(colour, tuning.neighbour_turn)
                )
                break
    return result


def varied(
    colours: Mapping[int, RGB | None],
    used: tuple[int, ...],
    strength: str = "balanced",
    same: float = 5.0,
) -> dict[int, RGB | None]:
    """Too few colours (O10): fields in use that look alike take nuances first.

    Lamps sharing a field get the same colour on purpose; that is not too few.
    """
    result = dict(colours)
    taken: list[RGB] = []
    for number in sorted(set(used)):
        colour = result.get(number)
        if colour is None:
            continue
        if any(delta_e(colour, other) < same for other in taken):
            options = catalogue.nuances(colour, strength)
            colour = next(
                (
                    option
                    for option in options
                    if all(delta_e(option, other) >= same for other in taken)
                ),
                colour,
            )
            result[number] = colour
        taken.append(colour)
    return result


def fade_s(wanted_s: int, interval_s: int) -> int:
    """A fade never outlasts the next picture (R23)."""
    return max(0, min(wanted_s, interval_s))
