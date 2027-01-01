"""Logical Prisma contract and field names Luma reads (design §6.1, G2).

Kaleido maps the logical names to the selected Prisma contracts. Luma reads
only the declared fields. Lamps are selected through the configuration.

Field names follow Prisma 1.3.0 (``day.phase``, the light group type and
``resource.light``).
Luma reads no contract type that Prisma does not offer.
"""

from collections.abc import Collection
from typing import Final

from kaleido_sdk import InputRef

MAIN_PHASES: Final = ("morning", "day", "evening", "night")
# Detail phase -> main phase (LH §5.0, M9.2: 3-4-4-1).
DETAIL_PHASES: Final = {
    "early_morning": "morning",
    "morning": "morning",
    "late_morning": "morning",
    "forenoon": "day",
    "midday": "day",
    "afternoon": "day",
    "late_afternoon": "day",
    "early_evening": "evening",
    "evening": "evening",
    "late_evening": "evening",
    "early_night": "evening",
    "night": "night",
}

# Light groups of Prisma. Twelve slots, see design §5.4.
GROUP_SLOTS: Final = tuple(f"lightgroup.slot_{number:02d}" for number in range(1, 13))


# Labels and type IDs follow the published Prisma contract types.
LINKS: Final = {
    "day.phase": ("Tagesphase", "day.phase"),
    "presence.location": ("Aufenthaltsort", "presence.location"),
    "presence.arrival": ("Gerade angekommen", "presence.arrival"),
    "presence.hallway": (
        "Bewegung im Flur und Verlassen der Wohnung",
        "presence.hallway",
    ),
    "sleep.state_view": ("Schlafzustand", "sleep.state_view"),
    "room.dark_living": ("Dunkelheit im Wohnbereich", "room.dark"),
    "room.dark_outside": ("Dunkelheit draußen", "room.dark"),
    "room.dark_hallway": ("Dunkelheit im Flur", "room.dark"),
    "device.tv.power": ("Fernseher eingeschaltet", "device.power_state"),
    "media.lead_device": ("Führendes Mediengerät", "media.lead_device"),
    "activity.work_light": ("Arbeitslicht", "activity.work_light"),
    "activity.homeoffice": ("Homeoffice", "activity.homeoffice"),
    "media.private_time": ("Private Zeit", "media.private_time"),
    "media.date_time": ("Zeit zu zweit", "presence.command_context"),
    "season.meteorological": ("Jahreszeit", "season.meteorological"),
    "day.occasions": ("Anlässe des Tages", "blueprint.calendar_day"),
    "presence.simulation": ("Anwesenheitssimulation", "blueprint.simulation_frame"),
}
LIGHT_GROUP_TYPE: Final = "light.group"
OPTIONAL: Final = {
    "device.tv.power",
    "season.meteorological",
    "day.occasions",
    "room.dark_hallway",
}


def _ref(contract: str, field: str) -> InputRef:
    group = contract in GROUP_SLOTS
    label, kind = (
        (f"Lichtgruppe {int(contract[-2:])}", LIGHT_GROUP_TYPE)
        if group
        else LINKS[contract]
    )
    return InputRef(
        contract=contract,
        field=field,
        display_name=label,
        contract_type=kind,
        auto_select=contract != "device.tv.power",
        required=not group
        and contract not in OPTIONAL
        and field
        not in ("title_key", "session_id", "operating_day", "early_night_start", "lux")
        and not field.startswith("raw_"),
    )


DAY_PHASE_VALUE: Final = _ref("day.phase", "value")
DAY_PHASE_MAIN: Final = _ref("day.phase", "main")
DAY_PHASE_START: Final = _ref("day.phase", "start")


def group_members(slot: str) -> InputRef:
    return _ref(slot, "members")


# Presence: place (home, parents, away), "just arrived" and the door rule.
PRESENCE_LOCATION: Final = _ref("presence.location", "value")
PRESENCE_ARRIVAL: Final = _ref("presence.arrival", "value")
HOME_LEFT: Final = _ref("presence.hallway", "left")
HOME_LEFT_AT: Final = _ref("presence.hallway", "changed_at")

# Sleep: state plus the confirmed start of the episode.
SLEEP_VALUE: Final = _ref("sleep.state_view", "value")
SLEEP_ENTERED_AT: Final = _ref("sleep.state_view", "last_sleep_entered_at")
SLEEP_EPISODE: Final = _ref("sleep.state_view", "last_sleep_episode_id")

# "Raum dunkel" of the living area, decided by Prisma (40/90 lx, 5 min).
ROOM_DARK_LIVING: Final = _ref("room.dark_living", "value")
ROOM_LUX: Final = _ref("room.dark_living", "lux")
OUTSIDE_DARK: Final = InputRef(
    contract="room.dark_outside",
    field="value",
    contract_type="room.dark",
    display_name="Dunkelheit draußen",
    required=False,
    auto_select=False,
)

# Room brightness before the lamps are taken off (``room.dark`` Version 2). Only the
# calibration reads it; an older Prisma leaves the fields out.
RAW_LIVING_PRIMARY: Final = _ref("room.dark_living", "raw_primary")
RAW_LIVING_SECONDARY: Final = _ref("room.dark_living", "raw_secondary")
RAW_HALL_PRIMARY: Final = _ref("room.dark_hallway", "raw_primary")

# The one media truth: Prisma picks the leading source (LH §5.3).
MEDIA_SOURCES: Final = ("appletv", "tv", "ps5", "nintendo", "pc", "homepods")
MEDIA_TITLE: Final = _ref("media.lead_device", "title_key")
MEDIA_SESSION: Final = _ref("media.lead_device", "session_id")
TV_POWER: Final = _ref("device.tv.power", "value")
MEDIA_LEAD: Final = _ref("media.lead_device", "value")
MEDIA_PLAYBACK: Final = _ref("media.lead_device", "playback")


# Work light: switched by its button or a long press, ended by Prisma (LH §5.1).
WORK_LIGHT: Final = _ref("activity.work_light", "value")

# The other modes (LH §5.1). Prisma decides when each one starts and ends.
HOMEOFFICE: Final = _ref("activity.homeoffice", "value")
PRIVATE_TIME: Final = _ref("media.private_time", "value")
DATE_TIME: Final = _ref("media.date_time", "value")

# Hallway: the motion state and its own "Raum dunkel" (100 lx in Prisma, LH §5.7).
HALLWAY_MOTION: Final = _ref("presence.hallway", "value")
ROOM_DARK_HALLWAY: Final = _ref("room.dark_hallway", "value")

# The event kinds of the manifest: room buttons and hallway motion edges.
ROOM_BUTTON: Final = "room_button"
HALL_MOTION: Final = "hall_motion"
# The view starts, stops and discards a calibration run.
CALIBRATE: Final = "calibrate"
# The switch between theater and screen colours in the view (LH §5.1).
LIGHT_CHOICE: Final = "light_choice"
# Colour test and simulation, started and stopped in the view (LH §7.2, §7.3).
TEST: Final = "test"
# Light sources: the season and the occasions of the day (LH §4.3). The occasions
# come from Prisma's blueprint "Anlässe des Tages".
SEASON: Final = _ref("season.meteorological", "value")
# The frame of the presence simulation: Prisma's tool under docs/prisma (R32).
SIMULATION_DAY: Final = _ref("presence.simulation", "operating_day")
EARLY_NIGHT: Final = _ref("presence.simulation", "early_night_start")
SIMULATION_ACTIVE: Final = _ref("presence.simulation", "value")
SIMULATION_DARK_SINCE: Final = _ref("presence.simulation", "dark_since")
SIMULATION_DARK_EVENING: Final = _ref("presence.simulation", "dark_evening")
OCCASIONS: Final = _ref("day.occasions", "occasions")
SEASONS: Final = ("spring", "summer", "autumn", "winter")


LOOKS: Final = {
    "ps5": InputRef(
        contract="media.ps5.title_class",
        field="light_look",
        display_name="Lichtwahl · PlayStation 5",
        contract_type="media.ps5_class",
        required=False,
    ),
    "pc": InputRef(
        contract="media.pc.title_class",
        field="light_look",
        display_name="Lichtwahl · PC",
        contract_type="media.pc_class",
        required=False,
    ),
    "appletv": InputRef(
        contract="media.appletv.title_class",
        field="light_look",
        display_name="Lichtwahl · Apple TV",
        contract_type="media.appletv_title_class",
        required=False,
    ),
}
INPUT_REFS: Final = (
    DAY_PHASE_VALUE,
    DAY_PHASE_MAIN,
    DAY_PHASE_START,
    *(group_members(slot) for slot in GROUP_SLOTS),
    PRESENCE_LOCATION,
    PRESENCE_ARRIVAL,
    HOME_LEFT,
    HOME_LEFT_AT,
    SLEEP_VALUE,
    SLEEP_ENTERED_AT,
    SLEEP_EPISODE,
    ROOM_DARK_LIVING,
    ROOM_LUX,
    OUTSIDE_DARK,
    MEDIA_LEAD,
    MEDIA_PLAYBACK,
    MEDIA_TITLE,
    MEDIA_SESSION,
    TV_POWER,
    WORK_LIGHT,
    HALLWAY_MOTION,
    ROOM_DARK_HALLWAY,
    HOMEOFFICE,
    PRIVATE_TIME,
    DATE_TIME,
    RAW_LIVING_PRIMARY,
    RAW_LIVING_SECONDARY,
    RAW_HALL_PRIMARY,
    SEASON,
    OCCASIONS,
    SIMULATION_ACTIVE,
    SIMULATION_DARK_SINCE,
    SIMULATION_DARK_EVENING,
    SIMULATION_DAY,
    EARLY_NIGHT,
    *LOOKS.values(),
)

# Fields Luma asks Kaleido for on every selected lamp.
LAMP_FIELDS: Final = (
    "actual",
    "origin",
    "reachable",
    "observed_at",
    "observation_id",
    "producer_id",
)
PRODUCER_ID: Final = "kaleido.luma"


def missing(
    inputs: Collection[str],
    slots: Collection[str],
    hallway: bool,
    season: bool = False,
    occasions: bool = False,
) -> tuple[str, ...]:
    """Contracts Luma reads that Kaleido does not deliver, by their Prisma name.

    ``slots`` are the configured light groups; "Raum dunkel" of the hallway counts
    only with hallway lamps, season and occasions only with sources that use them.
    """
    unused = {TV_POWER.contract}
    if not season:
        unused.add(SEASON.contract)
    if not occasions:
        unused.add(OCCASIONS.contract)
    wanted = dict.fromkeys(
        ref.contract
        for ref in INPUT_REFS
        if ref.field != "light_look"
        and ref.contract not in unused
        and (ref.contract not in GROUP_SLOTS or ref.contract in slots)
        and (hallway or ref.contract != ROOM_DARK_HALLWAY.contract)
    )
    return tuple(name for name in wanted if name not in inputs)
