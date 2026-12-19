"""Turn the Kaleido field envelope into typed facts (design §3.3 step 1).

Luma never computes freshness itself. It only maps the status that Prisma and
Kaleido deliver onto the five usability levels of the quality matrix (§7).
"""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from kaleido_sdk import FieldValue, InputRef, Inputs


class Usability(StrEnum):
    VALID = "valid"
    HELD = "held"
    STALE = "stale"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


@dataclass(frozen=True)
class Fact:
    ref: InputRef
    usability: Usability
    value: object = None
    since: datetime | None = None


def _usability(envelope: FieldValue | None) -> Usability:
    if envelope is None:
        return Usability.UNKNOWN
    match envelope.status:
        case "valid":
            return Usability.VALID
        case "held":
            return Usability.HELD
        case "stale":
            return Usability.STALE
        case "not_applicable":
            return Usability.NOT_APPLICABLE
        # "unresolved" and every status this code does not know are unclear.
        case _:
            return Usability.UNKNOWN


def read_fact(inputs: Inputs, ref: InputRef) -> Fact:
    """A missing field is unknown. Never replace a value by a made-up one."""
    envelope = inputs.get(ref.contract, {}).get(ref.field)
    usability = _usability(envelope)
    if envelope is None or usability is Usability.UNKNOWN:
        return Fact(ref, usability)
    return Fact(ref, usability, envelope.value, envelope.since)
