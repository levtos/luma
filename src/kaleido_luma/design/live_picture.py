"""Compact live-frame measurements and the temporal light choice (#76)."""

import colorsys
import math
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Final

from kaleido_sdk import ColorSample

from kaleido_luma.design import picture
from kaleido_luma.design.colour import RGB
from kaleido_luma.state import LiveMemory

# The family IDs are shared with the stored live measurements.
HUE_FAMILIES: Final = 12
NEUTRAL: Final = HUE_FAMILIES


@dataclass(frozen=True)
class Look:
    colours: dict[int, RGB | None]
    memory: LiveMemory


def tone_kind(sample: ColorSample) -> str | None:
    if sample.state == "black":
        return "black"
    level = sample.colors.get("level")
    if sample.state != "ready" or level is None:
        return None
    if level[0] < 30 and not any(key.startswith("m0_") for key in sample.colors):
        return "black"
    if level[0] < 204:
        return None
    neutral = f"m0_{NEUTRAL}"
    families = {key for key in sample.colors if key.startswith("m0_")}
    return "white" if families == {neutral} else None


def _neighbours(family: int) -> tuple[int, int]:
    return (family - 1) % HUE_FAMILIES, (family + 1) % HUE_FAMILIES


def _near(scores: Mapping[int, float], family: int, tuning: picture.Tuning) -> float:
    own = scores.get(family, 0.0)
    if family == NEUTRAL or not own:
        return own
    left, right = _neighbours(family)
    return own + tuning.live_neighbour_weight * (
        scores.get(left, 0.0) + scores.get(right, 0.0)
    )


def _scores(cells: list[RGB], tuning: picture.Tuning) -> dict[int, RGB]:
    if not cells:
        return {}
    families: dict[int, list[tuple[float, RGB]]] = {}
    lit = 0
    neutral = 0.0
    for cell in cells:
        hue, saturation, value = colorsys.rgb_to_hsv(*(part / 255 for part in cell))
        if value < tuning.black_value:
            continue
        lit += 1
        if saturation < tuning.neutral_saturation:
            neutral += value**2
            continue
        strength = saturation**2 * value
        low, high = tuning.live_muted_hues
        if low <= hue * 360 <= high and (
            value < tuning.brown_value or saturation < tuning.live_muted_saturation
        ):
            strength *= tuning.live_muted_weight
        family = int(hue * HUE_FAMILIES + 0.5) % HUE_FAMILIES
        families.setdefault(family, []).append((strength, cell))
    strengths = {
        family: sum(weight for weight, _ in members) / len(cells)
        for family, members in families.items()
    }
    found: dict[int, RGB] = {}
    needed = max(tuning.live_min_cells, tuning.live_share * lit)
    for family, members in families.items():
        left, right = _neighbours(family)
        nearby = (
            len(members) + len(families.get(left, [])) + len(families.get(right, []))
        )
        if (
            nearby < needed
            or _near(strengths, family, tuning) < tuning.live_min_strength
        ):
            continue
        hue, saturation, _ = colorsys.rgb_to_hsv(
            *(part / 255 for part in picture._full(members))
        )
        found[family] = (
            round(hue * 255),
            round(saturation * 255),
            max(1, round(255 * strengths[family])),
        )
    if neutral:
        strength = tuning.live_neutral_weight * neutral / len(cells)
        found[NEUTRAL] = (0, 0, max(1, min(255, round(255 * strength))))
    return found


def measure(
    pixels: bytes,
    areas: Mapping[int, picture.Area],
    tuning: picture.Tuning = picture.Tuning(),
) -> dict[str, RGB]:
    measurements = {}
    for number, area in areas.items():
        cells = picture._cells(pixels, area)
        scores = _scores(cells, tuning)
        measurements.update(
            {f"m{number}_{family}": vote for family, vote in scores.items()}
        )
        if number == picture.WHOLE:
            mean = sum(max(cell) for cell in cells) / max(1, len(cells)) / 255
            encoded = round(mean * 65535)
            measurements["level"] = (encoded >> 8, encoded & 255, 0)
    return measurements


def _far(left: int, right: int) -> bool:
    if NEUTRAL in (left, right):
        return left != right
    distance = abs(left - right)
    return min(distance, HUE_FAMILIES - distance) > 1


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
    return replace(
        previous,
        votes={
            key: (score * decay, hue, saturation)
            for key, (score, hue, saturation) in previous.votes.items()
        },
        frame={},
        sequence=sequence,
        captured=captured,
        pending=None,
        cut=False,
        smoothed=smoothed,
        brightness=brightness,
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
    high, low, _ = frame["level"]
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
        raw_whole = {
            int(key[3:]): score
            for key, (score, _, _) in fresh.items()
            if key.startswith("m0_")
        }
        whole = {family: _near(raw_whole, family, tuning) for family in raw_whole}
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
        chosen = {}
        for number in range(6):
            raw = {
                family: votes.get(f"m0_{family}", (0.0, 0, 0))[0]
                + (votes.get(f"m{number}_{family}", (0.0, 0, 0))[0] if number else 0)
                for family in range(HUE_FAMILIES + 1)
            }
            scores = {family: _near(raw, family, tuning) for family in raw}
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
        if family == NEUTRAL:
            continue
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
