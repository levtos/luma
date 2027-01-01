"""LH §9. Source defaults and sparse per-title overrides in normalized coordinates."""

import hashlib
from collections.abc import Mapping
from typing import Any, cast

from kaleido_sdk import Document, Inputs
from pydantic import JsonValue

from kaleido_luma import contracts
from kaleido_luma.design import picture
from kaleido_luma.facts import read_fact
from kaleido_luma.rules.media import identity

ASPECTS = {"16:9": 16 / 9, "4:3": 4 / 3, "cinema": 2.39}
RECTANGLES: list[JsonValue] = ["rectangle"] * 5


def inner_frame(
    raw: Mapping[str, Any], base: Mapping[str, Any]
) -> tuple[float, float, float, float]:
    left, top, right, bottom = raw["margins"]
    selected = raw.get("format")
    ratio = ASPECTS.get(selected) if isinstance(selected, str) else None
    if ratio:
        width = 1 - left - right
        height = 1 - top - bottom
        display = base.get("width_cm", 170.5) / base.get("height_cm", 95.9)
        edge = max(0, width - height * ratio / display) / 2
        rim = max(0, height - width * display / ratio) / 2
        left, top, right, bottom = left + edge, top + rim, right + edge, bottom + rim
    return left, top, right, bottom


def source_for(inputs: Inputs) -> str:
    source = read_fact(inputs, contracts.MEDIA_LEAD).value
    if source == "pc":
        return "pc"
    return (
        "screen" if source in contracts.MEDIA_SOURCES and source != "homepods" else ""
    )


def key(inputs: Inputs) -> str:
    title, _ = identity(inputs)
    source = source_for(inputs)
    return (
        source + ":" + hashlib.sha256(title.encode()).hexdigest()
        if source and title
        else ""
    )


def keys(inputs: Inputs) -> tuple[str, ...]:
    ident = key(inputs)
    return (ident,) if ident else ()


def source_setup(config: Document, source: str) -> Mapping[str, Any]:
    screens = config.get("screens")
    if isinstance(screens, dict) and isinstance(screens.get(source), dict):
        return cast(dict[str, Any], screens[source])
    return {}


def normalize(raw: Mapping[str, Any], base: Mapping[str, Any]) -> Document:
    values: Document = {}
    if "cm" in raw:
        left, top, right, bottom = raw["cm"]
        width = base.get("width_cm", 170.5)
        height = base.get("height_cm", 95.9)
        if left + right >= width or top + bottom >= height:
            raise ValueError("Bildrand lässt kein Bild übrig.")
        values["margins"] = [left / width, top / height, right / width, bottom / height]
    if "groups" in raw:
        values["groups"] = raw["groups"]
    if "areas" in raw:
        if any(x1 >= r or t >= b for x1, t, r, b in raw["areas"]):
            raise ValueError("Messbereich ist leer.")
        values["areas"] = raw["areas"]
    for field in ("format", "shapes"):
        if field in raw:
            values[field] = raw[field]
    return values


def layout(inputs: Inputs, config: Document, source: str) -> Document:
    base = source_setup(config, source)
    try:
        fallback = normalize(
            {"cm": [3] * 4, "areas": [list(area) for area in picture.FIELDS.values()]}
            | dict(base),
            base,
        )
    except ValueError:
        fallback = normalize(
            {"cm": [3] * 4, "areas": [list(area) for area in picture.FIELDS.values()]},
            {},
        )
    if source_for(inputs) == source:
        title = getattr(inputs, "data", {}).get("titles", {}).get(key(inputs), {})
        if "areas" in title and "shapes" not in title:
            fallback["shapes"] = RECTANGLES[:]
        fallback.update(title)
    return fallback


def areas(inputs: Inputs, config: Document, source: str) -> Mapping[int, picture.Area]:
    if source not in ("screen", "pc"):
        return picture.FIELDS
    frame: Mapping[str, Any] = layout(inputs, config, source)
    left, top, right, bottom = inner_frame(frame, source_setup(config, source))
    width, height = 1 - left - right, 1 - top - bottom
    result: dict[int, picture.Area] = {0: (left, top, left + width, top + height)}
    for i, (x1, t, r, b) in enumerate(frame["areas"], start=1):
        bounds = (
            left + x1 * width,
            top + t * height,
            left + r * width,
            top + b * height,
        )
        shape = frame.get("shapes", RECTANGLES)[i - 1]
        result[i] = bounds if shape == "rectangle" else (*bounds, shape)
    return result


def changes(
    inputs: Inputs, config: Document
) -> tuple[dict[str, Document], str, Document]:
    writes: dict[str, Document] = {}
    message = ""
    selected: Document = {}
    for item in getattr(inputs, "events", ()):
        if item.kind != "framing":
            continue
        command = item.payload
        source = source_for(inputs)
        ident = key(inputs)
        if (
            not ident
            or command["source"] != source
            or command.get("binding", ident) != ident
        ):
            message = "Keine passende Wiedergabe mit Titelschlüssel."
            continue
        selected = layout(inputs, config, source)
        if command["action"] == "read":
            message = "Bildrand und Messbereiche der laufenden Wiedergabe."
            continue
        try:
            if command["action"] == "reset":
                writes[ident] = {}
                selected = layout({}, config, source)
                message = "Die Vorgaben der Quelle gelten wieder."
            else:
                value = normalize(command, source_setup(config, source))
                if not value:
                    raise ValueError("Bildrand oder Messbereiche fehlen.")
                stored = getattr(inputs, "data", {}).get("titles", {}).get(ident, {})
                writes[ident] = {**writes.get(ident, stored), **value}
                selected.update(writes[ident])
                message = "Für die laufende Wiedergabe gespeichert."
        except ValueError as exc:
            message = str(exc)
    if selected:
        selected["binding"] = key(inputs)
    return writes, message, selected
