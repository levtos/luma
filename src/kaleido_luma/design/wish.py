"""Light wish. L0.3 delivers the neutral wish and the choice of its basis.

Brightness profiles, Kelvin definitions and the winner per lamp follow with L1.1.
"""

from dataclasses import dataclass
from enum import StrEnum

from kaleido_luma.quality import Behaviour, Resolution
from kaleido_luma.settings import Settings


@dataclass(frozen=True)
class Wish:
    """Colour temperature and brightness. Deliberately without any day phase."""

    kelvin: int
    brightness_percent: int


class WishBasis(StrEnum):
    PHASE = "phase"  # the current valid day phase
    LAST_VALID_PHASE = "last_valid_phase"  # a lamp that newly switches on
    NEUTRAL = "neutral"  # no phase has ever been valid


def neutral_wish(settings: Settings) -> Wish:
    """Start wish when no valid day phase exists: 4000 K at 50 % by default (R12).

    Luma invents no substitute phase; the neutral wish stands on its own.
    """
    return Wish(settings.neutral_kelvin, settings.neutral_brightness_percent)


def choose_basis(day_phase: Resolution) -> WishBasis:
    """Decide on which basis a lamp that has to switch on gets its wish.

    Lamps that already burn are not touched by an unclear phase; that is the
    caller's concern (quality matrix, behaviour ``keep`` for burning light).
    """
    if day_phase.rule != "day_phase_wish" or day_phase.input != "day_phase":
        raise ValueError("The wish basis follows only from the day phase")
    if day_phase.behaviour is Behaviour.USE:
        return WishBasis.PHASE
    if day_phase.behaviour is Behaviour.LAST_VALID_THEN_NEUTRAL:
        return (
            WishBasis.NEUTRAL if day_phase.value is None else WishBasis.LAST_VALID_PHASE
        )
    raise ValueError("Unexpected behaviour for the day phase")
