"""Luma: light plugin for Kaleido.

``evaluate`` is the only entry point (design D1). It has no I/O, clock, randomness
or global state. Until the setup is complete (``setup_complete``) it gives no
desired state at all (lastenheft §7.1, §13 no. 2). The rule chain follows from L1.
"""

from datetime import datetime

from kaleido_sdk import Document, Evaluation, Feedback, Inputs

from kaleido_luma import explain
from kaleido_luma.settings import read_settings
from kaleido_luma.state import load_state


def evaluate(
    inputs: Inputs,
    configuration: Document,
    state: Document,
    now: datetime,
    feedback: tuple[Feedback, ...],
) -> Evaluation:
    settings = read_settings(configuration)
    current = load_state(state)
    if not settings.setup_complete:
        # No rule, no action, no deadline. Feedback and inputs are ignored: an open
        # setup must never send anything on its own. Explicitly triggered test
        # actions are possible only after Kaleido can carry them (design B7).
        return Evaluation(
            desired={},
            reasons=(explain.setup_open(),),
            due_at=None,
            state=current.to_document(),
        )
    return Evaluation(
        desired={},
        reasons=(explain.idle(),),
        due_at=None,
        state=current.to_document(),
    )
