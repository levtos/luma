"""Rooms with their own short chain (LH §5.7). The bathroom so far.

The hallway needs motion edges as ordered events (R29), which Kaleido does not
deliver to plugins yet (kaleido#30).

Bathroom (R43): Luma never switches it on. A confirmed switch-on starts one fixed
deadline that neither activity nor a restart extends; "really away" ends it
earlier. It applies whoever switched the light on, also by hand (LH §5.7).
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import read_fact
from kaleido_luma.observations import Lamp
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.settings import Settings


class BathCause(StrEnum):
    LIMIT = "limit"
    AWAY = "away"


@dataclass(frozen=True)
class Bathroom:
    since: Mapping[str, datetime] = field(default_factory=dict)  # switched on at
    off: Mapping[str, BathCause] = field(default_factory=dict)
    deadline: datetime | None = None


def _away(inputs: Inputs, settings: Settings, place: Presence) -> bool:
    fact = read_fact(inputs, contracts.PRESENCE_LOCATION)
    confirmed = resolve("bathroom", "presence", fact, settings)
    # ``place`` already counts an arrival newer than the last location.
    return (
        confirmed.behaviour is Behaviour.USE
        and confirmed.value == Whereabouts.AWAY
        and place.where is Whereabouts.AWAY
    )


def bathroom(
    inputs: Inputs,
    settings: Settings,
    place: Presence,
    lamps: Iterable[Lamp],
    previous: Mapping[str, datetime],
    now: datetime,
) -> Bathroom:
    away = _away(inputs, settings, place)
    limit = timedelta(seconds=settings.bathroom_limit_s)
    since: dict[str, datetime] = {}
    off: dict[str, BathCause] = {}
    deadlines: list[datetime] = []
    for lamp in lamps:
        if lamp.id not in settings.bathroom_lamps:
            continue
        started = previous.get(lamp.id)
        if lamp.on is None or not lamp.reachable:  # unclear: keep the time, wait
            if started is not None:
                since[lamp.id] = started
            continue
        if not lamp.on:
            continue
        seen = min(lamp.origin_at or now, now)
        # Observed after the limit had run out: it was switched on again.
        if started is None or seen > started + limit:
            started = seen
        since[lamp.id] = started
        if away:
            off[lamp.id] = BathCause.AWAY
        elif now >= started + limit:
            off[lamp.id] = BathCause.LIMIT
        else:
            deadlines.append(started + limit)
    return Bathroom(since, off, min(deadlines, default=None))
