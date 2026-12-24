"""Durable domain state (design §4).

Every top-level key is one row in ``plugin_state`` and changes only on a domain
change (D7). Keys that hold nothing are left out, so an unused feature writes
nothing. New keys are additive: an older document without them stays valid.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Final

from kaleido_sdk import Document

from kaleido_luma.observations import Phase, aware

STATE_REVISION: Final = 1


@dataclass(frozen=True)
class State:
    revision: int = STATE_REVISION
    # Last valid day phase, used only when light has to come on (LH §5.0).
    last_phase: Phase | None = None
    # Lamps of each light group as last read, to protect them if a group fails.
    members: Mapping[str, frozenset[str]] = field(default_factory=dict)

    def to_document(self) -> Document:
        document: Document = {"revision": self.revision}
        if self.last_phase is not None:
            phase: Document = {
                "main": self.last_phase.main,
                "detail": self.last_phase.detail,
            }
            if self.last_phase.start is not None:
                phase["start"] = self.last_phase.start.isoformat()
            document["last_phase"] = phase
        if self.members:
            document["members"] = {
                slot: [*sorted(lamps)] for slot, lamps in self.members.items()
            }
        return document


def _phase(value: object) -> Phase | None:
    if value is None:
        return None
    if isinstance(value, dict):
        main, detail = value.get("main"), value.get("detail")
        if isinstance(main, str) and isinstance(detail, str):
            return Phase(detail, main, aware(value.get("start")))
    raise ValueError("State has an invalid last phase")


def _members(value: object) -> dict[str, frozenset[str]]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("State has invalid group members")
    members: dict[str, frozenset[str]] = {}
    for slot, lamps in value.items():
        if not isinstance(lamps, list):
            raise ValueError("State has invalid group members")
        members[slot] = frozenset(str(lamp) for lamp in lamps)
    return members


def load_state(document: Document) -> State:
    """Check the stored state and convert it forward to the current revision.

    An empty document is a fresh installation. A newer revision than this code
    knows is never guessed at: the evaluation fails and Kaleido reports a fault.
    """
    if not document:
        return State()
    revision = document.get("revision")
    if type(revision) is not int or revision < 1:
        raise ValueError("State revision is missing or invalid")
    if revision > STATE_REVISION:
        raise ValueError("State was written by a newer Luma version")
    # Older revisions are converted forward here once they exist.
    return State(
        last_phase=_phase(document.get("last_phase")),
        members=_members(document.get("members")),
    )
