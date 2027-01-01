"""Rooms with their own short chain (LH §5.7): bathroom and hallway.

Hallway (R6, R29): its lamps answer to the motion sensor only; neither a manual
exception nor unclear origin protects them. A motion edge switches the light on
where the hallway itself is dark. A burning lamp goes out the auto-off time after
the later of its observed switch-on and the end of the last motion, whoever
switched it on; a restart keeps both times. A lamp switched off stays off until the
next motion edge. The motion state only ends or resumes a motion after lost edges;
it never switches on.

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
from kaleido_luma.state import Attempt, Hallway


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
        seen = min(lamp.origin_at, now) if lamp.origin_at is not None else None
        # Only an observed switch-on can replace a remembered start.
        if started is None:
            started = seen or now
        elif seen is not None and seen > started + limit:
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
    state: Hallway | None = None
    lit: frozenset[str] = frozenset()
    expired: frozenset[str] = frozenset()  # auto-off has run out, not yet seen off
    deadline: datetime | None = None


def _confirmed(inputs: Inputs, settings: Settings, name: str, ref: InputRef) -> object:
    result = resolve("hallway", name, read_fact(inputs, ref), settings)
    return result.value if result.behaviour is Behaviour.USE else None


def _follow(
    inputs: Inputs,
    settings: Settings,
    at: datetime | None,
    moving: bool,
    now: datetime,
) -> tuple[datetime | None, bool]:
    """Let the motion state end or resume a motion after lost edges."""
    truth = _confirmed(inputs, settings, "hallway_motion", contracts.HALLWAY_MOTION)
    changed = read_fact(inputs, contracts.HALLWAY_MOTION).since
    newer = None
    if changed is not None and (at is None or changed > at):
        newer = changed
    if not moving:
        if truth is None or newer is None:
            return at, False
        return newer, truth is True
    if truth is True or (truth is False and changed is not None and newer is None):
        return at, True  # still moving, or the state is older than the edge
    return (newer if truth is False else None) or now, False


def _lamps_seen(
    own: Iterable[Lamp],
    before: Hallway,
    attempts: Mapping[str, Attempt],
    limit: timedelta,
    now: datetime,
) -> tuple[dict[str, datetime], set[str]]:
    """Since when each lamp burns, and which were switched off by somebody."""
    since: dict[str, datetime] = {}
    off = set(before.off)
    for lamp in own:
        started = before.since.get(lamp.id)
        if lamp.on is None or not lamp.reachable:  # unclear: keep the time, wait
            if started is not None:
                since[lamp.id] = started
            continue
        ours = lamp.producer_id == contracts.PRODUCER_ID
        ours = ours and lamp.origin == "automatic"
        if not lamp.on:
            # Luma's own change is never "switched off", also while a new motion
            # arrives before the lamp has reported it.
            last = attempts.get(lamp.id)
            if ours:
                off.discard(lamp.id)
            elif started is not None and before.wanted:
                if last is None or last.goal.on:
                    off.add(lamp.id)
            continue
        off.discard(lamp.id)
        seen = min(lamp.origin_at, now) if lamp.origin_at is not None else None
        if started is None:
            started = seen or now
        elif seen is not None and not ours:
            end = max(started, before.at or started) + limit
            if seen > end:
                started = seen
        since[lamp.id] = started
    return since, off


def _edges(
    motions: Iterable[Motion],
    before: Hallway,
    off: set[str],
    burning: bool,
    dark: bool,
    limit: timedelta,
) -> tuple[datetime | None, bool, bool, set[str]]:
    """Apply the motion edges: when, still moving, light wanted, lamps left off."""
    at, moving, wanted = before.at, before.moving, before.wanted
    for motion in motions:
        if motion.active:
            running = wanted and not off
            running = running and (
                moving or (at is not None and motion.at < at + limit)
            )
            # The threshold only decides switching on (LH §5.7).
            wanted = running or burning or dark
            at, moving, off = motion.at, True, set()  # a new edge frees them all
        elif moving:
            at, moving = motion.at, False
    return at, moving, wanted, off


def hallway(
    inputs: Inputs,
    settings: Settings,
    motions: Iterable[Motion],
    lamps: Iterable[Lamp],
    previous: Hallway | None,
    attempts: Mapping[str, Attempt],
    slept_at: datetime | None,
    now: datetime,
) -> HallwayLight:
    own = [lamp for lamp in lamps if lamp.id in settings.hallway_lamps]
    if not own:
        return HallwayLight()
    dark = _confirmed(inputs, settings, "hallway_dark", contracts.ROOM_DARK_HALLWAY)
    limit = timedelta(seconds=settings.hallway_off_s)
    before = previous or Hallway()
    since, off = _lamps_seen(own, before, attempts, limit, now)
    burning = any(lamp.on for lamp in own)
    at, moving, wanted, off = _edges(motions, before, off, burning, dark is True, limit)
    # The hard off at sleep start ends it; only new motion lights up again.
    if slept_at is not None and at is not None and slept_at > at:
        wanted = False
    at, moving = _follow(inputs, settings, at, moving, now)
    if not moving and (at is None or now >= at + limit):
        at, wanted, off = None, False, set()

    lit: set[str] = set()
    expired: set[str] = set()
    ends: list[datetime] = []
    for lamp in own:
        if lamp.on is None or not lamp.reachable:
            continue
        if lamp.on and not moving:
            # From the later of: seen switched on, end of the last motion.
            end = max(since[lamp.id], at or since[lamp.id]) + limit
            if now >= end:
                expired.add(lamp.id)
                continue
            ends.append(end)
        if wanted and lamp.id not in off:
            lit.add(lamp.id)
            if at is not None and not moving and not lamp.on:
                ends.append(at + limit)

    state = Hallway(at, moving, wanted, since, frozenset(off))
    return HallwayLight(
        None if state == Hallway() else state,
        frozenset(lit),
        frozenset(expired),
        min(ends, default=None),
    )
