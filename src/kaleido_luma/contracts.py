"""Logical Prisma contract and field names Luma reads (design §6.1, G2).

Prisma contracts carry freely chosen names, but a Kaleido manifest lists its inputs
in advance. Luma therefore fixes one name per truth and Benni creates the
contracts in Prisma under these names. Lamps are different: they are selected in
the configuration (``resources``) and are never listed here.

Field names follow Prisma 1.3.0 (``day.phase``, the light group type and
``resource.light``).
Luma reads no contract type that Prisma does not offer.
"""

from typing import Final

from kaleido_sdk import InputRef

MAIN_PHASES: Final = ("morning", "day", "evening", "night")
# Detail phase -> main phase (LH §5.0, M9.2: 3-4-4-1).
DETAIL_PHASES: Final = {
    "early_morning": "morning",
    "morning": "morning",
    "late_morning": "morning",
    "forenoon": "day",
    "midday": "day",
    "afternoon": "day",
    "late_afternoon": "day",
    "early_evening": "evening",
    "evening": "evening",
    "late_evening": "evening",
    "early_night": "evening",
    "night": "night",
}

# Light groups of Prisma. Twelve slots, see design §5.4.
GROUP_SLOTS: Final = tuple(f"lightgroup.slot_{number:02d}" for number in range(1, 13))


def _ref(contract: str, field: str) -> InputRef:
    return InputRef(contract=contract, field=field)


DAY_PHASE_VALUE: Final = _ref("day.phase", "value")
DAY_PHASE_MAIN: Final = _ref("day.phase", "main")
DAY_PHASE_START: Final = _ref("day.phase", "start")


def group_members(slot: str) -> InputRef:
    return _ref(slot, "members")


INPUT_REFS: Final = (
    DAY_PHASE_VALUE,
    DAY_PHASE_MAIN,
    DAY_PHASE_START,
    *(group_members(slot) for slot in GROUP_SLOTS),
)
