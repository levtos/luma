"""Quality matrix (design §7, lastenheft §3 and O11, §15 R12).

Per rule and per input it states what Luma does when the input is valid, held,
stale, unknown or not applicable, and what happens after a restart. The matrix is
data. ``resolve`` is the only code that reads it, and a test demands exactly one
row for every rule and every input that rule reads.

Luma never computes freshness itself: the usability of a fact comes from the
status Prisma and Kaleido deliver (``facts.py``). The restart column follows the
idea of the old ``startup_recovery.py``: after a start only values delivered
afresh count, and nothing is replayed.

Cells in ``proposed`` are technical proposals of the author that no decision of
the Lastenheft, the design or Benni covers yet. They are marked in the generated
document (``docs/qualitaetsmatrix.md``) for the review.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Final

from kaleido_luma.facts import Fact, Usability
from kaleido_luma.settings import Settings


class Behaviour(StrEnum):
    USE = "use"  # the value counts as delivered
    KEEP = "keep"  # what exists stays, nothing new starts or ends on this basis
    INACTIVE = "inactive"  # the rule does not fire, the chain moves on
    PROTECT = "protect"  # the lamp is protected: no action on it
    NO_REPLAY = "no_replay"  # events that were missed are not played back
    ASSUME_CONFIGURED = "assume_configured"  # use the assumption from the settings
    LAST_VALID_THEN_NEUTRAL = "last_valid_then_neutral"
    FALLBACK = "fallback"  # next step of the fallback chain
    INVALIDATE = "invalidate"  # discard what is being recorded


class Restart(StrEnum):
    PERSISTED = "persisted"  # stays in the domain state, continues
    DEADLINE = "deadline"  # the absolute deadline keeps running, nothing is caught up
    REEVALUATE = "reevaluate"  # recomputed from current inputs, nothing replayed
    RESUME = "resume"  # continues at the position reached
    DISCARD = "discard"  # dropped on restart
    EVENT_POINTER = "event_pointer"  # new upper bound, old events are not played


BEHAVIOUR_TEXT: Final[Mapping[Behaviour, str]] = {
    Behaviour.USE: "der Wert gilt",
    Behaviour.KEEP: "Bestehendes bleibt, nichts Neues beginnt oder endet",
    Behaviour.INACTIVE: "die Regel greift nicht",
    Behaviour.PROTECT: "die Lampe ist geschützt, Luma tut nichts an ihr",
    Behaviour.NO_REPLAY: "Verpasstes wird nicht nachgespielt",
    Behaviour.ASSUME_CONFIGURED: "Luma nimmt die eingestellte Annahme",
    Behaviour.LAST_VALID_THEN_NEUTRAL: (
        "Luma nimmt die letzte gültige Phase, ganz ohne Phase den neutralen Wunsch"
    ),
    Behaviour.FALLBACK: "die nächste Stufe der Rückfallkette gilt",
    Behaviour.INVALIDATE: "die laufende Aufzeichnung wird verworfen",
}
RESTART_TEXT: Final[Mapping[Restart, str]] = {
    Restart.PERSISTED: "bleibt im Fachzustand",
    Restart.DEADLINE: "absolute Frist läuft weiter, nichts wird nachgeholt",
    Restart.REEVALUATE: "neu aus aktuellen Eingängen, nichts wird nachgespielt",
    Restart.RESUME: "weiter an der erreichten Stelle",
    Restart.DISCARD: "wird verworfen",
    Restart.EVENT_POINTER: "neue Oberkante, alte Ereignisse werden nicht abgespielt",
}
USABILITY_TEXT: Final[Mapping[Usability, str]] = {
    Usability.VALID: "gültig",
    Usability.HELD: "gehalten",
    Usability.STALE: "veraltet",
    Usability.UNKNOWN: "unbekannt",
    Usability.NOT_APPLICABLE: "nicht anwendbar",
}


@dataclass(frozen=True)
class InputInfo:
    label: str  # German label for messages and the generated document
    since: str  # first building phase that reads it (design §6.1)


# Logical inputs. The Prisma contract behind each one is fixed at the start of the
# phase that reads it (G2); there is deliberately no calendar day type here: the
# calendar day type "away" is no substitute for presence (Benni, 19.12.2026).
INPUTS: Final[Mapping[str, InputInfo]] = {
    "day_phase": InputInfo("Tagesphase", "L1"),
    "presence": InputInfo("Anwesenheit", "L1"),
    "presence_arrival": InputInfo("Ankunft", "L1"),
    "home_left": InputInfo("Wohnung verlassen", "L1"),
    "room_dark": InputInfo("Raum dunkel", "L1"),
    "hallway_dark": InputInfo("Flur dunkel", "L2"),
    "hallway_motion": InputInfo("Bewegung im Flur (Stand)", "L2"),
    "tv_power": InputInfo("Fernseher eingeschaltet", "L2"),
    "sleep_state": InputInfo("Schlafzustand", "L1"),
    "sleep_transition": InputInfo("Übergang des Schlafzustands", "L1"),
    "light_groups": InputInfo("Lichtgruppen", "L1"),
    "lamp_state": InputInfo("Ist-Zustand der Lampe", "L1"),
    "lamp_origin": InputInfo("Herkunft der Lampe", "L1"),
    "lamp_reachable": InputInfo("Erreichbarkeit der Lampe", "L1"),
    "lamp_capabilities": InputInfo("Fähigkeiten der Lampe", "L1"),
    "button_events": InputInfo("Tasterereignisse", "L2"),
    "motion_events": InputInfo("Bewegungsflanken", "L2"),
    "work_light": InputInfo("Arbeitslicht", "L2"),
    "homeoffice": InputInfo("Homeoffice", "L2"),
    "private_time": InputInfo("Private Time", "L2"),
    "date_time": InputInfo("Date", "L2"),
    "media_lead": InputInfo("Führendes Mediengerät", "L3"),
    "media_activity": InputInfo("Menü-Zustand der Quelle", "L3"),
    "media_session": InputInfo("Mediensitzung", "L3"),
    "title_key": InputInfo("Titelschlüssel", "L3"),
    "media_playback": InputInfo("Wiedergabezustand", "L3"),
    "season": InputInfo("Jahreszeit", "L4"),
    "occasion": InputInfo("Anlass", "L4"),
    "cover": InputInfo("Cover", "L4"),
    "screen_colours": InputInfo("Bildschirmfarben", "L5"),
    "simulation_frame": InputInfo("Simulationsrahmen", "L6"),
    "room_lux": InputInfo("Rohwert der Raumhelligkeit", "L2"),
    "colour_sample": InputInfo("Farbraster der Lichtquelle", "L4"),
}


@dataclass(frozen=True)
class Rule:
    id: str  # at the same time the rule ID in journal, replay and the "Warum" view
    title: str
    module: str
    section: str  # Lastenheft or design reference
    reads: tuple[str, ...]


RULES: Final[tuple[Rule, ...]] = (
    Rule("dark_gate", "Raum dunkel und Mindestbrenndauer", "rules/gates", "§5.2, R8, R42", ("room_dark",)),
    Rule("presence_gate", "Kommen und Gehen", "rules/gates", "§5.6, R3, R12", ("presence", "presence_arrival", "home_left")),
    Rule("departure_lock", "Sperre nach „Wohnung verlassen“", "rules/gates", "§5.6, R28, R40", ("home_left", "presence", "presence_arrival")),
    Rule("manual_exception", "Manuelle Ausnahme je Lampe", "rules/manual", "§5.4, R41", ("lamp_origin", "lamp_state", "lamp_reachable")),
    Rule("reset_bounds", "Rücksetzgrenzen der Ausnahmen", "rules/manual", "§5.4, R1, R28", ("sleep_transition", "presence", "button_events")),
    Rule("room_override", "Raumtaster-Überstimmung", "rules/manual", "§5.4, R5, R11, R29, R30", ("button_events", "presence")),
    Rule("private_time", "Private Time und Date", "rules/modes", "§5.1 Prio 4", ("private_time", "date_time")),
    Rule("homeoffice", "Homeoffice", "rules/modes", "§5.1 Prio 5", ("homeoffice",)),
    Rule("work_light", "Arbeitslicht", "rules/modes", "§5.1, R2, R5", ("work_light", "presence")),
    Rule("hallway", "Flur", "rules/areas", "§5.7, R6, R43", ("motion_events", "hallway_motion", "hallway_dark", "sleep_state", "lamp_state")),
    Rule("bathroom", "Bad", "rules/areas", "§5.7, R43", ("lamp_state", "presence")),
    Rule("media_choice", "Wahl je Quelle und Titel", "rules/media", "§5.3, R14", ("media_lead", "media_activity", "title_key", "media_session", "tv_power")),
    Rule("theater_switch", "Umschalter und „Merken“", "rules/media", "§5.1, R14", ("media_session", "title_key")),
    Rule("bias_light", "Bias Light", "rules/media", "R13", ("tv_power",)),
    Rule("pause_light", "Pause-Licht", "rules/media", "§5.3, R15", ("media_playback", "media_lead", "sleep_state")),
    Rule("sleep_off", "Sleep: Hard-Off beim Schlafbeginn", "rules/sleep", "§5.5, R1", ("sleep_state", "sleep_transition", "lamp_origin", "lamp_state")),
    Rule("night_path", "Nachtweg", "rules/sleep", "§5.4, R6", ("sleep_state", "button_events", "motion_events")),
    Rule("waking", "Wecken", "rules/sleep", "§5.5, R2, R7", ("sleep_state", "sleep_transition", "presence")),
    Rule("presence_sim", "Anwesenheitssimulation", "rules/presence_sim", "§5.6, R16, R32", ("simulation_frame", "presence")),
    Rule("presence_record", "Aufzeichnung der Abende", "rules/presence_sim", "§5.6, R17", ("lamp_state", "presence")),
    Rule("away_off", "Abwesend oder bei Eltern: aus", "rules/chain", "§5.1 Prio 3", ("presence", "home_left", "simulation_frame")),
    Rule("group_release", "Freigabe der Lichtgruppen", "design/wish", "§5.1, R4", ("light_groups",)),
    Rule("day_phase_wish", "Lichtwunsch der Tagesphase", "design/wish", "§5.0, §5.1, R12", ("day_phase",)),
    Rule("device_limits", "Gerätegrenzen", "design/colour", "§4.2, R19", ("lamp_capabilities",)),
    Rule("light_source", "Lichtquelle und Rückfallkette", "colouring", "§4.3, R18, R20, R33", ("season", "occasion", "colour_sample", "cover", "lamp_state", "lamp_reachable")),
    Rule("screen_harmony", "Screen Harmony", "design/source", "§9, R20–R22", ("screen_colours", "media_session")),
    Rule("calibration", "Einmessen", "measuring", "§5.2, §7.1, R9, R10", ("room_lux", "sleep_state", "presence", "button_events", "lamp_origin", "lamp_state", "lamp_reachable")),
    Rule("test_mode", "Farbtest und Simulation", "testmode", "§7.2, §7.3, R24, R37", ("lamp_state",)),
    Rule("execution", "Soll-Ist und laufende Überblendung", "execution", "§6, R36", ("lamp_state", "lamp_reachable")),
)  # fmt: skip


@dataclass(frozen=True)
class Row:
    rule: str
    input: str
    valid: Behaviour
    held: Behaviour
    stale: Behaviour
    unknown: Behaviour
    not_applicable: Behaviour
    restart: Restart
    source: str
    proposed: frozenset[Usability] = frozenset()

    def behaviour(self, usability: Usability) -> Behaviour:
        match usability:
            case Usability.VALID:
                return self.valid
            case Usability.HELD:
                return self.held
            case Usability.STALE:
                return self.stale
            case Usability.UNKNOWN:
                return self.unknown
            case Usability.NOT_APPLICABLE:
                return self.not_applicable


B = Behaviour
R = Restart
V, H, S, U, N = (
    Usability.VALID,
    Usability.HELD,
    Usability.STALE,
    Usability.UNKNOWN,
    Usability.NOT_APPLICABLE,
)
type Pattern = tuple[Behaviour, Behaviour, Behaviour, Behaviour, Behaviour]
#                     valid  held     stale    unknown  n/a
GATE: Pattern = (B.USE, B.USE, B.KEEP, B.KEEP, B.KEEP)  # nothing new on unclear
FLAG: Pattern = (B.USE, B.USE, B.KEEP, B.KEEP, B.INACTIVE)  # mode switches
SAFE: Pattern = (
    B.USE,
    B.KEEP,
    B.KEEP,
    B.KEEP,
    B.INACTIVE,
)  # only a confirmed value acts
EVENT: Pattern = (B.USE, B.NO_REPLAY, B.NO_REPLAY, B.NO_REPLAY, B.INACTIVE)
GUARD: Pattern = (B.USE, B.PROTECT, B.PROTECT, B.PROTECT, B.PROTECT)  # lamp guard
ASSUME: Pattern = (B.USE, B.USE, B.ASSUME_CONFIGURED, B.ASSUME_CONFIGURED, B.ASSUME_CONFIGURED)  # fmt: skip
TRIGGER: Pattern = (B.USE, B.USE, B.INACTIVE, B.INACTIVE, B.INACTIVE)
CHAIN: Pattern = (B.USE, B.USE, B.FALLBACK, B.FALLBACK, B.FALLBACK)


def _row(
    rule: str,
    input_name: str,
    pattern: Pattern,
    restart: Restart,
    source: str,
    *proposed: Usability,
) -> Row:
    return Row(rule, input_name, *pattern, restart, source, frozenset(proposed))


MATRIX: Final[tuple[Row, ...]] = (
    # --- gates -------------------------------------------------------------
    _row("dark_gate", "room_dark", GATE, R.DEADLINE, "Design §7: nichts neu ein, nichts wegen Helligkeit aus", H, N),
    _row("presence_gate", "presence", ASSUME, R.REEVALUATE, "Benni 19.12.: unbekannt gilt als anwesend (umstellbar); LH §5.6", S, N),
    _row("presence_gate", "presence_arrival", TRIGGER, R.REEVALUATE, "R3: zeitlich begrenzte Beobachtung", H, S, U, N),
    _row("presence_gate", "home_left", TRIGGER, R.PERSISTED, "R28, R40", H, S, U, N),
    _row("departure_lock", "home_left", (B.USE, B.USE, B.KEEP, B.KEEP, B.INACTIVE), R.PERSISTED, "R40: Sperre bleibt bis zur bestätigten Rückkehr", H, S, U, N),
    _row("departure_lock", "presence", (B.USE, B.KEEP, B.KEEP, B.KEEP, B.KEEP), R.PERSISTED, "Benni 19.12.: unbekannt ist keine bestätigte Rückkehr", H, S, N),
    _row("departure_lock", "presence_arrival", (B.USE, B.KEEP, B.KEEP, B.KEEP, B.INACTIVE), R.PERSISTED, "R40: neuere Rückkehr hebt die Sperre auf", H, S, U, N),
    # --- manual exceptions -------------------------------------------------
    _row("manual_exception", "lamp_origin", (B.USE, B.USE, B.PROTECT, B.PROTECT, B.PROTECT), R.PERSISTED, "§5.4: Herkunft unklar schützt die Lampe bis Schlafbeginn oder „wirklich weg“; nicht für Flurlampen (§5.7); R41", H, S, N),
    _row("manual_exception", "lamp_state", GUARD, R.PERSISTED, "§5.4: Ist unklar, keine Aktion", H, N),
    _row("manual_exception", "lamp_reachable", GUARD, R.PERSISTED, "§5.4: nicht erreichbar, Lampe draußen", H, N),
    _row("reset_bounds", "sleep_transition", SAFE, R.PERSISTED, "Design §3.3 Schritt 3: bestätigte Übergangszeiten", N),
    _row("reset_bounds", "presence", SAFE, R.PERSISTED, "R28: erst bei bestätigtem „wirklich weg“", N),
    _row("reset_bounds", "button_events", EVENT, R.EVENT_POINTER, "R11, R29", N),
    _row("room_override", "button_events", EVENT, R.EVENT_POINTER, "R11, R29, R30", N),
    _row("room_override", "presence", ASSUME, R.PERSISTED, "R2: endet beim Gehen zu den Eltern", S, N),
    # --- modes -------------------------------------------------------------
    _row("private_time", "private_time", FLAG, R.REEVALUATE, "§5.1 Prio 4", H, S, U, N),
    _row("private_time", "date_time", FLAG, R.REEVALUATE, "§5.1: Date wie Private Time", H, S, U, N),
    _row("homeoffice", "homeoffice", FLAG, R.REEVALUATE, "§5.1 Prio 5", H, S, U, N),
    _row("work_light", "work_light", FLAG, R.REEVALUATE, "§5.1: endet nur per Knopf, daher bleibt es bei unklarem Wert", H, N),
    _row("work_light", "presence", ASSUME, R.REEVALUATE, "R2: endet beim Gehen zu den Eltern", S, N),
    # --- areas -------------------------------------------------------------
    _row("hallway", "motion_events", EVENT, R.EVENT_POINTER, "R6, R29", N),
    _row("hallway", "hallway_motion", TRIGGER, R.DEADLINE, "§5.7, R6: der Stand hält oder beendet eine Bewegung, er schaltet nie ein; unbekannt startet die Auto-Off-Frist", H, S, U, N),
    _row("hallway", "lamp_state", GUARD, R.PERSISTED, "§5.7: beobachtetes Einschalten startet die Auto-Off-Frist, egal durch wen; unklar, keine Aktion", H, N),
    _row("hallway", "hallway_dark", GATE, R.DEADLINE, "§5.7: Schwelle entscheidet nur beim Einschalten", H, S, U, N),
    _row("hallway", "sleep_state", (B.USE, B.USE, B.KEEP, B.KEEP, B.INACTIVE), R.DEADLINE, "§5.7: Nachtstufe während Sleep", H, S, U, N),
    _row("bathroom", "lamp_state", GUARD, R.DEADLINE, "§5.7, R43: Frist ab bestätigtem Einschalten", H, N),
    _row("bathroom", "presence", SAFE, R.DEADLINE, "§5.7: bei „wirklich weg“ früher aus", H, S, U, N),
    # --- media -------------------------------------------------------------
    _row("media_choice", "tv_power", (B.USE, B.KEEP, B.KEEP, B.KEEP, B.KEEP), R.PERSISTED, "D11: Nur ein bestätigt ausgeschalteter Fernseher beendet das Warten sofort. Nach dem Ende der Wiedergabe wartet Luma sonst bis zu 30 s, bei unklarer Quelle bis zu 5 min."),
    _row("media_choice", "media_lead", FLAG, R.PERSISTED, "R14: kurz unbekannt hält die letzte Medienregel (Start 5 min), dann normale Kette; kein Rückgriff auf andere Quellen", H, N),
    _row("media_choice", "media_activity", FLAG, R.PERSISTED, "§5.3: ohne Menü-Zustand gilt der Quellen-Standard; kurz unbekannte Wiedergabe derselben Quelle hält die letzte Medienregel", H, N),
    _row("media_choice", "title_key", CHAIN, R.PERSISTED, "R14: neue Titel erben den Quellen-Standard", H, S, N),
    _row("media_choice", "media_session", FLAG, R.PERSISTED, "R14: Sitzung hält den Umschalter", H, S, U, N),
    _row("theater_switch", "media_session", FLAG, R.PERSISTED, "R14: neue Sitzung beendet den Umschalter", H, S, U, N),
    _row("theater_switch", "title_key", (B.USE, B.INACTIVE, B.INACTIVE, B.INACTIVE, B.INACTIVE), R.PERSISTED, "R14: „Merken“ nur mit bestätigtem Titelschlüssel", N),
    _row("bias_light", "tv_power", (B.USE, B.KEEP, B.KEEP, B.KEEP, B.KEEP), R.REEVALUATE, "R13: nur bestätigter Fernsehzustand"),
    _row("pause_light", "sleep_state", (B.USE, B.INACTIVE, B.INACTIVE, B.INACTIVE, B.INACTIVE), R.REEVALUATE, "R15: nur bei bestätigtem Wachzustand"),
    _row("pause_light", "media_playback", (B.USE, B.INACTIVE, B.INACTIVE, B.INACTIVE, B.INACTIVE), R.REEVALUATE, "R15: nur bei bestätigtem „pausiert“", N),
    _row("pause_light", "media_lead", FLAG, R.PERSISTED, "R14, R15: die gehaltene Entscheidung umfasst das Pause-Licht", H, N),
    # --- sleep -------------------------------------------------------------
    _row("sleep_off", "sleep_state", SAFE, R.PERSISTED, "Design §7: kein neuer Hard-Off bei unklarem Schlafzustand", H, N),
    _row("sleep_off", "sleep_transition", SAFE, R.PERSISTED, "R1: kein zweiter Hard-Off nach Neustart", H, N),
    _row("sleep_off", "lamp_origin", GUARD, R.PERSISTED, "R1: unklare Herkunft schützt beim Hard-Off nur, wenn erst nach dem Einschlafen beobachtet", H, S, N),
    _row("sleep_off", "lamp_state", GUARD, R.PERSISTED, "R1: nur Lampen, deren Ist zum letzten eigenen Ziel passt", H, N),
    _row("night_path", "sleep_state", (B.USE, B.USE, B.KEEP, B.KEEP, B.INACTIVE), R.DEADLINE, "§5.4: Nachtweg nur während Sleep", H, S, U, N),
    _row("night_path", "button_events", EVENT, R.EVENT_POINTER, "R6, R29", N),
    _row("night_path", "motion_events", EVENT, R.EVENT_POINTER, "R6, R29", N),
    _row("waking", "sleep_state", SAFE, R.RESUME, "Design §7: kein neues Wecken bei unklarem Schlafzustand", H, N),
    _row("waking", "sleep_transition", SAFE, R.RESUME, "R7: Beginn von Waking als Bezug", H, N),
    _row("waking", "presence", ASSUME, R.RESUME, "R2: Waking nur, wenn Benni zuhause ist", S, N),
    # --- simulation --------------------------------------------------------
    _row("presence_sim", "simulation_frame", (B.USE, B.USE, B.KEEP, B.KEEP, B.INACTIVE), R.RESUME, "§5.6: laufende Simulation bis Fensterende, neue startet nicht; R32", H, N),
    _row("presence_sim", "presence", ASSUME, R.RESUME, "Benni 19.12.; bewusst: bei Ausfall auf Reisen keine Simulation", S, N),
    _row("presence_record", "lamp_state", (B.USE, B.INVALIDATE, B.INVALIDATE, B.INVALIDATE, B.INVALIDATE), R.DISCARD, "R17: nur gültiges Ist, Ausfall macht den Abend unbrauchbar", H, N),
    _row("presence_record", "presence", (B.USE, B.USE, B.INVALIDATE, B.INVALIDATE, B.INVALIDATE), R.DISCARD, "R17: nur echte Anwesenheitsabende", S, U, N),
    _row("away_off", "presence", ASSUME, R.REEVALUATE, "Benni 19.12.", S, N),
    _row("away_off", "home_left", TRIGGER, R.REEVALUATE, "R3: 30 s Nachleuchten, nur bestätigt", H, S, U, N),
    _row("away_off", "simulation_frame", (B.USE, B.USE, B.KEEP, B.KEEP, B.INACTIVE), R.REEVALUATE, "§5.6: Simulationsvertrag unklar", H, N),
    # --- wish and design ---------------------------------------------------
    _row("group_release", "light_groups", (B.USE, B.USE, B.PROTECT, B.PROTECT, B.PROTECT), R.REEVALUATE, "§5.1: Lampen ohne Gruppe bleiben unberührt", H, S, N),
    _row("day_phase_wish", "day_phase", (B.USE, B.USE, B.LAST_VALID_THEN_NEUTRAL, B.LAST_VALID_THEN_NEUTRAL, B.LAST_VALID_THEN_NEUTRAL), R.PERSISTED, "§5.0, R12: Brennendes bleibt, neu Einschaltendes nimmt die letzte gültige Phase, sonst neutral", H, S, N),
    _row("device_limits", "lamp_capabilities", (B.USE, B.USE, B.PROTECT, B.PROTECT, B.PROTECT), R.REEVALUATE, "§4.2, R19: ohne Fähigkeiten keine Farb- oder Kelvin-Aktion", H, S, U, N),
    _row("light_source", "season", CHAIN, R.REEVALUATE, "§4.3: ohne Jahreszeit gilt der Standardordner", H, S, U, N),
    _row("light_source", "occasion", CHAIN, R.REEVALUATE, "§4.3: ohne Anlass gilt die Jahreszeit", H, S, U, N),
    _row("light_source", "colour_sample", CHAIN, R.PERSISTED, "R20: Ausfall führt zur nächsten Quelle, nie zu Dunkel", H, S, U, N),
    _row("light_source", "lamp_state", GUARD, R.REEVALUATE, "R36: keine Aktion auf unklarem Ist", H, S, U, N),
    _row("light_source", "lamp_reachable", GUARD, R.REEVALUATE, "§5.4: nicht erreichbar, keine Aktion", H, S, U, N),
    _row("light_source", "cover", CHAIN, R.PERSISTED, "R33: Platzhalter zählt nicht als Cover", H, N),
    _row("screen_harmony", "screen_colours", CHAIN, R.DISCARD, "Design §7, R22: Haltefrist, dann Rückfallkette; Neustart verwirft", N),
    _row("screen_harmony", "media_session", CHAIN, R.DISCARD, "R22: Sitzungswechsel verwirft", H, S, U, N),
    # --- execution ---------------------------------------------------------
    _row("calibration", "room_lux", SAFE, R.RESUME, "§7.1, R9: gemessen wird nur ein gültiger Rohwert", H, S, U, N),
    _row("calibration", "sleep_state", TRIGGER, R.RESUME, "§7.1: nur bestätigter Schlaf oder bestätigtes Wecken bricht ab", H, S, U, N),
    _row("calibration", "presence", TRIGGER, R.RESUME, "§7.1: nur bestätigte Abwesenheit bricht ab", H, S, U, N),
    _row("calibration", "button_events", EVENT, R.EVENT_POINTER, "§5.4: ein Raumtaster bricht den Lauf ab", N),
    _row("calibration", "lamp_origin", TRIGGER, R.RESUME, "R41: ein Eingriff von Hand bricht ab", H, S, U, N),
    _row("calibration", "lamp_state", GUARD, R.RESUME, "§7.1: gemessen wird erst, wenn alle Lampen den Schritt zeigen", H, S, U, N),
    _row("calibration", "lamp_reachable", GUARD, R.RESUME, "§5.4: nicht erreichbare Lampen werden nicht gemessen", H, S, U, N),
    _row("test_mode", "lamp_state", GUARD, R.RESUME, "§7.2: ein Farbtest braucht eine Lampe, die Farbe meldet", H, S, U, N),
    _row("execution", "lamp_state", GUARD, R.REEVALUATE, "R36: erst mit frischem Ist neu entscheiden", H, N),
    _row("execution", "lamp_reachable", GUARD, R.REEVALUATE, "§5.4: nicht erreichbar, keine Aktion", H, N),
)  # fmt: skip

_BY_KEY: Final[Mapping[tuple[str, str], Row]] = {
    (row.rule, row.input): row for row in MATRIX
}


def row_for(rule: str, input_name: str) -> Row:
    """The one row of a rule and input. Unknown pairs are a programming error."""
    try:
        return _BY_KEY[(rule, input_name)]
    except KeyError:
        raise KeyError(
            f"No quality row for rule {rule!r} and input {input_name!r}"
        ) from None


def _assumed_presence(settings: Settings) -> str:
    return "home" if settings.unknown_presence == "present" else "away"


# The only input with a configurable assumption: presence (Benni, 19.12.2026).
ASSUMPTIONS: Final[Mapping[str, Callable[[Settings], object]]] = {
    "presence": _assumed_presence,
}


@dataclass(frozen=True)
class Resolution:
    rule: str
    input: str
    usability: Usability
    behaviour: Behaviour
    value: object = None
    assumed: bool = False

    @property
    def message(self) -> str:
        return describe(self.rule, self.input, self.usability)


def describe(rule: str, input_name: str, usability: Usability) -> str:
    """German sentence for the "Warum" view: what Luma does with this input."""
    behaviour = row_for(rule, input_name).behaviour(usability)
    label = INPUTS[input_name].label
    if usability is Usability.VALID:
        return f"{label} ist gültig: {BEHAVIOUR_TEXT[behaviour]}."
    return f"{label} ist {USABILITY_TEXT[usability]}: {BEHAVIOUR_TEXT[behaviour]}."


def resolve(
    rule: str,
    input_name: str,
    fact: Fact,
    settings: Settings,
    *,
    last_valid: object = None,
) -> Resolution:
    """Apply the matrix to one fact.

    ``last_valid`` is the last valid value Luma remembers for this input, if any.
    The value of an unclear fact is never passed on, except the assumption from
    the settings and the remembered last valid value.
    """
    behaviour = row_for(rule, input_name).behaviour(fact.usability)
    value: object = None
    assumed = False
    match behaviour:
        case Behaviour.USE:
            value = fact.value
        case Behaviour.ASSUME_CONFIGURED:
            value, assumed = ASSUMPTIONS[input_name](settings), True
        case Behaviour.LAST_VALID_THEN_NEUTRAL:
            value = last_valid
        case _:
            pass
    return Resolution(rule, input_name, fact.usability, behaviour, value, assumed)


def render_markdown() -> str:
    """The generated document ``docs/qualitaetsmatrix.md``."""
    out = [
        "# Qualitätsmatrix Luma",
        "",
        "> Erzeugt aus `src/kaleido_luma/quality.py`, nicht von Hand ändern "
        "(`uv run python scripts/render_quality_matrix.py`).",
        "> Grundlage: Lastenheft §3 und O11, §15 R12; Design §7. Luma rechnet Frische "
        "und Qualität nicht selbst nach, es nimmt die Bewertung von Prisma und Kaleido.",
        "",
        "**Vorgaben von Benni (19.12.2026)**",
        "",
        "- Meldet die Anwesenheitserkennung „unbekannt“, gilt Benni als **anwesend**. "
        "Das ist ein Standardwert und in den Einstellungen auf „abwesend“ umstellbar "
        "(`unknown_presence`).",
        "- Die Kalender-Tagesart „Abwesend“ ist kein Ersatz für die Anwesenheit. "
        "Sie ist deshalb kein Eingang dieser Matrix.",
        "- Nach „Wohnung verlassen“ bleibt das Licht aus, auch wenn die Anwesenheit "
        "danach unbekannt wird. „Unbekannt gilt als anwesend“ ist keine bestätigte "
        "Rückkehr (Regel `departure_lock`).",
        "- Bewusst hingenommen: Fällt die Anwesenheitserkennung auf einer Reise aus, "
        "läuft keine Anwesenheitssimulation.",
        "",
        "**Neutraler Wunsch (R12):** Fehlt eine gültige Tagesphase und gab es noch nie "
        "eine, gilt 4000 K bei 50 %, ohne Ersatzphase.",
        "",
        "**Lesart:** Je Regel und gelesenem Eingang eine Zeile. † bedeutet: "
        "Vorschlag des Autors, den Lastenheft, Design und Benni noch nicht entscheiden "
        "(im Review zu prüfen). Ohne † folgt die Zelle einer Entscheidung der Quelle. "
        "Die Spalte „Neustart“ sagt, was beim Wiederanlauf mit dem Eingang geschieht.",
        "",
        "| Verhalten | Bedeutung |",
        "|---|---|",
    ]
    out += [f"| `{b.value}` | {text} |" for b, text in BEHAVIOUR_TEXT.items()]
    out += ["", "| Neustart | Bedeutung |", "|---|---|"]
    out += [f"| `{r.value}` | {text} |" for r, text in RESTART_TEXT.items()]
    columns = (V, H, S, U, N)
    for rule in RULES:
        out += [
            "",
            f"## `{rule.id}`: {rule.title}",
            "",
            f"Modul `{rule.module}` · Lastenheft {rule.section}",
            "",
            "| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for row in (r for r in MATRIX if r.rule == rule.id):
            cells = [
                f"`{row.behaviour(c).value}`{' †' if c in row.proposed else ''}"
                for c in columns
            ]
            out.append(
                f"| {INPUTS[row.input].label} (`{row.input}`) | "
                + " | ".join(cells)
                + f" | `{row.restart.value}` | {row.source} |"
            )
    return "\n".join(out) + "\n"
