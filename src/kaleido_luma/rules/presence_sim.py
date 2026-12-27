"""Presence simulation (LH §5.6, §15 R16, R17, §15.1 R32; luma#20).

On an evening at home Luma notes which lamp went on or off, counted from the moment
it turned dark. Away in the evening, one of these evenings is played back from that
same moment. Prisma alone says when it is dark and when the simulation may run.
Brightness and colour come from the day phase as always.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import read_fact
from kaleido_luma.observations import Lamp
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.settings import Settings
from kaleido_luma.state import Evening, SimulationRun

KEPT_EVENINGS = 60  # R17, start value
MAX_CHANGES = 40  # per evening; keeps the plugin state small
LONGEST = timedelta(hours=14)
# Without any recording the light goes off 0 to 30 minutes into the early night.
SPREAD_MINUTES = 31
LATE = ("early_night", "night")


@dataclass(frozen=True)
class Frame:
    """What Prisma says about this evening."""

    active: bool | None = None  # away in the evening; None: cannot tell
    dark_since: datetime | None = None  # only once the evening turned dark


@dataclass(frozen=True)
class Playback:
    run: SimulationRun | None = None
    lit: frozenset[str] = frozenset()
    scope: frozenset[str] = frozenset()  # the lamps the simulation decides about
    deadline: datetime | None = None


def read_frame(inputs: Inputs, settings: Settings) -> Frame:
    fact = read_fact(inputs, contracts.SIMULATION_ACTIVE)
    seen = resolve("presence_sim", "simulation_frame", fact, settings)
    active: bool | None = None
    if seen.behaviour is Behaviour.USE:
        active = seen.value is True
    elif seen.behaviour is not Behaviour.KEEP:
        active = False
    dark = read_fact(inputs, contracts.SIMULATION_DARK_EVENING).value
    since = read_fact(inputs, contracts.SIMULATION_DARK_SINCE).value
    if dark is not True or not isinstance(since, str):
        return Frame(active)
    try:
        moment = datetime.fromisoformat(since)
    except ValueError:
        return Frame(active)
    return Frame(active, None if moment.tzinfo is None else moment)


def _states(evening: Evening, minute: int) -> dict[str, bool]:
    return {
        evening.lamps[index]: on for at, index, on in evening.changes if at <= minute
    }


def usable(evening: Evening) -> bool:
    return any(on for _, _, on in evening.changes)


def record(
    evenings: Mapping[str, Evening],
    dark_since: datetime,
    lamps: Mapping[str, Lamp],
    theater: bool,
    sleeping: bool,
    now: datetime,
) -> Mapping[str, Evening]:
    """What changed at home since the last look; unclear states are not noted."""
    day = dark_since.date().isoformat()
    evening = evenings.get(day) or Evening(dark_since)
    offset = now - evening.dark
    if not timedelta(0) <= offset <= LONGEST:
        return evenings
    minute = int(offset.total_seconds() // 60)
    names, changes = list(evening.lamps), list(evening.changes)
    spans = list(evening.theater)
    watching = bool(spans) and spans[-1][1] is None
    if theater and not watching:
        spans.append((minute, None))
    elif watching and not theater:
        spans[-1] = (spans[-1][0], minute)
    if not theater:  # dark lamps during theater are filled in when played back
        states = _states(evening, minute)
        for name, lamp in sorted(lamps.items()):
            if lamp.on is None or lamp.on == states.get(name, False):
                continue
            if sleeping and lamp.on:
                continue  # night path and the like are no part of an evening
            if len(changes) >= MAX_CHANGES:
                break
            if name not in names:
                names.append(name)
            changes.append((minute, names.index(name), lamp.on))
    noted = Evening(evening.dark, tuple(names), tuple(changes), tuple(spans))
    if noted == evening or not (noted.changes or noted.theater):
        return evenings
    kept = {**evenings, day: noted}
    return {key: kept[key] for key in sorted(kept)[-KEPT_EVENINGS:]}


def leave(
    evenings: Mapping[str, Evening], dark_since: datetime, now: datetime
) -> Mapping[str, Evening]:
    """Leaving ends the evening at home: what still burned goes off in the record."""
    day = dark_since.date().isoformat()
    evening = evenings.get(day)
    if evening is None:
        return evenings
    minute = max(0, int((now - evening.dark).total_seconds() // 60))
    states = _states(evening, minute)
    off = tuple(
        (minute, evening.lamps.index(name), False) for name, on in states.items() if on
    )
    spans = evening.theater
    if spans and spans[-1][1] is None:
        spans = (*spans[:-1], (spans[-1][0], minute))
    ended = replace(evening, changes=evening.changes + off, theater=spans)
    return evenings if ended == evening else {**evenings, day: ended}


def play(
    evenings: Mapping[str, Evening],
    frame: Frame,
    running: SimulationRun | None,
    living: frozenset[str],
    phase: str | None,
    phase_start: datetime | None,
    now: datetime,
) -> Playback:
    """The lamps of the chosen evening at this distance from darkness."""
    if frame.active is False:
        return Playback()  # home again, or morning
    run = running
    if frame.active and frame.dark_since is not None:
        day = frame.dark_since.date()
        if run is None or run.day != day.isoformat():
            choices = sorted(
                key
                for key, item in evenings.items()
                if key != day.isoformat() and usable(item)
            )
            # No chance in a pure rule: the date walks through all evenings.
            chosen = choices[day.toordinal() % len(choices)] if choices else None
            run = SimulationRun(day.isoformat(), frame.dark_since, chosen)
    if run is None:
        return Playback()
    offset = now - run.dark
    evening = None if run.evening is None else evenings.get(run.evening)
    if offset > LONGEST:
        return Playback(run, scope=living)
    if evening is None:
        return _without_recording(run, living, phase, phase_start, now)
    minute = int(offset.total_seconds() // 60)
    lit = {name for name, on in _states(evening, minute).items() if on}
    upcoming = [at for at, _, _ in evening.changes if at > minute]
    for start, end in evening.theater:
        if start <= minute and (end is None or minute < end):
            lit |= living
        upcoming += [at for at in (start, end) if at is not None and at > minute]
    return Playback(
        run,
        frozenset(lit),
        living | frozenset(evening.lamps),
        run.dark + timedelta(minutes=min(upcoming)) if upcoming else None,
    )


def _without_recording(
    run: SimulationRun,
    living: frozenset[str],
    phase: str | None,
    phase_start: datetime | None,
    now: datetime,
) -> Playback:
    """Day phase light until a little into the early night (R17)."""
    if phase == "night":
        return Playback(run, scope=living)
    if phase != "early_night" or phase_start is None:
        return Playback(run, living, living)
    spread = date.fromisoformat(run.day).toordinal() % SPREAD_MINUTES
    end = phase_start + timedelta(minutes=spread)
    if now >= end:
        return Playback(run, scope=living)
    return Playback(run, living, living, end)
