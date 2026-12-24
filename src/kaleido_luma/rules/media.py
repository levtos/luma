"""What the leading media device asks of the living area (LH §5.3, §15 R14, R15).

Prisma alone says which source counts; Luma keeps no ranking of its own and never
falls back to another source while the leading one is unknown. Each source has a
standard choice, a console menu may have its own. The choice per title and the
switch between theater and screen colours follow with their control (luma#12).

A leading device, or the playback of the same source, that is unknown for a moment
keeps the theater decision in force for a limited time, also across a restart. Both
share one deadline. A confirmed "nothing runs" ends it.
"""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import read_fact
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.settings import Settings
from kaleido_luma.state import MediaHold

ACTIVE = ("playing", "paused", "menu")


@dataclass(frozen=True)
class Media:
    source: str | None = None
    theater: bool = False  # the living area stays dark
    pause_light: bool = False  # theater, paused long enough
    deadline: datetime | None = None  # end of the pause delay or of the hold
    hold: MediaHold | None = None  # the decision to remember
    held: bool = False  # device or playback is unknown right now


def _theater(
    source: str, pause_light: bool = False, deadline: datetime | None = None
) -> Media:
    hold = MediaHold(source, pause_light)
    return Media(source, True, pause_light, deadline, hold)


def _keep(remembered: MediaHold | None, settings: Settings, now: datetime) -> Media:
    """The last decision while device or playback is unknown (R14)."""
    if remembered is None:
        return Media()
    lost = remembered.lost or now
    end = lost + timedelta(seconds=settings.media_hold_s)
    if now >= end:
        return Media()
    return Media(
        remembered.source,
        True,
        remembered.pause_light,
        end,
        replace(remembered, lost=lost),
        True,
    )


def read_media(
    inputs: Inputs, settings: Settings, remembered: MediaHold | None, now: datetime
) -> Media:
    lead = resolve(
        "media_choice",
        "media_lead",
        read_fact(inputs, contracts.MEDIA_LEAD),
        settings,
    )
    if lead.behaviour is Behaviour.KEEP:
        return _keep(remembered, settings, now)
    choice = settings.sources.get(str(lead.value))
    if lead.behaviour is not Behaviour.USE or choice is None:
        return Media()
    source = str(lead.value)
    fact = read_fact(inputs, contracts.MEDIA_PLAYBACK)
    playback = resolve("media_choice", "media_activity", fact, settings)
    if playback.behaviour is Behaviour.KEEP:
        # Only the same source's decision: another one's would be a fallback.
        same = remembered is not None and remembered.source == source
        return _keep(remembered, settings, now) if same else Media(source)
    if playback.behaviour is not Behaviour.USE or playback.value not in ACTIVE:
        return Media(source)  # nothing runs: theater is over

    wanted = choice.standard
    if playback.value == "menu" and choice.menu is not None:
        wanted = choice.menu
    if wanted != "theater":
        return Media(source)

    paused = resolve("pause_light", "media_playback", fact, settings)
    if paused.behaviour is not Behaviour.USE or paused.value != "paused":
        return _theater(source)
    if fact.since is not None:
        start = fact.since + timedelta(seconds=settings.pause_delay_s)
        if now < start:
            return _theater(source, deadline=start)
    return _theater(source, pause_light=True)
