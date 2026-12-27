"""Priority chain of the living area (LH §5.1). The first matching rule wins.

The chain answers only whether light may burn. Which lamp gets which brightness
and colour is the business of ``design``. Rule 2a (night path) lives in
``rules/night`` and rule 2b (waking light) in ``rules/waking``; both act on their
own lamps on top of the chain. Rule 7 (simulation) joins in later. Media (rules 8 to 12)
comes from ``rules/media``. A room button "on" (2c) holds single lamps and is
applied per lamp in ``design``; work light (2c), the call (2d) and the modes
(4 to 5) are here.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum

from kaleido_luma.facts import Usability
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.rules.media import Media
from kaleido_luma.state import Departure


class Light(StrEnum):
    ON = "on"  # released lamps may come on
    HOLD = "hold"  # burning lamps follow the wish, none newly comes on
    FADE = "fade"  # glow out after leaving
    OFF = "off"
    KEEP = "keep"  # nothing changes on its own


class Cause(StrEnum):
    SLEEP = "sleep"
    LEFT_GLOW = "left_glow"
    LEFT = "left"
    AWAY_GLOW = "away_glow"
    AWAY = "away"
    PARENTS = "parents"
    BRIGHT = "bright"
    BRIGHT_BURNING = "bright_burning"
    DARK_UNKNOWN = "dark_unknown"
    DARK = "dark"
    THEATER = "theater"
    PAUSE = "pause"
    WORK = "work"
    CALL = "call"
    PRIVATE = "private"
    HOMEOFFICE = "homeoffice"
    WAKING = "waking"


@dataclass(frozen=True)
class Decision:
    light: Light
    cause: Cause
    fade_s: int | None = None
    deadline: datetime | None = None
    assumed: Usability | None = None  # presence came from the assumption
    dim_percent: int | None = None  # share of the day phase brightness


def decide(
    place: Presence,
    departure: Departure | None,
    dark: bool | None,
    sleeping: bool,
    burning: datetime | None,
    glow_s: int,
    minimum_burn_s: int,
    now: datetime,
    media: Media,
    change_s: int,
    pause_percent: int,
    work: bool = False,
    call: bool = False,
    mode: Cause | None = None,  # Private Time or Homeoffice
    waking: bool = False,
) -> Decision:
    glow = timedelta(seconds=glow_s)
    if sleeping and place.where is Whereabouts.HOME:
        return Decision(Light.KEEP, Cause.SLEEP, assumed=place.assumed)

    # Rule 3, first half: left the flat, away or at the parents.
    if departure is not None and not departure.returned:
        end = departure.at + glow
        if now < end:
            return Decision(Light.FADE, Cause.LEFT_GLOW, glow_s, end)
        return Decision(Light.OFF, Cause.LEFT)
    if place.where is not Whereabouts.HOME:
        if place.since is not None and now < place.since + glow:
            end = place.since + glow
            return Decision(Light.FADE, Cause.AWAY_GLOW, glow_s, end)
        cause = Cause.PARENTS if place.where is Whereabouts.PARENTS else Cause.AWAY
        return Decision(Light.OFF, cause, assumed=place.assumed)

    # Rule 2c: a deliberate work light beats theater and "not dark". It stands
    # below leaving, away and parents, which all end it (R2, R28).
    if work:
        return Decision(Light.ON, Cause.WORK, assumed=place.assumed)

    # Rule 2d: a call brightens the living area, only at home and in the dark.
    if call and dark is True:
        return Decision(Light.ON, Cause.CALL, assumed=place.assumed)

    # Rule 2b: the waking light plays its own lamps (``rules/waking``); no other
    # rule switches anything by itself until Benni is awake. Work light and the
    # call stand above, so their ceiling light stays available.
    if waking:
        return Decision(Light.KEEP, Cause.WAKING, assumed=place.assumed)

    # Rule 3, second half: bright, but only after the minimum burn time (R42).
    burn_end = None
    if dark is False:
        if burning is not None:
            burn_end = burning + timedelta(seconds=minimum_burn_s)
        if burn_end is None or now >= burn_end:
            return Decision(Light.OFF, Cause.BRIGHT, assumed=place.assumed)

    # Rules 4 to 5: they beat media, but not a bright room (rule 3).
    if mode is not None:
        light = Light.ON if dark else Light.HOLD
        return Decision(light, mode, deadline=burn_end, assumed=place.assumed)

    # Rules 8 to 12: theater keeps the living area dark, a pause dims it on (R15).
    if media.theater:
        if not media.pause_light:
            return Decision(Light.OFF, Cause.THEATER, change_s, assumed=place.assumed)
        return Decision(
            Light.ON if dark else Light.HOLD,
            Cause.PAUSE,
            assumed=place.assumed,
            dim_percent=pause_percent,
        )

    if dark is False:
        return Decision(
            Light.HOLD, Cause.BRIGHT_BURNING, deadline=burn_end, assumed=place.assumed
        )
    if dark is None:
        return Decision(Light.HOLD, Cause.DARK_UNKNOWN, assumed=place.assumed)
    # Rule 13: the wish of the day phase.
    return Decision(Light.ON, Cause.DARK, assumed=place.assumed)
