"""Lamp contribution for Prisma's daylight share (LH §5.2, §7.1, R9, R10).

Luma plans the measurement and computes the curves; Benni enters the export in
Prisma's administration, Luma never writes there. The format is the
``calibration`` list of one measurement source of Prisma's ``room.dark``.

Prisma subtracts a curve only if all its lamps burn with the same brightness, and
it never extrapolates: one curve per lamp is the robust choice.
"""

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from kaleido_sdk import Document

# Brightness as Home Assistant reports it; both ends, so Prisma can interpolate.
LEVELS: Final = (1, 64, 128, 191, 255)
# Prisma reads an on/off lamp as full brightness.
SWITCH_LEVELS: Final = (255,)
# Prisma's limits for one measurement source.
MAXIMUM_CURVES: Final = 64
MAXIMUM_LAMPS: Final = 64
MAXIMUM_POINTS: Final = 256


@dataclass(frozen=True)
class Unit:
    """One lamp, or lamps that are only ever switched together."""

    lamps: tuple[str, ...]  # Prisma resource names
    switch_only: bool = False


@dataclass(frozen=True)
class Step:
    """Only these lamps on, white, at this brightness; none means all off."""

    lamps: tuple[str, ...] = ()
    level: int = 0


@dataclass(frozen=True)
class Reading:
    lamps: tuple[str, ...]
    level: int  # the brightness the lamps actually reported
    lux: float  # measured by the room sensor, lamps included


def plan(units: Sequence[Unit]) -> tuple[Step, ...]:
    """At night, one unit after the other, dark reference first."""
    return (
        Step(),
        *(
            Step(unit.lamps, level)
            for unit in units
            for level in (SWITCH_LEVELS if unit.switch_only else LEVELS)
        ),
    )


def _lux(value: float) -> float:
    if not math.isfinite(value) or value < 0:
        raise ValueError("Lux must be a finite value of at least zero")
    return value


def curves(dark_lux: float, readings: Iterable[Reading]) -> list[Document]:
    """Curves in Prisma's format: what each unit adds to the dark reference."""
    reference = _lux(dark_lux)
    points: dict[tuple[str, ...], dict[int, float]] = {}
    owner: dict[str, tuple[str, ...]] = {}
    for reading in readings:
        unit = tuple(sorted(reading.lamps))
        if not unit or len(set(unit)) != len(unit) or len(unit) > MAXIMUM_LAMPS:
            raise ValueError("A reading needs distinct lamps")
        if any(owner.setdefault(lamp, unit) != unit for lamp in unit):
            raise ValueError("A lamp belongs to exactly one curve")
        if not 0 < reading.level <= 255:
            raise ValueError("Brightness must be between 1 and 255")
        measured = points.setdefault(unit, {})
        if reading.level in measured:
            raise ValueError("A brightness was measured twice")
        measured[reading.level] = round(max(0.0, _lux(reading.lux) - reference), 1)
    if len(points) > MAXIMUM_CURVES or any(
        len(measured) > MAXIMUM_POINTS for measured in points.values()
    ):
        raise ValueError("Too many curves or points for one measurement source")
    return [
        {
            "lamps": list(unit),
            "points": [
                {"level": level, "lux": lux} for level, lux in sorted(measured.items())
            ],
        }
        for unit, measured in sorted(points.items())
    ]


def export(
    room: str, sources: Mapping[str, tuple[float, Sequence[Reading]]]
) -> Document:
    """One room's ``measurement`` fragment: dark reference and readings per source."""
    if room not in ("living", "hall"):
        raise ValueError("Only living area and hallway are measured")
    result: Document = {"room": room}
    for name, (dark_lux, readings) in sources.items():
        if name not in (("primary",) if room == "hall" else ("primary", "secondary")):
            raise ValueError("Unknown measurement source")
        # The hallway has its own thresholds in Prisma, stored under "hall".
        key = "hall" if room == "hall" else name
        result[key] = {"calibration": [*curves(dark_lux, readings)]}
    return result
