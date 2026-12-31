"""Durable domain state (design §4).

Every top-level key is one row in ``plugin_state`` and changes only on a domain
change (D7). Keys that hold nothing are left out, so an unused feature writes
nothing. New keys are additive: an older document without them stays valid.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Final, cast

from kaleido_sdk import Document

from kaleido_luma.observations import Phase, aware

STATE_REVISION: Final = 1


@dataclass(frozen=True)
class Departure:
    """The last confirmed "left the flat" (LH §15.2 R40)."""

    at: datetime
    returned: bool = False
    # A place other than home was confirmed since: "home" then is a return.
    elsewhere: bool = False


@dataclass(frozen=True)
class SleepEpisode:
    """The last sleep episode Luma acted on; a hard off happens once per episode."""

    episode: str
    active: bool
    pending: frozenset[str] = frozenset()  # lamps still to be switched off


@dataclass(frozen=True)
class ManualException:
    """A lamp changed by hand, with the observation that proves it (R41)."""

    at: datetime
    observation: str | None = None


@dataclass(frozen=True)
class RoomCommand:
    """The last room button command of one control area (LH §5.4, R30).

    ``at`` stays after the command has ended: manual observations before it are
    answered and create no exception again.
    """

    at: datetime
    mode: str | None = None  # "on", "off" or ended
    event: str = ""


@dataclass(frozen=True)
class Hallway:
    """The hallway light (LH §5.7): the motion and what was seen of its lamps."""

    at: datetime | None = None  # start of the running motion, or end of the last one
    moving: bool = False
    wanted: bool = False  # a motion edge asked for light
    since: Mapping[str, datetime] = field(default_factory=dict)  # seen switched on
    off: frozenset[str] = frozenset()  # switched off; the next motion edge frees them


@dataclass(frozen=True)
class MediaHold:
    """The theater decision in force, kept while device or playback is unknown."""

    source: str
    pause_light: bool = False
    lost: datetime | None = None  # first evaluation that could not tell
    picture: str | None = None  # instead of theater: screen or a folder
    ended: datetime | None = None
    groups: frozenset[str] | None = (
        None  # title-specific selection before playback ended
    )


@dataclass(frozen=True)
class Evening:
    """The light of one evening at home, counted from darkness (R17)."""

    dark: datetime
    lamps: tuple[str, ...] = ()
    changes: tuple[tuple[int, int, bool], ...] = ()  # minute, lamp index, on
    theater: tuple[tuple[int, int | None], ...] = ()  # from, to minute


@dataclass(frozen=True)
class SimulationRun:
    """The evening being played back; restart and late start keep it."""

    day: str
    dark: datetime
    evening: str | None  # None: nothing recorded yet


@dataclass(frozen=True)
class TrialRun:
    """A colour test or a simulation from the view; never kept past an hour."""

    kind: str  # "colour" or "simulation"
    since: datetime
    until: datetime
    seen: datetime  # the last evaluation; a long gap means a restart
    lamps: tuple[str, ...] = ()
    colour: str = ""
    values: Mapping[str, str | bool] = field(default_factory=dict)
    state: Document | None = None  # the copy a simulation works on


@dataclass(frozen=True)
class MediaOverride:
    """The choice made in the view, for the running playback only (LH §5.1)."""

    source: str
    choice: str  # "theater" or "immersive"
    title: str | None = None
    session: str | None = None


@dataclass(frozen=True)
class NightPath:
    """A running night path (LH §5.4, R6). Every step ends at an absolute time."""

    started: datetime  # the "on" press
    step: str  # "out", "leaving", "away", "back" or "done"
    until: datetime  # end of the step, at the latest the maximum duration
    lamps: frozenset[str] = frozenset()  # lit by the path and not yet seen off
    edge: datetime | None = None  # last motion edge taken in
    dark_since: datetime | None = None  # since when the path wants them off


@dataclass(frozen=True)
class WakeLight:
    """The waking light (LH §5.5, R7)."""

    start: datetime | None  # start of waking; None once waking is over
    lamps: frozenset[str] = frozenset()  # lit by it and not yet handed back


@dataclass(frozen=True)
class LampReading:
    """Raw room brightness with one lamp burning, per meter (LH §7.1)."""

    lamp: str
    level: int  # the brightness the lamp actually reported
    values: Mapping[str, float]
    unchanged: bool = False  # the meter did not change since the step began


@dataclass(frozen=True)
class Calibration:
    """A guided measurement run; a finished one stays until it is discarded."""

    run: str  # event ID of the start
    room: str  # "living" or "hall"
    status: str  # "running", "ending", "done" or "aborted"
    started: datetime
    entered: datetime  # start of the current step, or of the ending
    lamps: tuple[tuple[str, bool], ...] = ()  # measured lamps and "switch only"
    step: int = 0
    ready: datetime | None = None  # since when the lamps show the step
    dark: Mapping[str, float] = field(default_factory=dict)
    readings: tuple[LampReading, ...] = ()
    skipped: Mapping[str, str] = field(default_factory=dict)  # lamp -> why
    note: str = ""  # why it was aborted


@dataclass(frozen=True)
class Goal:
    """What Luma wants a lamp to be; compared with the actual state (R36)."""

    on: bool
    brightness_percent: int | None = None
    kelvin: int | None = None
    xy: tuple[float, float] | None = None  # a picture colour instead of kelvin


@dataclass(frozen=True)
class LiveMemory:
    """Derived measurements from one playback episode."""

    votes: dict[str, tuple[float, int, int]]
    chosen: dict[int, int]
    frame: dict[str, tuple[int, int, int]]
    sequence: int | None
    captured: datetime | None
    pending: int | None
    smoothed: float
    brightness: int
    cut: bool = False


@dataclass(frozen=True)
class SourceMemory:
    """The last usable colours of a source, and since when it shows black."""

    fields: Mapping[int, tuple[int, int, int] | None]
    black_since: datetime | None = None
    captured: datetime | None = None
    interval: float | None = None
    failed: datetime | None = None
    playback: tuple[str | None, ...] = ()
    live: LiveMemory | None = None


@dataclass(frozen=True)
class DarkMemory:
    dark: bool
    activation: str | None = None
    since: datetime | None = None
    home_since: datetime | None = None


@dataclass(frozen=True)
class Attempt:
    """The last goal of a lamp and how far sending it got."""

    goal: Goal
    sent: int = 0  # send time in milliseconds, base of the request ID
    tries: int = 0
    until: datetime | None = None  # end of transition and wait, then decide again
    done: bool = False  # the actual state reached the goal


@dataclass(frozen=True)
class State:
    revision: int = STATE_REVISION
    # Last valid day phase, used only when light has to come on (LH §5.0).
    last_phase: Phase | None = None
    # Lamps of each light group as last read, to protect them if a group fails.
    members: Mapping[str, frozenset[str]] = field(default_factory=dict)
    departure: Departure | None = None
    sleep: SleepEpisode | None = None
    # Confirmed automatic switch-on of the living area (15 minute minimum, R42).
    burn: datetime | None = None
    darkness: DarkMemory | None = None
    exceptions: Mapping[str, ManualException] = field(default_factory=dict)
    # Observations up to this moment no longer create an exception (R41).
    reset_at: datetime | None = None
    execution: Mapping[str, Attempt] = field(default_factory=dict)
    # Confirmed switch-on per bathroom lamp; the limit runs from here (R43).
    bathroom: Mapping[str, datetime] = field(default_factory=dict)
    media: MediaHold | None = None
    media_daylight_off: bool = False
    # Last command per control area of the room buttons.
    rooms: Mapping[str, RoomCommand] = field(default_factory=dict)
    # Modes that are on, with the time they were first seen on.
    modes: Mapping[str, datetime] = field(default_factory=dict)
    hallway: Hallway | None = None
    night: NightPath | None = None
    waking: WakeLight | None = None
    calibration: Calibration | None = None
    sources: Mapping[str, SourceMemory] = field(default_factory=dict)
    override: MediaOverride | None = None
    week: Document = field(default_factory=dict)  # LH R32: slots and cursors only
    # Legacy on/off-only recordings from beta.6, never eligible under D7.
    evenings: Mapping[str, Evening] = field(default_factory=dict)
    simulation: SimulationRun | None = None
    trial: TrialRun | None = None

    def to_document(self) -> Document:
        document: Document = {"revision": self.revision}
        if self.last_phase is not None:
            phase: Document = {
                "main": self.last_phase.main,
                "detail": self.last_phase.detail,
            }
            if self.last_phase.start is not None:
                phase["start"] = self.last_phase.start.isoformat()
            document["last_phase"] = phase
        if self.members:
            document["members"] = {
                slot: [*sorted(lamps)] for slot, lamps in self.members.items()
            }
        if self.departure is not None:
            document["departure"] = {
                "at": self.departure.at.isoformat(),
                "returned": self.departure.returned,
                "elsewhere": self.departure.elsewhere,
            }
        if self.sleep is not None:
            document["sleep"] = {
                "episode": self.sleep.episode,
                "active": self.sleep.active,
                "pending": [*sorted(self.sleep.pending)],
            }
        if self.burn is not None:
            document["burn"] = {"living": self.burn.isoformat()}
        if self.darkness is not None:
            darkness = self.darkness
            document["darkness"] = {
                "dark": darkness.dark,
                "activation": darkness.activation,
                "since": darkness.since.isoformat() if darkness.since else None,
                "home_since": darkness.home_since.isoformat()
                if darkness.home_since
                else None,
            }
        if self.exceptions:
            document["exceptions"] = {
                lamp: {"at": item.at.isoformat(), "observation": item.observation}
                for lamp, item in sorted(self.exceptions.items())
            }
        if self.reset_at is not None:
            document["reset_bounds"] = {"at": self.reset_at.isoformat()}
        if self.execution:
            document["execution"] = {
                lamp: {
                    "goal": [
                        item.goal.on,
                        item.goal.brightness_percent,
                        item.goal.kelvin,
                    ],
                    # Separate from "goal" so that older versions still read it.
                    **({} if item.goal.xy is None else {"xy": [*item.goal.xy]}),
                    "sent": item.sent,
                    "tries": item.tries,
                    "until": None if item.until is None else item.until.isoformat(),
                    "done": item.done,
                }
                for lamp, item in sorted(self.execution.items())
            }
        areas: Document = {}
        if self.bathroom:
            areas["bathroom"] = {
                lamp: since.isoformat() for lamp, since in sorted(self.bathroom.items())
            }
        if self.hallway is not None:
            at = self.hallway.at
            areas["hallway"] = {
                "at": None if at is None else at.isoformat(),
                "moving": self.hallway.moving,
                "wanted": self.hallway.wanted,
                "since": {
                    lamp: since.isoformat()
                    for lamp, since in sorted(self.hallway.since.items())
                },
                "off": [*sorted(self.hallway.off)],
            }
        if areas:
            document["areas"] = areas
        if self.media is not None:
            lost = self.media.lost
            document["media"] = {
                "source": self.media.source,
                "pause_light": self.media.pause_light,
                **({"picture": self.media.picture} if self.media.picture else {}),
                **({"ended": self.media.ended.isoformat()} if self.media.ended else {}),
                **(
                    {"groups": [*sorted(self.media.groups)]}
                    if self.media.groups is not None
                    else {}
                ),
                "lost": None if lost is None else lost.isoformat(),
            }
        if self.media_daylight_off:
            document["media_daylight_off"] = True
        if self.rooms:
            document["room_overrides"] = {
                source: {
                    "at": item.at.isoformat(),
                    "mode": item.mode,
                    "event": item.event,
                }
                for source, item in sorted(self.rooms.items())
            }
        if self.night is not None:
            edge, dark = self.night.edge, self.night.dark_since
            document["night"] = {
                "started": self.night.started.isoformat(),
                "step": self.night.step,
                "until": self.night.until.isoformat(),
                "lamps": [*sorted(self.night.lamps)],
                "edge": None if edge is None else edge.isoformat(),
                "dark_since": None if dark is None else dark.isoformat(),
            }
        if self.waking is not None:
            start = self.waking.start
            document["waking"] = {
                "start": None if start is None else start.isoformat(),
                "lamps": [*sorted(self.waking.lamps)],
            }
        if self.week:
            document["week"] = self.week
        for day, evening in self.evenings.items():
            document[f"evening_{day}"] = {
                "dark": evening.dark.isoformat(),
                "lamps": list(evening.lamps),
                "changes": [
                    [minute, lamp, int(on)] for minute, lamp, on in evening.changes
                ],
                "theater": [list(span) for span in evening.theater],
            }
        if self.simulation is not None:
            document["simulation"] = {
                "day": self.simulation.day,
                "dark": self.simulation.dark.isoformat(),
                "evening": self.simulation.evening,
            }
        if self.trial is not None:
            document["trial"] = {
                "kind": self.trial.kind,
                "since": self.trial.since.isoformat(),
                "until": self.trial.until.isoformat(),
                "seen": self.trial.seen.isoformat(),
                "lamps": list(self.trial.lamps),
                "colour": self.trial.colour,
                "values": dict(self.trial.values),
                "state": self.trial.state,
            }
        if self.override is not None:
            document["override"] = {
                "source": self.override.source,
                "choice": self.override.choice,
                **{
                    k: v
                    for k, v in (
                        ("title", self.override.title),
                        ("session", self.override.session),
                    )
                    if v is not None
                },
            }
        if self.sources:
            document["sources"] = {
                name: {
                    "fields": {
                        str(number): None if colour is None else [*colour]
                        for number, colour in sorted(item.fields.items())
                    },
                    **(
                        {"captured": item.captured.isoformat()} if item.captured else {}
                    ),
                    **({"interval": item.interval} if item.interval else {}),
                    **({"failed": item.failed.isoformat()} if item.failed else {}),
                    **({"playback": list(item.playback)} if item.playback else {}),
                    **({"live": _live_document(item.live)} if item.live else {}),
                    "black_since": None
                    if item.black_since is None
                    else item.black_since.isoformat(),
                }
                for name, item in sorted(self.sources.items())
            }
        if self.calibration is not None:
            document["calibration"] = _calibration_document(self.calibration)
        if self.modes:
            document["modes"] = {
                name: since.isoformat() for name, since in sorted(self.modes.items())
            }
        return document


def _calibration_document(item: Calibration) -> Document:
    ready = item.ready
    return {
        "run": item.run,
        "room": item.room,
        "status": item.status,
        "started": item.started.isoformat(),
        "entered": item.entered.isoformat(),
        "lamps": [[name, switch_only] for name, switch_only in item.lamps],
        "step": item.step,
        "ready": None if ready is None else ready.isoformat(),
        "dark": dict(item.dark),
        "readings": [
            [one.lamp, one.level, dict(one.values), one.unchanged]
            for one in item.readings
        ],
        "skipped": dict(item.skipped),
        "note": item.note,
    }


class _Reader:
    """Strict reading of stored keys; a broken document is never half used."""

    def __init__(self, document: Document) -> None:
        self.document = document

    def section(self, key: str) -> dict[str, object] | None:
        value = self.document.get(key)
        if value is None:
            return None
        if not isinstance(value, dict):
            raise ValueError(f"State has an invalid {key}")
        return dict(value)


def _instant(value: object, key: str) -> datetime:
    parsed = aware(value)
    if parsed is None:
        raise ValueError(f"State has an invalid time in {key}")
    return parsed


def _names(value: object, key: str) -> frozenset[str]:
    if not isinstance(value, list):
        raise ValueError(f"State has an invalid {key}")
    return frozenset(str(name) for name in value)


def _phase(reader: _Reader) -> Phase | None:
    value = reader.section("last_phase")
    if value is None:
        return None
    main, detail = value.get("main"), value.get("detail")
    if not isinstance(main, str) or not isinstance(detail, str):
        raise ValueError("State has an invalid last phase")
    return Phase(detail, main, aware(value.get("start")))


def _departure(reader: _Reader) -> Departure | None:
    value = reader.section("departure")
    if value is None:
        return None
    return Departure(
        _instant(value.get("at"), "departure"),
        value.get("returned") is True,
        value.get("elsewhere") is True,
    )


def _sleep(reader: _Reader) -> SleepEpisode | None:
    value = reader.section("sleep")
    if value is None:
        return None
    return SleepEpisode(
        str(value.get("episode")),
        value.get("active") is True,
        _names(value.get("pending", []), "sleep"),
    )


def _exceptions(reader: _Reader) -> dict[str, ManualException]:
    result: dict[str, ManualException] = {}
    for lamp, raw in (reader.section("exceptions") or {}).items():
        if not isinstance(raw, dict):
            raise ValueError("State has invalid exceptions")
        observation = raw.get("observation")
        result[lamp] = ManualException(
            _instant(raw.get("at"), "exceptions"),
            observation if isinstance(observation, str) else None,
        )
    return result


def _count(value: object) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("State has invalid execution")
    return value


def _optional(value: object) -> int | None:
    return None if value is None else _count(value)


def _execution(reader: _Reader) -> dict[str, Attempt]:
    result: dict[str, Attempt] = {}
    for lamp, raw in (reader.section("execution") or {}).items():
        goal = raw.get("goal") if isinstance(raw, dict) else None
        if not isinstance(raw, dict) or not isinstance(goal, list) or len(goal) != 3:
            raise ValueError("State has invalid execution")
        until = raw.get("until")
        xy = raw.get("xy")
        if xy is not None and not (
            isinstance(xy, list)
            and len(xy) == 2
            and all(isinstance(one, int | float) for one in xy)
        ):
            raise ValueError("State has invalid execution")
        result[lamp] = Attempt(
            Goal(
                goal[0] is True,
                _optional(goal[1]),
                _optional(goal[2]),
                None if xy is None else (float(xy[0]), float(xy[1])),
            ),
            _count(raw.get("sent")),
            _count(raw.get("tries")),
            None if until is None else _instant(until, "execution"),
            raw.get("done") is True,
        )
    return result


def _bathroom(reader: _Reader) -> dict[str, datetime]:
    value = (reader.section("areas") or {}).get("bathroom", {})
    if not isinstance(value, dict):
        raise ValueError("State has invalid areas")
    return {str(lamp): _instant(since, "areas") for lamp, since in value.items()}


def _hallway(reader: _Reader) -> Hallway | None:
    value = (reader.section("areas") or {}).get("hallway")
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("State has invalid areas")
    since = value.get("since", {})
    if not isinstance(since, dict):
        raise ValueError("State has invalid areas")
    at = value.get("at")
    return Hallway(
        None if at is None else _instant(at, "areas"),
        value.get("moving") is True,
        value.get("wanted") is True,
        {str(lamp): _instant(seen, "areas") for lamp, seen in since.items()},
        _names(value.get("off", []), "areas"),
    )


def _media(reader: _Reader) -> MediaHold | None:
    value = reader.section("media")
    if value is None:
        return None
    source, lost = value.get("source"), value.get("lost")
    if not isinstance(source, str):
        raise ValueError("State has an invalid media entry")
    picture = value.get("picture")
    return MediaHold(
        source,
        value.get("pause_light") is True,
        None if lost is None else _instant(lost, "media"),
        picture if isinstance(picture, str) else None,
        _maybe(value.get("ended"), "media"),
        _names(value["groups"], "media") if "groups" in value else None,
    )


def _evenings(reader: _Reader) -> dict[str, Evening]:
    result = {}
    for key in sorted(reader.document):
        if not key.startswith("evening_"):
            continue
        value = reader.section(key)
        assert value is not None
        lamps, changes = value.get("lamps"), value.get("changes")
        spans = value.get("theater")
        if not (
            isinstance(lamps, list)
            and isinstance(changes, list)
            and isinstance(spans, list)
        ):
            raise ValueError("State has an invalid evening")
        try:
            noted = tuple(
                (int(minute), int(lamp), bool(on)) for minute, lamp, on in changes
            )
            watched = tuple(
                (int(start), None if end is None else int(end)) for start, end in spans
            )
        except TypeError as error:
            raise ValueError("State has an invalid evening") from error
        if any(not 0 <= lamp < len(lamps) for _, lamp, _ in noted):
            raise ValueError("State has an invalid evening")
        result[key.removeprefix("evening_")] = Evening(
            _instant(value.get("dark"), "evening"),
            tuple(str(name) for name in lamps),
            noted,
            watched,
        )
    return result


def _simulation(reader: _Reader) -> SimulationRun | None:
    value = reader.section("simulation")
    if value is None:
        return None
    day, evening = value.get("day"), value.get("evening")
    if not isinstance(day, str):
        raise ValueError("State has an invalid simulation")
    return SimulationRun(
        day,
        _instant(value.get("dark"), "simulation"),
        evening if isinstance(evening, str) else None,
    )


def _trial(reader: _Reader) -> TrialRun | None:
    value = reader.section("trial")
    if value is None:
        return None
    kind, lamps = value.get("kind"), value.get("lamps")
    values, copy = value.get("values"), value.get("state")
    if (
        kind not in ("colour", "simulation")
        or not isinstance(lamps, list)
        or not isinstance(values, dict)
        or not (copy is None or isinstance(copy, dict))
    ):
        raise ValueError("State has an invalid test")
    return TrialRun(
        str(kind),
        _instant(value.get("since"), "trial"),
        _instant(value.get("until"), "trial"),
        _instant(value.get("seen"), "trial"),
        tuple(str(name) for name in lamps),
        str(value.get("colour", "")),
        values,
        copy,
    )


def _override(reader: _Reader) -> MediaOverride | None:
    value = reader.section("override")
    if value is None:
        return None
    source, choice = value.get("source"), value.get("choice")
    if not isinstance(source, str) or choice not in ("theater", "immersive"):
        raise ValueError("State has an invalid override")
    title, session = value.get("title"), value.get("session")
    return MediaOverride(
        source,
        str(choice),
        title if isinstance(title, str) else None,
        session if isinstance(session, str) else None,
    )


def _rooms(reader: _Reader) -> dict[str, RoomCommand]:
    result: dict[str, RoomCommand] = {}
    for source, raw in (reader.section("room_overrides") or {}).items():
        mode = raw.get("mode") if isinstance(raw, dict) else ""
        if not isinstance(raw, dict) or mode not in ("on", "off", None):
            raise ValueError("State has invalid room overrides")
        result[source] = RoomCommand(
            _instant(raw.get("at"), "room_overrides"),
            None if mode is None else str(mode),
            str(raw.get("event", "")),
        )
    return result


def _maybe(value: object, key: str) -> datetime | None:
    return None if value is None else _instant(value, key)


def _night(reader: _Reader) -> NightPath | None:
    value = reader.section("night")
    if value is None:
        return None
    step = value.get("step")
    if step not in ("out", "leaving", "away", "back", "done"):
        raise ValueError("State has an invalid night path")
    return NightPath(
        _instant(value.get("started"), "night"),
        str(step),
        _instant(value.get("until"), "night"),
        _names(value.get("lamps", []), "night"),
        _maybe(value.get("edge"), "night"),
        _maybe(value.get("dark_since"), "night"),
    )


def _waking(reader: _Reader) -> WakeLight | None:
    value = reader.section("waking")
    if value is None:
        return None
    return WakeLight(
        _maybe(value.get("start"), "waking"),
        _names(value.get("lamps", []), "waking"),
    )


def _lux_values(value: object) -> dict[str, float]:
    if not isinstance(value, dict) or not all(
        type(lux) in (int, float) for lux in value.values()
    ):
        raise ValueError("State has invalid calibration")
    return {str(meter): float(lux) for meter, lux in value.items()}


def _calibration(reader: _Reader) -> Calibration | None:
    value = reader.section("calibration")
    if value is None:
        return None
    lamps, readings = value.get("lamps"), value.get("readings")
    skipped, step = value.get("skipped"), value.get("step")
    if (
        not isinstance(lamps, list)
        or not isinstance(readings, list)
        or not isinstance(skipped, dict)
        or type(step) is not int
        or not all(isinstance(one, list) and len(one) == 2 for one in lamps)
        or not all(isinstance(one, list) and len(one) == 4 for one in readings)
    ):
        raise ValueError("State has invalid calibration")
    return Calibration(
        str(value.get("run")),
        str(value.get("room")),
        str(value.get("status")),
        _instant(value.get("started"), "calibration"),
        _instant(value.get("entered"), "calibration"),
        tuple((str(name), switch_only is True) for name, switch_only in lamps),
        step,
        _maybe(value.get("ready"), "calibration"),
        _lux_values(value.get("dark")),
        tuple(
            LampReading(
                str(lamp), _count(level), _lux_values(values), unchanged is True
            )
            for lamp, level, values, unchanged in readings
        ),
        {str(lamp): str(why) for lamp, why in skipped.items()},
        str(value.get("note", "")),
    )


def _colour(value: object) -> tuple[int, int, int] | None:
    if value is None:
        return None
    if not (
        isinstance(value, list)
        and len(value) == 3
        and all(type(one) is int and 0 <= one <= 255 for one in value)
    ):
        raise ValueError("State has invalid sources")
    return value[0], value[1], value[2]


def _live_document(item: LiveMemory) -> Document:
    return {
        "votes": {key: [*vote] for key, vote in item.votes.items()},
        "chosen": {str(field): family for field, family in item.chosen.items()},
        "frame": {key: [*colour] for key, colour in item.frame.items()},
        "sequence": item.sequence,
        "captured": item.captured.isoformat() if item.captured else None,
        "pending": item.pending,
        "smoothed": item.smoothed,
        "brightness": item.brightness,
        "cut": item.cut,
    }


def _live(value: object) -> LiveMemory | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("State has invalid live measurements")
    votes, chosen, frame = value.get("votes"), value.get("chosen"), value.get("frame")
    smoothed, brightness = value.get("smoothed"), value.get("brightness")
    if (
        not isinstance(votes, dict)
        or not isinstance(chosen, dict)
        or not isinstance(frame, dict)
        or not isinstance(smoothed, int | float)
        or not isinstance(brightness, int)
        or not 1 <= smoothed <= 100
        or not 1 <= brightness <= 100
    ):
        raise ValueError("State has invalid live measurements")
    scores = {}
    for key, vote in votes.items():
        if not (
            isinstance(vote, list)
            and len(vote) == 3
            and isinstance(vote[0], int | float)
            and isinstance(vote[1], int)
            and isinstance(vote[2], int)
        ):
            raise ValueError("State has invalid live votes")
        scores[str(key)] = (float(vote[0]), int(vote[1]), int(vote[2]))
    sequence, pending = value.get("sequence"), value.get("pending")
    return LiveMemory(
        votes=scores,
        chosen={int(field): int(family) for field, family in chosen.items()},
        frame={
            str(key): colour
            for key, raw in frame.items()
            if (colour := _colour(raw)) is not None
        },
        sequence=sequence if isinstance(sequence, int) else None,
        captured=_maybe(value.get("captured"), "live measurements"),
        pending=pending if isinstance(pending, int) else None,
        smoothed=float(smoothed),
        brightness=brightness,
        cut=value.get("cut") is True,
    )


def _sources(reader: _Reader) -> dict[str, SourceMemory]:
    result: dict[str, SourceMemory] = {}
    for name, raw in (reader.section("sources") or {}).items():
        fields = raw.get("fields") if isinstance(raw, dict) else None
        if not isinstance(raw, dict) or not isinstance(fields, dict):
            raise ValueError("State has invalid sources")
        result[name] = SourceMemory(
            {int(number): _colour(colour) for number, colour in fields.items()},
            _maybe(raw.get("black_since"), "sources"),
            _maybe(raw.get("captured"), "sources"),
            float(raw["interval"])
            if isinstance(raw.get("interval"), int | float)
            else None,
            _maybe(raw.get("failed"), "sources"),
            tuple(str(x) if x is not None else None for x in raw.get("playback", [])),
            _live(raw.get("live")),
        )
    return result


def load_state(document: Document) -> State:
    """Check the stored state and convert it forward to the current revision.

    An empty document is a fresh installation. A newer revision than this code
    knows is never guessed at: the evaluation fails and Kaleido reports a fault.
    """
    if not document:
        return State()
    revision = document.get("revision")
    if type(revision) is not int or revision < 1:
        raise ValueError("State revision is missing or invalid")
    if revision > STATE_REVISION:
        raise ValueError("State was written by a newer Luma version")
    # Older revisions are converted forward here once they exist.
    reader = _Reader(document)
    burn = reader.section("burn")
    dark = reader.section("darkness")
    reset = reader.section("reset_bounds")
    return State(
        last_phase=_phase(reader),
        members={
            slot: _names(lamps, "members")
            for slot, lamps in (reader.section("members") or {}).items()
        },
        departure=_departure(reader),
        sleep=_sleep(reader),
        burn=None if burn is None else _instant(burn.get("living"), "burn"),
        darkness=DarkMemory(
            dark["dark"] is True,
            cast(str | None, dark.get("activation")),
            _maybe(dark.get("since"), "darkness"),
            _maybe(dark.get("home_since"), "darkness"),
        )
        if dark
        else None,
        exceptions=_exceptions(reader),
        reset_at=None if reset is None else _instant(reset.get("at"), "reset_bounds"),
        execution=_execution(reader),
        bathroom=_bathroom(reader),
        media=_media(reader),
        media_daylight_off=document.get("media_daylight_off") is True,
        rooms=_rooms(reader),
        modes={
            name: _instant(since, "modes")
            for name, since in (reader.section("modes") or {}).items()
        },
        hallway=_hallway(reader),
        night=_night(reader),
        waking=_waking(reader),
        calibration=_calibration(reader),
        sources=_sources(reader),
        override=_override(reader),
        week=cast(Document, reader.section("week") or {}),
        evenings=_evenings(reader),
        simulation=_simulation(reader),
        trial=_trial(reader),
    )
