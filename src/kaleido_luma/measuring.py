"""Guided measurement of what each lamp adds to the room brightness (LH §5.2, §7.1).

Started from the view, never by a rule. One lamp after the other burns white at
fixed brightness levels while all others are off; after a settle time Prisma's raw
room brightness is read. Luma computes the curves and shows the export, Benni
enters it in Prisma. Luma never writes to Prisma.

A run only overrides the targets of the lamps it needs. All rules keep running
underneath, so they take over as soon as the run ends.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import Final

from kaleido_sdk import Document, InputRef, Inputs

from kaleido_luma import contracts, execution
from kaleido_luma.design import calibration as curve
from kaleido_luma.design.wish import Target
from kaleido_luma.facts import Usability, read_fact
from kaleido_luma.observations import Lamp, read_presses
from kaleido_luma.settings import Settings
from kaleido_luma.state import Calibration, Goal, LampReading

# Meter name of the export -> Prisma field with the raw reading.
METERS: Final[Mapping[str, tuple[tuple[str, InputRef], ...]]] = {
    "living": (
        ("primary", contracts.RAW_LIVING_PRIMARY),
        ("secondary", contracts.RAW_LIVING_SECONDARY),
    ),
    "hall": (("primary", contracts.RAW_HALL_PRIMARY),),
}
KELVIN: Final = 4000  # one white tone for every curve
FADE_S: Final = 1
REACH_LIMIT_S: Final = 120  # a lamp that does not follow by then is left out
VALUE_LIMIT_S: Final = 180  # after the settle time: how long a meter may stay silent


@dataclass(frozen=True)
class Result:
    run: Calibration | None
    targets: Mapping[str, Target]  # override what the rules want
    deadline: datetime | None = None


def participants(settings: Settings) -> tuple[str, ...]:
    """Lamps a run switches. The bathroom has its own chain and stays with it."""
    return tuple(
        lamp.resource
        for lamp in settings.lamps
        if lamp.resource not in settings.bathroom_lamps
    )


def _end(run: Calibration, note: str, now: datetime) -> Calibration:
    return replace(run, status="ending", entered=now, ready=None, note=note)


def _meters(inputs: Inputs, room: str) -> tuple[tuple[str, InputRef], ...]:
    """The meters Prisma delivers a raw field for in this room."""
    return tuple(
        (name, ref)
        for name, ref in METERS[room]
        if ref.field in inputs.get(ref.contract, {})
        and read_fact(inputs, ref).usability is not Usability.NOT_APPLICABLE
    )


def _values(inputs: Inputs, room: str) -> dict[str, float]:
    found: dict[str, float] = {}
    for name, ref in _meters(inputs, room):
        fact = read_fact(inputs, ref)
        value = fact.value
        if (
            fact.usability is Usability.VALID
            and isinstance(value, int | float)
            and not isinstance(value, bool)
            and 0 <= value < float("inf")
        ):
            found[name] = float(value)
    return found


def _blocked(inputs: Inputs) -> str:
    """Why nothing may be measured now; only confirmed values count."""
    sleep = read_fact(inputs, contracts.SLEEP_VALUE)
    if sleep.usability is Usability.VALID and sleep.value in ("sleep", "waking"):
        return "Du schläfst oder wachst gerade auf"
    place = read_fact(inputs, contracts.PRESENCE_LOCATION)
    if place.usability is Usability.VALID and place.value != "home":
        return "Du bist nicht zuhause"
    return ""


def _by_hand(lamp: Lamp, since: datetime) -> bool:
    at = lamp.origin_at
    return lamp.origin == "manual" and at is not None and at > since


def _interrupted(
    inputs: Inputs, run: Calibration, lamps: Mapping[str, Lamp], names: tuple[str, ...]
) -> str:
    if read_presses(inputs):
        return "Raumtaster gedrückt"
    if any(_by_hand(lamps[name], run.started) for name in names):
        return "Eine Lampe wurde von Hand geschaltet"
    return _blocked(inputs)


def _start(
    payload: Document,
    event_id: str,
    inputs: Inputs,
    settings: Settings,
    lamps: Mapping[str, Lamp],
    now: datetime,
) -> Calibration | None:
    room = payload.get("room")
    if room not in ("living", "hall"):
        return None
    hallway = set(settings.hallway_lamps)
    names = [
        name for name in participants(settings) if (name in hallway) == (room == "hall")
    ]
    selected = payload.get("lamps")
    if isinstance(selected, list):
        names = [name for name in names if name in selected]
    reachable = [name for name in names if name in lamps and lamps[name].reachable]
    run = Calibration(
        event_id,
        str(room),
        "running",
        now,
        now,
        tuple((name, lamps[name].switch_only) for name in reachable),
        skipped={name: "nicht erreichbar" for name in names if name not in reachable},
    )
    note = _blocked(inputs)
    if not reachable:
        note = "Keine erreichbare Lampe zum Einmessen"
    elif not _meters(inputs, run.room):
        note = "Prisma liefert für diesen Raum keinen Rohwert (room.dark Version 2)"
    # Nothing was switched yet, so there is nothing to wind down.
    return replace(run, status="aborted", note=note) if note else run


def _command(
    inputs: Inputs,
    settings: Settings,
    run: Calibration | None,
    lamps: Mapping[str, Lamp],
    now: datetime,
) -> Calibration | None:
    for item in sorted(getattr(inputs, "events", ()), key=lambda one: one.order):
        if item.kind != contracts.CALIBRATE:
            continue
        action = item.payload.get("action")
        busy = run is not None and run.status in ("running", "ending")
        if action == "start" and not busy:
            run = _start(item.payload, item.event_id, inputs, settings, lamps, now)
        elif action == "stop" and run is not None and run.status == "running":
            run = _end(run, "Von dir gestoppt", now)
        elif action == "discard" and not busy:
            run = None
    return run


def _plan(run: Calibration) -> tuple[curve.Step, ...]:
    return curve.plan([curve.Unit((name,), only) for name, only in run.lamps])


def _percent(level: int) -> int:
    # Level 1 is the lowest brightness a lamp can be sent; 0 % stands for it.
    return 0 if level == 1 else round(level * 100 / 255)


def _targets(
    run: Calibration, lamps: Mapping[str, Lamp], names: tuple[str, ...]
) -> dict[str, Target]:
    """The current step: its lamp on and white, everything else off."""
    step = _plan(run)[run.step]
    switch_only = dict(run.lamps)
    targets: dict[str, Target] = {}
    for name in names:
        lamp = lamps[name]
        if not lamp.reachable:
            continue
        if name not in step.lamps:
            targets[name] = Target(False, transition_s=FADE_S)
        elif switch_only[name]:
            targets[name] = Target(True)
        else:
            kelvin = min(
                max(KELVIN, lamp.min_kelvin or KELVIN), lamp.max_kelvin or KELVIN
            )
            targets[name] = Target(
                True,
                _percent(step.level),
                kelvin,
                transition_s=FADE_S,
                switch_on_s=FADE_S,
            )
    return targets


def _failing(
    run: Calibration,
    settings: Settings,
    lamps: Mapping[str, Lamp],
    names: tuple[str, ...],
) -> set[str]:
    """Lamps that do not (yet) show the current step."""
    targets = _targets(run, lamps, names)
    failing = {
        name
        for name, target in targets.items()
        if not execution.reached(
            lamps[name],
            Goal(target.on, target.brightness_percent, target.kelvin),
            settings.tolerance_percent,
        )
    }
    # The measured lamp has to be there; an unreachable other one is ignored.
    return failing | {
        name for name in _plan(run)[run.step].lamps if name not in targets
    }


def _next(run: Calibration, now: datetime) -> Calibration:
    plan = _plan(run)
    index = run.step + 1
    while index < len(plan) and plan[index].lamps[0] in run.skipped:
        index += 1
    if index == len(plan):
        return _end(run, "", now)
    return replace(run, step=index, entered=now, ready=None)


def _skip(run: Calibration, lamp: str, why: str, now: datetime) -> Calibration:
    return _next(replace(run, skipped={**run.skipped, lamp: why}), now)


def _advance(
    run: Calibration,
    inputs: Inputs,
    settings: Settings,
    lamps: Mapping[str, Lamp],
    names: tuple[str, ...],
    now: datetime,
) -> tuple[Calibration, datetime | None]:
    step = _plan(run)[run.step]
    failing = _failing(run, settings, lamps, names)
    reach = run.entered + timedelta(seconds=REACH_LIMIT_S)
    if failing:
        if run.ready is not None:  # something changed: wait for the step again
            return replace(run, ready=None, entered=now), now + timedelta(seconds=1)
        if now < reach:
            return run, reach
        if not failing.intersection(step.lamps):
            return _end(run, "Eine Lampe ging nicht aus", now), None
        if not run.readings:
            note = "Die Lampe folgt nicht. Ist das Schalten in Kaleido eingeschaltet?"
            return _end(run, note, now), None
        return _skip(run, step.lamps[0], "folgt nicht", now), None
    ready = run.ready or now
    run = replace(run, ready=ready)
    settled = ready + timedelta(seconds=settings.calibration_settle_s)
    if now < settled:
        return run, settled
    read = _values(inputs, run.room)
    wanted = set(run.dark) if step.lamps else {m for m, _ in _meters(inputs, run.room)}
    limit = settled + timedelta(seconds=VALUE_LIMIT_S)
    missing = not wanted or not wanted <= read.keys()
    if missing and now < limit:
        return run, limit
    if not step.lamps:
        if not read:
            return _end(run, "Prisma liefert keinen Rohwert", now), None
        return _next(replace(run, dark=read), now), None
    lamp = step.lamps[0]
    if missing:
        return _skip(run, lamp, "kein Rohwert", now), None
    level = step.level
    if not dict(run.lamps)[lamp] and lamps[lamp].brightness is not None:
        level = round(lamps[lamp].brightness or 0)
    since = [read_fact(inputs, ref).since for m, ref in METERS[run.room] if m in wanted]
    reading = LampReading(
        lamp,
        level,
        {meter: read[meter] for meter in sorted(wanted)},
        all(at is not None and at < run.entered for at in since),
    )
    return _next(replace(run, readings=(*run.readings, reading)), now), None


def step(
    inputs: Inputs,
    settings: Settings,
    previous: Calibration | None,
    lamps: Mapping[str, Lamp],
    normal: Mapping[str, Target],
    now: datetime,
) -> Result:
    """One evaluation of the run; ``normal`` is what the rules want without it."""
    run = _command(inputs, settings, previous, lamps, now)
    if run is None or run.status not in ("running", "ending"):
        return Result(run, {})
    names = participants(settings)
    deadline: datetime | None = None
    if run.status == "running":
        kept = tuple(item for item in run.lamps if item[0] in names)
        if kept != run.lamps:
            run = _end(run, "Die Lampenauswahl wurde geändert", now)
        elif note := _interrupted(inputs, run, lamps, names):
            run = _end(run, note, now)
        else:
            run, deadline = _advance(run, inputs, settings, lamps, names, now)
    if run.status == "running":
        limit = run.entered + timedelta(seconds=REACH_LIMIT_S)
        return Result(run, _targets(run, lamps, names), deadline or limit)

    # Ending: switch off what only the run wanted on, then hand back to the rules.
    # A lamp somebody switched by hand in the meantime is left as it is.
    off = {
        name: Target(False, transition_s=FADE_S)
        for name in names
        if name not in normal
        and lamps[name].reachable
        and not _by_hand(lamps[name], run.started)
    }
    limit = run.entered + timedelta(seconds=REACH_LIMIT_S)
    if all(lamps[name].on is False for name in off) or now >= limit:
        return Result(replace(run, status="aborted" if run.note else "done"), {})
    return Result(run, off, limit)


def export(run: Calibration) -> Document | None:
    """The curves of all completely measured lamps, in Prisma's format."""
    levels = {
        only: len(curve.SWITCH_LEVELS if only else curve.LEVELS)
        for only in (True, False)
    }
    complete = {
        name
        for name, only in run.lamps
        if name not in run.skipped
        and sum(one.lamp == name for one in run.readings) == levels[only]
    }
    if not complete or not run.dark:
        return None
    sources: dict[str, tuple[float, list[curve.Reading]]] = {}
    for meter, dark in run.dark.items():
        # A lamp with a lowest step of its own reports one brightness twice.
        seen: dict[tuple[str, int], float] = {}
        for one in run.readings:
            if one.lamp in complete and meter in one.values:
                seen.setdefault((one.lamp, one.level), one.values[meter])
        sources[meter] = (
            dark,
            [curve.Reading((lamp,), level, lux) for (lamp, level), lux in seen.items()],
        )
    return curve.export(run.room, sources)


def progress(run: Calibration) -> tuple[int, int]:
    """Current step and number of steps, for people (from 1)."""
    plan = _plan(run)
    left = [
        index
        for index, item in enumerate(plan)
        if not item.lamps or item.lamps[0] not in run.skipped
    ]
    return sum(index <= run.step for index in left), len(left)
