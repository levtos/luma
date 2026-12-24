"""Read the snapshot into typed observations (design §3.3 step 1).

Every value keeps the usability Prisma and Kaleido deliver. Nothing is guessed: a
missing or unclear field stays ``None``. Which of these observations a rule may
use is decided by the quality matrix, not here.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from kaleido_sdk import FieldValue, Inputs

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


def _whole(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return round(value)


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
        lamps[selection.resource] = Lamp(
            id=selection.resource,
            template=selection.template,
            on=power if isinstance(power, bool) else None,
            reachable=_valid(resource.fields, "reachable") is True,
            modes=frozenset(mode for mode in modes if isinstance(mode, str))
            if isinstance(modes, list) and modes
            else None,
            min_kelvin=_whole(snapshot.get("minimum_kelvin")),
            max_kelvin=_whole(snapshot.get("maximum_kelvin")),
        )
    return lamps
