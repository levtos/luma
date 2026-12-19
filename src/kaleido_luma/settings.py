"""Typed view on the plugin configuration (design §5.3).

The defaults here must equal the defaults in ``manifest.json``; a contract test
checks that. Kaleido validates the configuration against the JSON schema, so this
module only narrows types and still refuses anything unexpected.
"""

from dataclasses import dataclass
from typing import Final, Literal

from kaleido_sdk import Document

type UnknownPresence = Literal["present", "away"]

DEFAULT_SETUP_COMPLETE: Final = False
DEFAULT_UNKNOWN_PRESENCE: Final[UnknownPresence] = "present"
UNKNOWN_PRESENCE_VALUES: Final[tuple[UnknownPresence, ...]] = ("present", "away")


@dataclass(frozen=True)
class Settings:
    setup_complete: bool = DEFAULT_SETUP_COMPLETE
    unknown_presence: UnknownPresence = DEFAULT_UNKNOWN_PRESENCE


def read_settings(configuration: Document) -> Settings:
    """Build typed settings. A missing key takes its default (design D10)."""
    setup_complete = configuration.get("setup_complete", DEFAULT_SETUP_COMPLETE)
    if type(setup_complete) is not bool:
        raise ValueError("setup_complete must be a boolean")
    presence = configuration.get("unknown_presence", DEFAULT_UNKNOWN_PRESENCE)
    for allowed in UNKNOWN_PRESENCE_VALUES:
        if presence == allowed:
            return Settings(setup_complete, allowed)
    raise ValueError("unknown_presence must be 'present' or 'away'")
