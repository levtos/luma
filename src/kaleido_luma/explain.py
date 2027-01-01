"""Rule IDs and reasons (design §3.1). Base of the later "Warum" view.

A rule name is at the same time its rule ID in journal, replay and the view.
Messages are German user text (Du-Form) and never contain private values.
"""

from collections.abc import Collection, Iterable, Mapping
from datetime import date, datetime
from typing import Final, cast

from kaleido_sdk import Document, InputRef, Inputs, Reason

from kaleido_luma import colouring, contracts, measuring
from kaleido_luma.design import framing
from kaleido_luma.design.wish import DayPhase, Plan, Target, WishBasis
from kaleido_luma.facts import Usability, read_fact
from kaleido_luma.observations import Lamp, read_members, read_season_and_occasions
from kaleido_luma.quality import RULES, describe
from kaleido_luma.rules.chain import Cause, Decision, Light
from kaleido_luma.rules.manual import Protection
from kaleido_luma.rules.media import ACTIVE, Media
from kaleido_luma.settings import Settings
from kaleido_luma.state import Calibration, MediaOverride, SimulationRun, TrialRun

RULE_IDLE: Final = "idle"
RULE_SETUP_OPEN: Final = "setup_open"
RULE_NEUTRAL_WISH: Final = "neutral_wish"

# Reasons that belong to no chain rule, plus the ID of every rule of the matrix.
GENERAL_RULE_IDS: Final[tuple[str, ...]] = (
    RULE_IDLE,
    RULE_SETUP_OPEN,
    RULE_NEUTRAL_WISH,
    "private_light",
)
RULE_IDS: Final[tuple[str, ...]] = GENERAL_RULE_IDS + tuple(rule.id for rule in RULES)


PHASE_NAMES: Final = {
    "early_morning": "Frühmorgen",
    "morning": "Morgen",
    "late_morning": "Spätmorgen",
    "forenoon": "Vormittag",
    "midday": "Mittag",
    "afternoon": "Nachmittag",
    "late_afternoon": "später Nachmittag",
    "early_evening": "früher Abend",
    "evening": "Abend",
    "late_evening": "Spätabend",
    "early_night": "frühe Nacht",
    "night": "Nacht",
}


def reason(rule_id: str, message: str, need: Document | None = None) -> Reason:
    """Only known rule IDs reach journal, replay and the "Warum" view."""
    if rule_id not in RULE_IDS:
        raise ValueError(f"Unknown rule ID {rule_id!r}")
    return Reason(rule_id=rule_id, message=message, need=need)


def _lamps(lamps: Iterable[str]) -> Document:
    return {"lamps": [*sorted(lamps)]}


def idle() -> Reason:
    return reason(RULE_IDLE, "Luma wünscht gerade kein Licht.")


def setup_open(
    missing: tuple[str, ...] = (),
    connected: bool = False,
    *,
    outside_unknown: bool = False,
) -> Reason:
    """``missing`` names the Prisma contracts Luma still waits for."""
    message = (
        "Die Einrichtung ist nicht abgeschlossen: Luma wertet keine Regeln aus "
        "und sendet nichts von selbst."
    )
    if not connected:
        message += " Von Prisma kommen noch keine Daten."
    elif missing:
        message += f" Diese Prisma-Verträge fehlen noch: {', '.join(missing)}."
    need: Document = {"missing_contracts": [*missing]} if missing else {}
    if outside_unknown:
        need["outsideUnknown"] = True
    return reason(RULE_SETUP_OPEN, message, need or None)


def neutral_wish(settings: Settings) -> Reason:
    return reason(
        RULE_NEUTRAL_WISH,
        "Es gibt noch nie eine gültige Tagesphase: Luma nimmt den neutralen Wunsch "
        f"{settings.neutral_kelvin} K bei {settings.neutral_brightness_percent} %.",
    )


def _day_phase(day: DayPhase, settings: Settings) -> Reason:
    if day.phase is None:
        return neutral_wish(settings)
    name = PHASE_NAMES[day.phase.detail]
    need: Document = {"phase": day.phase.detail}
    if day.basis is WishBasis.PHASE:
        return reason(
            "day_phase_wish", f"Helligkeit und Farbton folgen der Phase {name}.", need
        )
    return reason(
        "day_phase_wish",
        "Die Tagesphase ist unklar: Brennendes Licht bleibt, neues nimmt die "
        f"letzte gültige Phase ({name}).",
        need,
    )


CAUSE_MESSAGES: Final[dict[Cause, tuple[str, str]]] = {
    Cause.SLEEP: ("sleep_off", "Du schläfst: Luma schaltet nichts von selbst ein."),
    Cause.LEFT_GLOW: (
        "departure_lock",
        "Wohnung verlassen: Das Licht leuchtet noch kurz nach.",
    ),
    Cause.LEFT: (
        "departure_lock",
        "Wohnung verlassen: Das Licht bleibt aus, bis eine neuere Rückkehr "
        "bestätigt ist.",
    ),
    Cause.AWAY_GLOW: ("away_off", "Du bist weg: Das Licht leuchtet noch kurz nach."),
    Cause.AWAY: ("away_off", "Du bist weg: Das Licht bleibt aus."),
    Cause.PARENTS: ("away_off", "Du bist bei deinen Eltern: Das Licht bleibt aus."),
    Cause.BRIGHT: ("dark_gate", "Der Raum ist hell genug: Das Licht bleibt aus."),
    Cause.BRIGHT_BURNING: (
        "dark_gate",
        "Es ist wieder hell: Das Licht brennt noch bis zum Ende der Mindestbrenndauer.",
    ),
    Cause.MEDIA_END: (
        "media_choice",
        "Wiedergabe beendet. Das Licht bleibt, bis der Fernseher ausgeht, etwas Neues startet oder die Wartezeit endet.",
    ),
    Cause.MEDIA_UNKNOWN: (
        "media_choice",
        "Wiedergabe unklar. Das Licht bleibt bis zur nächsten klaren Meldung oder bis die Wartezeit endet.",
    ),
    Cause.THEATER: ("media_choice", "Theater-Mode: Der Wohnbereich bleibt dunkel."),
    Cause.PAUSE: ("pause_light", "Pause: Das Licht geht gedimmt an."),
    Cause.WORK: (
        "work_light",
        "Arbeitslicht: Das Deckenlicht ist hell, dazu das Licht der Tagesphase.",
    ),
    Cause.PRIVATE: ("private_time", "Private Time oder Date: Das Licht ist gedimmt."),
    Cause.HOMEOFFICE: ("homeoffice", "Homeoffice: Das Licht ist kühlweiß."),
    Cause.DARK_UNKNOWN: (
        "dark_gate",
        "Unklar, ob der Raum dunkel ist: Brennendes Licht bleibt, neues geht nicht an.",
    ),
}


def chain(decision: Decision, legacy: bool = False) -> list[Reason]:
    """Why light may burn or not. A dark room needs no reason of its own."""
    reasons: list[Reason] = []
    if decision.cause in CAUSE_MESSAGES:
        rule, message = CAUSE_MESSAGES[decision.cause]
        if legacy and decision.cause in (Cause.THEATER, Cause.PAUSE):
            message += " Kein Wohnbereich markiert. Alle Gruppen sind beteiligt."
        reasons.append(reason(rule, message))
    if decision.assumed is not None:
        reasons.append(quality("presence_gate", "presence", decision.assumed))
    return reasons


def rooms(on: Iterable[str], off: Iterable[str]) -> list[Reason]:
    """What the room buttons hold right now."""
    reasons: list[Reason] = []
    for lamps, message in (
        (on, "Raumtaster „an“: Dieses Licht bleibt an, bis du dort „aus“ drückst."),
        (
            off,
            "Raumtaster „aus“: Diese Lampen bleiben aus, bis du dort „an“ drückst, "
            "schläfst oder wirklich weg bist.",
        ),
    ):
        if names := sorted(lamps):
            reasons.append(reason("room_override", message, _lamps(names)))
    return reasons


def wish(
    plan: Plan,
    day: DayPhase,
    decision: Decision,
    settings: Settings,
    held_on: bool = False,
) -> list[Reason]:
    """Reasons for the light wish. Nothing to say if no lamp is concerned."""
    reasons: list[Reason] = []
    if plan.concerns_light and (held_on or decision.light in (Light.ON, Light.HOLD)):
        reasons.append(_day_phase(day, settings))
    if plan.ties:
        reasons.append(
            reason(
                "group_release",
                "Lampen liegen in gleich großen Gruppen: Es gilt die eingestellte "
                "Reihenfolge. Du kannst sie in den Einstellungen ändern.",
                {"groups": [[*pair] for pair in plan.ties]},
            )
        )
    by_cause: dict[Protection, list[str]] = {}
    for lamp, cause in plan.protected.items():
        by_cause.setdefault(cause, []).append(lamp)
    for cause, rule_id, message in (
        (
            Protection.MANUAL,
            "manual_exception",
            "Von Hand geändert: Luma lässt diese Lampen in Ruhe, bis du schläfst "
            "oder wirklich weg bist.",
        ),
        (
            Protection.ORIGIN,
            "manual_exception",
            "Unklar, wer diese Lampen zuletzt geschaltet hat: Luma lässt sie in "
            "Ruhe, bis du schläfst oder wirklich weg bist.",
        ),
        (
            Protection.UNCLEAR,
            "execution",
            "Nicht erreichbar oder Ist unklar: Luma tut an diesen Lampen nichts.",
        ),
        (
            Protection.CAPABILITY,
            "device_limits",
            "Fähigkeiten unbekannt: Luma tut an diesen Lampen nichts.",
        ),
        (
            Protection.GROUP,
            "group_release",
            "Eine Lichtgruppe ist nicht lesbar: Ihre Lampen bleiben unberührt.",
        ),
    ):
        if lamps := by_cause.get(cause):
            reasons.append(reason(rule_id, message, _lamps(lamps)))
    if plan.unselected:
        reasons.append(
            reason(
                "group_release",
                "Eine Lichtgruppe enthält Lampen, die nicht für Luma ausgewählt sind.",
                _lamps(plan.unselected),
            )
        )
    if plan.clamped:
        reasons.append(
            reason(
                "device_limits",
                "Der Farbton ist auf den Bereich der Lampe begrenzt.",
                _lamps(plan.clamped),
            )
        )
    return reasons


def sending(
    gave_up: Iterable[str],
    held: Iterable[str],
    refused: Iterable[str],
    releases: Iterable[object],
) -> list[Reason]:
    """What happened on the way to the lamps; a release always needs a reason."""
    reasons: list[Reason] = []
    for lamps, message in (
        (
            gave_up,
            "Diese Lampen haben den Wunsch nicht übernommen: Luma versucht es erst "
            "bei einer Änderung wieder.",
        ),
        (
            held,
            "Der Ausgang des letzten Befehls ist unbekannt: Luma wartet auf eine "
            "neue Beobachtung.",
        ),
        (refused, "Kaleido hat Befehle an diese Lampen nicht ausgeführt."),
    ):
        if names := sorted(set(lamps)):
            reasons.append(reason("execution", message, _lamps(names)))
    if tuple(releases):
        reasons.append(
            reason(
                "execution",
                "Eine neue Beobachtung liegt vor: Luma hebt die Sperre nach "
                "unbekanntem Ausgang auf.",
            )
        )
    return reasons


def bathroom(off: Mapping[str, str]) -> list[Reason]:
    messages = {
        "limit": "Das Badlicht hat seine höchste Brenndauer erreicht: Luma "
        "schaltet es aus.",
        "away": "Du bist wirklich weg: Luma schaltet das Badlicht aus.",
    }
    return [
        reason("bathroom", message, _lamps(sorted(names)))
        for cause, message in messages.items()
        if (names := [lamp for lamp, why in off.items() if why == cause])
    ]


def hallway(lit: Iterable[str], off: Iterable[str], night: bool) -> list[Reason]:
    stage = "Nachtstufe" if night else "Wachstufe"
    reasons: list[Reason] = []
    for lamps, message in (
        (lit, f"Bewegung im Flur: Das Flurlicht ist an ({stage})."),
        (off, "Keine Bewegung im Flur und die Zeit ist um: Luma schaltet es aus."),
    ):
        if names := sorted(lamps):
            reasons.append(reason("hallway", message, _lamps(names)))
    return reasons


def night_path(step: str, lit: Iterable[str]) -> list[Reason]:
    messages = {
        "out": "Nachtweg: Das Nachtlicht ist an.",
        "leaving": "Nachtweg: Bewegung im Flur, das Nachtlicht geht gleich aus.",
        "away": "Nachtweg: Luma wartet auf deinen Rückweg.",
        "back": "Nachtweg: Rückweg, das Nachtlicht ist kurz an.",
    }
    if step not in messages:
        return []
    names = sorted(lit)
    return [reason("night_path", messages[step], _lamps(names) if names else None)]


def waking(lit: Iterable[str], over: bool) -> list[Reason]:
    message = (
        "Das Wecklicht ist vorbei: Es geht aus, ab jetzt gelten die normalen Regeln."
        if over
        else "Wecken: Das Wecklicht läuft, auch wenn der Raum hell ist."
    )
    return [reason("waking", message, _lamps(lit))] if (lit := sorted(lit)) else []


def test(run: TrialRun) -> list[Reason]:
    what = (
        "Simulation: die Lampen folgen den gewählten Werten"
        if run.kind == "simulation"
        else "Farbtest: die gewählten Lampen zeigen die Testfarbe"
    )
    if preview := run.values.get("comparison"):
        what += f". {preview}"
    return [
        reason(
            "test_mode",
            f"Luma-Test. {what}. Endet spätestens eine Stunde nach der letzten "
            "Änderung.",
            {
                "test": "Luma-Test",
                "kind": run.kind,
                "folder": bool(run.values.get("folder")),
            },
        )
    ]


def presence_simulation(run: SimulationRun | None) -> list[Reason]:
    if run is None:
        return []
    if run.evening is None:
        message = (
            "Anwesenheitssimulation: noch kein aufgezeichneter Abend, "
            "Licht bis zur frühen Nacht."
        )
    else:
        day = date.fromisoformat(run.evening)
        message = (
            f"Anwesenheitssimulation: der Abend vom {day:%d.%m.} wird nachgespielt."
        )
    return [reason("presence_sim", message, {"evening": run.evening})]


def media_override(override: MediaOverride | None) -> list[Reason]:
    if override is None:
        return []
    label = "Screen Harmony" if override.choice == "immersive" else "Theater-Mode"
    return [
        reason(
            "media_choice",
            f"Für diese Wiedergabe umgeschaltet: {label}.",
            {"source": override.source, "choice": override.choice},
        )
    ]


_ROLES: Final[Mapping[str, str]] = {
    "screen": "vom Bildschirm",
    "title": "aus dem gewählten Ordner",
    "season": "aus dem Jahreszeit-Ordner",
    "standard": "aus dem Standardordner",
    "sunrise": "aus dem Sonnenaufgangs-Ordner",
}


def light_sources(shown: Iterable[colouring.Shown]) -> list[Reason]:
    """Where the colours come from, and that a source gave nothing."""
    result = []
    for item in shown:
        if not item.role:
            message = "Keine Lichtquelle liefert Farben: Luma zeigt Weiß."
        else:
            where = (
                "aus dem Notfallbild"
                if item.role == "emergency"
                else _ROLES.get(item.role, f"aus dem Ordner für {item.name}")
            )
            message = f"Farben {where}."
            if item.failed:
                message = f"Eine Lichtquelle liefert nichts. Farben {where}."
            if not item.lamps:
                message = f"Das Bild {where} ist farblos: Luma zeigt Weiß."
        need: Document = {
            "role": item.role,
            "template": item.template if item.role != "screen" else None,
            "lamps": [*item.lamps],
            "failed": [*item.failed],
        }
        if item.progress:
            message += " " + item.progress
        if item.brightness_limit:
            picture, maximum = item.brightness_limit
            message += (
                f" Bild wäre {picture} %, in dieser Tagesphase höchstens {maximum} %."
            )
        result.append(reason("light_source", message, need))
    return result


def private_look(mode: str, configured: str, shown: colouring.Shown | None) -> Reason:
    if shown is not None and shown.role == "private":
        template = "Private Time" if configured == "private-time" else configured
        message = f"{mode}: Das Licht zeigt die Vorlage „{template}“."
    elif shown is not None and shown.role == "screen":
        message = f"{mode}: Das Licht folgt dem Live-Bild."
        if configured != "immersive":
            message += " Die gewählte Vorlage lieferte keine Farben."
    else:
        message = f"{mode}: Das Licht bleibt gedimmt und weiß."
        if configured != "white":
            message += " Es steht kein brauchbares Bild zur Verfügung."
    return reason(
        "private_light",
        message,
        {"mode": mode, "lamps": list(shown.lamps) if shown else []},
    )


def calibration(run: Calibration | None) -> list[Reason]:
    """Progress and result of a calibration run; the view reads ``need``."""
    if run is None:
        return []
    step, steps = measuring.progress(run)
    message = {
        "running": f"Einmessen läuft: Schritt {step} von {steps}.",
        "ending": "Einmessen: Luma schaltet die Messlampen wieder aus.",
        "done": "Einmessen fertig: Der Export liegt bereit.",
    }.get(run.status, f"Einmessen abgebrochen: {run.note}.")
    export = measuring.export(run)
    if run.status == "done" and export is None:
        message = "Einmessen fertig, aber keine Lampe wurde vollständig gemessen."
    need: Document = {
        "status": run.status,
        "room": run.room,
        "step": step,
        "steps": steps,
        "note": run.note,
        "skipped": dict(run.skipped),
        "unchanged": [*sorted({one.lamp for one in run.readings if one.unchanged})],
        "export": export,
    }
    return [reason("calibration", message, need)]


def quality(rule_id: str, input_name: str, usability: Usability) -> Reason:
    """Why a rule treats an input the way it does, straight from the matrix."""
    return reason(rule_id, describe(rule_id, input_name, usability))


def next_deadline(deadlines: Iterable[datetime | None]) -> datetime | None:
    """Earliest open deadline for ``due_at``; ``None`` when nothing is open."""
    open_deadlines = [deadline for deadline in deadlines if deadline is not None]
    if any(deadline.tzinfo is None for deadline in open_deadlines):
        raise ValueError("Deadlines need a time zone")
    return min(open_deadlines, default=None)


def per_lamp(
    reasons: list[Reason],
    inputs: Inputs,
    lamps: Mapping[str, Lamp],
    targets: Mapping[str, Target],
    main: Decision,
    normal: Decision,
    participants: Collection[str],
    plan: Plan,
    settings: Settings,
    overrides: Mapping[str, tuple[str, str, InputRef]],
    bias: Lamp | None,
) -> list[Reason]:
    """LH §8. Attach the winning rule at the same point as the final target."""
    rows: Document = {}
    signals = {
        Cause.SLEEP: contracts.SLEEP_VALUE,
        Cause.WAKING: contracts.SLEEP_VALUE,
        Cause.AWAY: contracts.PRESENCE_LOCATION,
        Cause.AWAY_GLOW: contracts.PRESENCE_LOCATION,
        Cause.PARENTS: contracts.PRESENCE_LOCATION,
        Cause.LEFT: contracts.HOME_LEFT,
        Cause.LEFT_GLOW: contracts.HOME_LEFT,
        Cause.MEDIA_END: contracts.MEDIA_PLAYBACK,
        Cause.MEDIA_UNKNOWN: contracts.MEDIA_LEAD,
        Cause.THEATER: contracts.MEDIA_LEAD,
        Cause.PAUSE: contracts.MEDIA_PLAYBACK,
        Cause.WORK: contracts.WORK_LIGHT,
        Cause.PRIVATE: contracts.DATE_TIME
        if read_fact(inputs, contracts.DATE_TIME).value is True
        else contracts.PRIVATE_TIME,
        Cause.HOMEOFFICE: contracts.HOMEOFFICE,
        Cause.DARK: contracts.DAY_PHASE_VALUE,
    }
    grouped: dict[tuple[str, str], list[str]] = {}
    for name, lamp in sorted((dict(lamps) | ({bias.id: bias} if bias else {})).items()):
        winning = main if name in participants else normal
        cause = winning.cause
        rule, text = CAUSE_MESSAGES.get(
            cause, ("day_phase_wish", "Dunkler Raum, Licht der Tagesphase.")
        )
        ref = signals.get(cause, contracts.ROOM_DARK_LIVING)
        goal = targets.get(name)
        if name in plan.protected:
            for reason_item in reasons:
                if (
                    isinstance(reason_item.need, dict)
                    and isinstance(reason_item.need.get("lamps"), list)
                    and name in cast(list[str], reason_item.need["lamps"])
                    and reason_item.rule_id
                    in (
                        "manual_exception",
                        "device_limits",
                        "execution",
                        "group_release",
                    )
                ):
                    rule, text = reason_item.rule_id, reason_item.message
                    break
        elif (
            goal
            and not goal.on
            and winning.light == Light.ON
            and cause != Cause.PRIVATE
        ):
            rule, text, ref = (
                "group_release",
                "Keine Freigabe für diese Phase.",
                contracts.DAY_PHASE_VALUE,
            )
        elif goal is None and name not in plan.kept and winning.light != Light.KEEP:
            rule, text, ref = (
                "group_release",
                "Keine aktive Gruppenzuordnung.",
                contracts.DAY_PHASE_VALUE,
            )
        if name in overrides:
            rule, text, ref = overrides[name]
        if name == settings.bias_switch:
            rule, text, ref = (
                "bias_light",
                "Nur der bestätigte TV-Zustand zählt.",
                contracts.TV_POWER,
            )
        fact = read_fact(inputs, ref)
        value = fact.value
        allowed = (
            set(PHASE_NAMES)
            | set(contracts.MEDIA_SOURCES)
            | {
                "home",
                "parents",
                "away",
                "awake",
                "sleep",
                "pre_sleep",
                "waking",
                "playing",
                "paused",
                "idle",
                "menu",
                "stopped",
            }
        )
        row: Document = {
            "rule": rule,
            "reason": text,
            "contract": ref.contract,
            "field": ref.field,
            "status": fact.usability.value,
            "value": value
            if isinstance(value, bool | int | float)
            or (isinstance(value, str) and value in allowed)
            else None,
            "group": goal.group if goal else None,
            "on": goal.on if goal else None,
            "target": goal.value() if goal else None,
            "input": ref.display_name,
            "since": fact.since.isoformat() if fact.since else None,
            "until": winning.deadline.isoformat()
            if winning.deadline and name not in overrides
            else None,
        }
        if name in plan.protected and name not in overrides:
            row.update(
                input="Beobachtete Änderung",
                since=lamp.origin_at.isoformat() if lamp.origin_at else None,
                contract=name,
                field="origin" if rule == "manual_exception" else "actual",
                value=lamp.origin if rule == "manual_exception" else lamp.on,
                status="valid" if lamp.reachable and lamp.on is not None else "unknown",
            )
        rows[name] = row
        if goal is not None:
            grouped.setdefault((rule, text), []).append(name)
    for (rule, text), names in grouped.items():
        for index, item in enumerate(reasons):
            if item.rule_id == rule and item.message == text:
                need = dict(item.need) if isinstance(item.need, dict) else {}
                if "lamps" not in need:
                    reasons[index] = item.model_copy(
                        update={"need": {**need, "lamps": [*names]}}
                    )
                break
        else:
            reasons.append(reason(rule, text, {"lamps": [*names]}))
    if not reasons:
        reasons = [idle()]
    if rows:
        first = reasons[0]
        need = dict(first.need) if isinstance(first.need, dict) else {}
        reasons[0] = first.model_copy(update={"need": {**need, "per_lamp": rows}})
    return reasons


def overview(
    reasons: list[Reason], inputs: Inputs, lamps: Mapping[str, Lamp], playing: Media
) -> list[Reason]:
    """Bounded, typed diagnostics. Never forward title/session keys or image data."""
    facts: Document = {}
    allowed = (
        set(PHASE_NAMES)
        | set(contracts.MEDIA_SOURCES)
        | set(ACTIVE)
        | {
            "stopped",
            "idle",
            "sleep",
            "pre_sleep",
            "awake",
            "waking",
            "home",
            "away",
            "parents",
        }
    )
    for key, ref in {
        "phase": contracts.DAY_PHASE_VALUE,
        "dark": contracts.ROOM_DARK_LIVING,
        "lux": contracts.ROOM_LUX,
        "lead": contracts.MEDIA_LEAD,
        "playback": contracts.MEDIA_PLAYBACK,
        "place": contracts.PRESENCE_LOCATION,
        "sleep": contracts.SLEEP_VALUE,
        "work": contracts.WORK_LIGHT,
        "office": contracts.HOMEOFFICE,
        "date": contracts.DATE_TIME,
        "private": contracts.PRIVATE_TIME,
        "tvPower": contracts.TV_POWER,
        "left": contracts.HOME_LEFT,
    }.items():
        item = read_fact(inputs, ref)
        v = item.value
        facts[key] = {
            "label": ref.display_name,
            "value": v
            if isinstance(v, bool)
            or (key == "lux" and isinstance(v, (int, float)))
            or (isinstance(v, str) and v in allowed)
            else None,
            "status": item.usability.value,
            "since": item.since.isoformat() if item.since else None,
        }
    actual: Document = {}
    for name, lamp in lamps.items():
        actual[name] = {
            "on": lamp.on,
            "reachable": lamp.reachable if lamp.reachability_known else None,
            "origin": (
                "luma"
                if lamp.origin == "automatic"
                and lamp.producer_id == contracts.PRODUCER_ID
                else lamp.origin
                if lamp.origin in ("manual", "automatic")
                else None
            ),
            "unclear": lamp.unclear_origin,
            "at": lamp.origin_at.isoformat() if lamp.origin_at else None,
            "brightness_percent": round(100 * lamp.brightness / 255)
            if lamp.brightness is not None
            else None,
            "kelvin": lamp.kelvin,
            "xy": list(lamp.xy) if lamp.xy else None,
            "known": lamp.modes is not None,
            "colour": lamp.colour,
            "white": lamp.colour_temperature,
            "simple": lamp.switch_only,
            "min": lamp.min_kelvin,
            "max": lamp.max_kelvin,
            "fade": lamp.transition,
        }
    season, occasions = read_season_and_occasions(inputs)
    active = read_fact(inputs, contracts.MEDIA_PLAYBACK)
    lead = read_fact(inputs, contracts.MEDIA_LEAD)
    title = read_fact(inputs, contracts.MEDIA_TITLE)
    looks: Document = {}
    for device, ref in contracts.LOOKS.items():
        if ref.field in inputs.get(ref.contract, {}):
            look = read_fact(inputs, ref)
            looks[device] = (
                look.value.strip()[:128]
                if look.usability is Usability.VALID and isinstance(look.value, str)
                else None
            )
    detail: Document = {
        "deviceLooks": looks,
        "facts": facts,
        "actual": actual,
        "season": season,
        "occasions": list(occasions[:64]),
        "members": {
            slot: [*sorted(members.intersection(lamps))]
            for slot in contracts.GROUP_SLOTS
            if (members := read_members(inputs, slot)[1]) is not None
        },
        "canSwitch": lead.usability is Usability.VALID
        and lead.value in contracts.MEDIA_SOURCES
        and lead.value != "homepods"
        and active.usability is Usability.VALID
        and active.value in ACTIVE,
        "hasTitle": title.usability is Usability.VALID and bool(title.value),
        "choice": "theater" if playing.theater else playing.picture or "standard",
        "choiceOrigin": "temporary"
        if playing.override
        else "prisma"
        if playing.prisma_look or playing.source in looks
        else "local",
        "look": playing.prisma_look[:128],
        "unmapped": playing.unmapped,
        "binding": framing.key(inputs),
        "framing": getattr(inputs, "data", {})
        .get("titles", {})
        .get(framing.key(inputs), {}),
        "held": playing.held,
        "ended": bool(playing.held and playing.hold and playing.hold.ended),
        "mediaUntil": playing.deadline.isoformat() if playing.deadline else None,
    }
    first = reasons[0]
    need = dict(first.need) if isinstance(first.need, dict) else {}
    reasons[0] = first.model_copy(update={"need": {**need, "overview": detail}})
    return reasons
