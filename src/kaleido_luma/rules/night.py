"""Night path: orientation light while asleep, without waking (LH §5.4, R6).

A short "on" at a room button during sleep lights the night path lamps. The first
new motion in the hallway is the way there: they go out shortly after. The next one
is the way back: they light once more and the path is over. "Off" ends it at once,
and so does the end of sleep. Every step has an absolute end; nothing is caught up
after a restart. Only lamps the path itself lit are switched off again.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from enum import StrEnum

from kaleido_luma.observations import Lamp, Motion, Press, RoomWish
from kaleido_luma.rules.manual import Protection
from kaleido_luma.settings import Settings
from kaleido_luma.state import NightPath


class Step(StrEnum):
    OUT = "out"  # lit, waiting for the way there
    LEAVING = "leaving"  # motion seen, going out shortly
    AWAY = "away"  # dark, waiting for the way back
    BACK = "back"  # lit for the way back
    DONE = "done"  # over; lamps still lit are switched off


LIT = (Step.OUT, Step.LEAVING, Step.BACK)


@dataclass(frozen=True)
class Walk:
    path: NightPath | None
    ends: frozenset[str] = frozenset()  # "off" presses that ended the path


def _end(path: NightPath, at: datetime) -> NightPath:
    dark = path.dark_since if path.step == Step.AWAY else at
    return replace(path, step=Step.DONE, until=at, dark_since=dark or at)


def _until(path: NightPath, moment: datetime, settings: Settings) -> NightPath:
    """Let every step that has run out by ``moment`` end."""
    if path.step == Step.DONE:
        return path
    longest = path.started + timedelta(seconds=settings.night_max_s)
    if path.step == Step.LEAVING and moment >= path.until:
        path = replace(path, step=Step.AWAY, dark_since=path.until, until=longest)
    if path.step in (Step.OUT, Step.BACK) and moment >= path.until:
        return _end(path, path.until)
    if moment >= longest:
        return _end(path, longest)
    return path


def walk(
    settings: Settings,
    previous: NightPath | None,
    asleep: bool,
    presses: Iterable[Press | RoomWish],
    motions: Iterable[Motion],
    areas: Mapping[str, frozenset[str]],
    now: datetime,
) -> Walk:
    """Take in presses, motion edges and elapsed time in their order."""
    path = previous
    ends: set[str] = set()
    if path is not None and not asleep and path.step != Step.DONE:
        path = _end(path, now)  # sleep is over
    seen: list[Press | RoomWish | Motion] = [
        press for press in presses if press.source in areas
    ]
    seen += [motion for motion in motions if motion.active]
    for item in sorted(seen, key=lambda one: one.at):
        if path is not None:
            path = _until(path, item.at, settings)
        running = path is not None and path.step != Step.DONE
        if isinstance(item, Press | RoomWish):
            if item.on and not item.long and asleep:
                path = NightPath(
                    item.at,
                    Step.OUT,
                    item.at + timedelta(seconds=settings.night_out_s),
                    frozenset() if path is None else path.lamps,
                )
            elif not item.on and path is not None and running:
                # "Off" also reaches what else burns in the button's area.
                path = replace(
                    _end(path, item.at), lamps=path.lamps | areas[item.source]
                )
                ends.add(item.event_id)
        elif path is not None and running and item.at > (path.edge or path.started):
            if path.step == Step.OUT:
                until = item.at + timedelta(seconds=settings.night_follow_s)
                path = replace(path, step=Step.LEAVING, until=until, edge=item.at)
            elif path.step == Step.AWAY:
                until = item.at + timedelta(seconds=settings.night_back_s)
                path = replace(
                    path, step=Step.BACK, until=until, edge=item.at, dark_since=None
                )
    if path is not None:
        path = _until(path, now, settings)
    return Walk(path, frozenset(ends))


@dataclass(frozen=True)
class NightLight:
    path: NightPath | None = None
    lit: frozenset[str] = frozenset()  # get the night light now
    off: frozenset[str] = frozenset()  # switched off by the path
    deadline: datetime | None = None


def lamps(
    settings: Settings,
    path: NightPath | None,
    state: Mapping[str, Lamp],
    blocked: Mapping[str, Protection],
    now: datetime,
) -> NightLight:
    """Which lamps the path lights or switches off right now."""
    if path is None:
        return NightLight()
    owned = set(path.lamps)
    # A lamp changed by hand during the path is Benni's from then on.
    owned -= {lamp for lamp in owned if blocked.get(lamp) is Protection.MANUAL}
    lit: set[str] = set()
    off: set[str] = set()
    deadlines: list[datetime] = []
    if path.step in LIT:
        for name in settings.night_lamps:
            lamp = state.get(name)
            if (
                lamp is None
                or name in settings.hallway_lamps  # they follow motion only
                or lamp.on is None
                or not lamp.reachable
                or name in blocked
            ):
                continue
            if name in owned or lamp.on is False:
                lit.add(name)
        owned |= lit
        deadlines.append(path.until)
    else:
        # A lamp seen off right after the request may still be about to come on.
        settled = (path.dark_since or now) + timedelta(seconds=settings.retry_after_s)
        for name in sorted(owned):
            lamp = state.get(name)
            if lamp is None or (lamp.on is False and now >= settled):
                owned.discard(name)
            elif lamp.on is not None and lamp.reachable and name not in blocked:
                off.add(name)
        if owned and now < settled:
            deadlines.append(settled)
        if path.step == Step.AWAY:
            deadlines.append(path.until)
    path = replace(path, lamps=frozenset(owned))
    if path.step == Step.DONE and not owned:
        return NightLight(None, deadline=None)
    return NightLight(
        path, frozenset(lit), frozenset(off), min(deadlines, default=None)
    )
