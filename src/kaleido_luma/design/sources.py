"""Which light source counts and what it shows (LH §4.3, §15 R20, R23).

Folders use host-owned sequences. The cover stage waits for
Prisma (prisma#273).
"""

import colorsys
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta

from kaleido_sdk import ColorSample, SequenceInfo

from kaleido_luma.design import catalogue, picture, profiles
from kaleido_luma.design.colour import RGB, rgb_to_xy
from kaleido_luma.design.precomputed import BUILTIN
from kaleido_luma.settings import IMMERSIVE, LightSources
from kaleido_luma.state import SourceMemory

type Fields = Mapping[int, RGB | None]


@dataclass(frozen=True)
class Choice:
    source: str
    role: str  # "screen", "title", "occasion", "season", "standard" or "sunrise"
    name: str = ""  # the occasion


def private_choices(source: str, lead: str | None) -> tuple[Choice, ...]:
    if source == "white":
        return ()
    selected = () if source == IMMERSIVE else (Choice(source, "private"),)
    screens = (Choice("screen", "screen"),) if lead in {"tv", "appletv"} else ()
    return (*selected, *screens, Choice("pc", "screen"))


def candidates(
    setup: LightSources,
    season: str | None,
    occasions: tuple[str, ...],
    sunrise: bool = False,
    first: Choice | None = None,
    week: int = 1,
) -> tuple[Choice, ...]:
    """The fallback chain, best first; each folder once."""
    found: list[Choice] = [] if first is None else [first]
    if sunrise and (source := setup.roles.get("sunrise")):
        return (Choice(source, "sunrise"),)
    for name, source in setup.occasions:
        if source and name.casefold() in {item.casefold() for item in occasions}:
            found.append(Choice(source, "occasion", name))
            break
    if season and (rotation := setup.weekly.get(season)):
        found.append(Choice(rotation[(week - 1) % len(rotation)], "season"))
    elif season and (source := setup.roles.get(season)):
        found.append(Choice(source, "season"))
    if source := setup.roles.get("standard"):
        found.append(Choice(source, "standard"))
    unique: dict[str, Choice] = {}
    for item in found:
        unique.setdefault(item.source, item)
    return tuple(unique.values())


def read_source(
    state: str,
    colours: Mapping[int, RGB],
    used: tuple[int, ...],
    before: SourceMemory | None,
    black_hold_s: int,
    now: datetime,
) -> tuple[Fields | None, SourceMemory | None, datetime | None]:
    """The fields to show (None: the source failed), what to keep, when to look."""
    if state == "ready":
        fields = picture.varied(
            {number: colours.get(number) for number in (picture.WHOLE, *used)}, used
        )
        return fields, SourceMemory(fields), None
    if state != "black" or before is None:
        return None, before, None
    since = before.black_since or now
    until = since + timedelta(seconds=black_hold_s)
    kept = SourceMemory(before.fields, since)
    return (before.fields, kept, until) if now < until else (None, kept, None)


def field_colours(colours: Mapping[str, RGB]) -> dict[int, RGB]:
    """The names of ``measure_colors`` back into field numbers."""
    return {int(name.removeprefix("f")): colour for name, colour in colours.items()}


def measured(
    pixels: bytes,
    previous: SourceMemory | None,
    fields: Mapping[int, picture.Area] = picture.FIELDS,
) -> dict[str, RGB]:
    """All five fields and the whole picture; white fields are left out."""
    before = previous.fields if previous else None
    return {
        f"f{number}": colour
        for number, colour in picture.read(pixels, fields, previous=before).items()
        if colour is not None
    }


def locked_colour(wanted: RGB, lamp: str, setup: LightSources) -> RGB | None:
    """``wanted``, or the next colour this lamp may show."""
    colours = palette(setup)
    made = tuple(
        profiles.Profile(
            item.name,
            frozenset(item.lamps),
            locked=frozenset(
                name
                for name in colours
                if name.split(".")[0] in item.locked or name in item.locked
            ),
        )
        for item in setup.profiles
    )
    return profiles.allowed(wanted, lamp, colours, made, distance=setup.lock_distance)


def palette(setup: LightSources) -> dict[str, RGB]:
    return catalogue.colours(
        catalogue.Catalogue(setup.strength, setup.base, setup.manual, setup.disabled)
    )


def calibrated(
    rgb: RGB, lamp: str, setup: LightSources, key: str | None = None
) -> tuple[float, float]:
    """T3: circular interpolation of XY offsets, never of brightness."""
    fixes = dict(next((p.xy for p in setup.profiles if lamp in p.lamps), {}))
    fixes.update(setup.xy.get(lamp, {}))
    xy = rgb_to_xy(rgb)
    if not fixes:
        return xy
    if key in fixes and key is not None:
        return fixes[key]
    hue, sat, _ = colorsys.rgb_to_hsv(*rgb)
    if not sat:
        return xy
    anchors: dict[float, tuple[float, float]] = {}
    for name, color in palette(setup).items():
        h, s, _ = colorsys.rgb_to_hsv(*color)
        if not s:
            continue
        if color == rgb and name in fixes:
            return fixes[name]
        # Automatic nuances without their own correction inherit the base arc.
        if "." in name and name not in fixes:
            continue
        if name in fixes:
            x, y = rgb_to_xy(color)
            a, b = fixes[name]
            anchors[h] = ((a - x) * min(1, sat / s), (b - y) * min(1, sat / s))
        else:
            anchors.setdefault(h, (0, 0))
    if not anchors:
        return xy
    left = min(anchors, key=lambda h: (hue - h) % 1)
    right = min(anchors, key=lambda h: (h - hue) % 1)
    share = 0 if left == right else (hue - left) % 1 / ((right - left) % 1)
    x, y = [
        max(0, v + anchors[left][i] * (1 - share) + anchors[right][i] * share)
        for i, v in enumerate(xy)
    ]
    scale = max(1, x + y)
    return x / scale, y / scale


SLOTS = {
    "title": "selected",
    "private": "selected",
    "sunrise": "dawn",
    "preview": "preview",
    "occasion": "occasion",
    "season": "season",
    "standard": "fallback",
}


def prepared(
    key: str, elapsed: int, loop: bool = True, duration_s: int = 1800
) -> ColorSample | None:
    if key not in BUILTIN:
        return None
    sequence = BUILTIN[key]
    count = len(sequence)
    interval = 15000 if loop else max(1000, duration_s * 1000 // max(1, count - 1))
    position, offset = divmod(elapsed, interval)
    index = position % count if loop else min(position, count - 1)
    remaining = interval - offset if count > 1 and (loop or index < count - 1) else 0
    return ColorSample(
        state="ready",
        sequence=index,
        colors=sequence[index],
        frame=SequenceInfo(
            revision=1,
            index=index,
            count=count,
            interval_ms=interval,
            fade_ms=min(interval, 5000),
            remaining_ms=remaining,
        ),
    )


def elapsed(now: datetime, start: datetime | None = None) -> int:
    return max(
        0, int(((now - start).total_seconds() if start else now.timestamp()) * 1000)
    )


def folder_sample(
    choice: Choice,
    samples: Mapping[str, ColorSample],
    now: datetime,
    start: datetime | None = None,
    duration_s: int = 1800,
    wander: bool = False,
) -> ColorSample | None:
    if choice.source in samples:
        return samples[choice.source]
    stored = samples.get(SLOTS.get(choice.role, ""))
    if stored and stored.frame:
        return stored
    return prepared(
        choice.source,
        elapsed(now, start) // (5 if wander else 1),
        choice.role != "sunrise",
        duration_s,
    )


def rotation(colours: Mapping[int, RGB], offset: int) -> dict[int, RGB]:
    return {(n - 1 + offset) % 5 + 1 if n else 0: v for n, v in colours.items()}


def progress(sample: ColorSample | None, ms: int, wander: bool) -> tuple[int, str, int]:
    if not sample or not sample.frame:
        return 0, "", 0
    info = sample.frame
    interval = info.interval_ms
    steps = info.count * (5 if wander else 1)
    step = (ms // interval) % steps if wander else info.index
    remaining = interval - ms % interval if wander else info.remaining_ms
    duration = f"{steps * interval / 1000:g} s" if steps > 1 else "Fester Look"
    return (
        step % 5 if wander else 0,
        f"Schritt {step + 1} von {steps} · {duration}",
        remaining,
    )
