"""Light wish: release, winner per lamp, brightness and Kelvin (LH §5.1, §15 R4).

Light groups say *which* lamps may burn, never *that* they burn: the rule chain
decides that before. For every lamp exactly one group wins; a lamp that no
configured group contains is left alone. "Not released" means off only if no other
released group needs the lamp and no group of the lamp is unreadable.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum

from kaleido_sdk import Document, Inputs

from kaleido_luma.design.kelvin import ToneNow, ramp_at, tone_at
from kaleido_luma.facts import Fact, Usability
from kaleido_luma.observations import Lamp, Phase, read_members
from kaleido_luma.quality import Behaviour, Resolution, resolve, row_for
from kaleido_luma.rules.chain import Decision, Light
from kaleido_luma.rules.manual import Protection
from kaleido_luma.settings import GroupSettings, Settings, Stage


@dataclass(frozen=True)
class Wish:
    """Colour temperature and brightness. Deliberately without any day phase."""

    kelvin: int
    brightness_percent: int


class WishBasis(StrEnum):
    PHASE = "phase"  # the current valid day phase
    LAST_VALID_PHASE = "last_valid_phase"  # a lamp that newly switches on
    NEUTRAL = "neutral"  # no phase has ever been valid


def neutral_wish(settings: Settings) -> Wish:
    """Start wish when no valid day phase exists: 4000 K at 50 % by default (R12).

    Luma invents no substitute phase; the neutral wish stands on its own.
    """
    return Wish(settings.neutral_kelvin, settings.neutral_brightness_percent)


def choose_basis(day_phase: Resolution) -> WishBasis:
    """Decide on which basis a lamp that has to switch on gets its wish.

    Lamps that already burn are not touched by an unclear phase; that is the
    caller's concern (quality matrix, behaviour ``keep`` for burning light).
    """
    if day_phase.rule != "day_phase_wish" or day_phase.input != "day_phase":
        raise ValueError("The wish basis follows only from the day phase")
    if day_phase.behaviour is Behaviour.USE:
        return WishBasis.PHASE
    if day_phase.behaviour is Behaviour.LAST_VALID_THEN_NEUTRAL:
        return (
            WishBasis.NEUTRAL if day_phase.value is None else WishBasis.LAST_VALID_PHASE
        )
    raise ValueError("Unexpected behaviour for the day phase")


@dataclass(frozen=True)
class DayPhase:
    basis: WishBasis
    phase: Phase | None  # None only for the neutral basis


def day_phase(
    fact: Fact, current: Phase | None, last: Phase | None, settings: Settings
) -> DayPhase:
    resolution = resolve("day_phase_wish", "day_phase", fact, settings, last_valid=last)
    basis = choose_basis(resolution)
    return DayPhase(basis, current if basis is WishBasis.PHASE else last)


@dataclass(frozen=True)
class Groups:
    """Configured light groups as they can be read now."""

    healthy: Mapping[str, frozenset[str]]
    unreadable: Mapping[str, Usability]
    # Members of every configured group, for unreadable ones as last read.
    members: Mapping[str, frozenset[str]]


def read_groups(
    inputs: Inputs, settings: Settings, remembered: Mapping[str, frozenset[str]]
) -> Groups:
    healthy: dict[str, frozenset[str]] = {}
    unreadable: dict[str, Usability] = {}
    members: dict[str, frozenset[str]] = {}
    for cfg in settings.groups:
        slot = cfg.contract
        usability, lamps = read_members(inputs, slot)
        behaviour = row_for("group_release", "light_groups").behaviour(usability)
        if behaviour is Behaviour.USE and lamps is not None:
            healthy[slot] = members[slot] = lamps
        else:
            unreadable[slot] = usability
            if slot in remembered:
                members[slot] = remembered[slot]
    return Groups(healthy, unreadable, members)


@dataclass(frozen=True)
class Target:
    on: bool
    brightness_percent: int | None = None
    kelvin: int | None = None
    transition_s: float | None = None
    group: str | None = None
    switch_on_s: float | None = None  # its own fade on, instead of the usual one
    xy: tuple[float, float] | None = None  # a picture colour instead of kelvin

    def value(self) -> Document:
        document: Document = {"on": self.on}
        if self.brightness_percent is not None:
            document["brightness_percent"] = self.brightness_percent
        if self.kelvin is not None:
            document["kelvin"] = self.kelvin
        if self.xy is not None:
            document["xy"] = [*self.xy]
        return document


@dataclass(frozen=True)
class Look:
    """What Private Time or Homeoffice make of the day phase wish (LH §5.1)."""

    percent: int
    kelvin: int | None = None
    lit: frozenset[str] = frozenset()  # lit released or not
    off: frozenset[str] = frozenset()  # stays off


def _in_look(target: Target, look: Look, lamp: Lamp, nudge_percent: int) -> Target:
    if target.brightness_percent is None:
        return target
    target = replace(target, brightness_percent=nudged(look.percent, nudge_percent))
    if look.kelvin is None or target.kelvin is None:
        return target
    kelvin = look.kelvin
    if lamp.colour_temperature:
        kelvin = _clamped(kelvin, lamp)
    return replace(target, kelvin=kelvin, transition_s=None)


@dataclass(frozen=True)
class Plan:
    targets: Mapping[str, Target] = field(default_factory=dict)
    protected: Mapping[str, Protection] = field(default_factory=dict)
    kept: tuple[str, ...] = ()  # burning lamps left as they are
    released: tuple[str, ...] = ()
    ties: tuple[tuple[str, str], ...] = ()
    unselected: tuple[str, ...] = ()  # group members Luma was not given
    clamped: tuple[str, ...] = ()
    next_change: datetime | None = None

    @property
    def concerns_light(self) -> bool:
        """Some lamp burns, should burn or is withheld from that."""
        return bool(
            self.kept
            or self.protected
            or any(target.on for target in self.targets.values())
        )


def nudged(percent: int, nudge_percent: int) -> int:
    """Relative brightness correction of the winning group, applied once (R4)."""
    return max(1, min(100, (percent * (100 + nudge_percent) + 50) // 100))


def _clamped(kelvin: int, lamp: Lamp) -> int:
    if lamp.min_kelvin is not None:
        kelvin = max(kelvin, lamp.min_kelvin)
    if lamp.max_kelvin is not None:
        kelvin = min(kelvin, lamp.max_kelvin)
    return kelvin


def _lamp_wish(
    lamp: Lamp,
    cfg: GroupSettings,
    day: DayPhase,
    settings: Settings,
    now: datetime,
) -> tuple[Target, ToneNow | None, bool] | None:
    """Target, its tone and whether Kelvin was clamped; ``None`` if unclear."""
    if lamp.switch_only:
        return Target(True, group=cfg.contract), None, False
    if lamp.modes is None:
        return None
    if day.phase is None:
        neutral = neutral_wish(settings)
        percent, tone = neutral.brightness_percent, ToneNow(neutral.kelvin)
    else:
        phase = day.phase
        percent = settings.brightness.at(phase.detail, phase.main)
        tone = tone_at(settings.kelvin.at(phase.detail, phase.main), phase.start, now)
    kelvin: int | None = None
    clamped = False
    if lamp.colour_temperature or lamp.colour:
        kelvin = tone.kelvin
        if lamp.colour_temperature:
            kelvin = _clamped(kelvin, lamp)
            clamped = kelvin != tone.kelvin
    target = Target(
        True,
        nudged(percent, cfg.nudge_percent),
        kelvin,
        tone.transition_s if kelvin is not None else None,
        cfg.contract,
    )
    return target, tone if kelvin is not None else None, clamped


def stage_wish(
    lamp: Lamp, stage: Stage, day: DayPhase, switch_on_s: int, now: datetime
) -> tuple[Target, datetime | None] | None:
    """A hallway lamp in its stage (LH §5.7); ``None`` if capabilities are unclear."""
    if lamp.switch_only:
        return Target(True), None
    if lamp.modes is None:
        return None
    tone = tone_at(stage.tone, None if day.phase is None else day.phase.start, now)
    kelvin = tone.kelvin if lamp.colour_temperature or lamp.colour else None
    if kelvin is not None and lamp.colour_temperature:
        kelvin = _clamped(kelvin, lamp)
    target = Target(True, stage.percent, kelvin, switch_on_s=switch_on_s)
    return target, tone.next_change


# Fewer, larger steps than a day phase ramp: each one stays above the tolerance,
# and its transition covers the whole step, so the light rises without a pause.
WAKING_STEPS = 10


def waking_wish(
    lamp: Lamp, settings: Settings, start: datetime, now: datetime
) -> tuple[Target, datetime | None] | None:
    """A lamp in the waking light (LH §5.5); ``None`` if capabilities are unclear.

    Brightness and white tone rise on their own, both anchored on the start of
    waking (R7). A pure colour lamp takes the approximated white tone.
    """
    if lamp.switch_only:
        return Target(True), None
    if lamp.modes is None:
        return None
    level = ramp_at(
        settings.waking_from_percent,
        settings.waking_to_percent,
        settings.waking_duration_s,
        start,
        now,
        WAKING_STEPS,
    )
    tone = tone_at(settings.waking_tone, start, now, WAKING_STEPS)
    kelvin = tone.kelvin if lamp.colour_temperature or lamp.colour else None
    if kelvin is not None and lamp.colour_temperature:
        kelvin = _clamped(kelvin, lamp)
    changes = [
        moment for moment in (level.next_change, tone.next_change) if moment is not None
    ]
    steps = [
        seconds
        for seconds in (level.transition_s, tone.transition_s)
        if seconds is not None
    ]
    target = Target(True, level.value, kelvin, min(steps, default=None))
    return target, min(changes, default=None)


def _ties(settings: Settings, groups: Groups) -> tuple[tuple[str, str], ...]:
    """Groups of equal size that share a lamp: only the order decides between them."""
    slots = [g.contract for g in settings.groups if g.contract in groups.healthy]
    return tuple(
        (first, second)
        for index, first in enumerate(slots)
        for second in slots[index + 1 :]
        if len(groups.healthy[first]) == len(groups.healthy[second])
        and groups.healthy[first] & groups.healthy[second]
    )


def _switched_off(lamp: Lamp, decision: Decision) -> Target | None:
    """Off, or the glow after leaving; ``None`` keeps a lamp that cannot fade."""
    if not lamp.on:
        return Target(False)
    if decision.light is Light.OFF:
        return Target(False, transition_s=decision.fade_s if lamp.transition else None)
    if lamp.transition:
        return Target(False, transition_s=decision.fade_s)
    return None


def _dimmed(target: Target, percent: int) -> Target:
    if target.brightness_percent is None:
        return Target(False, group=target.group)
    share = max(1, (target.brightness_percent * percent + 50) // 100)
    return replace(target, brightness_percent=share)


def plan(
    settings: Settings,
    day: DayPhase,
    groups: Groups,
    lamps: Mapping[str, Lamp],
    now: datetime,
    decision: Decision,
    blocked: Mapping[str, Protection],
    hard_off: frozenset[str],
    held_on: frozenset[str] = frozenset(),
    held_off: frozenset[str] = frozenset(),
    ceiling: frozenset[str] = frozenset(),
    look: Look | None = None,
    normal: Decision | None = None,
    participants: frozenset[str] = frozenset(),
) -> Plan:
    """One desired state per concerned lamp, or the reason why it has none.

    ``blocked`` are lamps changed by hand or of unclear origin, ``hard_off`` the
    lamps sleep still has to switch off; the hard off reaches manual lamps too.
    ``held_on`` and ``held_off`` follow a room button: "on" ignores the chain and
    the group release, "off" beats everything that would light the lamp again
    (R30). ``ceiling`` is lit brightly by work light or a call, released or not.
    ``look`` changes brightness and colour for Private Time and Homeoffice; a room
    button "on" stays above it.
    """
    targets: dict[str, Target] = {}
    protected: dict[str, Protection] = {}
    kept: list[str] = []
    released: set[str] = set()
    clamped: list[str] = []
    changes: list[datetime] = []

    def is_released(cfg: GroupSettings) -> bool:
        if day.phase is None:
            return True
        return cfg.release.at(day.phase.detail, day.phase.main)

    active = decision
    for lamp_id in sorted(lamps):
        decision = active if normal is None or lamp_id in participants else normal
        lamp = lamps[lamp_id]
        containing = [
            (rank, cfg)
            for rank, cfg in enumerate(settings.groups)
            if lamp_id in groups.healthy.get(cfg.contract, ())
        ]
        lost = any(
            lamp_id in groups.members.get(slot, ()) for slot in groups.unreadable
        )
        sleep_off = lamp_id in hard_off
        if not containing and not lost and not sleep_off:
            continue  # lamps without a group stay untouched
        if lamp.on is None or not lamp.reachable:
            protected[lamp_id] = Protection.UNCLEAR
            continue
        if sleep_off and blocked.get(lamp_id) is not Protection.ORIGIN:
            targets[lamp_id] = Target(False)
            continue
        if lamp_id in blocked:
            protected[lamp_id] = blocked[lamp_id]
            continue
        if lamp_id in held_off:
            targets[lamp_id] = Target(False)
            continue
        # Deliberately lit: neither chain, release nor pause dimming apply.
        wanted = lamp_id in held_on or lamp_id in ceiling
        styled = None if wanted else look
        if styled is not None and lamp_id in styled.off:
            targets[lamp_id] = Target(False)
            continue
        if not wanted and decision.light in (Light.OFF, Light.FADE):
            off = _switched_off(lamp, decision)
            if off is None:
                kept.append(lamp_id)
            else:
                targets[lamp_id] = off
            continue
        if not wanted and (
            decision.light is Light.KEEP
            or (decision.light is Light.HOLD and not lamp.on)
        ):
            if lamp.on:
                kept.append(lamp_id)
            continue
        if day.basis is not WishBasis.PHASE and lamp.on:
            kept.append(lamp_id)  # an unclear phase changes no burning light
            continue
        lit = wanted or (styled is not None and lamp_id in styled.lit)
        open_groups = [item for item in containing if lit or is_released(item[1])]
        released.update(cfg.contract for _, cfg in open_groups)
        if not open_groups:
            if lost:
                protected[lamp_id] = Protection.GROUP
            else:
                targets[lamp_id] = Target(False)
            continue
        # Specific before general; on equal size the configured order (R4).
        _, winner = min(
            open_groups,
            key=lambda item: (len(groups.healthy[item[1].contract]), item[0]),
        )
        wished = _lamp_wish(lamp, winner, day, settings, now)
        if wished is None:
            protected[lamp_id] = Protection.CAPABILITY
            continue
        target, tone, was_clamped = wished
        if lamp_id in ceiling and target.brightness_percent is not None:
            target = replace(target, brightness_percent=settings.ceiling_percent)
        if styled is not None:
            target = _in_look(target, styled, lamp, winner.nudge_percent)
        if decision.dim_percent is not None and not wanted:
            target = _dimmed(target, decision.dim_percent)  # pause light
        targets[lamp_id] = target
        if was_clamped:
            clamped.append(lamp_id)
        if tone is not None and tone.next_change is not None:
            changes.append(tone.next_change)

    members = frozenset[str]().union(*groups.healthy.values())
    return Plan(
        targets=targets,
        protected=protected,
        kept=tuple(kept),
        released=tuple(sorted(released)),
        ties=_ties(settings, groups),
        unselected=tuple(sorted(members - lamps.keys())),
        clamped=tuple(clamped),
        next_change=min(changes, default=None),
    )
