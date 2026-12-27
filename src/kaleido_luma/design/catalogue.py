"""The colour catalogue (LH §4.1): ten base colours with one level of nuances.

Luma keeps only what differs from the start set: replaced or added base colours,
nuances set by hand and disabled ones. Automatic nuances follow their base colour;
a nuance set by hand stays. Catalogue colours are references, not measured light.
"""

import colorsys
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Final

from kaleido_luma.design.colour import RGB

# Five master colours and five bridge colours, in the order of the colour wheel.
START: Final[Mapping[str, tuple[str, RGB]]] = {
    "red": ("Rot", (255, 0, 0)),
    "orange": ("Orange", (255, 128, 0)),
    "yellow": ("Gelb", (255, 215, 0)),
    "lime": ("Gelbgrün", (160, 230, 0)),
    "green": ("Grün", (0, 200, 60)),
    "teal": ("Petrol", (0, 170, 170)),
    "blue": ("Blau", (0, 90, 255)),
    "indigo": ("Indigo", (75, 40, 220)),
    "violet": ("Violett", (150, 50, 255)),
    "magenta": ("Magenta", (235, 30, 170)),
}
# Variant strength: hue turn in degrees and share of white of the light nuance.
STRENGTHS: Final[Mapping[str, tuple[int, float]]] = {
    "balanced": (12, 0.3),
    "subtle": (6, 0.18),
}
AUTOMATIC: Final = 3  # nuances .1 to .3; .4 and .5 exist only when set by hand
MAXIMUM_NUANCES: Final = 5


@dataclass(frozen=True)
class Catalogue:
    strength: str = "balanced"
    base: Mapping[str, RGB] = field(default_factory=dict)  # replaced or added
    manual: Mapping[str, RGB] = field(default_factory=dict)  # nuance -> colour
    disabled: frozenset[str] = frozenset()  # nuances


def turned(colour: RGB, degrees: float) -> RGB:
    """The same colour, a few degrees further round the colour wheel."""
    hue, saturation, value = colorsys.rgb_to_hsv(*(c / 255 for c in colour))
    r, g, b = colorsys.hsv_to_rgb((hue + degrees / 360) % 1, saturation, value)
    return round(r * 255), round(g * 255), round(b * 255)


def nuances(colour: RGB, strength: str = "balanced") -> tuple[RGB, RGB, RGB]:
    """Warmer or cooler by a few degrees, and lighter; never a large jump."""
    degrees, white = STRENGTHS[strength]
    r, g, b = (round(c + (255 - c) * white) for c in colour)
    return turned(colour, -degrees), turned(colour, degrees), (r, g, b)


def bases(catalogue: Catalogue) -> dict[str, RGB]:
    return {name: colour for name, (_, colour) in START.items()} | dict(catalogue.base)


def colours(catalogue: Catalogue) -> dict[str, RGB]:
    """Every usable colour by its ID: base colours and ``<base>.<number>``."""
    result: dict[str, RGB] = {}
    for name, colour in bases(catalogue).items():
        result[name] = colour
        automatic = nuances(colour, catalogue.strength)
        for number in range(1, MAXIMUM_NUANCES + 1):
            nuance = f"{name}.{number}"
            chosen = catalogue.manual.get(nuance)
            if chosen is None and number <= AUTOMATIC:
                chosen = automatic[number - 1]
            if chosen is not None and nuance not in catalogue.disabled:
                result[nuance] = chosen
    return result


def following(catalogue: Catalogue, name: str) -> tuple[str, ...]:
    """Nuances that would change with their base colour, for a preview."""
    return tuple(
        nuance
        for number in range(1, AUTOMATIC + 1)
        if (nuance := f"{name}.{number}") not in catalogue.manual
    )
