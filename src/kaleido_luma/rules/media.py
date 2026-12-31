"""What the leading media device asks of the living area (LH §5.3, §15 R14, R15).

Prisma alone says which source counts; Luma keeps no ranking of its own and never
falls back to another source while the leading one is unknown. Each source has a
standard choice, a console menu may have its own. The view switches between
theater and screen colours for the running playback. Saving a choice per title
waits for Prisma: only the opaque identifiers are needed here.

A leading device, or the playback of the same source, that is unknown for a moment
keeps the theater decision in force for a limited time, also across a restart. Both
share one deadline. A confirmed end of playback has a shorter deadline (D11).
"""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import Usability, read_fact
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.settings import IMMERSIVE, Settings, SourceChoice
from kaleido_luma.state import MediaHold, MediaOverride

ACTIVE = ("playing", "paused", "menu")


@dataclass(frozen=True)
class Media:
    source: str | None = None
    theater: bool = False  # the living area stays dark
    pause_light: bool = False  # theater, paused long enough
    deadline: datetime | None = None  # end of the pause delay or of the hold
    hold: MediaHold | None = None  # the decision to remember
    held: bool = False  # device or playback is unknown right now
    picture: str | None = None  # "immersive" or a folder for this playback
    override: MediaOverride | None = None  # chosen in the view
    prisma_look: str = ""
    unmapped: bool = False
    playback: bool | None = None  # active, confirmed end, or unclear


def _theater(
    source: str, pause_light: bool = False, deadline: datetime | None = None
) -> Media:
    hold = MediaHold(source, pause_light)
    return Media(source, True, pause_light, deadline, hold)


def _picture(source: str, picture: str, override: MediaOverride | None) -> Media:
    hold = MediaHold(source, picture=picture)
    return Media(source, hold=hold, picture=picture, override=override)


def _chosen(inputs: Inputs) -> str | None:
    """The newest choice from the view; applying it twice changes nothing."""
    found = None
    for item in sorted(getattr(inputs, "events", ()), key=lambda one: one.order):
        choice = item.payload.get("choice")
        if item.kind == contracts.LIGHT_CHOICE and choice in ("theater", IMMERSIVE):
            found = str(choice)
    return found


def _keep(
    remembered: MediaHold | None,
    settings: Settings,
    now: datetime,
    *,
    ended: bool = False,
) -> Media:
    """The last decision while device or playback is unknown (R14)."""
    playback = False if ended else None
    if remembered is None:
        return Media(playback=playback)
    # Switching between unknown and idle must never restart an existing timer.
    lost = remembered.lost or (None if ended else now)
    stopped = remembered.ended or (now if ended else None)
    if stopped is not None:
        end = stopped + timedelta(seconds=settings.media_end_s)
        if lost is not None:
            end = min(end, lost + timedelta(seconds=settings.media_hold_s))
    else:
        end = (lost or now) + timedelta(seconds=settings.media_hold_s)
    if now >= end:
        return Media(playback=playback)
    return Media(
        remembered.source,
        remembered.picture is None,
        remembered.pause_light,
        end,
        replace(remembered, lost=lost, ended=stopped),
        True,
        remembered.picture,
        playback=playback,
    )


def identity(inputs: Inputs) -> tuple[str | None, str | None]:
    def valid(value: object) -> str | None:
        return value if isinstance(value, str) and value else None

    t = read_fact(inputs, contracts.MEDIA_TITLE)
    s = read_fact(inputs, contracts.MEDIA_SESSION)
    return (
        valid(t.value) if t.usability is Usability.VALID else None,
        valid(s.value) if s.usability is Usability.VALID else None,
    )


def read_media(
    inputs: Inputs,
    settings: Settings,
    remembered: MediaHold | None,
    now: datetime,
    override: MediaOverride | None = None,
    probe: bool = False,
) -> Media:
    sleep = read_fact(inputs, contracts.SLEEP_VALUE)
    awake = sleep.usability is Usability.VALID and sleep.value == "awake"
    if remembered and not awake:
        remembered = replace(remembered, pause_light=False)
    lead = resolve(
        "media_choice",
        "media_lead",
        read_fact(inputs, contracts.MEDIA_LEAD),
        settings,
    )
    power = resolve(
        "media_choice", "tv_power", read_fact(inputs, contracts.TV_POWER), settings
    )
    tv_off = power.behaviour is Behaviour.USE and power.value is False
    no_playback = False if tv_off else None
    if tv_off:
        remembered = None
    if lead.behaviour is Behaviour.USE and lead.value == "none":
        return _keep(remembered, settings, now, ended=True)
    if lead.behaviour is Behaviour.KEEP:
        return replace(
            _keep(remembered, settings, now, ended=tv_off), override=override
        )
    source = str(lead.value)
    # A switch in the view works for every source with a picture, also without a
    # configured standard.
    switchable = source in contracts.MEDIA_SOURCES and source != "homepods"
    choice = settings.sources.get(source)
    if choice is None and switchable:
        choice = SourceChoice()
    if lead.behaviour is not Behaviour.USE or choice is None:
        return Media(playback=no_playback)
    fact = read_fact(inputs, contracts.MEDIA_PLAYBACK)
    playback = resolve("media_choice", "media_activity", fact, settings)
    if playback.behaviour is Behaviour.USE and playback.value not in ACTIVE:
        return _keep(remembered, settings, now, ended=True)
    title, session = identity(inputs)
    if override is not None:
        if (
            override.source != source
            or (title and override.title and title != override.title)
            or (session and override.session and session != override.session)
        ):
            override = None
            remembered = None
        else:
            override = replace(
                override,
                title=title or override.title,
                session=session or override.session,
            )
    if playback.behaviour is Behaviour.KEEP:
        # Only the same source's decision: another one's would be a fallback.
        # After a confirmed stop we wait for actual playback, not just another device name.
        same = remembered is not None and (
            remembered.source == source or remembered.ended is not None
        )
        kept = (
            _keep(remembered, settings, now)
            if same
            else Media(source, playback=no_playback)
        )
        return replace(kept, override=override)
    if playback.behaviour is not Behaviour.USE:
        return Media(source, playback=no_playback)

    wanted = choice.standard
    if playback.value == "menu" and choice.menu is not None:
        wanted = choice.menu
    ref = contracts.LOOKS.get(source)
    raw = read_fact(inputs, ref) if ref else None
    look = (
        raw.value.strip()
        if raw and raw.usability is Usability.VALID and isinstance(raw.value, str)
        else ""
    )
    unmapped = False
    if ref and ref.field in inputs.get(ref.contract, {}) and not look:
        # Keep the transition setting for devices without a Prisma field only.
        wanted = "standard"
    if look:
        if look in ("standard", "theater", IMMERSIVE) or look in (
            *contracts.SEASONS,
            "sunrise",
        ):
            wanted = look
        elif look in settings.look_effects:
            wanted = settings.look_effects[look]
        elif (
            len(look) <= 128
            and look.isascii()
            and look[0].islower()
            and look not in ("pc", "screen")
            and all(x.islower() or x.isdigit() or x in "_-" for x in look)
            and (probe or getattr(inputs, "colors", {}).get("selected") is not None)
        ):
            wanted = look
        else:
            wanted = "standard"
            unmapped = True
    if override is not None and override.source != source:
        override = None  # another device leads: its own choice again
    if switchable and (pressed := _chosen(inputs)) is not None:
        override = MediaOverride(source, pressed, title, session)
    if override is not None:
        wanted = override.choice
    if wanted == "standard":
        return Media(
            source,
            override=override,
            prisma_look=look,
            unmapped=unmapped,
            playback=True,
        )
    if wanted != "theater":
        return replace(
            _picture(source, wanted, override),
            prisma_look=look,
            unmapped=unmapped,
            playback=True,
        )

    paused = resolve("pause_light", "media_playback", fact, settings)
    result = _theater(source)
    if awake and paused.behaviour is Behaviour.USE and paused.value == "paused":
        start = (
            None
            if fact.since is None
            else max(fact.since, sleep.since or fact.since)
            + timedelta(seconds=settings.pause_delay_s)
        )
        if start is not None and now < start:
            result = _theater(source, deadline=start)
        else:
            result = _theater(source, pause_light=True)
    return replace(
        result, override=override, prisma_look=look, unmapped=unmapped, playback=True
    )
