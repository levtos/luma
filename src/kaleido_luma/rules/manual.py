"""Manual exceptions, the protection of unclear origin and room buttons (LH §5.4).

A lamp changed by hand stays out until sleep starts or Benni is really away. Only
an observation newer than the last reset creates an exception again; an old value
"manual" that is still standing does not.

A change nobody can be named for protects the lamp up to the same bounds, counted
from the time it was observed. It is deliberately not stored as an exception: Luma's
own change looks the same while Prisma is still attributing it.

A room button press answers everything that happened to its lamps before (R30):
"on" holds them lit until "off", sleep, the parents, leaving or really away; "off"
holds them out until "on", sleep or really away.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum

from kaleido_sdk import Action, Execution, Feedback, Inputs, Once

from kaleido_luma.observations import Lamp, Press, RoomWish
from kaleido_luma.settings import Settings
from kaleido_luma.state import ManualException, RoomCommand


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
    answered: Mapping[str, datetime],
) -> Manual:
    """Apply confirmed reset times, then take in new manual observations.

    ``answered`` is the last room button press per lamp; it answers older
    observations of that lamp only.
    """
    moments = [moment for moment in (reset_at, *resets) if moment is not None]
    bound = max(moments, default=None)

    def newer(lamp: str, at: datetime) -> bool:
        press = answered.get(lamp)
        return (bound is None or at > bound) and (press is None or at > press)

    kept = {lamp: item for lamp, item in exceptions.items() if newer(lamp, item.at)}
    blocked: dict[str, Protection] = {}
    for lamp in lamps:
        if lamp.origin == "manual" and lamp.origin_at is not None:
            previous = kept.get(lamp.id)
            if newer(lamp.id, lamp.origin_at) and (
                previous is None or lamp.origin_at > previous.at
            ):
                kept[lamp.id] = ManualException(lamp.origin_at, lamp.observation_id)
        elif lamp.unclear_origin and (
            lamp.origin_at is None or newer(lamp.id, lamp.origin_at)
        ):
            blocked[lamp.id] = Protection.ORIGIN
    blocked.update(dict.fromkeys(kept, Protection.MANUAL))
    return Manual(kept, bound, blocked)


@dataclass(frozen=True)
class Rooms:
    commands: Mapping[str, RoomCommand]
    on: frozenset[str] = frozenset()  # lamps a press holds lit
    off: frozenset[str] = frozenset()  # lamps a press holds out
    answered: Mapping[str, datetime] = field(default_factory=dict)
    pressed: frozenset[str] = frozenset()  # lamps pressed just now


def _after(moment: datetime | None, press: datetime) -> bool:
    return moment is not None and moment > press


def button_areas(
    settings: Settings, members: Mapping[str, frozenset[str]], sources: set[str]
) -> dict[str, frozenset[str]]:
    """Prisma supplies members but no group names to the worker. Keep explicit routes."""

    def union(slots: Iterable[str]) -> frozenset[str]:
        return frozenset[str]().union(*(members.get(k, ()) for k in slots))

    routes = {
        control.source: union(control.groups) for control in settings.room_controls
    }
    living = union(g.contract for g in settings.groups if g.living)
    if living:
        for source in sources:
            routes.setdefault(source, living)
    return routes


def buttons(
    previous: Mapping[str, RoomCommand],
    presses: Iterable[Press | RoomWish],
    areas: Mapping[str, frozenset[str]],
    *,
    asleep: bool,
    slept_at: datetime | None,
    away_at: datetime | None,
    parents_at: datetime | None,
    left_at: datetime | None,
    expired: frozenset[str],
    night_ends: frozenset[str] = frozenset(),
) -> Rooms:
    """Take in the presses of each control area and end what has run out.

    ``areas`` are the lamps of each configured button source, ``expired`` the
    lamps whose burn limit has been reached. ``night_ends`` are the "off" presses
    that ended a night path: they answer the lamps but hold nothing out, so the
    next evening is not affected.
    """
    commands = {source: item for source, item in previous.items() if source in areas}
    pressed: set[str] = set()
    for press in presses:
        before = commands.get(press.source)
        if press.source not in areas or (
            before and (press.at < before.at or press.event_id == before.command)
        ):
            continue
        if press.on and asleep:
            continue  # "on" during sleep is the night path (``rules/night``)
        mode: str | None = None if press.event_id in night_ends else "off"
        if press.on:
            # Long "on" is Prisma's work light: here it only lifts an "off".
            held = before is not None and before.mode == "on"
            mode = "on" if held or not press.long else None
        commands[press.source] = RoomCommand(press.at, mode, press.event_id)
        pressed |= areas[press.source]

    for source, item in commands.items():
        ended = _after(slept_at, item.at) or _after(away_at, item.at)
        if item.mode == "on":
            # A quick departure ends it too (R28); neither it nor parents end "off".
            ended = (
                ended
                or asleep
                or _after(parents_at, item.at)
                or _after(left_at, item.at)
                or bool(areas[source] & expired)
            )
        if ended:
            commands[source] = replace(item, mode=None)

    latest: dict[str, RoomCommand] = {}
    for source, item in sorted(commands.items(), key=lambda pair: pair[1].at):
        latest.update(dict.fromkeys(areas[source], item))
    return Rooms(
        commands,
        frozenset(lamp for lamp, item in latest.items() if item.mode == "on"),
        frozenset(lamp for lamp, item in latest.items() if item.mode == "off"),
        {lamp: item.at for lamp, item in latest.items()},
        frozenset(pressed),
    )


def mcp_requests(
    inputs: Inputs,
    now: datetime,
    lamps: Mapping[str, Lamp],
    exceptions: Mapping[str, ManualException],
    feedback: tuple[Feedback, ...],
    busy: bool,
) -> tuple[dict[str, ManualException], dict[str, Once]]:
    kept = dict(exceptions)
    for result in feedback:
        old = kept.get(result.resource)
        if (
            old
            and result.request_id
            and result.request_id.startswith("mcp_")
            and old.observation == result.request_id
            and result.execution not in (Execution.SENT, Execution.UNKNOWN)
        ):
            del kept[result.resource]
    wanted: dict[str, Once] = {}
    if busy:
        return kept, wanted
    for command in getattr(inputs, "events", ()):
        if (
            command.source != "view"
            or command.kind != "mcp_manual_light"
            or not command.event_id.startswith("mcp_")
            or command.valid_until <= now
        ):
            continue
        name, on = command.payload.get("resource"), command.payload.get("on")
        if not isinstance(name, str) or type(on) is not bool:
            continue
        lamp = lamps.get(name)
        if lamp is None or lamp.template == "switch" or not lamp.reachable:
            continue
        kept[name] = ManualException(command.occurred_at, command.event_id)
        wanted[name] = Once(
            id=command.event_id,
            resource=name,
            action=Action(service="light.turn_on" if on else "light.turn_off"),
            valid_until=command.valid_until,
        )
    return kept, wanted
