"""Rule IDs and reasons (design §3.1). Base of the later "Warum" view.

A rule name is at the same time its rule ID in journal, replay and the view.
Messages are German user text (Du-Form) and never contain private values.
"""

from collections.abc import Iterable
from datetime import datetime
from typing import Final

from kaleido_sdk import Reason

from kaleido_luma.facts import Usability
from kaleido_luma.quality import RULES, describe
from kaleido_luma.settings import Settings

RULE_IDLE: Final = "idle"
RULE_SETUP_OPEN: Final = "setup_open"
RULE_NEUTRAL_WISH: Final = "neutral_wish"

# Reasons that belong to no chain rule, plus the ID of every rule of the matrix.
GENERAL_RULE_IDS: Final[tuple[str, ...]] = (
    RULE_IDLE,
    RULE_SETUP_OPEN,
    RULE_NEUTRAL_WISH,
)
RULE_IDS: Final[tuple[str, ...]] = GENERAL_RULE_IDS + tuple(rule.id for rule in RULES)


def reason(rule_id: str, message: str) -> Reason:
    """Only known rule IDs reach journal, replay and the "Warum" view."""
    if rule_id not in RULE_IDS:
        raise ValueError(f"Unknown rule ID {rule_id!r}")
    return Reason(rule_id=rule_id, message=message)


def idle() -> Reason:
    return reason(RULE_IDLE, "Luma wünscht gerade kein Licht.")


def setup_open() -> Reason:
    return reason(
        RULE_SETUP_OPEN,
        "Die Einrichtung ist nicht abgeschlossen: Luma wertet keine Regeln aus "
        "und sendet nichts von selbst.",
    )


def neutral_wish(settings: Settings) -> Reason:
    return reason(
        RULE_NEUTRAL_WISH,
        "Es gibt noch nie eine gültige Tagesphase: Luma nimmt den neutralen Wunsch "
        f"{settings.neutral_kelvin} K bei {settings.neutral_brightness_percent} %.",
    )


def quality(rule_id: str, input_name: str, usability: Usability) -> Reason:
    """Why a rule treats an input the way it does, straight from the matrix."""
    return reason(rule_id, describe(rule_id, input_name, usability))


def next_deadline(deadlines: Iterable[datetime | None]) -> datetime | None:
    """Earliest open deadline for ``due_at``; ``None`` when nothing is open."""
    open_deadlines = [deadline for deadline in deadlines if deadline is not None]
    if any(deadline.tzinfo is None for deadline in open_deadlines):
        raise ValueError("Deadlines need a time zone")
    return min(open_deadlines, default=None)
