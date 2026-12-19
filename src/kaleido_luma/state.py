"""Durable domain state (design §4).

Every top-level key is one row in ``plugin_state`` and changes only on a domain
change (D7). L0.2 stores nothing but the format revision.
"""

from dataclasses import dataclass
from typing import Final

from kaleido_sdk import Document

STATE_REVISION: Final = 1


@dataclass(frozen=True)
class State:
    revision: int = STATE_REVISION

    def to_document(self) -> Document:
        return {"revision": self.revision}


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
    return State()
