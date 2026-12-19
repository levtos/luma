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
DEFAULT_NEUTRAL_KELVIN: Final = 4000
DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT: Final = 50
KELVIN_RANGE: Final = (1000, 10000)
BRIGHTNESS_PERCENT_RANGE: Final = (1, 100)


@dataclass(frozen=True)
class Settings:
    setup_complete: bool = DEFAULT_SETUP_COMPLETE
    unknown_presence: UnknownPresence = DEFAULT_UNKNOWN_PRESENCE
    neutral_kelvin: int = DEFAULT_NEUTRAL_KELVIN
    neutral_brightness_percent: int = DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT


def _integer(value: object, name: str, bounds: tuple[int, int]) -> int:
    # JSON Schema integers include numbers such as 4000.0.
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if type(value) is not int or not bounds[0] <= value <= bounds[1]:
        raise ValueError(
            f"{name} must be a whole number from {bounds[0]} to {bounds[1]}"
        )
    return value


def read_settings(configuration: Document) -> Settings:
    """Build typed settings. A missing key takes its default (design D10)."""
    setup_complete = configuration.get("setup_complete", DEFAULT_SETUP_COMPLETE)
    if type(setup_complete) is not bool:
        raise ValueError("setup_complete must be a boolean")

    presence = configuration.get("unknown_presence", DEFAULT_UNKNOWN_PRESENCE)
    unknown_presence = next(
        (allowed for allowed in UNKNOWN_PRESENCE_VALUES if presence == allowed), None
    )
    if unknown_presence is None:
        raise ValueError("unknown_presence must be 'present' or 'away'")

    neutral = configuration.get("neutral_wish", {})
    if not isinstance(neutral, dict) or not neutral.keys() <= {
        "kelvin",
        "brightness_percent",
    }:
        raise ValueError(
            "neutral_wish must be an object with kelvin and brightness_percent"
        )
    return Settings(
        setup_complete,
        unknown_presence,
        _integer(neutral.get("kelvin", DEFAULT_NEUTRAL_KELVIN), "kelvin", KELVIN_RANGE),
        _integer(
            neutral.get("brightness_percent", DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT),
            "brightness_percent",
            BRIGHTNESS_PERCENT_RANGE,
        ),
    )
