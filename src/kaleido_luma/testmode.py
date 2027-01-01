"""Colour test and live simulation, started from the view (LH §7.2, §7.3, §15 R24).

A colour test shows one catalogue colour on chosen lamps; everything else goes on
as usual. A simulation replaces single inputs and runs the rules on a copy of the
state, so real deadlines and memories stay as they were and nothing is recorded.
Both end by button or after an hour without a change. Every action stays Luma's
own; "Luma-Test" is only a note in the journal.
"""

from collections.abc import Mapping
from dataclasses import replace
from datetime import datetime, timedelta

from kaleido_sdk import Context, Document, FieldValue, InputRef, Inputs, snapshot

from kaleido_luma import contracts
from kaleido_luma.design import picture, sources
from kaleido_luma.design.colour import RGB, rgb_to_xy
from kaleido_luma.design.wish import Target
from kaleido_luma.observations import Lamp
from kaleido_luma.settings import LightSources, Settings, xy_value
from kaleido_luma.state import State, TrialRun

LASTS = timedelta(minutes=60)
TICK = timedelta(seconds=60)
# Luma looks every minute; a longer silence was a restart, which ends a test.
SILENCE = timedelta(seconds=150)

MAIN_PHASES = contracts.DETAIL_PHASES
# What a simulation value stands for; phase, sleep and place need more fields.
PLAIN: Mapping[str, tuple[InputRef, ...]] = {
    "dark": (contracts.ROOM_DARK_LIVING, contracts.ROOM_DARK_HALLWAY),
    "media": (contracts.MEDIA_LEAD,),
    "playback": (contracts.MEDIA_PLAYBACK,),
    "work": (contracts.WORK_LIGHT,),
    "private": (contracts.PRIVATE_TIME,),
    "homeoffice": (contracts.HOMEOFFICE,),
    "motion": (contracts.HALLWAY_MOTION,),
}


def _copy(current: State) -> Document:
    """What a simulation starts from: without recordings, runs and attempts."""
    bare = replace(
        current,
        evenings={},
        simulation=None,
        calibration=None,
        trial=None,
        execution={},
    )
    return bare.to_document()


def command(
    inputs: Inputs, current: State, now: datetime, settings: Settings = Settings()
) -> TrialRun | None:
    """The test in force after the events of the view."""
    run = current.trial
    activation = getattr(inputs, "activation", None)
    if run is not None and (now >= run.until or now - run.seen > SILENCE):
        run = None
    # Switched off and on again: the view could not send a stop while Luma was off.
    if (
        run is not None
        and run.kind == "colour"
        and run.values.get("activation", activation) != activation
    ):
        run = None
    for item in sorted(getattr(inputs, "events", ()), key=lambda one: one.order):
        if item.kind != contracts.TEST:
            continue
        payload = item.payload
        action = payload.get("action")
        if action == "stop":
            run = None
        elif action in ("colour", "folder"):
            lamps, colour = payload.get("lamps"), payload.get("colour")
            setup = settings.colour_sources
            profile = payload.get("profile")
            if profile:
                lamps = list(
                    next((p.lamps for p in setup.profiles if p.name == profile), ())
                )
            values_for_test: dict[str, str | bool] = {}
            if action == "folder":
                colour = payload.get("folder")
                if not isinstance(colour, str) or not colour:
                    continue
                values_for_test["folder"] = True
            elif not isinstance(colour, str) or colour not in sources.palette(setup):
                continue
            if "xy" in payload:
                try:
                    x, y = xy_value(payload["xy"])
                except ValueError:
                    continue
                values_for_test.update(x=str(x), y=str(y))
            if isinstance(lamps, list) and lamps and action == "colour":
                sample = sources.palette(setup)[str(colour)]
                old = sources.calibrated(sample, str(lamps[0]), setup, str(colour))
                target = rgb_to_xy(sample)
                values_for_test["comparison"] = (
                    f"Ziel {target[0]:.4f}/{target[1]:.4f} · Vorher {old[0]:.4f}/{old[1]:.4f} · Nachher {float(values_for_test.get('x', str(old[0]))):.4f}/{float(values_for_test.get('y', str(old[1]))):.4f}"
                )
            if isinstance(lamps, list) and lamps:
                if isinstance(activation, str):
                    values_for_test["activation"] = activation
                run = TrialRun(
                    "colour",
                    now,
                    now + LASTS,
                    now,
                    lamps=tuple(str(name) for name in lamps),
                    colour=str(colour),
                    values=values_for_test,
                )
        elif action == "simulate":
            values = payload.get("values")
            if not isinstance(values, dict):
                continue
            chosen = {
                str(key): value
                for key, value in values.items()
                if isinstance(value, str | bool)
            }
            running = run if run is not None and run.kind == "simulation" else None
            run = TrialRun(
                "simulation",
                now if running is None else running.since,
                now + LASTS,
                now,
                values=chosen,
                state=_copy(current) if running is None else running.state,
            )
    return None if run is None else replace(run, seen=now)


def simulated_now(run: TrialRun, now: datetime) -> datetime:
    clock = run.values.get("clock")
    if isinstance(clock, str) and len(clock) == 5 and clock[2] == ":":
        try:
            return run.since.replace(
                hour=int(clock[:2]), minute=int(clock[3:]), second=0, microsecond=0
            ) + (now - run.since)
        except ValueError:
            pass
    return now


def next_look(run: TrialRun, now: datetime) -> datetime:
    return min(run.until, now + TICK)


def overridden(inputs: Inputs, run: TrialRun) -> Inputs:
    """The real inputs with the chosen values laid over them."""
    fields = {contract: dict(values) for contract, values in inputs.items()}

    def put(ref: InputRef, value: str | bool) -> None:
        fields.setdefault(ref.contract, {})[ref.field] = FieldValue(
            value=value, status="valid", since=run.since
        )

    since = run.since.isoformat()
    for name, value in run.values.items():
        for ref in PLAIN.get(name, ()):
            put(ref, value)
    if (phase := run.values.get("phase")) in MAIN_PHASES:
        put(contracts.DAY_PHASE_VALUE, str(phase))
        put(contracts.DAY_PHASE_MAIN, MAIN_PHASES[str(phase)])
        put(contracts.DAY_PHASE_START, since)
    if (sleeping := run.values.get("sleep")) is not None:
        put(contracts.SLEEP_VALUE, sleeping)
        if sleeping == "sleep":
            put(contracts.SLEEP_ENTERED_AT, since)
            put(contracts.SLEEP_EPISODE, f"test-{since}")
    if (where := run.values.get("where")) is not None:
        put(contracts.PRESENCE_LOCATION, where)
        put(contracts.PRESENCE_ARRIVAL, False)
        put(contracts.HOME_LEFT, False)
        away = where != "home" and run.values.get("dark") is True
        put(contracts.SIMULATION_ACTIVE, away)
        put(contracts.SIMULATION_DARK_EVENING, away)
        put(contracts.SIMULATION_DARK_SINCE, since)
    context = Context(
        data={key: dict(value) for key, value in getattr(inputs, "data", {}).items()},
        colors=dict(getattr(inputs, "colors", {})),
        events=getattr(inputs, "events", ()),
        resources=dict(getattr(inputs, "resources", {})),
        guards=dict(getattr(inputs, "guards", {})),
    )
    return snapshot(fields, context)


def preview(
    run: TrialRun, setup: LightSources, inputs: Inputs
) -> tuple[dict[int, RGB], str, int]:
    wander = run.colour in setup.wander
    sample = sources.folder_sample(
        sources.Choice(run.colour, "preview"),
        getattr(inputs, "colors", {}),
        run.seen,
        run.since,
        wander=wander,
    )
    shift, progress, remaining = sources.progress(
        sample, sources.elapsed(run.seen, run.since), wander
    )
    colors = (
        sources.rotation(sources.field_colours(sample.colors), shift)
        if sample and sample.state == "ready"
        else {}
    )
    return colors, progress, remaining


def colour_targets(
    run: TrialRun | None, lamps: Mapping[str, Lamp], settings: Settings, inputs: Inputs
) -> dict[str, Target]:
    if run is None or run.kind != "colour":
        return {}
    setup = settings.colour_sources
    result: dict[str, Target] = {}
    for name in run.lamps:
        if name not in lamps or not lamps[name].colour:
            continue
        rgb = sources.palette(setup).get(run.colour)
        if run.values.get("folder"):
            rgb = preview(run, setup, inputs)[0].get(
                setup.fields.get(name, picture.WHOLE)
            )
        if rgb is None:
            continue
        if "x" in run.values:
            xy = (float(run.values["x"]), float(run.values["y"]))
        else:
            xy = sources.calibrated(rgb, name, setup, run.colour)
        immediate = not run.values.get("folder")
        result[name] = Target(
            True,
            100,
            xy=xy,
            transition_s=0 if immediate else None,
            switch_on_s=0 if immediate else None,
        )
    return result
