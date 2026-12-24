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


def tone_at(tone: Tone, start: datetime | None, now: datetime) -> ToneNow:
    """Kelvin now. Without a known phase start a definition cannot move."""
    if tone.kind == "static":
        return ToneNow(tone.kelvin)
    if start is None:
        return ToneNow(tone.to_kelvin if tone.kind == "ramp" else tone.from_kelvin)
    elapsed = max(0, int((now - start).total_seconds()))
    if tone.kind == "swing":
        index = elapsed // tone.interval_s
        return ToneNow(
            tone.from_kelvin if index % 2 == 0 else tone.to_kelvin,
            tone.transition_s,
            start + timedelta(seconds=(index + 1) * tone.interval_s),
        )
    step = max(RAMP_MINIMUM_STEP_S, tone.duration_s // RAMP_STEPS)
    index = elapsed // step
    done = min(index * step, tone.duration_s)
    if done >= tone.duration_s:
        return ToneNow(tone.to_kelvin)
    change = (tone.to_kelvin - tone.from_kelvin) * done // tone.duration_s
    return ToneNow(
        tone.from_kelvin + change,
        min(step, tone.duration_s - done),
        start + timedelta(seconds=(index + 1) * step),
    )
