"""Device profiles, correction cascade and colour locks (LH §4.2, §15 R19).

A profile only holds deviations. The most precise entry wins: standard, then the
device profile, then the single lamp.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Final

from kaleido_luma.design.colour import RGB, delta_e

# A colour "at" a locked one is closer than this (CIEDE2000, start value).
LOCK_DISTANCE: Final = 10.0


@dataclass(frozen=True)
class Profile:
    name: str
    lamps: frozenset[str] = frozenset()
    corrections: Mapping[str, RGB] = field(default_factory=dict)  # colour ID
    locked: frozenset[str] = frozenset()  # colour IDs never shown on these lamps


def full(colour: RGB) -> RGB:
    """The same hue and saturation at full brightness: the day phase sets that."""
    top = max(colour)
    if not top:
        return colour
    r, g, b = (round(channel * 255 / top) for channel in colour)
    return r, g, b


def profile_of(profiles: Sequence[Profile], lamp: str) -> Profile | None:
    return next((profile for profile in profiles if lamp in profile.lamps), None)


def corrected(
    colour: str,
    lamp: str,
    colours: Mapping[str, RGB],
    profiles: Sequence[Profile],
    lamp_corrections: Mapping[str, Mapping[str, RGB]],
) -> RGB:
    """What a catalogue colour is on this lamp: standard -> profile -> lamp."""
    profile = profile_of(profiles, lamp)
    result = colours[colour]
    if profile is not None:
        result = profile.corrections.get(colour, result)
    return lamp_corrections.get(lamp, {}).get(colour, result)


def allowed(
    wanted: RGB,
    lamp: str,
    colours: Mapping[str, RGB],
    profiles: Sequence[Profile],
    lamp_corrections: Mapping[str, Mapping[str, RGB]] | None = None,
    distance: float = LOCK_DISTANCE,
) -> RGB | None:
    """``wanted``, or the next allowed catalogue colour if it is locked here.

    ``None`` when no colour is left: the caller takes the white of the day phase.
    """
    profile = profile_of(profiles, lamp)
    locked = [
        colours[name] for name in (profile.locked if profile else ()) if name in colours
    ]

    def free(colour: RGB) -> bool:
        return all(delta_e(full(colour), full(other)) >= distance for other in locked)

    if not locked or free(wanted):
        return wanted
    candidates = [name for name, colour in colours.items() if free(colour)]
    if not candidates:
        return None
    nearest = min(
        candidates, key=lambda name: delta_e(full(wanted), full(colours[name]))
    )
    return corrected(nearest, lamp, colours, profiles, lamp_corrections or {})
