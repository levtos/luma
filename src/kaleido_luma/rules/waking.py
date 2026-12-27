"""Waking light (LH §5.5, R2, R7). It ignores "Raum dunkel": it is meant to wake.

It runs while Prisma says "waking" and Benni is at home, anchored on the stable
start of waking, so a restart continues where it is. Once awake, the normal rules
take over directly; a waking lamp they do not want lit goes out.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import read_fact
from kaleido_luma.observations import Lamp
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.rules.manual import Protection
from kaleido_luma.settings import Settings
from kaleido_luma.state import WakeLight


def start_of_waking(
    inputs: Inputs, settings: Settings, previous: WakeLight | None, now: datetime
) -> datetime | None:
    """When the running waking began; ``None`` if Benni is not waking."""
    fact = read_fact(inputs, contracts.SLEEP_VALUE)
    state = resolve("waking", "sleep_state", fact, settings)
    known = None if previous is None else previous.start
    if state.behaviour is Behaviour.KEEP:
        return known  # unclear: what runs goes on, nothing new starts
    if state.behaviour is not Behaviour.USE or state.value != "waking":
        return None
    since = resolve("waking", "sleep_transition", fact, settings)
    started = fact.since if since.behaviour is Behaviour.USE else None
    return started or known or now


@dataclass(frozen=True)
class Waking:
    state: WakeLight | None = None
    lit: frozenset[str] = frozenset()  # get the waking light now
    off: frozenset[str] = frozenset()  # back from it, to be switched off


def play(
    settings: Settings,
    start: datetime | None,
    previous: WakeLight | None,
    lamps: Mapping[str, Lamp],
    blocked: Mapping[str, Protection],
    held_off: frozenset[str],
    normal: frozenset[str],
) -> Waking:
    """The waking lamps while ``start`` is set, otherwise the way back.

    ``normal`` are the lamps the other rules want lit in this evaluation.
    """
    before = frozenset() if previous is None else previous.lamps
    if start is not None:
        lit = frozenset(
            name
            for name in settings.waking_lamps
            if (lamp := lamps.get(name)) is not None
            and name not in settings.hallway_lamps  # they follow motion only
            and lamp.on is not None
            and lamp.reachable
            and (lamp.switch_only or lamp.modes is not None)
            and name not in blocked
            and name not in held_off
        )
        return Waking(WakeLight(start, before | lit), lit)

    left: set[str] = set()
    off: set[str] = set()
    for name in before:
        lamp = lamps.get(name)
        if lamp is None or blocked.get(name) is Protection.MANUAL:
            continue
        # Lit by the normal rules: they change it directly, without off and on.
        if name in normal or lamp.on is False:
            continue
        left.add(name)
        if lamp.on and lamp.reachable and name not in blocked:
            off.add(name)
    remaining = WakeLight(None, frozenset(left)) if left else None
    return Waking(remaining, off=frozenset(off))
