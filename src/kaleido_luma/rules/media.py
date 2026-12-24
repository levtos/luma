"""What the leading media device asks of the living area (LH §5.3, §15 R14, R15).

Prisma alone says which source counts; Luma keeps no ranking of its own and never
falls back to another source while the leading one is unknown. Each source has a
standard choice, a console menu may have its own. The choice per title and the
switch between theater and screen colours follow with their control (luma#12).
"""

from dataclasses import dataclass
from datetime import datetime, timedelta

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import read_fact
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.settings import Settings

ACTIVE = ("playing", "paused", "menu")


@dataclass(frozen=True)
class Media:
    source: str | None = None
    theater: bool = False  # the living area stays dark
    pause_light: bool = False  # theater, paused long enough
    deadline: datetime | None = None  # end of the delay before the pause light


def read_media(inputs: Inputs, settings: Settings, now: datetime) -> Media:
    lead = resolve(
        "media_choice",
        "media_lead",
        read_fact(inputs, contracts.MEDIA_LEAD),
        settings,
    )
    choice = settings.sources.get(str(lead.value))
    if lead.behaviour is not Behaviour.USE or choice is None:
        return Media()
    source = str(lead.value)
    fact = read_fact(inputs, contracts.MEDIA_PLAYBACK)
    playback = resolve("media_choice", "media_activity", fact, settings)
    if playback.behaviour is not Behaviour.USE or playback.value not in ACTIVE:
        return Media(source)  # nothing runs: theater is over

    wanted = choice.standard
    if playback.value == "menu" and choice.menu is not None:
        wanted = choice.menu
    if wanted != "theater":
        return Media(source)

    paused = resolve("pause_light", "media_playback", fact, settings)
    if paused.behaviour is not Behaviour.USE or paused.value != "paused":
        return Media(source, theater=True)
    if fact.since is not None:
        start = fact.since + timedelta(seconds=settings.pause_delay_s)
        if now < start:
            return Media(source, theater=True, deadline=start)
    return Media(source, theater=True, pause_light=True)
