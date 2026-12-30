"""LH §5.6, D7, R16/17/32. Weekday slots point at complete recordings only."""

from bisect import bisect_right
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from typing import Any

from kaleido_sdk import Document, Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import Usability, read_fact
from kaleido_luma.observations import Lamp, aware
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.settings import Settings
from kaleido_luma.state import SimulationRun, State

PAGE = 12
MORNING = {"early_morning", "morning", "late_morning", "forenoon", "midday"}


@dataclass(frozen=True)
class Frame:
    active: bool | None = None
    dark_since: datetime | None = None
    day: str = ""
    early: datetime | None = None


@dataclass(frozen=True)
class Playback:
    run: SimulationRun | None = None
    lit: frozenset[str] = frozenset()
    scope: frozenset[str] = frozenset()
    deadline: datetime | None = None
    values: Mapping[str, Any] = field(default_factory=dict)
    seeking: bool = False


def read_frame(inputs: Inputs, settings: Settings) -> Frame:
    fact = read_fact(inputs, contracts.SIMULATION_ACTIVE)
    seen = resolve("presence_sim", "simulation_frame", fact, settings)
    active = (
        None
        if seen.behaviour is Behaviour.KEEP
        else (seen.behaviour is Behaviour.USE and seen.value is True)
    )
    dark = read_fact(inputs, contracts.SIMULATION_DARK_EVENING)
    since = read_fact(inputs, contracts.SIMULATION_DARK_SINCE)
    when = aware(since.value)
    if (
        dark.value is not True
        or when is None
        or since.usability is not Usability.VALID
        or dark.usability is not Usability.VALID
    ):
        return Frame(active)
    day = read_fact(inputs, contracts.SIMULATION_DAY)
    try:
        start = (
            date.fromisoformat(str(day.value))
            if day.usability is Usability.VALID
            else when.date()
        )
    except ValueError:
        start = when.date()
    early = read_fact(inputs, contracts.EARLY_NIGHT)
    return Frame(
        active,
        when,
        start.isoformat(),
        aware(early.value) if early.usability is Usability.VALID else None,
    )


def slot(day: str) -> str:
    return str(date.fromisoformat(day).weekday())


def nearest(week: Mapping[str, Any], day: str) -> str | None:
    if not day:
        return None
    weekday = int(slot(day))
    for distance in (0, -1, 1, -2, 2, -3, 3):
        choice = week.get(str((weekday + distance) % 7))
        if isinstance(choice, str) and choice != day:
            return choice
    return None


def keys(inputs: Inputs, settings: Settings, state: State) -> tuple[str, ...]:
    """Only the current page and directory are needed, even after restart."""
    week: Mapping[str, Any] = state.week
    ask: set[str] = set()
    take = week.get("take")
    if take:
        ask.update((take["day"], f"{take['day']}:{take['page']}"))
    frame = read_frame(inputs, settings)
    if frame.active is not False:
        day = (
            state.simulation.evening
            if state.simulation and (not frame.day or state.simulation.day == frame.day)
            else nearest(week, frame.day)
        )
        if day:
            page = week.get("cursor", 0)
            ask.update((day, f"{day}:{page}"))
    return tuple(sorted(ask))


def invalidate(state: State, frame: Frame) -> Document:
    week: dict[str, Any] = dict(state.week)
    if frame.day:
        week["reason" + slot(frame.day)] = "Test oder Einmessung lief."
        week["skip"] = frame.day
    if "take" in week:
        week["take"] = {**week["take"], "invalid": True}
    return week


def record(
    inputs: Inputs,
    state: State,
    frame: Frame,
    lamps: Mapping[str, Lamp],
    home: bool,
    sleeping: bool,
    invalid: bool,
    now: datetime,
    problem: str = "",
) -> tuple[Document, dict[str, Document]]:
    week: dict[str, Any] = dict(state.week)
    writes: dict[str, Document] = {}
    rows: Mapping[str, Any] = getattr(inputs, "data", {}).get("evenings", {})
    for item in getattr(inputs, "events", ()):
        if item.kind != "evening":
            continue
        key = str(item.payload.get("weekday"))
        if key not in tuple(map(str, range(7))):
            continue
        if item.payload.get("action") == "clear":
            week.pop("reason" + key, None)
            if key in week:
                writes[week.pop(key)] = {}
            week.pop("replace" + key, None)
            if week.get("take") and slot(week["take"]["day"]) == key:
                week["skip"] = week["take"]["day"]
        elif item.payload.get("action") == "replace":
            week["replace" + key] = True

    take = dict(week.get("take", {}))
    if take:
        day = take["day"]
        if (
            take.get("invalid")
            or take.get("activation") != getattr(inputs, "activation", None)
            or (not frame.day and frame.active is not False)
            or week.get("skip") == day
            or (day == frame.day and invalid)
        ):
            if week.get("skip") != day:
                week["reason" + slot(day)] = (
                    problem or "Aufzeichnung wurde unterbrochen."
                )
            writes[day] = {}
            week.pop("take")
            week["skip"] = day
            take = {}
        elif not home or sleeping or day != frame.day:
            # Close only a real, complete recording. A loss of the frame is not sleep.
            key = slot(day)
            if take.get("colour") and (frame.day or frame.active is False):
                end = int(
                    (now - datetime.fromisoformat(take["dark"])).total_seconds() * 1000
                )
                if day != frame.day:
                    end = take["last"]
                if key in week:
                    writes[week[key]] = {}
                week[key] = day
                week.pop("reason" + key, None)
                week.pop("replace" + key, None)
                writes[day] = {**rows.get(day, {}), "end": end}
            else:
                week["reason" + key] = "Kein vollständiger Abend mit Farblicht."
                writes[day] = {}
            week.pop("take")
            week["skip"] = day
            take = {}
    if not home or not frame.day or not frame.dark_since or sleeping:
        return week, writes
    key = slot(frame.day)
    if invalid:
        if week.get("skip") != frame.day:
            week["reason" + key] = problem or "Aufzeichnung wurde unterbrochen."
        week["skip"] = frame.day
        return week, writes
    if week.get("skip") == frame.day or (key in week and not week.get("replace" + key)):
        return week, writes
    if not take:
        take = {
            "day": frame.day,
            "page": 0,
            "dark": frame.dark_since.isoformat(),
            "activation": getattr(inputs, "activation", None),
        }
    at = int((now - datetime.fromisoformat(take["dark"])).total_seconds() * 1000)
    if at < 0:
        return week, writes
    current: dict[str, Any] = {}
    for name, lamp in sorted(lamps.items()):
        if not lamp.on:
            continue
        current[name] = list(lamp.xy) if lamp.xy else lamp.kelvin or True
        if lamp.xy:
            take["colour"] = True
    page = take["page"]
    row = f"{frame.day}:{page}"
    frames = list(rows.get(row, {}).get("frames", []))
    if not frames or frames[-1][1] != current:
        if len(frames) >= PAGE:
            page += 1
            take["page"] = page
            frames = []
            row = f"{frame.day}:{page}"
        if not frames:
            ticks = rows.get(frame.day, {}).get("ticks", [])
            writes[frame.day] = {"ticks": [*ticks, at]}
        frames.append([at, current])
        writes[row] = {"frames": frames}
        take["last"] = at
    week["take"] = take
    return week, writes


def local_end(dark: datetime, clock: str) -> datetime:
    local = dark.astimezone()
    # Resolve each calendar date in the worker's local zone, including DST.
    wall = datetime.combine(local.date(), time.fromisoformat(clock))
    for day in (0, 1):
        for fold in (0, 1):
            candidate = (wall + timedelta(days=day)).replace(fold=fold).astimezone(UTC)
            if candidate > dark:
                return candidate
    raise ValueError("Invalid local end")


def play(
    inputs: Inputs,
    week: dict[str, Any],
    frame: Frame,
    running: SimulationRun | None,
    living: frozenset[str],
    scope: frozenset[str],
    phase: str | None,
    phase_start: datetime | None,
    now: datetime,
    spread: int,
    clock: str = "01:00",
) -> Playback:
    if frame.active is False or phase in MORNING:
        return Playback()
    run = running
    if frame.active and frame.dark_since and (run is None or run.day != frame.day):
        chosen = nearest(week, frame.day)
        run = SimulationRun(frame.day, frame.dark_since, chosen)
        week.pop("cursor", None)
    if not run:
        return Playback()
    if now < run.dark or (
        frame.active is None and now - run.dark >= timedelta(hours=14)
    ):
        return Playback(run, scope=scope)
    if not run.evening:
        # Stable pseudo-random offset. Never draw again on restart.
        n = date.fromisoformat(run.day).toordinal()
        delta = ((n * 1103515245 + 12345) % 2147483648) % (2 * spread + 1) - spread
        end = local_end(run.dark, clock) + timedelta(minutes=delta)
        if now >= end:
            return Playback(run, scope=living)
        return Playback(run, living, living, end)
    rows: Mapping[str, Any] = getattr(inputs, "data", {}).get("evenings", {})
    directory = rows.get(run.evening)
    at = int((now - run.dark).total_seconds() * 1000)
    if (
        directory is None
        and run.evening in week.values()
        and week.get("looking") != run.evening
    ):
        week["looking"] = run.evening
        return Playback(
            run, scope=scope, deadline=now + timedelta(milliseconds=100), seeking=True
        )
    if not directory or "end" not in directory or at >= directory["end"]:
        return Playback(run, scope=scope)
    ticks = directory["ticks"]
    page = bisect_right(ticks, at) - 1
    if page < 0:
        return Playback(
            run, scope=scope, deadline=run.dark + timedelta(milliseconds=ticks[0])
        )
    prior = week.get("cursor", 0)
    week["cursor"] = page
    row = rows.get(f"{run.evening}:{page}")
    if not row and prior == page:
        return Playback(run, scope=scope)
    if not row:
        return Playback(
            run, scope=scope, deadline=now + timedelta(milliseconds=100), seeking=True
        )
    values: dict[str, Any] = {}
    until = ticks[page + 1] if page + 1 < len(ticks) else directory["end"]
    for start, lights in row["frames"]:
        if start > at:
            until = start
            break
        values = lights
    return Playback(
        run, frozenset(values), scope, run.dark + timedelta(milliseconds=until), values
    )
