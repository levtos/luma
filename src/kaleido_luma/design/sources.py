"""Which light source counts and what it shows (LH §4.3, §15 R20, R23).

Folders are image-colors sources. Luma switches them through their "active"
switch and reads their colour grid. A source that fails hands over to the next
one: occasion, season, standard. Behind the last one stands the white of the day
phase, so a broken source never leaves a lamp dark. The cover stage waits for
Prisma (prisma#273).
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta

from kaleido_luma.design import catalogue, picture, profiles
from kaleido_luma.design.colour import RGB
from kaleido_luma.settings import LightSources
from kaleido_luma.state import SourceMemory

type Fields = Mapping[int, RGB | None]


@dataclass(frozen=True)
class Choice:
    source: str
    role: str  # "screen", "title", "occasion", "season", "standard" or "sunrise"
    name: str = ""  # the occasion


def candidates(
    setup: LightSources,
    season: str | None,
    occasions: tuple[str, ...],
    sunrise: bool = False,
    first: Choice | None = None,
) -> tuple[Choice, ...]:
    """The fallback chain, best first; each folder once."""
    found: list[Choice] = [] if first is None else [first]
    if sunrise and (source := setup.roles.get("sunrise")):
        return (Choice(source, "sunrise"),)
    for name, source in setup.occasions:
        if name.casefold() in {item.casefold() for item in occasions}:
            found.append(Choice(source, "occasion", name))
            break
    if season and (source := setup.roles.get(season)):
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


def measured(pixels: bytes, previous: SourceMemory | None) -> dict[str, RGB]:
    """All five fields and the whole picture; white fields are left out."""
    before = previous.fields if previous else None
    return {
        f"f{number}": colour
        for number, colour in picture.read(pixels, previous=before).items()
        if colour is not None
    }


def locked_colour(wanted: RGB, lamp: str, setup: LightSources) -> RGB | None:
    """``wanted``, or the next colour this lamp may show."""
    colours = catalogue.colours(catalogue.Catalogue())
    made = tuple(
        profiles.Profile(
            item.name,
            frozenset(item.lamps),
            locked=frozenset(
                name for name in colours if name.split(".")[0] in item.locked
            ),
        )
        for item in setup.profiles
    )
    return profiles.allowed(wanted, lamp, colours, made)
