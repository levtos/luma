"""Rooms with their own short chain (LH §5.7): bathroom and hallway.

Hallway (R6, R29): a motion edge switches the light on where the hallway itself is
dark. The auto-off runs from the end of the last motion, as an absolute time that a
restart keeps. The motion state only follows a light already held, so that a lost
edge cannot leave it burning; it never switches on.

Bathroom (R43): Luma never switches it on. A confirmed switch-on starts one fixed
deadline that neither activity nor a restart extends; "really away" ends it
earlier. It applies whoever switched the light on, also by hand (LH §5.7).
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum

from kaleido_sdk import InputRef, Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import read_fact
from kaleido_luma.observations import Lamp, Motion
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.settings import Settings
from kaleido_luma.state import Hallway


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


@dataclass(frozen=True)
class HallwayLight:
    held: Hallway | None = None
    lit: frozenset[str] = frozenset()
    off: frozenset[str] = frozenset()  # auto-off has run out, not yet seen off
    deadline: datetime | None = None


def _confirmed(inputs: Inputs, settings: Settings, name: str, ref: InputRef) -> object:
    result = resolve("hallway", name, read_fact(inputs, ref), settings)
    return result.value if result.behaviour is Behaviour.USE else None


def _follow(
    inputs: Inputs, settings: Settings, held: Hallway, now: datetime
) -> Hallway:
    """Let the motion state end or resume a held light after lost edges."""
    truth = _confirmed(inputs, settings, "hallway_motion", contracts.HALLWAY_MOTION)
    changed = read_fact(inputs, contracts.HALLWAY_MOTION).since
    newer = None if changed is None or changed <= held.at else changed
    if not held.moving:
        return held if truth is not True or newer is None else Hallway(newer, True)
    if truth is True or (truth is False and changed is not None and newer is None):
        return held  # still moving, or the state is older than the edge
    return Hallway((newer if truth is False else None) or now, False)


def hallway(
    inputs: Inputs,
    settings: Settings,
    motions: Iterable[Motion],
    lamps: Iterable[Lamp],
    previous: Hallway | None,
    slept_at: datetime | None,
    now: datetime,
) -> HallwayLight:
    own = [lamp for lamp in lamps if lamp.id in settings.hallway_lamps]
    if not own:
        return HallwayLight()
    # The threshold only decides switching on (LH §5.7).
    dark = _confirmed(inputs, settings, "hallway_dark", contracts.ROOM_DARK_HALLWAY)
    limit = timedelta(seconds=settings.hallway_off_s)
    burning = any(lamp.on for lamp in own)
    held = previous
    for motion in motions:
        current = held is not None and (
            held.moving or burning or motion.at < held.at + limit
        )
        if motion.active and (current or dark is True):
            held = Hallway(motion.at, True)
        elif not motion.active and held is not None and held.moving:
            held = Hallway(motion.at, False)
    # The hard off at sleep start ends it; only new motion lights up again.
    if held is not None and slept_at is not None and slept_at > held.at:
        held = None
    if held is None:
        return HallwayLight()
    held = _follow(inputs, settings, held, now)
    end = held.at + limit
    if held.moving or now < end:
        lit = frozenset(lamp.id for lamp in own)
        return HallwayLight(held, lit, deadline=None if held.moving else end)
    # Over: hold on until every lamp is seen off, so that a lost command is retried.
    waiting = frozenset(lamp.id for lamp in own if lamp.on is not False)
    return HallwayLight(held if waiting else None, off=waiting)
