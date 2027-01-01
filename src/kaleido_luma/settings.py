"""Typed view on the plugin configuration (design §5.3).

The defaults here must equal the defaults in ``manifest.json``; a contract test
checks that. Kaleido validates the configuration against the JSON schema and only
fills top-level defaults, so missing keys inside a section are filled here (design
D10) and anything unexpected is still refused.
"""

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Final, Literal

from kaleido_sdk import Document

from kaleido_luma.contracts import (
    DETAIL_PHASES,
    GROUP_SLOTS,
    MAIN_PHASES,
    MEDIA_SOURCES,
)

type UnknownPresence = Literal["present", "away"]
type ToneKind = Literal["static", "ramp", "swing"]
type Parser[T] = Callable[[object, str], T]

DEFAULT_SETUP_COMPLETE: Final = False
DEFAULT_UNKNOWN_PRESENCE: Final[UnknownPresence] = "present"
UNKNOWN_PRESENCE_VALUES: Final[tuple[UnknownPresence, ...]] = ("present", "away")
DEFAULT_NEUTRAL_KELVIN: Final = 4000
DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT: Final = 50
KELVIN_RANGE: Final = (1000, 10000)
BRIGHTNESS_PERCENT_RANGE: Final = (1, 100)
NUDGE_RANGE: Final = (-50, 50)
RAMP_DURATION_RANGE: Final = (60, 14400)
SWING_INTERVAL_RANGE: Final = (30, 3600)
TEMPLATES: Final = ("light", "switch")
MAX_LAMPS: Final = 32
DEFAULT_GLOW_S: Final = 30
DEFAULT_MINIMUM_BURN_S: Final = 900
# Design §5.3: transitions, then a limited number of retries.
DEFAULT_SWITCH_ON_S: Final = 5
DEFAULT_CHANGE_S: Final = 12
DEFAULT_SWITCH_OFF_S: Final = 3
DEFAULT_RETRIES: Final = 2
DEFAULT_RETRY_AFTER_S: Final = 10
DEFAULT_TOLERANCE_PERCENT: Final = 5
# LH §5.7: 3600 s is the upper limit; it can only be set lower.
DEFAULT_BATHROOM_LIMIT_S: Final = 3600
BATHROOM_LIMIT_RANGE: Final = (60, 3600)
GLOW_RANGE: Final = (0, 300)
# Per source; folders and screen colours join in later phases (LH §5.3).
CHOICES: Final = ("standard", "theater")
IMMERSIVE: Final = "immersive"  # colours from the screen
DEFAULT_PAUSE_PERCENT: Final = 20
DEFAULT_PAUSE_DELAY_S: Final = 5
PAUSE_DELAY_RANGE: Final = (0, 60)
# How long a media rule stays while device or playback is unknown (R14).
DEFAULT_MEDIA_HOLD_S: Final = 300
DEFAULT_MEDIA_END_S: Final = 30
MEDIA_HOLD_RANGE: Final = (0, 3600)
MINIMUM_BURN_RANGE: Final = (0, 7200)
MAX_ROOM_CONTROLS: Final = 16
# Brightness of the ceiling light while a mode asks for it (design §5.3, "hell").
DEFAULT_CEILING_PERCENT: Final = 100
# Design §5.3: Private Time and Homeoffice as in the old system (80 and 220 of 255),
# Homeoffice cool white (LH §5.1).
DEFAULT_PRIVATE_PERCENT: Final = 31
PRIVATE_TEMPLATE: Final = "private-time"
DEFAULT_HOMEOFFICE_PERCENT: Final = 86
DEFAULT_HOMEOFFICE_KELVIN: Final = 5000
# Hallway (LH §5.7): auto-off from the end of motion, and a short fade on: a motion
# light that takes the usual 15 s comes too late.
DEFAULT_HALLWAY_OFF_S: Final = 120
HALLWAY_OFF_RANGE: Final = (10, 3600)
DEFAULT_HALLWAY_ON_S: Final = 1
HALLWAY_ON_RANGE: Final = (0, 30)
# Night path (LH §5.4): warm and very dim; 3 min without motion, 20 s after the way
# there, 60 s for the way back, over after 30 min at the latest.
NIGHT_PATH_TIMES: Final[Mapping[str, tuple[int, tuple[int, int]]]] = MappingProxyType(
    {
        "out_s": (180, (30, 900)),
        "follow_s": (20, (0, 120)),
        "back_s": (60, (10, 600)),
        "max_s": (1800, (300, 7200)),
    }
)
DEFAULT_NIGHT_PATH_PERCENT: Final = 5
DEFAULT_NIGHT_PATH_TONE_KELVIN: Final = 2200
# Waking light (LH §5.5, R7): tone and brightness rise over 30 min by default.
DEFAULT_WAKING_FROM_KELVIN: Final = 2000
DEFAULT_WAKING_TO_KELVIN: Final = 4000
DEFAULT_WAKING_FROM_PERCENT: Final = 1
DEFAULT_WAKING_TO_PERCENT: Final = 100
DEFAULT_WAKING_DURATION_S: Final = 1800
TRANSITION_RANGE: Final = (0, 300)
RETRIES_RANGE: Final = (0, 5)
RETRY_AFTER_RANGE: Final = (5, 120)
TOLERANCE_RANGE: Final = (1, 20)
TIMING: Final[Mapping[str, tuple[int, tuple[int, int]]]] = MappingProxyType(
    {
        "glow_s": (DEFAULT_GLOW_S, GLOW_RANGE),
        "minimum_burn_s": (DEFAULT_MINIMUM_BURN_S, MINIMUM_BURN_RANGE),
        "day_dark_s": (600, (0, 3600)),
        "switch_on_s": (DEFAULT_SWITCH_ON_S, TRANSITION_RANGE),
        "change_s": (DEFAULT_CHANGE_S, TRANSITION_RANGE),
        "switch_off_s": (DEFAULT_SWITCH_OFF_S, TRANSITION_RANGE),
        "retries": (DEFAULT_RETRIES, RETRIES_RANGE),
        "retry_after_s": (DEFAULT_RETRY_AFTER_S, RETRY_AFTER_RANGE),
        "tolerance_percent": (DEFAULT_TOLERANCE_PERCENT, TOLERANCE_RANGE),
        "bathroom_limit_s": (DEFAULT_BATHROOM_LIMIT_S, BATHROOM_LIMIT_RANGE),
        "media_end_s": (DEFAULT_MEDIA_END_S, MEDIA_HOLD_RANGE),
        "media_hold_s": (DEFAULT_MEDIA_HOLD_S, MEDIA_HOLD_RANGE),
        "hallway_off_s": (DEFAULT_HALLWAY_OFF_S, HALLWAY_OFF_RANGE),
        "hallway_on_s": (DEFAULT_HALLWAY_ON_S, HALLWAY_ON_RANGE),
    }
)

# Start values from design §5.3 and LH §4.4; all of them are editable.
DEFAULT_BRIGHTNESS: Final[Mapping[str, int]] = MappingProxyType(
    {"morning": 100, "day": 100, "evening": 86, "night": 39}
)
DEFAULT_KELVIN: Final[Mapping[str, int]] = MappingProxyType(
    {"morning": 6500, "day": 5000, "evening": 4000, "night": 2700}
)


@dataclass(frozen=True)
class PhaseValues[T]:
    """One value per main phase; single detail phases may deviate."""

    main: Mapping[str, T]
    detail: Mapping[str, T] = field(default_factory=dict)

    def at(self, detail: str, main: str) -> T:
        return self.detail[detail] if detail in self.detail else self.main[main]


DEFAULT_IMMERSIVE_CAP: Final[Mapping[str, int]] = MappingProxyType(
    {"morning": 100, "day": 100, "evening": 80, "night": 50}
)


@dataclass(frozen=True)
class Tone:
    """One Kelvin definition: static, a directed ramp or a swing (LH §4.4)."""

    kind: ToneKind = "static"
    kelvin: int = DEFAULT_NEUTRAL_KELVIN
    from_kelvin: int = DEFAULT_NEUTRAL_KELVIN
    to_kelvin: int = DEFAULT_NEUTRAL_KELVIN
    duration_s: int = 0
    interval_s: int = 0
    transition_s: int = 0


@dataclass(frozen=True)
class LampSelection:
    template: str
    resource: str


@dataclass(frozen=True)
class SourceChoice:
    standard: str = "standard"
    menu: str | None = None
    groups: tuple[str, ...] = ()  # without its own choice the menu inherits


@dataclass(frozen=True)
class GroupSettings:
    """A configured light group. Its position is the order used on a tie (R4)."""

    contract: str
    release: PhaseValues[bool]
    nudge_percent: int = 0
    ceiling: bool = False
    living: bool = False  # ceiling light of work light (LH §5.1)


@dataclass(frozen=True)
class RoomControl:
    """One room button source and the light groups it acts on (LH §5.4)."""

    source: str
    groups: tuple[str, ...]


@dataclass(frozen=True)
class Stage:
    """One hallway stage: a Kelvin definition with its own brightness (LH §5.7)."""

    tone: Tone
    percent: int


# Design §5.3 start values.
DEFAULT_AWAKE: Final = Stage(Tone(kelvin=4000), 60)
DEFAULT_NIGHT: Final = Stage(Tone(kelvin=2700), 10)


DEFAULT_NIGHT_PATH: Final = Stage(
    Tone(kelvin=DEFAULT_NIGHT_PATH_TONE_KELVIN), DEFAULT_NIGHT_PATH_PERCENT
)
DEFAULT_WAKING_TONE: Final = Tone(
    "ramp",
    from_kelvin=DEFAULT_WAKING_FROM_KELVIN,
    to_kelvin=DEFAULT_WAKING_TO_KELVIN,
    duration_s=DEFAULT_WAKING_DURATION_S,
)


# Calibration (LH §7.1): how long a level burns before the meter is read.
DEFAULT_SETTLE_S: Final = 45
SETTLE_RANGE: Final = (10, 600)


# Light sources (LH §4.3). Folders are image-colors sources mapped in Kaleido.
FOLDERS: Final = tuple(f"folder_{number}" for number in range(1, 7))
ROLES: Final = ("spring", "summer", "autumn", "winter", "standard", "sunrise")
SCREENS: Final = ("screen", "pc")  # live pictures: television and PC
# Screen colours (#16): a change below this is not sent, a big one comes fast.
DEFAULT_SCREEN_MIN_CHANGE: Final = 20  # thousandths of the xy distance
SCREEN_MIN_CHANGE_RANGE: Final = (0, 200)
DEFAULT_SCREEN_FADE_S: Final = 3
SCREEN_FADE_RANGE: Final = (0, 10)
DEFAULT_SCREEN_JUMP_MS: Final = 1000
SCREEN_JUMP_RANGE: Final = (0, 2000)
DEFAULT_OCCASIONS: Final = (
    "Partytag",
    "Geburtstag",
    "Silvester",
    "Neujahr",
    "Valentinstag",
    "St. Patrick’s Day",
    "Halloween",
    "Nikolaus",
    "Advent 1",
    "Advent 2",
    "Advent 3",
    "Advent 4",
    "Weihnachten",
    "Karneval",
    "Ostern",
    "Pfingsten",
    "Pride",
)

OCCASION_FOLDERS: Final = {
    name: f"occasion_{index:02}" for index, name in enumerate(DEFAULT_OCCASIONS, 1)
}

FIELD_RANGE: Final = (1, 5)
DEFAULT_PICTURE_FADE_S: Final = 5
PICTURE_FADE_RANGE: Final = (0, 60)
DEFAULT_BLACK_HOLD_S: Final = 30  # black counts as a failure only after this
BLACK_HOLD_RANGE: Final = (0, 600)


@dataclass(frozen=True)
class ProfileChoice:
    """Lamps that share colour locks, named freely (LH §4.2)."""

    name: str
    lamps: tuple[str, ...] = ()
    xy: Mapping[str, tuple[float, float]] = field(default_factory=dict)
    locked: tuple[str, ...] = ()  # base colours of the catalogue


@dataclass(frozen=True)
class LightSources:
    roles: Mapping[str, str] = field(
        default_factory=lambda: {name: name for name in ROLES}
    )  # role -> folder
    occasions: tuple[tuple[str, str], ...] = field(
        default_factory=lambda: tuple(OCCASION_FOLDERS.items())
    )  # name, folder; first one wins
    switches: Mapping[str, str] = field(default_factory=dict)  # folder -> contract
    fields: Mapping[str, int] = field(default_factory=dict)  # lamp -> field
    white_lamps: frozenset[str] = frozenset()  # colour lamps that stay white
    profiles: tuple[ProfileChoice, ...] = ()
    fade_s: int = DEFAULT_PICTURE_FADE_S
    black_hold_s: int = DEFAULT_BLACK_HOLD_S
    screen_min_change: int = DEFAULT_SCREEN_MIN_CHANGE
    screen_fade_s: int = DEFAULT_SCREEN_FADE_S
    screen_jump_ms: int = DEFAULT_SCREEN_JUMP_MS
    pc_fields: Mapping[str, int] = field(default_factory=dict)
    lock_distance: float = 10
    xy: Mapping[str, Mapping[str, tuple[float, float]]] = field(default_factory=dict)
    base: Mapping[str, tuple[int, int, int]] = field(default_factory=dict)
    manual: Mapping[str, tuple[int, int, int]] = field(default_factory=dict)
    disabled: frozenset[str] = frozenset()
    strength: str = "balanced"
    wander: tuple[str, ...] = ()
    weekly: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    screen_min_brightness_percent: int = 15
    screen_factor: float = 1.0
    screen_bright_test: bool = False
    screen_tones: Mapping[str, ScreenTone] = field(default_factory=dict)


@dataclass(frozen=True)
class ScreenTone:
    rgb: tuple[int, int, int]
    brightness: int


def _screen_tones(value: object) -> dict[str, ScreenTone]:
    settings = _object(value, "screen_tones", {"white", "black"})
    tones = {}
    for kind, raw in settings.items():
        tone = _object(raw, f"screen_tones.{kind}", {"color", "brightness"})
        color = tone.get("color")
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("Invalid screen tone colour")
        red, green, blue = (int(color[index : index + 2], 16) for index in (1, 3, 5))
        brightness = _integer(
            tone.get("brightness"), f"screen_tones.{kind}.brightness", (1, 100)
        )
        tones[kind] = ScreenTone((red, green, blue), brightness)
    return tones


def _static(values: Mapping[str, int]) -> PhaseValues[Tone]:
    return PhaseValues({phase: Tone(kelvin=k) for phase, k in values.items()})


@dataclass(frozen=True)
class Settings:
    setup_complete: bool = DEFAULT_SETUP_COMPLETE
    unknown_presence: UnknownPresence = DEFAULT_UNKNOWN_PRESENCE
    neutral_kelvin: int = DEFAULT_NEUTRAL_KELVIN
    neutral_brightness_percent: int = DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT
    lamps: tuple[LampSelection, ...] = ()
    groups: tuple[GroupSettings, ...] = ()
    brightness: PhaseValues[int] = field(
        default_factory=lambda: PhaseValues(DEFAULT_BRIGHTNESS)
    )
    kelvin: PhaseValues[Tone] = field(default_factory=lambda: _static(DEFAULT_KELVIN))
    glow_s: int = DEFAULT_GLOW_S  # afterglow when leaving (LH §15 R3)
    minimum_burn_s: int = DEFAULT_MINIMUM_BURN_S  # LH §15.2 R42
    day_dark_s: int = 600
    switch_on_s: int = DEFAULT_SWITCH_ON_S
    change_s: int = DEFAULT_CHANGE_S
    switch_off_s: int = DEFAULT_SWITCH_OFF_S
    retries: int = DEFAULT_RETRIES
    retry_after_s: int = DEFAULT_RETRY_AFTER_S
    tolerance_percent: int = DEFAULT_TOLERANCE_PERCENT
    bathroom_limit_s: int = DEFAULT_BATHROOM_LIMIT_S
    bathroom_lamps: tuple[str, ...] = ()
    colour_sources: LightSources = field(default_factory=LightSources)
    bias_switch: str = ""
    look_effects: Mapping[str, str] = field(default_factory=dict)
    sources: Mapping[str, SourceChoice] = field(default_factory=dict)
    pause_percent: int = DEFAULT_PAUSE_PERCENT  # of the day phase brightness
    pause_delay_s: int = DEFAULT_PAUSE_DELAY_S
    media_end_s: int = DEFAULT_MEDIA_END_S
    media_hold_s: int = DEFAULT_MEDIA_HOLD_S
    room_controls: tuple[RoomControl, ...] = ()
    ceiling_percent: int = DEFAULT_CEILING_PERCENT
    hallway_lamps: tuple[str, ...] = ()
    hallway_awake: Stage = DEFAULT_AWAKE
    hallway_night: Stage = DEFAULT_NIGHT
    hallway_off_s: int = DEFAULT_HALLWAY_OFF_S
    hallway_on_s: int = DEFAULT_HALLWAY_ON_S
    work_lamps: tuple[str, ...] = ()
    homeoffice_lamps: tuple[str, ...] = ()
    private_lamps: tuple[str, ...] = ()
    private_percent: int = DEFAULT_PRIVATE_PERCENT
    private_source: str = PRIVATE_TEMPLATE
    presence_simulation: bool = True
    evening_end: str = "01:00"
    evening_spread_min: int = 15
    homeoffice_percent: int = DEFAULT_HOMEOFFICE_PERCENT
    homeoffice_kelvin: int = DEFAULT_HOMEOFFICE_KELVIN
    night_lamps: tuple[str, ...] = ()
    night_stage: Stage = DEFAULT_NIGHT_PATH
    night_out_s: int = NIGHT_PATH_TIMES["out_s"][0]
    night_follow_s: int = NIGHT_PATH_TIMES["follow_s"][0]
    night_back_s: int = NIGHT_PATH_TIMES["back_s"][0]
    night_max_s: int = NIGHT_PATH_TIMES["max_s"][0]
    waking_lamps: tuple[str, ...] = ()
    waking_tone: Tone = DEFAULT_WAKING_TONE
    waking_from_percent: int = DEFAULT_WAKING_FROM_PERCENT
    waking_to_percent: int = DEFAULT_WAKING_TO_PERCENT
    waking_duration_s: int = DEFAULT_WAKING_DURATION_S
    sunrise_s: int = DEFAULT_WAKING_DURATION_S
    calibration_settle_s: int = DEFAULT_SETTLE_S
    immersive_cap: PhaseValues[int] = field(
        default_factory=lambda: PhaseValues(DEFAULT_IMMERSIVE_CAP)
    )


def _integer(value: object, name: str, bounds: tuple[int, int]) -> int:
    # JSON Schema integers include numbers such as 4000.0.
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if type(value) is not int or not bounds[0] <= value <= bounds[1]:
        raise ValueError(
            f"{name} must be a whole number from {bounds[0]} to {bounds[1]}"
        )
    return value


def _object(value: object, name: str, keys: set[str]) -> dict[str, object]:
    if not isinstance(value, dict) or not value.keys() <= keys:
        raise ValueError(f"{name} must be an object with {', '.join(sorted(keys))}")
    return dict(value)


def _boolean(value: object, name: str) -> bool:
    if type(value) is not bool:
        raise ValueError(f"{name} must be a boolean")
    return value


def _percent(value: object, name: str) -> int:
    return _integer(value, name, BRIGHTNESS_PERCENT_RANGE)


def _tone(value: object, name: str) -> Tone:
    keys = {
        "kind",
        "kelvin",
        "from_kelvin",
        "to_kelvin",
        "duration_s",
        "interval_s",
        "transition_s",
    }
    raw = _object(value, name, keys)

    def kelvin(key: str) -> int:
        return _integer(raw.get(key), f"{name}.{key}", KELVIN_RANGE)

    match raw.get("kind"):
        case "static":
            return Tone(kelvin=kelvin("kelvin"))
        case "ramp":
            return Tone(
                "ramp",
                from_kelvin=kelvin("from_kelvin"),
                to_kelvin=kelvin("to_kelvin"),
                duration_s=_integer(
                    raw.get("duration_s"), f"{name}.duration_s", RAMP_DURATION_RANGE
                ),
            )
        case "swing":
            interval = _integer(
                raw.get("interval_s"), f"{name}.interval_s", SWING_INTERVAL_RANGE
            )
            return Tone(
                "swing",
                from_kelvin=kelvin("from_kelvin"),
                to_kelvin=kelvin("to_kelvin"),
                interval_s=interval,
                transition_s=_integer(
                    raw.get("transition_s"), f"{name}.transition_s", (0, interval)
                ),
            )
        case _:
            raise ValueError(f"{name}.kind must be static, ramp or swing")


def _phase_values[T](
    value: object, name: str, defaults: Mapping[str, T], parse: Parser[T]
) -> PhaseValues[T]:
    section = _object(value, name, {"phases", "details"})
    main = _object(section.get("phases", {}), f"{name}.phases", set(MAIN_PHASES))
    detail = _object(section.get("details", {}), f"{name}.details", set(DETAIL_PHASES))
    return PhaseValues(
        {
            phase: parse(main[phase], name) if phase in main else defaults[phase]
            for phase in MAIN_PHASES
        },
        {phase: parse(raw, name) for phase, raw in detail.items()},
    )


def _lamps(value: object) -> tuple[LampSelection, ...]:
    if not isinstance(value, list) or len(value) > MAX_LAMPS:
        raise ValueError(f"resources must be a list of at most {MAX_LAMPS} lamps")
    lamps: list[LampSelection] = []
    for entry in value:
        item = _object(entry, "resources", {"template", "resource"})
        template, resource = item.get("template"), item.get("resource")
        if template not in TEMPLATES or not isinstance(resource, str) or not resource:
            raise ValueError("resources needs a template and a resource per lamp")
        lamps.append(LampSelection(str(template), resource))
    if len({lamp.resource for lamp in lamps}) != len(lamps):
        raise ValueError("resources lists a lamp twice")
    return tuple(lamps)


def _folder(value: object, name: str) -> str:
    if (
        not isinstance(value, str)
        or not value.isascii()
        or not 1 <= len(value) <= 128
        or not value[0].islower()
        or not all(c.islower() or c.isdigit() or c in "_-" for c in value)
        or value in SCREENS
    ):
        raise ValueError(f"{name} must name one of the folder sources")
    return str(value)


def _text(value: object, name: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 40:
        raise ValueError(f"{name} must be a short text")
    return value.strip()


def _entries(
    value: object, name: str, keys: set[str], limit: int | None
) -> list[dict[str, object]]:
    if not isinstance(value, list) or (limit is not None and len(value) > limit):
        raise ValueError(f"{name} must be a list of at most {limit} entries")
    return [_object(entry, name, keys) for entry in value]


def _map(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("Mapping required")
    return {_text_id(k, "key"): v for k, v in value.items()}


def xy_value(value: object) -> tuple[float, float]:
    if (
        not isinstance(value, list)
        or len(value) != 2
        or not all(type(v) in (float, int) and 0 <= v <= 1 for v in value)
        or not 0 < sum(value) <= 1
    ):
        raise ValueError("Invalid XY")
    return float(value[0]), float(value[1])


def _rgb(value: object) -> tuple[int, int, int]:
    if (
        not isinstance(value, list)
        or len(value) != 3
        or not all(type(v) is int and 0 <= v <= 255 for v in value)
    ):
        raise ValueError("Invalid RGB")
    return value[0], value[1], value[2]


def _corrections(value: object) -> dict[str, tuple[float, float]]:
    return {key: xy_value(v) for key, v in _map(value).items()}


def _light_sources(configuration: Document) -> LightSources:
    section = _object(
        configuration.get("light_sources", {}),
        "light_sources",
        {
            "roles",
            "wander",
            "weekly",
            "occasions",
            "switches",
            "fade_s",
            "black_hold_s",
            "screen_min_change",
            "screen_fade_s",
            "screen_jump_ms",
            "screen_min_brightness_percent",
            "screen_bright_test",
            "screen_tones",
            "lock_distance",
        },
    )
    lamps = _object(
        configuration.get("lamp_colour", {}),
        "lamp_colour",
        {"fields", "white_lamps", "xy", "pc_fields"},
    )
    roles = _object(
        section.get("roles", {name: name for name in ROLES}),
        "light_sources.roles",
        set(ROLES),
    )
    switches = _object(
        section.get("switches", {}),
        "light_sources.switches",
        {*FOLDERS, *SCREENS},
    )
    occasions = tuple(
        (
            _text(item.get("name"), "occasions.name"),
            _folder(item.get("source"), "occasions.source")
            if item.get("source")
            else "",
        )
        for item in _entries(
            section.get(
                "occasions",
                [{"name": n, "source": k} for n, k in OCCASION_FOLDERS.items()],
            ),
            "occasions",
            {"name", "source"},
            None,
        )
    )
    fields = {
        _text_id(item.get("lamp"), "fields.lamp"): _integer(
            item.get("field"), "fields.field", FIELD_RANGE
        )
        for item in _entries(
            lamps.get("fields", []), "fields", {"lamp", "field"}, MAX_LAMPS
        )
    }
    profiles = tuple(
        ProfileChoice(
            _text(item.get("name"), "colour_profiles.name"),
            _names(item.get("lamps", []), "colour_profiles.lamps"),
            xy=_corrections(item.get("xy", {})),
            locked=_colour_names(item.get("locked", [])),
        )
        for item in _entries(
            configuration.get("colour_profiles", []),
            "colour_profiles",
            {"name", "lamps", "locked", "xy"},
            None,
        )
    )
    catalog = _map(configuration.get("catalogue", {}))
    strength = catalog.get("strength", "balanced")
    distance = section.get("lock_distance", 10)
    if (
        strength not in ("balanced", "subtle")
        or not isinstance(distance, float | int)
        or distance < 0
    ):
        raise ValueError("Invalid colour options")
    return LightSources(
        {role: _folder(source, f"roles.{role}") for role, source in roles.items()},
        occasions,
        {
            source: _text_id(contract, "switches")
            for source, contract in switches.items()
        },
        fields,
        frozenset(_names(lamps.get("white_lamps", []), "white_lamps")),
        profiles,
        _integer(
            section.get("fade_s", DEFAULT_PICTURE_FADE_S),
            "light_sources.fade_s",
            PICTURE_FADE_RANGE,
        ),
        _integer(
            section.get("black_hold_s", DEFAULT_BLACK_HOLD_S),
            "light_sources.black_hold_s",
            BLACK_HOLD_RANGE,
        ),
        _integer(
            section.get("screen_min_change", DEFAULT_SCREEN_MIN_CHANGE),
            "light_sources.screen_min_change",
            SCREEN_MIN_CHANGE_RANGE,
        ),
        _integer(
            section.get("screen_fade_s", DEFAULT_SCREEN_FADE_S),
            "light_sources.screen_fade_s",
            SCREEN_FADE_RANGE,
        ),
        _integer(
            section.get("screen_jump_ms", DEFAULT_SCREEN_JUMP_MS),
            "light_sources.screen_jump_ms",
            SCREEN_JUMP_RANGE,
        ),
        pc_fields={
            _text_id(i.get("lamp"), "lamp"): _integer(
                i.get("field"), "field", FIELD_RANGE
            )
            for i in _entries(
                lamps.get("pc_fields", []), "pc_fields", {"lamp", "field"}, MAX_LAMPS
            )
        },
        lock_distance=float(distance),
        xy={k: _corrections(v) for k, v in _map(lamps.get("xy", {})).items()},
        base={k: _rgb(v) for k, v in _map(catalog.get("base", {})).items()},
        manual={k: _rgb(v) for k, v in _map(catalog.get("manual", {})).items()},
        disabled=frozenset(_colour_names(catalog.get("disabled", []))),
        strength=str(strength),
        wander=tuple(
            _folder(v, "wander") for v in _colour_names(section.get("wander", []))
        ),
        weekly={
            key: tuple(_folder(v, "weekly") for v in _colour_names(items))
            for key, items in _map(section.get("weekly", {})).items()
        },
        screen_min_brightness_percent=_integer(
            section.get("screen_min_brightness_percent", 15),
            "light_sources.screen_min_brightness_percent",
            (1, 100),
        ),
        screen_bright_test=section.get("screen_bright_test") is True,
        screen_tones=_screen_tones(section.get("screen_tones", {})),
    )


def _text_id(value: object, name: str) -> str:
    if not isinstance(value, str) or not value or len(value) > 128:
        raise ValueError(f"{name} must name a contract")
    return value


def _colour_names(value: object) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(i, str) for i in value):
        raise ValueError("colour_profiles.locked must name colours")
    return tuple(value)


def _names(value: object, name: str) -> tuple[str, ...]:
    if not isinstance(value, list) or len(value) > MAX_LAMPS:
        raise ValueError(f"{name} must be a list of at most {MAX_LAMPS} lamps")
    if not all(isinstance(item, str) and item for item in value):
        raise ValueError(f"{name} must name lamps")
    return tuple(dict.fromkeys(str(item) for item in value))


def _effects(value: object) -> dict[str, str]:
    return {
        k: str(v) if v in (*CHOICES, IMMERSIVE) else _folder(v, "look_effects")
        for k, v in _map(value).items()
    }


def _sources(value: object) -> dict[str, SourceChoice]:
    result: dict[str, SourceChoice] = {}
    for source, raw in _object(value, "sources", set(MEDIA_SOURCES)).items():
        item = _object(raw, f"sources.{source}", {"standard", "menu", "groups"})
        standard, menu = item.get("standard", "standard"), item.get("menu")
        for option in (standard, menu):
            if option == IMMERSIVE and source == "homepods":
                raise ValueError("homepods cannot be immersive")
            if option is not None and option not in (*CHOICES, IMMERSIVE):
                _folder(option, "sources")
        slots = _names(item.get("groups", []), "sources.groups")
        if not set(slots) <= set(GROUP_SLOTS):
            raise ValueError("Invalid media group")
        result[source] = SourceChoice(
            str(standard), groups=slots, menu=None if menu is None else str(menu)
        )
    return result


def _groups(value: object) -> tuple[GroupSettings, ...]:
    if not isinstance(value, list):
        raise ValueError("groups must be a list")
    groups: dict[str, GroupSettings] = {}
    for entry in value:
        item = _object(
            entry,
            "groups",
            {"contract", "release", "nudge_percent", "ceiling", "living"},
        )
        contract = item.get("contract")
        if not isinstance(contract, str) or contract not in GROUP_SLOTS:
            raise ValueError("groups needs one of the light group slots")
        # A slot listed twice keeps its first entry; the later one is ignored.
        groups.setdefault(
            contract,
            GroupSettings(
                contract,
                _phase_values(
                    item.get("release", {}),
                    "groups.release",
                    dict.fromkeys(MAIN_PHASES, True),
                    _boolean,
                ),
                _integer(item.get("nudge_percent", 0), "nudge_percent", NUDGE_RANGE),
                living=_boolean(item.get("living", False), "groups.living"),
                ceiling=_boolean(item.get("ceiling", False), "groups.ceiling"),
            ),
        )
    return tuple(groups.values())


def _room_controls(value: object) -> tuple[RoomControl, ...]:
    if not isinstance(value, list) or len(value) > MAX_ROOM_CONTROLS:
        raise ValueError(f"room_controls must be a list of at most {MAX_ROOM_CONTROLS}")
    controls: dict[str, RoomControl] = {}
    for entry in value:
        item = _object(entry, "room_controls", {"source", "groups"})
        source, slots = item.get("source"), item.get("groups")
        if not isinstance(source, str) or not source:
            raise ValueError("room_controls needs a button source")
        if not isinstance(slots, list) or not set(map(str, slots)) <= set(GROUP_SLOTS):
            raise ValueError("room_controls needs light group slots")
        # A source listed twice keeps its first entry, like a light group.
        controls.setdefault(
            source, RoomControl(source, tuple(dict.fromkeys(map(str, slots))))
        )
    return tuple(controls.values())


def _stage(value: object, name: str, default: Stage) -> Stage:
    raw = _object(value, name, {"tone", "brightness_percent"})
    return Stage(
        _tone(raw["tone"], f"{name}.tone") if "tone" in raw else default.tone,
        _percent(raw.get("brightness_percent", default.percent), name),
    )


@dataclass(frozen=True)
class _NightPath:
    lamps: tuple[str, ...]
    stage: Stage
    times: Mapping[str, int]


def _night_path(value: object) -> _NightPath:
    raw = _object(
        value,
        "night_path",
        {"lamps", "tone", "brightness_percent", *NIGHT_PATH_TIMES},
    )
    look = {key: raw[key] for key in ("tone", "brightness_percent") if key in raw}
    return _NightPath(
        _names(raw.get("lamps", []), "night_path.lamps"),
        _stage(look, "night_path", DEFAULT_NIGHT_PATH),
        {
            name: _integer(raw.get(name, default), f"night_path.{name}", bounds)
            for name, (default, bounds) in NIGHT_PATH_TIMES.items()
        },
    )


@dataclass(frozen=True)
class _Waking:
    lamps: tuple[str, ...]
    tone: Tone
    from_percent: int
    to_percent: int
    duration_s: int
    sunrise_s: int


def _waking(value: object) -> _Waking:
    raw = _object(
        value,
        "waking",
        {"lamps", "tone", "from_percent", "to_percent", "duration_s", "sunrise_s"},
    )
    return _Waking(
        _names(raw.get("lamps", []), "waking.lamps"),
        _tone(raw["tone"], "waking.tone") if "tone" in raw else DEFAULT_WAKING_TONE,
        _percent(raw.get("from_percent", DEFAULT_WAKING_FROM_PERCENT), "waking"),
        _percent(raw.get("to_percent", DEFAULT_WAKING_TO_PERCENT), "waking"),
        _integer(
            raw.get("duration_s", DEFAULT_WAKING_DURATION_S),
            "waking.duration_s",
            RAMP_DURATION_RANGE,
        ),
        _integer(
            raw.get("sunrise_s", DEFAULT_WAKING_DURATION_S),
            "waking.sunrise_s",
            RAMP_DURATION_RANGE,
        ),
    )


def read_settings(configuration: Document) -> Settings:
    """Build typed settings. A missing key takes its default (design D10)."""
    setup_complete = _boolean(
        configuration.get("setup_complete", DEFAULT_SETUP_COMPLETE), "setup_complete"
    )

    presence = configuration.get("unknown_presence", DEFAULT_UNKNOWN_PRESENCE)
    unknown_presence = next(
        (allowed for allowed in UNKNOWN_PRESENCE_VALUES if presence == allowed), None
    )
    if unknown_presence is None:
        raise ValueError("unknown_presence must be 'present' or 'away'")

    neutral = _object(
        configuration.get("neutral_wish", {}),
        "neutral_wish",
        {"kelvin", "brightness_percent"},
    )
    timing = _object(configuration.get("timing", {}), "timing", set(TIMING))
    times = {
        name: _integer(timing.get(name, default), name, bounds)
        for name, (default, bounds) in TIMING.items()
    }
    pause = _object(
        configuration.get("pause_light", {}),
        "pause_light",
        {"brightness_percent", "delay_s"},
    )
    modes = _object(
        configuration.get("modes", {}),
        "modes",
        {
            "work_lamps",
            "homeoffice_lamps",
            "private_lamps",
            "ceiling_percent",
            "private_time_percent",
            "private_source",
            "homeoffice_percent",
            "homeoffice_kelvin",
        },
    )
    hallway = _object(configuration.get("hallway", {}), "hallway", {"awake", "night"})
    measuring = _object(
        configuration.get("calibration", {}), "calibration", {"settle_s"}
    )
    night = _night_path(configuration.get("night_path", {}))
    waking = _waking(configuration.get("waking", {}))
    tones = {k: _tone(v, k) for k, v in _map(configuration.get("tones", {})).items()}
    kelvin = _map(configuration.get("kelvin", {}))
    for phase, key in _map(configuration.get("tone_choices", {})).items():
        if not isinstance(key, str) or key not in tones:
            raise ValueError("Unknown tone")
        section = "phases" if phase in MAIN_PHASES else "details"
        kelvin[section] = _map(kelvin.get(section, {})) | {
            phase: _map(configuration["tones"])[key]
        }
    return Settings(
        setup_complete,
        unknown_presence,
        _integer(neutral.get("kelvin", DEFAULT_NEUTRAL_KELVIN), "kelvin", KELVIN_RANGE),
        _percent(
            neutral.get("brightness_percent", DEFAULT_NEUTRAL_BRIGHTNESS_PERCENT),
            "brightness_percent",
        ),
        _lamps(configuration.get("resources", [])),
        _groups(configuration.get("groups", [])),
        _phase_values(
            configuration.get("brightness", {}),
            "brightness",
            DEFAULT_BRIGHTNESS,
            _percent,
        ),
        _phase_values(
            kelvin,
            "kelvin",
            _static(DEFAULT_KELVIN).main,
            _tone,
        ),
        bathroom_lamps=_names(
            configuration.get("bathroom_lamps", []), "bathroom_lamps"
        ),
        colour_sources=_light_sources(configuration),
        immersive_cap=_phase_values(
            configuration.get("immersive_cap", {}),
            "immersive_cap",
            DEFAULT_IMMERSIVE_CAP,
            lambda value, name: _integer(value, name, (15, 100)),
        ),
        bias_switch=_text_id(configuration["bias_switch"], "bias_switch")
        if configuration.get("bias_switch")
        else "",
        look_effects=_effects(configuration.get("look_effects", {})),
        sources=_sources(configuration.get("sources", {})),
        pause_percent=_percent(
            pause.get("brightness_percent", DEFAULT_PAUSE_PERCENT), "pause_light"
        ),
        pause_delay_s=_integer(
            pause.get("delay_s", DEFAULT_PAUSE_DELAY_S),
            "pause_light.delay_s",
            PAUSE_DELAY_RANGE,
        ),
        room_controls=_room_controls(configuration.get("room_controls", [])),
        ceiling_percent=_percent(
            modes.get("ceiling_percent", DEFAULT_CEILING_PERCENT), "ceiling_percent"
        ),
        evening_end=str(configuration.get("evening_end", "01:00")),
        evening_spread_min=_integer(
            configuration.get("evening_spread_min", 15), "evening_spread_min", (0, 120)
        ),
        presence_simulation=_boolean(
            configuration.get("presence_simulation", True), "presence_simulation"
        ),
        work_lamps=_names(modes.get("work_lamps", []), "work_lamps"),
        homeoffice_lamps=_names(modes.get("homeoffice_lamps", []), "homeoffice_lamps"),
        private_lamps=_names(modes.get("private_lamps", []), "private_lamps"),
        private_percent=_percent(
            modes.get("private_time_percent", DEFAULT_PRIVATE_PERCENT),
            "private_time_percent",
        ),
        private_source=_folder(
            modes.get("private_source", PRIVATE_TEMPLATE), "modes.private_source"
        ),
        homeoffice_percent=_percent(
            modes.get("homeoffice_percent", DEFAULT_HOMEOFFICE_PERCENT),
            "homeoffice_percent",
        ),
        homeoffice_kelvin=_integer(
            modes.get("homeoffice_kelvin", DEFAULT_HOMEOFFICE_KELVIN),
            "homeoffice_kelvin",
            KELVIN_RANGE,
        ),
        hallway_lamps=_names(configuration.get("hallway_lamps", []), "hallway_lamps"),
        hallway_awake=_stage(hallway.get("awake", {}), "hallway.awake", DEFAULT_AWAKE),
        hallway_night=_stage(hallway.get("night", {}), "hallway.night", DEFAULT_NIGHT),
        night_lamps=night.lamps,
        night_stage=night.stage,
        night_out_s=night.times["out_s"],
        night_follow_s=night.times["follow_s"],
        night_back_s=night.times["back_s"],
        night_max_s=night.times["max_s"],
        waking_lamps=waking.lamps,
        waking_tone=waking.tone,
        waking_from_percent=waking.from_percent,
        waking_to_percent=waking.to_percent,
        waking_duration_s=waking.duration_s,
        sunrise_s=waking.sunrise_s,
        calibration_settle_s=_integer(
            measuring.get("settle_s", DEFAULT_SETTLE_S),
            "calibration.settle_s",
            SETTLE_RANGE,
        ),
        **times,
    )
