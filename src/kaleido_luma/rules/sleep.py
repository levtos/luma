"""Sleep: a lock on automatic light and one hard off at its start (LH §5.5, R1).

Sleep only counts at home (R16). The hard off reaches lamps changed by hand or by
nobody known, unless that happened after falling asleep. If the start happened
while Luma was not running, only lamps Luma itself switched are turned off.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Final

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import read_fact
from kaleido_luma.observations import Lamp, aware
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.settings import Settings
from kaleido_luma.state import SleepEpisode

# Older than this at first sight, the start was missed (restart or outage).
LIVE_ENTRY: Final = timedelta(seconds=120)


@dataclass(frozen=True)
class Sleep:
    episode: SleepEpisode | None
    entered_at: datetime | None = None  # confirmed start of the last sleep


def _switched_since(lamp: Lamp, started: datetime | None) -> bool:
    """Switched after falling asleep by hand or by nobody known: that stays (§5.5)."""
    if lamp.origin != "manual" and not lamp.unclear_origin:
        return False
    if lamp.origin_at is None:
        return lamp.unclear_origin  # no time, so no proof it came before
    return started is not None and lamp.origin_at > started


def _kept(lamp: Lamp, settings: Settings, started: datetime | None) -> bool:
    """Hallway lamps know no manual operation, so nothing keeps them on (§5.7)."""
    return lamp.id not in settings.hallway_lamps and _switched_since(lamp, started)


def _turn_off(
    lamp: Lamp, settings: Settings, missed: bool, started: datetime | None
) -> bool:
    if not lamp.on or _kept(lamp, settings, started):
        return False
    if missed:
        return lamp.origin == "automatic" and lamp.producer_id == contracts.PRODUCER_ID
    return True


def update(
    inputs: Inputs,
    settings: Settings,
    previous: SleepEpisode | None,
    place: Presence,
    lamps: Iterable[Lamp],
    now: datetime,
) -> Sleep:
    fact = read_fact(inputs, contracts.SLEEP_VALUE)
    state = resolve("sleep_off", "sleep_state", fact, settings)
    lamps = tuple(lamps)
    entry = read_fact(inputs, contracts.SLEEP_ENTERED_AT)
    confirmed = resolve("sleep_off", "sleep_transition", entry, settings)
    entered_at = aware(entry.value) if confirmed.behaviour is Behaviour.USE else None
    if state.behaviour is Behaviour.USE and state.value == "sleep":
        if place.where is Whereabouts.HOME:
            started = entered_at or fact.since
            raw = read_fact(inputs, contracts.SLEEP_EPISODE).value
            episode = str(raw) if raw else (started or now).isoformat()
            if previous is None or previous.episode != episode:
                missed = started is not None and now - started > LIVE_ENTRY
                pending = frozenset(
                    lamp.id
                    for lamp in lamps
                    if _turn_off(lamp, settings, missed, started)
                )
                previous = SleepEpisode(episode, True, pending)
            elif not previous.active:
                # The same episode again: no second hard off.
                previous = SleepEpisode(episode, True)
    elif state.behaviour is Behaviour.USE and previous is not None and previous.active:
        previous = SleepEpisode(previous.episode, False)

    if previous is not None and previous.pending:
        # Once a lamp is off it is done; switching it on again is Benni's.
        done = {
            lamp.id
            for lamp in lamps
            if lamp.on is False or _kept(lamp, settings, entered_at)
        }
        previous = SleepEpisode(
            previous.episode, previous.active, previous.pending - done
        )
    return Sleep(previous, entered_at)
