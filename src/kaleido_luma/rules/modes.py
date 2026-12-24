"""Modes Prisma decides and Luma turns into light (LH §5.1, design §3)."""

from datetime import datetime

from kaleido_sdk import InputRef, Inputs

from kaleido_luma.facts import read_fact
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.settings import Settings


def active_since(
    inputs: Inputs,
    settings: Settings,
    rule: str,
    input_name: str,
    ref: InputRef,
    since: datetime | None,
    now: datetime,
) -> datetime | None:
    """Since when a mode is on, or ``None``.

    ``since`` is the stored start. It stays while the truth stays on, and the
    quality matrix decides whether an unclear value keeps the mode.
    """
    fact = read_fact(inputs, ref)
    result = resolve(rule, input_name, fact, settings)
    if result.behaviour is Behaviour.USE:
        if result.value is not True:
            return None
        return since or fact.since or now
    return since if result.behaviour is Behaviour.KEEP else None
