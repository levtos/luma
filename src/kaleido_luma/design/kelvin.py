"""The value of a Kelvin definition at a point in time (LH §4.4).

A ramp and a swing are anchored on the start of the day phase. Both change in
steps, so Luma only needs one deadline for the next step and no timer of its own.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Final

from kaleido_luma.settings import Tone

RAMP_STEPS: Final = 20
RAMP_MINIMUM_STEP_S: Final = 30


@dataclass(frozen=True)
class ToneNow:
    kelvin: int
    transition_s: int | None = None
    next_change: datetime | None = None


@dataclass(frozen=True)
class RampNow:
    value: int
    transition_s: int | None = None
    next_change: datetime | None = None


def ramp_at(
    first: int,
    last: int,
    duration_s: int,
    start: datetime,
    now: datetime,
    steps: int = RAMP_STEPS,
) -> RampNow:
    """A directed ramp from ``start``, in steps with one deadline each."""
    elapsed = max(0, int((now - start).total_seconds()))
    step = max(RAMP_MINIMUM_STEP_S, duration_s // steps)
    index = elapsed // step
    done = min(index * step, duration_s)
    if done >= duration_s:
        return RampNow(last)
    return RampNow(
        first + (last - first) * done // duration_s,
        min(step, duration_s - done),
        start + timedelta(seconds=(index + 1) * step),
    )


def tone_at(
    tone: Tone, start: datetime | None, now: datetime, steps: int = RAMP_STEPS
) -> ToneNow:
    """Kelvin now. Without a known phase start a definition cannot move."""
    if tone.kind == "static":
        return ToneNow(tone.kelvin)
    if start is None:
        return ToneNow(tone.to_kelvin if tone.kind == "ramp" else tone.from_kelvin)
    if tone.kind == "swing":
        elapsed = max(0, int((now - start).total_seconds()))
        index = elapsed // tone.interval_s
        return ToneNow(
            tone.from_kelvin if index % 2 == 0 else tone.to_kelvin,
            tone.transition_s,
            start + timedelta(seconds=(index + 1) * tone.interval_s),
        )
    ramp = ramp_at(tone.from_kelvin, tone.to_kelvin, tone.duration_s, start, now, steps)
    return ToneNow(ramp.value, ramp.transition_s, ramp.next_change)
