"""Luma: light plugin for Kaleido.

``evaluate`` is the only entry point (design D1). It has no I/O, clock, randomness
or global state. Until the setup is complete (``setup_complete``) it gives no
desired state at all (lastenheft §7.1, §13 no. 2). The steps follow design §3.3.
"""

from datetime import datetime

from kaleido_sdk import Desired, Document, Evaluation, Feedback, Inputs

from kaleido_luma import explain
from kaleido_luma.design import wish
from kaleido_luma.observations import read_lamps, read_phase
from kaleido_luma.settings import read_settings
from kaleido_luma.state import State, load_state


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

    fact, phase = read_phase(inputs)
    day = wish.day_phase(fact, phase, current.last_phase, settings)
    groups = wish.read_groups(inputs, settings, current.members)
    plan = wish.plan(settings, day, groups, read_lamps(inputs, settings.lamps), now)

    reasons = explain.wish(plan, day, settings) or [explain.idle()]
    return Evaluation(
        desired={
            lamp: Desired(value=target.value())
            for lamp, target in sorted(plan.targets.items())
        },
        reasons=tuple(reasons),
        due_at=explain.next_deadline([plan.next_change]),
        state=State(
            last_phase=phase or current.last_phase,
            members=dict(groups.members),
        ).to_document(),
    )
