"""Compact live-frame measurements and the temporal light choice (#76)."""

import colorsys
import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from pydantic import BaseModel, Field

from kaleido_luma.design import picture
from kaleido_luma.design.colour import RGB


class LiveMemory(BaseModel):
    votes: dict[str, tuple[float, int, int]] = Field(default_factory=dict)
    chosen: dict[int, int] = Field(default_factory=dict)
    frame: dict[str, RGB] = Field(default_factory=dict)
    sequence: int | None = None
    captured: datetime | None = None
    pending: int | None = None
    smoothed: float
    brightness: int
    cut: bool = False


@dataclass(frozen=True)
class Look:
    colours: dict[int, RGB | None]
    memory: LiveMemory


def _scores(cells: list[RGB], tuning: picture.Tuning) -> tuple[dict[int, RGB], bool]:
    families: dict[int, list[tuple[float, RGB]]] = {}
    lit = 0
    for cell in cells:
        hue, saturation, value = colorsys.rgb_to_hsv(*(part / 255 for part in cell))
        if value < tuning.black_value:
            continue
        lit += 1
        if saturation < tuning.neutral_saturation:
            continue
        strength = saturation**2 * value
        low, high = tuning.live_muted_hues
        if low <= hue * 360 <= high and (
            value < tuning.brown_value or saturation < tuning.live_muted_saturation
        ):
            strength *= tuning.live_muted_weight
        family = int(hue * 12 + 0.5) % 12
        families.setdefault(family, []).append((strength, cell))
    found = {}
    strongest = 0.0
    for family, members in families.items():
        if len(members) < tuning.live_share * len(cells):
            continue
        hue, saturation, _ = colorsys.rgb_to_hsv(
            *(part / 255 for part in picture._full(members))
        )
        total = sum(weight for weight, _ in members)
        strongest = max(strongest, total / max(1, lit))
        found[family] = (
            round(hue * 255),
            round(saturation * 255),
            max(1, round(255 * total / len(cells))),
        )
    return found, strongest < tuning.live_neutral_strength


def measure(
    pixels: bytes,
    areas: Mapping[int, picture.Area],
    tuning: picture.Tuning = picture.Tuning(),
) -> dict[str, RGB]:
    measurements = {}
    for number, area in areas.items():
        cells = picture._cells(pixels, area)
        scores, neutral = _scores(cells, tuning)
        measurements.update(
            {f"m{number}_{family}": vote for family, vote in scores.items()}
        )
        if number == picture.WHOLE:
            mean = sum(max(cell) for cell in cells) / max(1, len(cells)) / 255
            encoded = round(mean * 65535)
            measurements["level"] = (encoded >> 8, encoded & 255, int(neutral))
    return measurements


def _far(left: int, right: int) -> bool:
    distance = abs(left - right)
    return min(distance, 12 - distance) > 1


def _brightness(
    target: float, previous: LiveMemory, delta: float, tuning: picture.Tuning
) -> tuple[float, int]:
    smoothed = target + (previous.smoothed - target) * math.exp(
        -delta / tuning.live_brightness_decay_s
    )
    brightness = round(smoothed)
    if abs(brightness - previous.brightness) < tuning.live_brightness_change:
        brightness = previous.brightness
    return smoothed, brightness


def hold_black(
    previous: LiveMemory,
    sequence: int | None,
    captured: datetime,
    minimum: int,
    tuning: picture.Tuning = picture.Tuning(),
) -> LiveMemory:
    if previous.captured is None or captured <= previous.captured:
        return previous
    delta = (captured - previous.captured).total_seconds()
    smoothed, brightness = _brightness(minimum, previous, delta, tuning)
    decay = math.exp(-delta / tuning.live_decay_s)
    return previous.model_copy(
        update={
            "votes": {
                key: (score * decay, hue, saturation)
                for key, (score, hue, saturation) in previous.votes.items()
            },
            "frame": {},
            "sequence": sequence,
            "captured": captured,
            "pending": None,
            "cut": False,
            "smoothed": smoothed,
            "brightness": brightness,
        }
    )


def choose(
    frame: Mapping[str, RGB],
    sequence: int | None,
    captured: datetime,
    previous: LiveMemory | None,
    minimum: int,
    screen_factor: float,
    tuning: picture.Tuning = picture.Tuning(),
) -> Look:
    high, low, neutral = frame["level"]
    mean = (high * 256 + low) / 65535
    target = max(
        minimum,
        min(100, 100 * tuning.live_brightness_gain * math.sqrt(mean * screen_factor)),
    )
    if previous and (sequence, captured, frame) == (
        previous.sequence,
        previous.captured,
        previous.frame,
    ):
        memory = previous
    else:
        delta = (
            max(0.1, (captured - previous.captured).total_seconds())
            if previous and previous.captured
            else tuning.live_brightness_decay_s
        )
        smoothed, brightness = (
            (target, round(target))
            if previous is None
            else _brightness(target, previous, delta, tuning)
        )
        fresh = {
            key: (score / 255, hue, saturation)
            for key, (hue, saturation, score) in frame.items()
            if key != "level"
        }
        whole = {
            int(key[3:]): score
            for key, (score, _, _) in fresh.items()
            if key.startswith("m0_")
        }
        strongest = max(whole, key=whole.__getitem__) if whole else None
        old = previous.chosen.get(0) if previous else None
        pending = (
            strongest
            if strongest is not None
            and old is not None
            and _far(strongest, old)
            and whole[strongest] >= tuning.live_scene_strength
            else None
        )
        cut = (
            pending is not None and previous is not None and pending == previous.pending
        )
        votes = {}
        if previous and not cut:
            decay = math.exp(-delta / tuning.live_decay_s)
            votes = {
                key: (score * decay, hue, sat)
                for key, (score, hue, sat) in previous.votes.items()
            }
        for key, (score, hue, saturation) in fresh.items():
            earlier = votes.get(key)
            votes[key] = (score + (earlier[0] if earlier else 0), hue, saturation)
        # A neutral frame has no colour of its own. Black frames use the
        # existing hold rule outside this choice.
        if neutral:
            votes = {}
        chosen = {}
        for number in range(6):
            scores = {
                family: votes.get(f"m0_{family}", (0.0, 0, 0))[0]
                + (votes.get(f"m{number}_{family}", (0.0, 0, 0))[0] if number else 0)
                for family in range(12)
            }
            best = max(scores, key=scores.__getitem__)
            held = previous.chosen.get(number) if previous and not cut else None
            if not scores[best]:
                continue
            if held is not None and (
                pending is not None
                and not cut
                or scores[held] >= tuning.keep * scores[best]
            ):
                best = held
            chosen[number] = best
        memory = LiveMemory(
            votes=votes,
            chosen=chosen,
            frame=dict(frame),
            sequence=sequence,
            captured=captured,
            pending=pending,
            smoothed=smoothed,
            brightness=brightness,
            cut=cut,
        )
    colours: dict[int, RGB | None] = dict.fromkeys(range(6))
    for number, family in memory.chosen.items():
        vote = memory.votes.get(f"m{number}_{family}") or memory.votes.get(
            f"m0_{family}"
        )
        if vote:
            _, hue, saturation = vote
            red, green, blue = colorsys.hsv_to_rgb(
                hue / 255, max(tuning.live_saturation, saturation / 255), 1
            )
            colours[number] = (round(red * 255), round(green * 255), round(blue * 255))
    return Look(colours, memory)
