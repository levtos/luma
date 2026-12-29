"""Desired against actual: send, wait or leave it (design §3.3 step 9, R36).

A lamp gets an action only for a new goal, or after transition and waiting time of
the last one have passed and the actual state still differs. Retries are limited;
an unknown outcome is never repeated blindly. While Kaleido holds a lamp after an
unknown outcome, Luma releases the hold only on a newer observation.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Final

from kaleido_sdk import Action, Desired, Document, Guard, ReleaseGuard, Resource

from kaleido_luma.design.colour import kelvin_to_xy
from kaleido_luma.design.wish import Target
from kaleido_luma.observations import Lamp
from kaleido_luma.settings import Settings
from kaleido_luma.state import Attempt, Goal

# Lamps report mireds, so a sent Kelvin value comes back slightly different.
KELVIN_TOLERANCE: Final = 100


@dataclass(frozen=True)
class Step:
    desired: Mapping[str, Desired]
    attempts: Mapping[str, Attempt]
    releases: tuple[ReleaseGuard, ...] = ()
    deadline: datetime | None = None
    gave_up: tuple[str, ...] = ()
    held: tuple[str, ...] = ()  # Kaleido holds these until a newer observation


def reached(lamp: Lamp, goal: Goal, tolerance_percent: int) -> bool:
    """Power, brightness and white tone match; unreported values cannot differ."""
    if lamp.on is not goal.on:
        return False
    if not goal.on or lamp.switch_only:
        return True
    if goal.brightness_percent is not None and lamp.brightness is not None:
        actual = lamp.brightness * 100 / 255
        if abs(actual - goal.brightness_percent) > tolerance_percent:
            return False
    if goal.xy is not None:
        return True
    if goal.kelvin is not None and lamp.colour_temperature and lamp.kelvin:
        return abs(lamp.kelvin - goal.kelvin) <= KELVIN_TOLERANCE
    return True


def _unverifiable(lamp: Lamp, goal: Goal) -> bool:
    """No lamp reports its colour: only Luma's own send proves it. The same holds
    for white on a pure colour lamp, which reports no Kelvin."""
    if goal.on and goal.xy is not None:
        return True
    return bool(goal.on and goal.kelvin and lamp.colour and not lamp.colour_temperature)


def _transition(lamp: Lamp, target: Target, settings: Settings) -> float | None:
    if not lamp.transition:
        return None
    if not target.on:
        return target.transition_s or settings.switch_off_s
    if not lamp.on:
        own = target.switch_on_s
        return settings.switch_on_s if own is None else own
    return settings.change_s if target.transition_s is None else target.transition_s


def _action(lamp: Lamp, goal: Goal, transition: float | None) -> Action:
    data: Document = {}
    if lamp.template == "light":
        if goal.on and not lamp.switch_only:
            if goal.brightness_percent is not None:
                data["brightness"] = max(1, (goal.brightness_percent * 255 + 50) // 100)
            if goal.xy is not None:
                data["xy_color"] = [*goal.xy]
            elif goal.kelvin is not None and lamp.colour_temperature:
                data["color_temp_kelvin"] = goal.kelvin
            elif goal.kelvin is not None and lamp.colour:
                data["xy_color"] = [*kelvin_to_xy(goal.kelvin)]
        if transition is not None:
            data["transition"] = transition
    service = f"{lamp.template}.turn_{'on' if goal.on else 'off'}"
    return Action(service=service, data=data)


def _releasable(guard: Guard, resource: Resource | None) -> bool:
    return (
        resource is not None
        and resource.binding_ref == guard.binding_ref
        and resource.observation_ref != guard.observation_ref
        and resource.observed_at > guard.after
    )


def apply(
    targets: Mapping[str, Target],
    lamps: Mapping[str, Lamp],
    previous: Mapping[str, Attempt],
    guards: Mapping[str, Guard],
    resources: Mapping[str, Resource],
    settings: Settings,
    now: datetime,
) -> Step:
    """One desired entry per target, with an action only where one is due."""
    desired: dict[str, Desired] = {}
    attempts = dict(previous)
    releases: list[ReleaseGuard] = []
    deadlines: list[datetime] = []
    gave_up: list[str] = []
    held: list[str] = []

    for lamp_id, target in sorted(targets.items()):
        lamp = lamps[lamp_id]
        goal = Goal(target.on, target.brightness_percent, target.kelvin, target.xy)
        value = target.value()
        before = previous.get(lamp_id)
        attempt = before if before is not None and before.goal == goal else None
        last_sent = 0 if before is None else before.sent

        # A lamp showing a colour reports no white tone, so white must be sent.
        coloured = before is not None and before.goal.xy is not None and not goal.xy
        if reached(lamp, goal, settings.tolerance_percent) and (
            attempt is not None or not (coloured or _unverifiable(lamp, goal))
        ):
            tries = attempt.tries if attempt else 0
            attempts[lamp_id] = Attempt(goal, last_sent, tries, None, True)
            desired[lamp_id] = Desired(value=value)
            continue

        tries = 1
        if attempt is not None and not attempt.done:
            request = f"{attempt.sent}:{attempt.tries}"
            if attempt.until is not None and now < attempt.until:
                desired[lamp_id] = Desired(value=value, request_id=request)
                deadlines.append(attempt.until)
                continue
            if attempt.tries > settings.retries:
                attempts[lamp_id] = Attempt(goal, attempt.sent, attempt.tries)
                desired[lamp_id] = Desired(value=value)
                gave_up.append(lamp_id)
                continue
            tries = attempt.tries + 1

        if guard := guards.get(lamp_id):
            desired[lamp_id] = Desired(value=value)
            resource = resources.get(lamp_id)
            if resource is not None and _releasable(guard, resource):
                releases.append(
                    ReleaseGuard(
                        resource=lamp_id,
                        attempt_id=guard.attempt_id,
                        binding_ref=guard.binding_ref,
                        observation_ref=resource.observation_ref,
                    )
                )
                deadlines.append(now + timedelta(seconds=1))  # send right after
            else:
                held.append(lamp_id)
            continue

        # Kaleido refuses a reused request ID, so it only ever moves forward.
        sent = max(int(now.timestamp() * 1000), last_sent + 1)
        transition = _transition(lamp, target, settings)
        until = now + timedelta(seconds=(transition or 0) + settings.retry_after_s)
        attempts[lamp_id] = Attempt(goal, sent, tries, until)
        desired[lamp_id] = Desired(
            value=value,
            action=_action(lamp, goal, transition),
            request_id=f"{sent}:{tries}",
        )
        deadlines.append(until)

    return Step(
        desired,
        attempts,
        tuple(releases),
        min(deadlines, default=None),
        tuple(gave_up),
        tuple(held),
    )
