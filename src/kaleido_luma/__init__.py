"""Luma: light plugin for Kaleido.

``evaluate`` is the only entry point (design D1). It has no I/O, clock, randomness
or global state. Until the setup is complete (``setup_complete``) it gives no
desired state at all (lastenheft §7.1, §13 no. 2). The steps follow design §3.3.
"""

from dataclasses import replace
from datetime import datetime, timedelta

from kaleido_sdk import (
    ColorGrid,
    DashboardEvent,
    DashboardReading,
    DataRequest,
    Document,
    Evaluation,
    Execution,
    Feedback,
    Inputs,
    SequencePick,
)

from kaleido_luma import (
    colouring,
    contracts,
    execution,
    explain,
    measuring,
    testmode,
)
from kaleido_luma.design import framing, live_picture, sources, wish
from kaleido_luma.design.wish import Target
from kaleido_luma.facts import Usability, read_fact
from kaleido_luma.observations import (
    read_lamps,
    read_motion,
    read_phase,
    read_presses,
    read_season_and_occasions,
)
from kaleido_luma.rules import (
    areas,
    chain,
    gates,
    manual,
    media,
    modes,
    night,
    presence_sim,
    sleep,
    waking,
)
from kaleido_luma.settings import IMMERSIVE, Settings, read_settings
from kaleido_luma.state import State, load_state


def select_data(
    inputs: Inputs,
    configuration: Document,
    state: Document,
    now: datetime,
    feedback: tuple[Feedback, ...],
) -> DataRequest:
    """LH §4.3, R34: bounded reads for this evaluation only."""
    settings = read_settings(configuration)
    current = load_state(state)
    trial = testmode.command(inputs, current, now, settings)
    setup = settings.colour_sources
    picks: dict[str, SequencePick] = {}
    if trial and trial.kind == "simulation":
        inputs = testmode.overridden(inputs, trial)
        now = testmode.simulated_now(trial, now)
    season, occasions = read_season_and_occasions(inputs)
    playing = media.read_media(
        inputs, settings, current.media, now, current.override, probe=True
    )
    start = waking.start_of_waking(inputs, settings, current.waking, now)
    first = (
        None
        if playing.held
        else colouring.first_choice(playing.picture, playing.source)
    )
    choices = sources.candidates(
        setup, season, occasions, False, first, now.isocalendar().week
    )
    if start is not None:
        choices += sources.candidates(setup, season, occasions, True)
    active_modes = modes.read_modes(
        inputs, settings, current.modes, current.departure, now
    )
    if active_modes.private and not active_modes.work:
        choices += sources.private_choices(settings.private_source, playing.source)
    for choice in choices:
        if choice.role in sources.SLOTS:
            picks[sources.SLOTS[choice.role]] = SequencePick(
                key=choice.source,
                elapsed_ms=sources.elapsed(
                    now, start if choice.role == "sunrise" else None
                )
                // (
                    5
                    if choice.role != "sunrise" and choice.source in setup.wander
                    else 1
                ),
                loop=choice.role != "sunrise",
                duration_ms=settings.sunrise_s * 1000
                if choice.role == "sunrise"
                else None,
            )
    if trial and trial.values.get("folder"):
        picks["preview"] = SequencePick(
            key=trial.colour,
            elapsed_ms=sources.elapsed(now, trial.since)
            // (5 if trial.colour in setup.wander else 1),
        )
    return DataRequest(
        tables={
            "evenings": presence_sim.keys(inputs, settings, current),
            "titles": framing.keys(inputs),
        },
        sequences=picks,
    )


def measure_colors(
    source: str,
    grid: ColorGrid,
    inputs: Inputs,
    configuration: Document,
    state: Document,
) -> dict[str, tuple[int, int, int]]:
    """The five measuring fields and the whole picture of one source (LH §9)."""
    if grid.sample.state != "ready":
        return {}  # a black picture keeps the colours already known
    if source in ("screen", "pc"):
        return live_picture.measure(
            grid.pixels, framing.areas(inputs, configuration, source)
        )
    previous = load_state(state).sources.get(source)
    if (
        source in ("screen", "pc")
        and previous
        and previous.playback
        != (
            read_fact(inputs, contracts.MEDIA_LEAD).value,
            *media.identity(inputs),
            getattr(inputs, "activation", None),
        )
    ):
        previous = None
    return sources.measured(
        grid.pixels, previous, framing.areas(inputs, configuration, source)
    )


def evaluate(
    inputs: Inputs,
    configuration: Document,
    state: Document,
    now: datetime,
    feedback: tuple[Feedback, ...],
) -> Evaluation:
    settings = read_settings(configuration)
    current = load_state(state)
    trial = testmode.command(inputs, current, now, settings)
    if trial is not None and trial.kind == "simulation" and settings.setup_complete:
        # The rules run on the copy; the real state only keeps the test itself.
        inside = replace(
            load_state(trial.state or {}), evenings=current.evenings, trial=None
        )
        clock = testmode.simulated_now(trial, now)
        result = _rules(
            testmode.overridden(inputs, trial),
            settings,
            inside,
            clock,
            feedback,
            testing=True,
        )
        kept = {
            key: value
            for key, value in result.state.items()
            if not key.startswith("evening_")
        }
        trial = replace(trial, state=kept)
        look = testmode.next_look(trial, now)
        return Evaluation(
            desired=result.desired,
            color_demand=result.color_demand,
            releases=result.releases,
            reasons=(*explain.test(trial), *result.reasons),
            due_at=look
            if result.due_at is None
            else min(look, now + (result.due_at - clock)),
            state=replace(
                current,
                week=presence_sim.invalidate(
                    current, presence_sim.read_frame(inputs, settings)
                ),
                trial=trial,
            ).to_document(),
        )
    before = current.trial
    if before is not None and before.kind == "simulation":
        # The simulation ended: what it sent last is what the lamps got.
        current = replace(current, execution=load_state(before.state or {}).execution)
    result = _rules(inputs, settings, replace(current, trial=trial), now, feedback)
    title_rows, notice, layout = framing.changes(inputs, configuration)
    if notice:
        result = result.model_copy(
            update={
                "writes": result.writes
                | ({"titles": title_rows} if title_rows else {}),
                "reasons": (
                    *result.reasons,
                    explain.reason("light_source", notice, layout),
                ),
            }
        )
    if trial is None:
        return result
    look = testmode.next_look(trial, now)
    if trial.values.get("folder"):
        _, progress, remaining = testmode.preview(
            trial, settings.colour_sources, inputs
        )
        if remaining:
            look = min(look, now + timedelta(milliseconds=remaining))
        trial = replace(
            trial,
            values={
                **trial.values,
                "comparison": progress or "Ordner liefert keine Farben.",
            },
        )
    return Evaluation(
        desired=result.desired,
        color_demand=result.color_demand,
        releases=result.releases,
        reasons=(*explain.test(trial), *result.reasons),
        due_at=look if result.due_at is None else min(look, result.due_at),
        state=result.state,
        writes=result.writes,
    )


def _rules(
    inputs: Inputs,
    settings: Settings,
    current: State,
    now: datetime,
    feedback: tuple[Feedback, ...],
    testing: bool = False,
) -> Evaluation:
    refused = sorted(
        item.resource for item in feedback if item.execution is not Execution.SENT
    )
    # The "active" switches of the light sources are no lamps: no rule sees them.
    selected = dict(read_lamps(inputs, settings.lamps))
    bias = selected.pop(settings.bias_switch, None)
    contracts_of_switches = set(settings.colour_sources.switches.values())
    lamps = {
        name: item
        for name, item in selected.items()
        if name not in contracts_of_switches
    }
    if not settings.setup_complete:
        # No rule runs: an open setup must never send anything on its own. Only a
        # calibration run started from the view switches lamps (LH §7.1).
        missing = contracts.missing(
            inputs,
            [cfg.contract for cfg in settings.groups],
            bool(settings.hallway_lamps),
            *colouring.needed(settings),
        )
        run = measuring.step(inputs, settings, current.calibration, lamps, {}, now)
        wanted = testmode.colour_targets(current.trial, lamps, settings, inputs) | dict(
            run.targets
        )
        step = execution.apply(
            wanted,
            lamps,
            current.execution,
            getattr(inputs, "guards", {}),
            getattr(inputs, "resources", {}),
            settings,
            now,
        )
        outdoor = read_fact(inputs, contracts.OUTSIDE_DARK)
        outside_unknown = contracts.OUTSIDE_DARK.contract in inputs and (
            outdoor.usability is not Usability.VALID
            or not isinstance(outdoor.value, bool)
        )
        reasons = [
            explain.setup_open(missing, bool(inputs), outside_unknown=outside_unknown)
        ]
        for name, device in lamps.items():
            if device.modes and (device.switch_only or not device.transition):
                reasons.append(
                    explain.reason(
                        "setup_open",
                        "Nur an/aus"
                        if device.switch_only
                        else "Wechselt direkt ohne Überblendung",
                        {"lamp": name},
                    )
                )
        reasons += explain.calibration(run.run)
        reasons = explain.overview(
            reasons,
            inputs,
            selected | ({bias.id: bias} if bias else {}),
            media.read_media(inputs, settings, current.media, now, current.override),
        )
        if wanted:
            reasons += explain.sending(step.gave_up, step.held, refused, step.releases)
        return Evaluation(
            desired=dict(step.desired),
            releases=step.releases,
            reasons=tuple(reasons),
            due_at=explain.next_deadline(
                deadline
                for deadline in (run.deadline, step.deadline)
                if deadline is not None and deadline > now
            ),
            state=replace(
                current,
                calibration=run.run,
                execution=step.attempts,
                week=presence_sim.invalidate(
                    current, presence_sim.read_frame(inputs, settings)
                )
                if current.week or run.run
                else current.week,
            ).to_document(),
        )

    # Steps of design §3.3: facts, bounds, events, chain, lamps, design, output.
    fact, phase = read_phase(inputs)
    place = gates.presence(inputs, settings)
    departure = gates.departure(inputs, settings, current.departure)
    asleep = sleep.update(inputs, settings, current.sleep, place, lamps.values(), now)
    sleeping = asleep.episode is not None and asleep.episode.active
    groups = wish.read_groups(inputs, settings, current.members)
    away_at = gates.really_away(inputs, settings)
    bath = areas.bathroom(
        inputs, settings, place, lamps.values(), current.bathroom, now
    )
    presses = read_presses(inputs, now)
    motions = read_motion(inputs)
    button_areas = manual.button_areas(
        settings, groups.members, set(current.rooms) | {p.source for p in presses}
    )
    at_home = place.where is gates.Whereabouts.HOME and (
        departure is None or departure.returned
    )
    walk = night.walk(
        settings,
        current.night,
        sleeping and at_home,
        presses,
        motions,
        button_areas,
        now,
    )
    rooms = manual.buttons(
        current.rooms,
        presses,
        button_areas,
        asleep=sleeping and place.where is gates.Whereabouts.HOME,
        slept_at=asleep.entered_at,
        away_at=away_at,
        parents_at=gates.at_parents(inputs, settings),
        left_at=None if departure is None else departure.at,
        expired=frozenset(bath.off),
        night_ends=walk.ends,
    )
    # A night path press answers older observations of its lamps, like any press.
    answered = dict(rooms.answered)
    if walk.path is not None:
        for name in (*settings.night_lamps, *walk.path.lamps):
            earlier = answered.get(name, walk.path.started)
            answered[name] = max(earlier, walk.path.started)
    # Hallway lamps answer to motion only: no manual exception, no protection of
    # unclear origin (LH §5.7).
    exceptions, hand_actions = manual.mcp_requests(
        inputs,
        now,
        lamps,
        current.exceptions,
        feedback,
        testing
        or current.trial is not None
        or (
            current.calibration is not None
            and current.calibration.status in ("running", "ending")
        ),
    )
    hands = manual.update(
        {
            lamp: item
            for lamp, item in exceptions.items()
            if lamp not in settings.hallway_lamps
        },
        current.reset_at,
        (asleep.entered_at, away_at),
        [x for x in lamps.values() if x.id not in settings.hallway_lamps],
        answered,
    )
    night_light = night.lamps(settings, walk.path, lamps, hands.blocked, now)
    wake_start = waking.start_of_waking(inputs, settings, current.waking, now)
    waking_on = wake_start is not None and at_home
    # Neither the night light nor the waking light starts the minimum burn time.
    special = night_light.lit | night_light.off
    special |= frozenset(() if current.waking is None else current.waking.lamps)
    if waking_on:
        special |= frozenset(settings.waking_lamps)
    if current.calibration is not None and current.calibration.status in (
        "running",
        "ending",
    ):
        special |= frozenset(measuring.participants(settings))
    mode = modes.read_modes(inputs, settings, current.modes, departure, now)
    ceilings = frozenset[str]().union(
        *(
            groups.members.get(cfg.contract, ())
            for cfg in settings.groups
            if cfg.ceiling
        )
    )
    # The minimum burn time is about light the automation switched on.
    own_chain = {*settings.bathroom_lamps, *settings.hallway_lamps}
    work_lights = frozenset(settings.work_lamps) or ceilings
    bright = work_lights if mode.work and not waking_on else frozenset[str]()
    living = [
        x
        for x in lamps.values()
        if x.id not in {*own_chain, *rooms.on, *bright, *special}
    ]
    burn = gates.burning_since(current.burn, living, now)
    playing = media.read_media(inputs, settings, current.media, now, current.override)
    day_phase = phase or current.last_phase
    daylight = gates.darkness(
        inputs,
        settings,
        current.darkness,
        bool(day_phase and day_phase.main == "day"),
        place,
        now,
    )
    # Keep the off wish after a confirmed end, even if a lamp reports an older
    # on state or the worker restarts before all lamps have answered.
    media_daylight_off = current.media_daylight_off
    if daylight.allowed is True or playing.playback is True:
        media_daylight_off = False
    elif daylight.outdoor_bright and current.media and playing.playback is False:
        media_daylight_off = True

    def decide(active: media.Media) -> chain.Decision:
        picture_test = (
            settings.colour_sources.screen_bright_test
            and active.picture == IMMERSIVE
            and active.hold is not None
            and active.hold.ended is None
        )
        dark = True if picture_test else daylight.allowed
        return chain.decide(
            place,
            departure,
            False if media_daylight_off else dark,
            sleeping,
            None if media_daylight_off else burn,
            settings.glow_s,
            settings.minimum_burn_s,
            now,
            active,
            settings.change_s,
            settings.pause_percent,
            mode.work,
            chain.Cause.PRIVATE
            if mode.private
            else chain.Cause.HOMEOFFICE
            if mode.homeoffice
            else None,
            waking=waking_on,
        )

    decision = decide(playing)
    normal = decide(media.Media())
    if playing.hold and decision.cause in (
        chain.Cause.SLEEP,
        chain.Cause.LEFT,
        chain.Cause.LEFT_GLOW,
        chain.Cause.AWAY,
        chain.Cause.AWAY_GLOW,
        chain.Cause.PARENTS,
        chain.Cause.WORK,
        chain.Cause.WAKING,
        chain.Cause.BRIGHT,
        chain.Cause.PRIVATE,
        chain.Cause.HOMEOFFICE,
    ):
        # A stronger decision ends the old media episode permanently.
        playing = replace(playing, hold=None, held=False, deadline=None, picture=None)
    base = {g.contract for g in settings.groups if g.living}
    source = settings.sources.get(playing.source or "")
    title_options = (
        getattr(inputs, "data", {}).get("titles", {}).get(framing.key(inputs), {})
    )
    if playing.hold and not playing.held and "groups" in title_options:
        playing = replace(
            playing,
            hold=replace(playing.hold, groups=frozenset(title_options["groups"])),
        )
    extra = playing.hold.groups if playing.hold else None
    involved = base.union(
        extra if extra is not None else source.groups if source else ()
    )
    participants = (
        frozenset[str]().union(*(groups.members.get(slot, ()) for slot in involved))
        if base
        else frozenset(lamps)
    )
    if playing.hold and participants and participants <= (rooms.on | rooms.off):
        playing = media.Media()
        decision = normal
    # What the deciding mode does to single lamps.
    ceiling = frozenset[str]()
    look = None
    if decision.cause is chain.Cause.WORK:
        ceiling = work_lights
    elif decision.cause is chain.Cause.PRIVATE:
        look = wish.Look(
            settings.private_percent,
            off=ceilings - frozenset(settings.private_lamps),
            lit=frozenset(settings.private_lamps),
        )
    elif decision.cause is chain.Cause.HOMEOFFICE:
        look = wish.Look(
            settings.homeoffice_percent,
            settings.homeoffice_kelvin,
            lit=frozenset(settings.homeoffice_lamps) or ceilings,
        )

    day = wish.day_phase(fact, phase, current.last_phase, settings)
    # The night light and the waking light answer the hard off of their lamps.
    episode = asleep.episode
    if episode is not None and (taken := episode.pending & special):
        episode = replace(episode, pending=episode.pending - taken)
    hard_off = frozenset() if episode is None else episode.pending
    plan = wish.plan(
        settings,
        day,
        groups,
        lamps,
        now,
        decision,
        hands.blocked,
        hard_off,
        rooms.on,
        rooms.off,
        ceiling,
        look,
        normal,
        participants,
    )

    # Bathroom and hallway have their own chain: the sleep hard off reaches both,
    # a room button only the bathroom.
    reaching = hard_off | ((rooms.on | rooms.off) - {*settings.hallway_lamps})
    hall = areas.hallway(
        inputs,
        settings,
        motions,
        lamps.values(),
        current.hallway,
        current.execution,
        asleep.entered_at,
        now,
    )
    stage = settings.hallway_night if sleeping else settings.hallway_awake
    hall_targets: dict[str, Target] = {}
    hall_changes: list[datetime] = []
    for lamp_id in sorted(hall.lit | hall.expired):
        lamp = lamps[lamp_id]
        if lamp_id in hard_off:
            continue
        if lamp_id in hall.expired:
            hall_targets[lamp_id] = Target(False)
            continue
        wished = wish.stage_wish(lamp, stage, day, settings.hallway_on_s, now)
        if wished is not None:
            hall_targets[lamp_id], change = wished
            if change is not None:
                hall_changes.append(change)
    targets = (
        {
            lamp: target
            for lamp, target in plan.targets.items()
            if lamp not in own_chain or lamp in reaching
        }
        | {lamp: Target(False) for lamp in bath.off}
        | hall_targets
    )
    for lamp_id in sorted(night_light.lit):
        wished = wish.stage_wish(
            lamps[lamp_id], settings.night_stage, day, settings.hallway_on_s, now
        )
        if wished is not None:
            targets[lamp_id] = wished[0]
    for lamp_id in sorted(night_light.off):
        # Asleep nothing else switches it; awake the normal rules take precedence.
        if sleeping or lamp_id not in targets:
            targets[lamp_id] = Target(False)
    wake = waking.play(
        settings,
        wake_start if waking_on else None,
        current.waking,
        lamps,
        hands.blocked,
        rooms.off,
        frozenset(lamp for lamp, target in targets.items() if target.on),
    )
    wake_changes: list[datetime] = []
    if wake_start is not None:
        for lamp_id in sorted(wake.lit):
            wished = wish.waking_wish(lamps[lamp_id], settings, wake_start, now)
            if wished is not None:
                targets[lamp_id], change = wished
                if change is not None:
                    wake_changes.append(change)
    for lamp_id in sorted(wake.off):
        targets.setdefault(lamp_id, Target(False))
    # Presence simulation: note the evening at home, play one back when away.
    calibrating = current.calibration is not None and current.calibration.status in (
        "running",
        "ending",
    )
    frame = presence_sim.read_frame(inputs, settings)
    playback = presence_sim.Playback()
    week = dict(current.week)
    writes: dict[str, Document] = {}
    if not testing and settings.presence_simulation:
        quiet = (
            calibrating
            or current.trial is not None
            or any(
                e.kind in ("test", "calibrate") for e in getattr(inputs, "events", ())
            )
        )
        observed = {
            k: lamp
            for k, lamp in lamps.items()
            if k not in refused
            and lamp.on is not None
            and lamp.reachable
            and not (lamp.on and lamp.colour and not lamp.xy and not lamp.kelvin)
        }
        problem = (
            "Test oder Einmessung lief."
            if quiet
            else "Theater-Mode war aktiv."
            if playing.theater
            else "Anwesenheit war unklar."
            if place.assumed is not None
            else "Keine Farblampe hat gültige Werte gemeldet."
            if not any(x.colour for x in observed.values())
            else ""
        )
        week, writes = presence_sim.record(
            inputs,
            current,
            frame,
            observed,
            at_home,
            sleeping,
            bool(problem),
            now,
            problem,
        )
        if not at_home:
            rooms_lit = (
                frozenset[str]().union(
                    *(
                        names
                        for slot, names in groups.members.items()
                        if not base or slot in base
                    )
                )
                & lamps.keys()
            )
            playback = presence_sim.play(
                inputs,
                week,
                frame,
                current.simulation,
                rooms_lit,
                frozenset(lamps),
                None if day.phase is None else day.phase.detail,
                None if day.phase is None else day.phase.start,
                now,
                settings.evening_spread_min,
                settings.evening_end,
            )
    elif current.week:
        week = presence_sim.invalidate(current, frame)
    simulated: frozenset[str] = frozenset()
    if decision.cause in (chain.Cause.LEFT, chain.Cause.AWAY, chain.Cause.PARENTS):
        evening_day = day
        if (
            playback.run
            and not playback.run.evening
            and day.phase
            and day.phase.detail == "night"
        ):
            evening_day = replace(
                day, phase=replace(day.phase, main="evening", detail="early_night")
            )
        evening_light = wish.plan(
            settings,
            evening_day,
            groups,
            lamps,
            now,
            chain.Decision(chain.Light.ON, chain.Cause.DARK),
            hands.blocked,
            frozenset(),
            frozenset(),
            frozenset(),
        ).targets
        for lamp_id in sorted(playback.scope & lamps.keys() - set(hands.blocked)):
            if playback.seeking:
                targets.pop(lamp_id, None)
                continue
            if lamp_id not in playback.lit:
                targets[lamp_id] = Target(False)
                continue
            wished_light = evening_light.get(lamp_id)
            targets[lamp_id] = (
                wished_light
                if wished_light is not None and wished_light.on
                else Target(True)
            )
            actual = playback.values.get(lamp_id)
            if isinstance(actual, list) and lamps[lamp_id].colour:
                targets[lamp_id] = replace(
                    targets[lamp_id], xy=(actual[0], actual[1]), kelvin=None
                )
            elif type(actual) is int and lamps[lamp_id].colour_temperature:
                targets[lamp_id] = replace(targets[lamp_id], kelvin=actual, xy=None)
        if not playback.run or not playback.run.evening:
            simulated = playback.lit & lamps.keys() - own_chain - set(hands.blocked)
    # Picture colours for the day phase light; white stays where a mode asks for it.
    private = decision.cause is chain.Cause.PRIVATE
    scene: set[str] = set(simulated)
    if private:
        scene |= set(plan.targets) - own_chain - night_light.lit - wake.lit
    if decision.dim_percent is None and decision.cause not in (
        chain.Cause.PRIVATE,
        chain.Cause.HOMEOFFICE,
    ):
        scene |= set(plan.targets) - own_chain - ceiling - night_light.lit - wake.lit
    if decision.dim_percent is not None:
        scene |= (
            set(plan.targets) - participants - own_chain - night_light.lit - wake.lit
        )
    if playback.run and playback.run.evening:
        scene -= playback.scope
    painted = colouring.step(
        inputs,
        settings,
        current.sources,
        lamps,
        targets,
        scene,
        wake.lit if wake_start is not None else (),
        now,
        None if private or playing.held else playing.picture,
        playing.source if private or not playing.held else None,
        current.execution,
        participants,
        wake_start,
        phase=day.phase,
        private=private,
    )
    targets = dict(painted.targets) | testmode.colour_targets(
        current.trial, lamps, settings, inputs
    )
    run = measuring.step(inputs, settings, current.calibration, lamps, targets, now)
    targets |= run.targets
    power = read_fact(inputs, contracts.TV_POWER)
    targets.pop(settings.bias_switch, None)
    if (
        bias
        and bias.template == "switch"
        and power.usability is Usability.VALID
        and isinstance(power.value, bool)
    ):
        lamps[bias.id] = bias
        targets[bias.id] = Target(power.value)
    for resource in hard_off & hand_actions.keys():
        hand_actions.pop(resource)
        if hands.exceptions.get(resource) == exceptions.get(resource):
            kept = dict(hands.exceptions)
            kept.pop(resource, None)
            hands = replace(hands, exceptions=kept)
    for resource in hand_actions:
        targets.pop(resource, None)
    step = execution.apply(
        targets,
        lamps,
        {
            lamp: attempt
            for lamp, attempt in current.execution.items()
            if lamp in lamps
            and lamp not in rooms.pressed  # a press also retries what gave up
            and (lamp in targets or lamp not in hands.exceptions)
        },
        getattr(inputs, "guards", {}),
        getattr(inputs, "resources", {}),
        settings,
        now,
    )
    reasons = []
    if settings.groups or hard_off:  # without light groups there is nothing to say
        reasons = explain.chain(decision, not base) + explain.rooms(rooms.on, rooms.off)
        reasons += explain.wish(plan, day, decision, settings, bool(rooms.on))
        reasons += explain.media_override(playing.override)
    if settings.bias_switch:
        reasons.append(
            explain.reason(
                "bias_light",
                ("Fernseher an" if power.value else "Fernseher aus")
                if settings.bias_switch in targets
                else "Kein bestätigter TV-Zustand oder Schalter. Bias Light unverändert.",
            )
        )
    if night_light.path is not None:
        reasons += explain.night_path(night_light.path.step, night_light.lit)
    if wake.state is not None:
        over = wake.state.start is None
        reasons += explain.waking(wake.state.lamps, over)
    reasons += explain.bathroom(bath.off)
    reasons += explain.hallway(
        hall.lit & hall_targets.keys(), hall.expired & hall_targets.keys(), sleeping
    )
    reasons += explain.light_sources(painted.shown)
    if private:
        selected_look = next(
            (item for item in painted.shown if item.role in {"private", "screen"}), None
        )
        mode_name = "Date" if "date_time" in mode.since else "Private Time"
        reasons.append(
            explain.private_look(mode_name, settings.private_source, selected_look)
        )
    darkness_check = daylight.waiting_until
    if not daylight.outdoor_known and contracts.OUTSIDE_DARK.contract in inputs:
        reasons.append(
            explain.reason(
                "dark_gate", "Für draußen fehlt der Wert.", {"outsideUnknown": True}
            )
        )
    if daylight.outdoor_bright:
        reasons.append(
            explain.reason(
                "dark_gate", "Draußen ist es noch hell.", {"darkDetail": True}
            )
        )
    if daylight.waiting_until and daylight.memory and daylight.memory.since:
        minutes = int((now - daylight.memory.since).total_seconds()) // 60
        darkness_check = min(
            daylight.waiting_until,
            daylight.memory.since + timedelta(minutes=minutes + 1),
        )
        reasons.append(
            explain.reason(
                "dark_gate",
                f"Dunkel seit {minutes} Minuten, Licht ab {settings.day_dark_s // 60}.",
                {"darkDetail": True},
            )
        )
    if settings.colour_sources.screen_bright_test:
        reasons.append(
            explain.reason(
                "dark_gate",
                "Immersiv auch bei Helligkeit. Der Test ist an.",
                {"brightTest": True},
            )
        )
    if simulated or playback.scope:
        reasons += explain.presence_simulation(playback.run)
    if any(k.startswith(("reason", "replace")) for k in week):
        reasons.append(
            explain.reason(
                "presence_sim",
                "Stand der Wochenaufnahmen.",
                {
                    "weekdays": [
                        {
                            "reason": week.get("reason" + str(n), ""),
                            "replace": bool(week.get("replace" + str(n))),
                        }
                        for n in range(7)
                    ]
                },
            )
        )
    if any(e.kind == "evening" for e in getattr(inputs, "events", ())):
        reasons.append(
            explain.reason(
                "presence_sim",
                "Wochentage von Montag bis Sonntag: "
                + ", ".join(
                    (
                        "Ersatz vorgemerkt"
                        if week.get("replace" + str(n))
                        else "gefüllt"
                        if str(n) in week
                        else "leer"
                    )
                    for n in range(7)
                ),
            )
        )
    reasons += explain.calibration(run.run)
    reasons += explain.sending(step.gave_up, step.held, refused, step.releases)
    overrides = {}
    for names, rule, detail, ref in (
        (
            rooms.on | rooms.off,
            "room_override",
            "Raumwunsch hat Vorrang.",
            contracts.PRESENCE_LOCATION,
        ),
        (hard_off, "sleep_off", "Schlafbeginn schaltet aus.", contracts.SLEEP_VALUE),
        (bath.off, "bathroom", "Ausschaltregel im Bad.", contracts.PRESENCE_LOCATION),
        (
            hall_targets,
            "hallway",
            "Flurlicht nach Bewegung und Nachlauf.",
            contracts.HALLWAY_MOTION,
        ),
        (
            night_light.lit,
            "night_path",
            "Orientierungslicht im Schlaf.",
            contracts.SLEEP_VALUE,
        ),
        (wake.lit, "waking", "Wecken mit Helligkeitsrampe.", contracts.SLEEP_VALUE),
        (
            playback.scope - set(hands.blocked),
            "presence_sim",
            "Anwesenheitssimulation ab Dunkelheit.",
            contracts.SIMULATION_ACTIVE,
        ),
        (
            testmode.colour_targets(current.trial, lamps, settings, inputs),
            "test_mode",
            "Farbtest aktiv.",
            contracts.DAY_PHASE_VALUE,
        ),
        (
            run.targets,
            "calibration",
            "Laufendes Einmessen.",
            contracts.RAW_LIVING_PRIMARY,
        ),
    ):
        for name in names:
            if name in targets:
                overrides[name] = (rule, detail, ref)
    reasons = explain.per_lamp(
        reasons,
        inputs,
        lamps,
        targets,
        decision,
        normal,
        participants,
        plan,
        settings,
        overrides,
        bias,
    )
    known = [
        item.on for item in selected.values() if item.on is not None and item.reachable
    ]
    lit = sum(known)
    phase_name = explain.PHASE_NAMES[phase.detail] if phase else "Tagesphase unbekannt"
    events = (
        (DashboardEvent(id="phase_start", at=phase.start, label=phase_name),)
        if phase and phase.start and phase.start <= now
        else ()
    )
    dashboard = {
        "lights": DashboardReading(
            headline=f"{lit} von {len(known)} an"
            if known
            else "Noch keine Rückmeldung",
            progress=100 * lit / len(known) if known else None,
            detail=f"Ohne Rückmeldung: {len(selected) - len(known)}"
            if len(known) < len(selected)
            else "Alle Lampen haben geantwortet"
            if known
            else None,
        ),
        "phase": DashboardReading(headline=phase_name, events=events),
    }
    dashboard["playback"] = _playback_reading(inputs)
    private_reason = next(
        (item for item in reasons if item.rule_id == "private_light"), None
    )
    if private_reason is not None:
        dashboard["light_rule"] = DashboardReading(
            headline="Wohnbereich", detail=private_reason.message
        )
    elif decision.cause in explain.CAUSE_MESSAGES:
        dashboard["light_rule"] = DashboardReading(
            headline="Wohnbereich", detail=explain.CAUSE_MESSAGES[decision.cause][1]
        )
    elif decision.cause == chain.Cause.DARK:
        dashboard["light_rule"] = DashboardReading(
            headline="Wohnbereich", detail="Dunkler Raum, Licht der Tagesphase."
        )
    return Evaluation(
        dashboard=dashboard,
        desired=dict(step.desired),
        color_demand=painted.color_demand,
        once=tuple(hand_actions.values()),
        writes={"evenings": writes} if writes else {},
        releases=step.releases,
        reasons=tuple(
            explain.overview(
                reasons or [explain.idle()],
                inputs,
                selected | ({bias.id: bias} if bias else {}),
                playing,
            )
        ),
        due_at=explain.next_deadline(
            [
                deadline
                for deadline in (
                    plan.next_change,
                    decision.deadline,
                    normal.deadline if set(lamps) - participants else None,
                    step.deadline,
                    bath.deadline,
                    playing.deadline,
                    hall.deadline,
                    night_light.deadline,
                    *hall_changes,
                    *wake_changes,
                    run.deadline,
                    painted.deadline,
                    darkness_check,
                    playback.deadline,
                )
                if deadline is not None and deadline > now
            ]
        ),
        state=State(
            last_phase=phase or current.last_phase,
            members=dict(groups.members),
            departure=departure,
            sleep=episode,
            burn=burn,
            darkness=daylight.memory,
            exceptions=hands.exceptions,
            reset_at=hands.reset_at,
            execution=step.attempts,
            bathroom=bath.since,
            media=playing.hold,
            media_daylight_off=media_daylight_off,
            rooms=rooms.commands,
            modes=mode.since,
            hallway=hall.state,
            night=night_light.path,
            waking=wake.state,
            calibration=run.run,
            sources=painted.memory,
            override=playing.override,
            week=week,
            simulation=playback.run,
            trial=current.trial,
        ).to_document(),
    )


def _playback_reading(inputs: Inputs) -> DashboardReading:
    lead = read_fact(inputs, contracts.MEDIA_LEAD)
    playback = read_fact(inputs, contracts.MEDIA_PLAYBACK)
    title = read_fact(inputs, contracts.MEDIA_TITLE)
    devices = {
        "appletv": "Apple TV",
        "tv": "Fernseher",
        "pc": "PC",
        "nintendo": "Nintendo",
        "ps5": "PlayStation 5",
        "homepods": "Musik",
    }
    states = {
        "playing": "Wiedergabe",
        "paused": "Pause",
        "menu": "Menü",
        "idle": "Bereit",
        "stopped": "Beendet",
    }
    device = devices.get(str(lead.value)) if lead.usability is Usability.VALID else None
    status = (
        states.get(str(playback.value))
        if playback.usability is Usability.VALID
        else None
    )
    return DashboardReading(
        headline=f"{device} · {status}"
        if device and status
        else "Keine bestätigte Wiedergabe",
        detail="Titel erkannt. Prisma liefert bisher weder Titeltext noch Cover."
        if device
        and status
        and playback.value in ("playing", "paused")
        and title.usability is Usability.VALID
        and title.value
        else None,
    )
