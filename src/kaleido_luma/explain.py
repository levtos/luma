"""Rule IDs and reasons (design §3.1). Base of the later "Warum" view.

A rule name is at the same time its rule ID in journal, replay and the view.
Messages are German user text (Du-Form) and never contain private values.
"""

from typing import Final

from kaleido_sdk import Reason

RULE_IDLE: Final = "idle"

RULE_IDS: Final[tuple[str, ...]] = (RULE_IDLE,)


def idle() -> Reason:
    return Reason(rule_id=RULE_IDLE, message="Luma wünscht gerade kein Licht.")
