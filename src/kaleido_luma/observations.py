"""Read the snapshot into typed observations (design §3.3 step 1).

Every value keeps the usability Prisma and Kaleido deliver. Nothing is guessed: a
missing or unclear field stays ``None``. Which of these observations a rule may
use is decided by the quality matrix, not here.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from kaleido_sdk import FieldValue, InputRef, Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import Fact, Usability, read_fact
from kaleido_luma.settings import LampSelection

# A value counts while Prisma says it is current or held for this session.
_CURRENT = (Usability.VALID, Usability.HELD)
COLOUR_MODES = frozenset({"xy", "hs", "rgb", "rgbw", "rgbww"})
_ON_OFF_ONLY = frozenset({"onoff", "unknown"})


def aware(value: object) -> datetime | None:
    """A timestamp with time zone, or ``None``."""
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


@dataclass(frozen=True)
class Phase:
    detail: str
    main: str
    start: datetime | None = None


def read_phase(inputs: Inputs) -> tuple[Fact, Phase | None]:
    """The current day phase. An unknown detail phase name counts as unknown."""
    fact = read_fact(inputs, contracts.DAY_PHASE_VALUE)
    if fact.usability not in _CURRENT:
        return fact, None
    detail = fact.value
    if not isinstance(detail, str) or detail not in contracts.DETAIL_PHASES:
        return Fact(fact.ref, Usability.UNKNOWN), None
    main_fact = read_fact(inputs, contracts.DAY_PHASE_MAIN)
    main = contracts.DETAIL_PHASES[detail]
    if main_fact.usability in _CURRENT and main_fact.value in contracts.MAIN_PHASES:
        main = str(main_fact.value)
    start_fact = read_fact(inputs, contracts.DAY_PHASE_START)
    start = aware(start_fact.value) if start_fact.usability in _CURRENT else None
    return fact, Phase(detail, main, start)


def read_members(inputs: Inputs, slot: str) -> tuple[Usability, frozenset[str] | None]:
    """Lamps of one Prisma light group; ``None`` when the group cannot be read."""
    fact = read_fact(inputs, contracts.group_members(slot))
    if fact.usability not in _CURRENT or not isinstance(fact.value, dict):
        usability = fact.usability
        if usability in _CURRENT:
            usability = Usability.UNKNOWN
        return usability, None
    return fact.usability, frozenset(fact.value)


# Names Prisma gives the two keys of a room button and its gestures.
_ROOM_KEYS = {"on_key": True, "off_key": False}


@dataclass(frozen=True)
class Press:
    """One press of a room button (LH §5.4)."""

    source: str
    on: bool
    long: bool
    at: datetime
    event_id: str


@dataclass(frozen=True)
class RoomWish:
    """LH E10/R31. An area refers to a configured set of groups."""

    area: str
    function: str
    at: datetime
    event_id: str
    valid_until: datetime

    @property
    def source(self) -> str:
        return self.area

    @property
    def on(self) -> bool:
        return self.function != "off"

    @property
    def long(self) -> bool:
        return self.function == "release_off"


def read_presses(inputs: Inputs, now: datetime | None = None) -> tuple[RoomWish, ...]:
    """Room button presses in their order. Kaleido delivers each exactly once."""
    presses = []
    seen: set[str] = set()
    for item in sorted(getattr(inputs, "events", ()), key=lambda one: one.order):
        if item.kind != contracts.ROOM_BUTTON:
            continue
        if item.event_id in seen or (
            now is not None and not item.occurred_at <= now < item.valid_until
        ):
            continue
        seen.add(item.event_id)
        source = item.payload.get("source")
        key = item.payload.get("button")
        gesture = item.payload.get("gesture")
        # Double press, hold and release have no meaning in LH §5.4.
        if (
            isinstance(source, str)
            and key in _ROOM_KEYS
            and gesture in ("short", "long")
        ):
            presses.append(
                RoomWish(
                    source,
                    "off"
                    if not _ROOM_KEYS[str(key)]
                    else "release_off"
                    if gesture == "long"
                    else "on",
                    item.occurred_at,
                    item.event_id,
                    item.valid_until,
                )
            )
    return tuple(presses)


@dataclass(frozen=True)
class Motion:
    """One edge of the hallway motion sensor (R29)."""

    active: bool
    at: datetime


def read_motion(inputs: Inputs) -> tuple[Motion, ...]:
    """Hallway motion edges in their order. Kaleido delivers each exactly once."""
    edges = []
    for item in sorted(getattr(inputs, "events", ()), key=lambda one: one.order):
        active = item.payload.get("active")
        if item.kind == contracts.HALL_MOTION and isinstance(active, bool):
            edges.append(Motion(active, item.occurred_at))
    return tuple(edges)


@dataclass(frozen=True)
class Lamp:
    """One selected lamp as Kaleido delivers it."""

    id: str
    template: str
    on: bool | None = None  # None: the actual state is unclear
    reachable: bool = False
    modes: frozenset[str] | None = None  # None: capabilities are unclear
    min_kelvin: int | None = None
    max_kelvin: int | None = None
    transition: bool = False  # the lamp can fade by itself
    origin: str | None = None  # "manual", "automatic" or unclear
    origin_at: datetime | None = None  # when the last change was observed
    observation_id: str | None = None
    producer_id: str | None = None  # who made an automatic change
    brightness: float | None = None  # actual, 0 to 255
    kelvin: int | None = None  # actual colour temperature
    xy: tuple[float, float] | None = None
    reachability_known: bool = False

    @property
    def unclear_origin(self) -> bool:
        """A change was observed and nobody can be named for it (LH §5.4).

        Without any observation, as after a Prisma restart, there is no change
        whose origin could be unclear.
        """
        if self.origin == "manual":
            return self.origin_at is None
        return self.origin is None and self.observation_id is not None

    @property
    def switch_only(self) -> bool:
        return self.template == "switch" or (
            self.modes is not None and self.modes <= _ON_OFF_ONLY
        )

    @property
    def colour_temperature(self) -> bool:
        return self.modes is not None and "color_temp" in self.modes

    @property
    def colour(self) -> bool:
        return self.modes is not None and bool(self.modes & COLOUR_MODES)


def _valid(fields: Mapping[str, FieldValue], name: str) -> object:
    envelope = fields.get(name)
    if envelope is None or envelope.status != "valid":
        return None
    return envelope.value


def read_season_and_occasions(
    inputs: Mapping[str, Mapping[str, FieldValue]],
) -> tuple[str | None, tuple[str, ...]]:
    def value(ref: InputRef) -> str:
        found = _valid(inputs.get(ref.contract, {}), ref.field)
        return found if isinstance(found, str) else ""

    season = value(contracts.SEASON)
    occasions = tuple(
        name.strip() for name in value(contracts.OCCASIONS).split(",") if name.strip()
    )
    return season if season in contracts.SEASONS else None, occasions


def _held(fields: Mapping[str, FieldValue], name: str) -> object:
    envelope = fields.get(name)
    if envelope is None or envelope.status not in _CURRENT:
        return None
    return envelope.value


def _text(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def _whole(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return round(value)


def observed_xy(snapshot: Mapping[str, object]) -> tuple[float, float] | None:
    """LH R17. Only chromaticity confirmed by the actual resource."""
    color = snapshot.get("color")
    pair = snapshot.get("xy_color")
    if isinstance(color, dict):
        pair = color.get("xy", color.get("xy_color", [color.get("x"), color.get("y")]))
    if snapshot.get("color_mode") in ("onoff", "brightness", "color_temp", "white"):
        return None
    if isinstance(pair, (tuple, list)) and len(pair) == 2:
        x, y = pair
        if (
            type(x) in (float, int)
            and type(y) in (float, int)
            and 0 <= x <= 1
            and 0 < y <= 1
            and x + y <= 1.0001
        ):
            return float(x), float(y)
    return None


def read_lamps(
    inputs: Inputs, selections: tuple[LampSelection, ...]
) -> dict[str, Lamp]:
    """Every selected lamp. Without a Kaleido channel a lamp stays unclear."""
    resources = getattr(inputs, "resources", {})
    lamps: dict[str, Lamp] = {}
    for selection in selections:
        resource = resources.get(selection.resource)
        if resource is None:
            lamps[selection.resource] = Lamp(selection.resource, selection.template)
            continue
        actual = _valid(resource.fields, "actual")
        snapshot: Mapping[str, object] = actual if isinstance(actual, dict) else {}
        power = snapshot.get("power")
        modes = snapshot.get("modes")
        origin = _held(resource.fields, "origin")
        lamps[selection.resource] = Lamp(
            id=selection.resource,
            template=selection.template,
            on=power if isinstance(power, bool) else None,
            reachable=_valid(resource.fields, "reachable") is True,
            reachability_known=isinstance(_valid(resource.fields, "reachable"), bool),
            modes=frozenset(mode for mode in modes if isinstance(mode, str))
            if isinstance(modes, list) and modes
            else None,
            min_kelvin=_whole(snapshot.get("minimum_kelvin")),
            max_kelvin=_whole(snapshot.get("maximum_kelvin")),
            transition=snapshot.get("transition") is True,
            origin=str(origin) if origin in ("manual", "automatic") else None,
            origin_at=aware(_held(resource.fields, "observed_at")),
            observation_id=_text(_held(resource.fields, "observation_id")),
            producer_id=_text(_held(resource.fields, "producer_id")),
            brightness=_whole(snapshot.get("brightness")),
            kelvin=_whole(snapshot.get("kelvin")),
            xy=observed_xy(snapshot),
        )
    return lamps
