"""Coming and going, the departure lock and "Raum dunkel" (LH §5.2, §5.6, R3, R40).

Every value passes the quality matrix first. Orders between observations come from
the time Prisma observed them, never from the time of this evaluation.
"""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from enum import StrEnum

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import Usability, read_fact
from kaleido_luma.observations import Lamp, aware
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.settings import Settings
from kaleido_luma.state import DarkMemory, Departure


class Whereabouts(StrEnum):
    HOME = "home"
    PARENTS = "parents"
    AWAY = "away"


@dataclass(frozen=True)
class Presence:
    where: Whereabouts
    since: datetime | None = None  # when this place was first observed
    assumed: Usability | None = None  # set while the configured assumption counts


def presence(inputs: Inputs, settings: Settings) -> Presence:
    fact = read_fact(inputs, contracts.PRESENCE_LOCATION)
    if fact.value not in tuple(Whereabouts):
        fact = replace(fact, usability=Usability.UNKNOWN, value=None, since=None)
    place = resolve("presence_gate", "presence", fact, settings)
    where = Whereabouts(str(place.value))
    since = None if place.assumed else fact.since
    assumed = fact.usability if place.assumed else None

    arrival = read_fact(inputs, contracts.PRESENCE_ARRIVAL)
    arriving = resolve("presence_gate", "presence_arrival", arrival, settings)
    if (
        arriving.behaviour is Behaviour.USE
        and arriving.value is True
        and where is not Whereabouts.PARENTS
        # R3: arrived counts as home until a newer observation says otherwise.
        and (place.assumed or where is Whereabouts.HOME or _newer(arrival.since, since))
    ):
        return Presence(Whereabouts.HOME, arrival.since)
    return Presence(where, since, assumed)


def _newer(later: datetime | None, earlier: datetime | None) -> bool:
    return later is not None and (earlier is None or later > earlier)


def departure(
    inputs: Inputs, settings: Settings, previous: Departure | None
) -> Departure | None:
    """Keep the lock from "left the flat" until a newer return is confirmed (R40).

    A return is newer than the departure: the door rule sees Benni back, Prisma
    reports an arrival, or "home" is confirmed after another place was. A repeated
    "home" alone is none: an unclear spell must not switch light on in an empty
    flat. Unknown presence is no return, even where unknown counts as present.
    """
    left = read_fact(inputs, contracts.HOME_LEFT)
    changed = read_fact(inputs, contracts.HOME_LEFT_AT)
    door = resolve("departure_lock", "home_left", left, settings)
    at = aware(changed.value)
    usable = door.behaviour is Behaviour.USE and at is not None
    if usable and left.value is True and at is not None:
        if previous is None or at > previous.at:
            previous = Departure(at)
    if previous is None or previous.returned:
        return previous

    location = read_fact(inputs, contracts.PRESENCE_LOCATION)
    place = resolve("departure_lock", "presence", location, settings)
    confirmed = str(location.value) if place.behaviour is Behaviour.USE else None
    elsewhere = previous.elsewhere or confirmed in (
        Whereabouts.PARENTS,
        Whereabouts.AWAY,
    )
    arrival = read_fact(inputs, contracts.PRESENCE_ARRIVAL)
    arriving = resolve("departure_lock", "presence_arrival", arrival, settings)
    came_back = (
        (usable and left.value is False and _newer(at, previous.at))
        or (
            arriving.behaviour is Behaviour.USE
            and arrival.value is True
            and _newer(arrival.since, previous.at)
        )
        or (
            previous.elsewhere
            and confirmed == Whereabouts.HOME
            and _newer(location.since, previous.at)
        )
    )
    return Departure(previous.at, came_back, elsewhere)


def really_away(inputs: Inputs, settings: Settings) -> datetime | None:
    """Since when Benni is confirmed away ("wirklich weg", R28); parents do not count."""
    fact = read_fact(inputs, contracts.PRESENCE_LOCATION)
    away = resolve("reset_bounds", "presence", fact, settings)
    if away.behaviour is Behaviour.USE and away.value == Whereabouts.AWAY:
        return fact.since
    return None


def at_parents(inputs: Inputs, settings: Settings) -> datetime | None:
    """Since when Benni is confirmed at the parents; ends a room "on" (R2)."""
    fact = read_fact(inputs, contracts.PRESENCE_LOCATION)
    place = resolve("room_override", "presence", fact, settings)
    if place.behaviour is Behaviour.USE and place.value == Whereabouts.PARENTS:
        return fact.since
    return None


def room_dark(inputs: Inputs, settings: Settings) -> bool | None:
    """Dark, bright, or ``None`` while it is unclear (then nothing changes)."""
    fact = read_fact(inputs, contracts.ROOM_DARK_LIVING)
    dark = resolve("dark_gate", "room_dark", fact, settings)
    if dark.behaviour is Behaviour.USE and isinstance(dark.value, bool):
        return dark.value
    return None


@dataclass(frozen=True)
class Darkness:
    allowed: bool | None
    memory: DarkMemory | None
    outdoor_known: bool
    outdoor_bright: bool
    waiting_until: datetime | None = None


def darkness(
    inputs: Inputs,
    settings: Settings,
    previous: DarkMemory | None,
    daytime: bool,
    place: Presence,
    now: datetime,
) -> Darkness:
    inside = room_dark(inputs, settings)
    outdoor = read_fact(inputs, contracts.OUTSIDE_DARK)
    known = outdoor.usability is Usability.VALID and isinstance(outdoor.value, bool)
    if not known and previous is None:
        return Darkness(inside, None, False, False)
    bright = known and outdoor.value is False
    current = False if bright else inside
    activation = getattr(inputs, "activation", None)
    if previous and previous.activation != activation:
        previous = None
    if current is None:
        # A gap breaks a pending dark interval but never forces a switch.
        if previous and previous.since is not None:
            previous = replace(previous, dark=False, since=None)
        return Darkness(None, previous, known, bright)
    home_since = place.since if place.where is Whereabouts.HOME else None
    if previous is None:
        return Darkness(
            current,
            DarkMemory(current, activation, home_since=home_since),
            known,
            bright,
        )
    since = now if current != previous.dark else previous.since
    arrived = home_since is not None and _newer(home_since, previous.home_since)
    if not current or arrived or not daytime:
        since = None
    memory = DarkMemory(current, activation, since, home_since)
    if since is None:
        return Darkness(current, memory, known, bright)
    end = since + timedelta(seconds=settings.day_dark_s)
    if daytime and now < end:
        return Darkness(None, memory, known, bright, waiting_until=end)
    return Darkness(True, replace(memory, since=None), known, bright)


def burning_since(
    previous: datetime | None, lamps: Iterable[Lamp], now: datetime
) -> datetime | None:
    """Start of the light Luma switched on and saw confirmed; ``None`` once off (R42).

    Later changes of brightness or colour do not restart the minimum burn time, and
    an outage or restart that leaves a lamp unclear does not end it.
    """
    lamps = tuple(lamps)
    starts = [
        lamp.origin_at or now
        for lamp in lamps
        if lamp.on
        and lamp.origin == "automatic"
        and lamp.producer_id == contracts.PRODUCER_ID
    ]
    if starts:
        return previous if previous is not None else min(starts)
    unclear = any(
        lamp.on is None or (lamp.on and lamp.origin is None) for lamp in lamps
    )
    return previous if unclear else None
