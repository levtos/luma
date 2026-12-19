"""Luma: light plugin for Kaleido.

``evaluate`` is the only entry point (design D1). It has no I/O, clock, randomness
or global state. L0.2 delivers the empty evaluation: no light wish, no action.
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
    read_settings(configuration)
    current = load_state(state)
    return Evaluation(
        desired={},
        reasons=(explain.idle(),),
        due_at=None,
        state=current.to_document(),
    )
