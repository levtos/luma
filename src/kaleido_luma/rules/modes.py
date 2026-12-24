"""Modes Prisma decides and Luma turns into light (LH §5.1, design §3)."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from kaleido_sdk import InputRef, Inputs

from kaleido_luma import contracts
from kaleido_luma.facts import read_fact
from kaleido_luma.quality import Behaviour, resolve
from kaleido_luma.settings import Settings
from kaleido_luma.state import Departure

# Stored name (also the input of the quality matrix), rule and truth of each mode.
MODES: tuple[tuple[str, str, InputRef], ...] = (
    ("work_light", "work_light", contracts.WORK_LIGHT),
    ("call_active", "call_light", contracts.CALL_ACTIVE),
    ("private_time", "private_time", contracts.PRIVATE_TIME),
    ("date_time", "private_time", contracts.DATE_TIME),
    ("homeoffice", "homeoffice", contracts.HOMEOFFICE),
)


@dataclass(frozen=True)
class Modes:
    since: Mapping[str, datetime]  # what is on, to be stored
    work: bool = False
    call: bool = False
    private: bool = False  # Private Time or a date
    homeoffice: bool = False


def read_modes(
    inputs: Inputs,
    settings: Settings,
    previous: Mapping[str, datetime],
    departure: Departure | None,
    now: datetime,
) -> Modes:
    since = {}
    for name, rule, ref in MODES:
        started = active_since(
            inputs, settings, rule, name, ref, previous.get(name), now
        )
        if started is not None:
            since[name] = started
    work = since.get("work_light")
    return Modes(
        since,
        # Leaving ends it (R28). Prisma does not, so an older one no longer counts.
        work=work is not None and (departure is None or work > departure.at),
        call="call_active" in since,
        private="private_time" in since or "date_time" in since,
        homeoffice="homeoffice" in since,
    )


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
