"""Priority chain of the living area (LH §5.1). The first matching rule wins.

The chain answers only whether light may burn. Which lamp gets which brightness
and colour is the business of ``design``. Rules 2a to 2d (night path, waking,
buttons, call), 4 to 6 (modes) and 7 to 12 (simulation, media) join in later
phases at the marked places.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum

from kaleido_luma.facts import Usability
from kaleido_luma.rules.gates import Presence, Whereabouts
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


@dataclass(frozen=True)
class Decision:
    light: Light
    cause: Cause
    fade_s: int | None = None
    deadline: datetime | None = None
    assumed: Usability | None = None  # presence came from the assumption


def decide(
    place: Presence,
    departure: Departure | None,
    dark: bool | None,
    sleeping: bool,
    burning: datetime | None,
    glow_s: int,
    minimum_burn_s: int,
    now: datetime,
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

    # Rule 3, second half: bright, but only after the minimum burn time (R42).
    if dark is False:
        if burning is not None:
            end = burning + timedelta(seconds=minimum_burn_s)
            if now < end:
                return Decision(
                    Light.HOLD,
                    Cause.BRIGHT_BURNING,
                    deadline=end,
                    assumed=place.assumed,
                )
        return Decision(Light.OFF, Cause.BRIGHT, assumed=place.assumed)
    if dark is None:
        return Decision(Light.HOLD, Cause.DARK_UNKNOWN, assumed=place.assumed)
    # Rule 13: the wish of the day phase.
    return Decision(Light.ON, Cause.DARK, assumed=place.assumed)
