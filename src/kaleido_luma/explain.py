"""Rule IDs and reasons (design §3.1). Base of the later "Warum" view.

A rule name is at the same time its rule ID in journal, replay and the view.
Messages are German user text (Du-Form) and never contain private values.
"""

from collections.abc import Iterable
from datetime import datetime
from typing import Final

from kaleido_sdk import Document, Reason

from kaleido_luma.design.wish import DayPhase, Plan, Protection, WishBasis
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


PHASE_NAMES: Final = {
    "early_morning": "Frühmorgen",
    "morning": "Morgen",
    "late_morning": "Spätmorgen",
    "forenoon": "Vormittag",
    "midday": "Mittag",
    "afternoon": "Nachmittag",
    "late_afternoon": "später Nachmittag",
    "early_evening": "früher Abend",
    "evening": "Abend",
    "late_evening": "Spätabend",
    "early_night": "frühe Nacht",
    "night": "Nacht",
}


def reason(rule_id: str, message: str, need: Document | None = None) -> Reason:
    """Only known rule IDs reach journal, replay and the "Warum" view."""
    if rule_id not in RULE_IDS:
        raise ValueError(f"Unknown rule ID {rule_id!r}")
    return Reason(rule_id=rule_id, message=message, need=need)


def _lamps(lamps: Iterable[str]) -> Document:
    return {"lamps": [*sorted(lamps)]}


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


def _day_phase(day: DayPhase, settings: Settings) -> Reason:
    if day.phase is None:
        return neutral_wish(settings)
    name = PHASE_NAMES[day.phase.detail]
    need: Document = {"phase": day.phase.detail}
    if day.basis is WishBasis.PHASE:
        return reason(
            "day_phase_wish", f"Helligkeit und Farbton folgen der Phase {name}.", need
        )
    return reason(
        "day_phase_wish",
        "Die Tagesphase ist unklar: Brennendes Licht bleibt, neues nimmt die "
        f"letzte gültige Phase ({name}).",
        need,
    )


def wish(plan: Plan, day: DayPhase, settings: Settings) -> list[Reason]:
    """Reasons for the light wish. Nothing to say if no lamp is concerned."""
    reasons: list[Reason] = []
    if plan.concerns_light:
        reasons.append(_day_phase(day, settings))
    if plan.ties:
        reasons.append(
            reason(
                "group_release",
                "Lampen liegen in gleich großen Gruppen: Es gilt die eingestellte "
                "Reihenfolge. Du kannst sie in den Einstellungen ändern.",
                {"groups": [[*pair] for pair in plan.ties]},
            )
        )
    by_cause: dict[Protection, list[str]] = {}
    for lamp, cause in plan.protected.items():
        by_cause.setdefault(cause, []).append(lamp)
    for cause, rule_id, message in (
        (
            Protection.UNCLEAR,
            "execution",
            "Nicht erreichbar oder Ist unklar: Luma tut an diesen Lampen nichts.",
        ),
        (
            Protection.CAPABILITY,
            "device_limits",
            "Fähigkeiten unbekannt: Luma tut an diesen Lampen nichts.",
        ),
        (
            Protection.GROUP,
            "group_release",
            "Eine Lichtgruppe ist nicht lesbar: Ihre Lampen bleiben unberührt.",
        ),
    ):
        if lamps := by_cause.get(cause):
            reasons.append(reason(rule_id, message, _lamps(lamps)))
    if plan.unselected:
        reasons.append(
            reason(
                "group_release",
                "Eine Lichtgruppe enthält Lampen, die nicht für Luma ausgewählt sind.",
                _lamps(plan.unselected),
            )
        )
    if plan.clamped:
        reasons.append(
            reason(
                "device_limits",
                "Der Farbton ist auf den Bereich der Lampe begrenzt.",
                _lamps(plan.clamped),
            )
        )
    return reasons


def quality(rule_id: str, input_name: str, usability: Usability) -> Reason:
    """Why a rule treats an input the way it does, straight from the matrix."""
    return reason(rule_id, describe(rule_id, input_name, usability))


def next_deadline(deadlines: Iterable[datetime | None]) -> datetime | None:
    """Earliest open deadline for ``due_at``; ``None`` when nothing is open."""
    open_deadlines = [deadline for deadline in deadlines if deadline is not None]
    if any(deadline.tzinfo is None for deadline in open_deadlines):
        raise ValueError("Deadlines need a time zone")
    return min(open_deadlines, default=None)
