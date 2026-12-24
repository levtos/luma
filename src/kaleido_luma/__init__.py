"""Luma: light plugin for Kaleido.

``evaluate`` is the only entry point (design D1). It has no I/O, clock, randomness
or global state. Until the setup is complete (``setup_complete``) it gives no
desired state at all (lastenheft §7.1, §13 no. 2). The steps follow design §3.3.
"""

from datetime import datetime

from kaleido_sdk import Document, Evaluation, Execution, Feedback, Inputs

from kaleido_luma import execution, explain
from kaleido_luma.design import wish
from kaleido_luma.design.wish import Target
from kaleido_luma.observations import read_lamps, read_phase
from kaleido_luma.rules import areas, chain, gates, manual, media, sleep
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

    # Steps of design §3.3: facts, bounds, events, chain, lamps, design, output.
    fact, phase = read_phase(inputs)
    lamps = read_lamps(inputs, settings.lamps)
    place = gates.presence(inputs, settings)
    departure = gates.departure(inputs, settings, current.departure)
    asleep = sleep.update(inputs, settings, current.sleep, place, lamps.values(), now)
    hands = manual.update(
        current.exceptions,
        current.reset_at,
        (asleep.entered_at, gates.really_away(inputs, settings)),
        lamps.values(),
    )
    bath = areas.bathroom(
        inputs, settings, place, lamps.values(), current.bathroom, now
    )
    living = [x for x in lamps.values() if x.id not in settings.bathroom_lamps]
    burn = gates.burning_since(current.burn, living, now)
    playing = media.read_media(inputs, settings, current.media, now)
    decision = chain.decide(
        place,
        departure,
        gates.room_dark(inputs, settings),
        asleep.episode is not None and asleep.episode.active,
        burn,
        settings.glow_s,
        settings.minimum_burn_s,
        now,
        playing,
        settings.change_s,
        settings.pause_percent,
    )

    day = wish.day_phase(fact, phase, current.last_phase, settings)
    groups = wish.read_groups(inputs, settings, current.members)
    plan = wish.plan(
        settings,
        day,
        groups,
        lamps,
        now,
        decision,
        hands.blocked,
        frozenset() if asleep.episode is None else asleep.episode.pending,
    )

    hard_off = frozenset() if asleep.episode is None else asleep.episode.pending
    # The bathroom has its own chain: only the sleep hard off reaches in there.
    targets = {
        lamp: target
        for lamp, target in plan.targets.items()
        if lamp not in settings.bathroom_lamps or lamp in hard_off
    } | {lamp: Target(False) for lamp in bath.off}
    step = execution.apply(
        targets,
        lamps,
        {
            lamp: attempt
            for lamp, attempt in current.execution.items()
            if lamp in lamps and (lamp in targets or lamp not in hands.exceptions)
        },
        getattr(inputs, "guards", {}),
        getattr(inputs, "resources", {}),
        settings,
        now,
    )
    refused = sorted(
        item.resource for item in feedback if item.execution is not Execution.SENT
    )
    reasons = []
    if settings.groups or hard_off:  # without light groups there is nothing to say
        reasons = explain.chain(decision) + explain.wish(plan, day, decision, settings)
        reasons += explain.media_held(playing.held, decision)
    reasons += explain.bathroom(bath.off)
    reasons += explain.sending(step.gave_up, step.held, refused, step.releases)
    return Evaluation(
        desired=dict(step.desired),
        releases=step.releases,
        reasons=tuple(reasons or [explain.idle()]),
        due_at=explain.next_deadline(
            [
                deadline
                for deadline in (
                    plan.next_change,
                    decision.deadline,
                    step.deadline,
                    bath.deadline,
                    playing.deadline,
                )
                if deadline is not None and deadline > now
            ]
        ),
        state=State(
            last_phase=phase or current.last_phase,
            members=dict(groups.members),
            departure=departure,
            sleep=asleep.episode,
            burn=burn,
            exceptions=hands.exceptions,
            reset_at=hands.reset_at,
            execution=step.attempts,
            bathroom=bath.since,
            media=playing.hold,
        ).to_document(),
    )
