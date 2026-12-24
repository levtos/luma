"""Manual exceptions per lamp and the protection of unclear origin (LH §5.4, R41).

A lamp changed by hand stays out until sleep starts or Benni is really away. Only
an observation newer than the last reset creates an exception again; an old value
"manual" that is still standing does not.

A change nobody can be named for protects the lamp up to the same bounds, counted
from the time it was observed. It is deliberately not stored as an exception: Luma's
own change looks the same while Prisma is still attributing it.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from kaleido_luma.observations import Lamp
from kaleido_luma.state import ManualException


class Protection(StrEnum):
    """Why a grouped lamp has no desired state. Leaving it out never means off."""

    UNCLEAR = "unclear"  # not reachable or actual state unknown
    CAPABILITY = "capability"  # colour or brightness capabilities unknown
    GROUP = "group"  # one of its groups cannot be read
    MANUAL = "manual"  # changed by hand
    ORIGIN = "origin"  # who changed it last is unclear


@dataclass(frozen=True)
class Manual:
    exceptions: Mapping[str, ManualException]
    reset_at: datetime | None
    blocked: Mapping[str, Protection]


def update(
    exceptions: Mapping[str, ManualException],
    reset_at: datetime | None,
    resets: Iterable[datetime | None],
    lamps: Iterable[Lamp],
) -> Manual:
    """Apply confirmed reset times, then take in new manual observations."""
    moments = [moment for moment in (reset_at, *resets) if moment is not None]
    bound = max(moments, default=None)
    kept = {
        lamp: item
        for lamp, item in exceptions.items()
        if bound is None or item.at > bound
    }
    blocked: dict[str, Protection] = {}
    for lamp in lamps:
        if lamp.origin == "manual" and lamp.origin_at is not None:
            if bound is None or lamp.origin_at > bound:
                kept[lamp.id] = ManualException(lamp.origin_at, lamp.observation_id)
        elif lamp.unclear_origin and (
            bound is None or lamp.origin_at is None or lamp.origin_at > bound
        ):
            blocked[lamp.id] = Protection.ORIGIN
    blocked.update(dict.fromkeys(kept, Protection.MANUAL))
    return Manual(kept, bound, blocked)
