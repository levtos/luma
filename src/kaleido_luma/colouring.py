"""Picture colours instead of the day phase white (LH §4.3, §5.1 row 13, §5.5).

Runs after all rules: they decide which lamp is lit and how bright. Lamps that
can show colour then take it from the first light source that works.
"""

import math
from collections.abc import Collection, Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from kaleido_sdk import Inputs

from kaleido_luma import contracts
from kaleido_luma.design import live_picture, picture, sources
from kaleido_luma.design.wish import Target
from kaleido_luma.observations import Lamp, Phase, read_season_and_occasions
from kaleido_luma.rules.media import identity
from kaleido_luma.settings import IMMERSIVE, SCREENS, LightSources, Settings
from kaleido_luma.state import Attempt, SourceMemory

# A change this far in the xy plane is a cut, not a slow drift (#16).
JUMP: float = 0.15


@dataclass(frozen=True)
class Shown:
    """Which source colours which lamps, for the why view."""

    role: str
    name: str
    lamps: tuple[str, ...]
    progress: str = ""
    failed: tuple[str, ...] = ()  # sources before it that gave nothing
    template: str | None = None
    brightness_limit: tuple[int, int] | None = None


@dataclass(frozen=True)
class Step:
    targets: Mapping[str, Target]
    memory: Mapping[str, SourceMemory]
    shown: tuple[Shown, ...] = ()
    deadline: datetime | None = None
    color_demand: tuple[str, ...] = ()


def _colourable(lamp: Lamp, setup: Settings) -> bool:
    return (
        lamp.colour
        and not lamp.switch_only
        and lamp.id not in setup.colour_sources.white_lamps
    )


def first_choice(picture_choice: str | None, lead: str | None) -> sources.Choice | None:
    if picture_choice is None:
        return None
    if picture_choice == IMMERSIVE:
        return sources.Choice("pc" if lead == "pc" else "screen", "screen")
    return sources.Choice(picture_choice, "title")


def _calmed(target: Target, before: Attempt | None, setup: LightSources) -> Target:
    """Screen colours follow the size of the change, not every picture (#16)."""
    shown = None if before is None or not before.goal.on else before.goal.xy
    if shown is None or target.xy is None:
        return target
    distance = math.dist(shown, target.xy)
    if distance * 1000 < setup.screen_min_change:
        return replace(target, xy=shown, transition_s=setup.screen_fade_s)
    fade = setup.screen_jump_ms / 1000 if distance >= JUMP else setup.screen_fade_s
    return replace(target, transition_s=fade)


def step(
    inputs: Inputs,
    settings: Settings,
    memory: Mapping[str, SourceMemory],
    lamps: Mapping[str, Lamp],
    targets: Mapping[str, Target],
    scene: Collection[str],
    waking: Collection[str],
    now: datetime,
    picture_choice: str | None = None,
    lead: str | None = None,
    execution: Mapping[str, Attempt] | None = None,
    participants: Collection[str] | None = None,
    wake_start: datetime | None = None,
    phase: Phase | None = None,
    private: bool = False,
) -> Step:
    """``scene`` shows the day phase, ``waking`` plays the sunrise."""
    setup = settings.colour_sources
    maximum = max(
        setup.screen_min_brightness_percent,
        settings.immersive_cap.at(phase.detail, phase.main) if phase else 100,
    )
    season, occasions = read_season_and_occasions(inputs)
    samples = getattr(inputs, "colors", {})
    result = dict(targets)
    kept: dict[str, SourceMemory] = {}
    wanted: set[str] = set()
    shown: list[Shown] = []
    deadlines: list[datetime] = []
    outside = (
        set(scene) - set(participants)
        if participants is not None and picture_choice == IMMERSIVE
        else set()
    )
    for names, sunrise, choice_for_group in (
        (set(scene) - outside, False, picture_choice),
        (outside, False, None),
        (waking, True, None),
    ):
        lit = {
            name
            for name in names
            if name in lamps and name in result and result[name].on
        }
        coloured = sorted(name for name in lit if _colourable(lamps[name], settings))
        first = None if sunrise else first_choice(choice_for_group, lead)
        dimmable = {
            name for name in lit if lamps[name].modes and not lamps[name].switch_only
        }
        chain = (
            *sources.candidates(
                setup, season, occasions, sunrise, first, now.isocalendar().week
            ),
            sources.Choice("emergency", "emergency"),
        )
        private_group = private and not sunrise
        if private_group:
            chain = sources.private_choices(settings.private_source, lead)
        if not coloured and not (
            dimmable and any(choice.role == "screen" for choice in chain)
        ):
            continue

        failed: list[str] = []
        for choice in chain:
            live = choice.source in SCREENS
            if live:
                wanted.add(choice.source)
            mapping = (
                setup.pc_fields
                if choice.source == "pc" and setup.pc_fields
                else setup.fields
            )
            used = tuple(
                sorted({mapping.get(name, picture.WHOLE) for name in coloured})
            )
            wander = not live and not sunrise and choice.source in setup.wander
            sample = (
                samples.get(choice.source)
                if live
                else sources.folder_sample(
                    choice,
                    samples,
                    now,
                    wake_start if sunrise else None,
                    settings.sunrise_s,
                    wander,
                )
            )
            shift, progress, remaining = sources.progress(
                sample, sources.elapsed(now), wander
            )
            before = memory.get(choice.source)
            playback = (
                (lead, *identity(inputs), getattr(inputs, "activation", None))
                if live
                else ()
            )
            if before and before.playback != playback:
                before = None
            captured = sample.captured_at if live and sample else None
            previous = before.captured if before else None
            interval = before.interval if before else None
            if (
                previous
                and captured
                and captured > previous
                and sample
                and sample.state in ("ready", "black")
            ):
                delta = (captured - previous).total_seconds()
                # LH R22: a missed acquisition is not a slower capture rate.
                if delta <= 30 and (not interval or delta < 2 * interval):
                    interval = delta
            fields: sources.Fields | None
            memo: SourceMemory | None
            look: datetime | None
            kind = (
                live_picture.tone_kind(sample)
                if live and sample and setup.screen_tones
                else None
            )
            tone = setup.screen_tones.get(kind) if kind else None
            if tone and kind == "black":
                fields = dict.fromkeys(range(6))
                memo = SourceMemory(fields)
                look = None
            elif (
                live and sample and sample.state == "ready" and "level" in sample.colors
            ):
                made = live_picture.choose(
                    sample.colors,
                    sample.sequence,
                    sample.captured_at or now,
                    before.live if before else None,
                    setup.screen_min_brightness_percent,
                    setup.screen_factor,
                )
                if made.memory.chosen.get(picture.WHOLE) != live_picture.NEUTRAL:
                    tone = None
                fields, memo, look = (
                    made.colours,
                    SourceMemory(made.colours, live=made.memory),
                    None,
                )
            else:
                fields, memo, look = sources.read_source(
                    "error" if sample is None else sample.state,
                    {}
                    if sample is None or sample.state != "ready"
                    else sources.rotation(sources.field_colours(sample.colors), shift),
                    used,
                    before,
                    setup.black_hold_s,
                    now,
                )
            if live and before and (sample is None or sample.state == "error"):
                failed_at = before.failed or now
                end = failed_at + timedelta(seconds=interval or setup.screen_fade_s)
                memo = replace(before, failed=failed_at)
                if now < end:
                    fields, look = before.fields, end
                else:
                    memo = None
            if live and sample and sample.state == "inactive":
                memo = None
            if (
                live
                and memo
                and before
                and before.live
                and not tone
                and sample
                and sample.state == "black"
            ):
                dim = live_picture.hold_black(
                    before.live,
                    sample.sequence,
                    sample.captured_at or now,
                    setup.screen_min_brightness_percent,
                )
                memo = replace(memo, live=dim)
            if memo is not None:
                kept[choice.source] = replace(
                    memo,
                    captured=captured or previous,
                    interval=interval,
                    playback=playback,
                )
            if look is not None:
                deadlines.append(look)
            if fields is None:
                failed.append(choice.source)
                continue
            if remaining:
                deadlines.append(now + timedelta(milliseconds=remaining))
            painted: list[str] = []
            live_fade = None
            brightness_limit = None
            live_memory = memo.live if live and memo else None
            level = (
                tone.brightness
                if tone
                else live_memory.brightness
                if live_memory
                else None
            )
            if level is not None:
                cut = bool(live_memory and live_memory.cut)
                if level > maximum and dimmable:
                    brightness_limit = (level, maximum)
                live_fade = min(
                    interval or 3,
                    setup.screen_jump_ms / 1000 if cut else min(3, setup.screen_fade_s),
                )
                for name in sorted(dimmable):
                    target = result[name]
                    result[name] = replace(
                        target,
                        brightness_percent=min(level, maximum),
                        transition_s=live_fade,
                    )
                    painted.append(name)
            for name in coloured:
                wanted_colour = (
                    tone.rgb if tone else fields.get(mapping.get(name, picture.WHOLE))
                )
                # A neutral live field is part of the picture, with the same fade.
                neutral_live = live and wanted_colour is None
                if neutral_live:
                    wanted_colour = (255, 255, 255)
                elif wanted_colour is None:
                    if sunrise and sample and sample.frame and sample.frame.count > 1:
                        # The neutral end of the sequence stays white independently of the Kelvin ramp.
                        result[name] = replace(
                            result[name],
                            kelvin=None,
                            xy=(0.3127, 0.329),
                            transition_s=sample.frame.fade_ms / 1000,
                        )
                        painted.append(name)
                    continue
                assert wanted_colour is not None
                colour = (
                    wanted_colour
                    if neutral_live or tone
                    else sources.locked_colour(wanted_colour, name, setup)
                )
                if colour is None:
                    continue
                target = result[name]
                result[name] = replace(
                    target,
                    kelvin=None,
                    xy=sources.calibrated(colour, name, setup),
                    # A new picture fades quickly; white to colour takes its time.
                    transition_s=(
                        setup.screen_fade_s
                        if neutral_live
                        else target.transition_s
                        if before is None
                        else setup.fade_s
                    ),
                )
                if sample and sample.frame:
                    info = sample.frame
                    result[name] = replace(
                        result[name],
                        transition_s=info.fade_ms / 1000,
                    )
                if live_fade is not None:
                    old = (execution or {}).get(name)
                    result[name] = replace(
                        result[name],
                        xy=_calmed(result[name], old, setup).xy
                        if memo and memo.live and not memo.live.cut
                        else result[name].xy,
                        transition_s=live_fade,
                    )
                elif live:
                    result[name] = _calmed(
                        result[name], (execution or {}).get(name), setup
                    )
                    if interval:
                        target = result[name]
                        result[name] = replace(
                            target,
                            transition_s=min(
                                interval,
                                target.transition_s
                                if target.transition_s is not None
                                else setup.screen_fade_s,
                            ),
                        )
                if name not in painted:
                    painted.append(name)
            shown.append(
                Shown(
                    choice.role,
                    choice.name,
                    tuple(painted),
                    progress,
                    tuple(failed),
                    choice.source,
                    brightness_limit,
                )
            )
            break
        else:
            shown.append(Shown("", "", tuple(coloured), "", tuple(failed)))
    return Step(
        result, kept, tuple(shown), min(deadlines, default=None), tuple(sorted(wanted))
    )


def needed(settings: Settings) -> tuple[bool, bool]:
    """Whether the season and the occasions matter for this setup."""
    setup = settings.colour_sources
    seasons = any(role in setup.roles for role in contracts.SEASONS)
    return seasons, bool(setup.occasions)
