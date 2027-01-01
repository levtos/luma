import colorsys
from collections.abc import Callable, Iterable
from datetime import UTC, datetime, timedelta
from random import Random

import pytest

from kaleido_luma.design import live_picture, picture
from kaleido_luma.design.colour import RGB
from kaleido_luma.state import LiveMemory, load_state

NOW = datetime(2030, 1, 1, tzinfo=UTC)
AREAS = {0: (0.0, 0.0, 1.0, 1.0), **picture.FIELDS}
PURPLE, RED, AZURE = (116, 10, 126), (48, 0, 0), (12, 144, 220)
NEUTRAL = 12


def raster(colours: list[tuple[int, RGB]]) -> bytes:
    row = b"".join(bytes(colour) * count for count, colour in colours)
    assert len(row) == picture.COLUMNS * 3
    return row * picture.ROWS


DIM = raster([(3, (75, 38, 0)), (29, (22, 22, 22))])
VIOLET = raster([(10, PURPLE), (22, (34, 34, 34))])
RED_ROOM = raster([(10, (30, 30, 30)), (22, RED)])
STREET = raster([(16, AZURE), (16, (100, 100, 100))])
SNOW = raster([(32, (244, 244, 244))])
GREY = raster([(32, (89, 89, 89))])


def choose(
    grid: bytes,
    time: int = 0,
    previous: LiveMemory | None = None,
    minimum: int = 15,
    factor: float = 1.0,
) -> live_picture.Look:
    return live_picture.choose(
        live_picture.measure(grid, AREAS),
        time,
        NOW + timedelta(seconds=time),
        previous,
        minimum,
        factor,
    )


@pytest.mark.parametrize(
    ("grid", "target", "family"),
    [
        (DIM, 36, 1),
        (VIOLET, 55, 10),
        (RED_ROOM, 44, 0),
        (STREET, 87, 7),
        (SNOW, 100, NEUTRAL),
        (GREY, 65, NEUTRAL),
    ],
)
def test_synthetic_comparison(grid: bytes, target: int, family: int) -> None:
    result = choose(grid)
    assert result.memory.brightness == pytest.approx(target, abs=2)
    assert result.memory.chosen.get(0) == family
    for selected in result.colours.values():
        if family == NEUTRAL:
            assert selected is None
        elif selected is not None:
            assert colorsys.rgb_to_hsv(*selected)[1] >= 0.8
    if grid == RED_ROOM:
        assert set(result.memory.chosen.values()) == {0}
        assert all(result.colours.values())


def test_dim_cuts_keep_the_purple_mood() -> None:
    first = choose(VIOLET)
    memory = first.memory
    for time in range(1, 14):
        look = choose(DIM if time % 2 else VIOLET, time, memory)
        assert look.colours == first.colours
        memory = look.memory
    tentative = choose(GREY, 14, memory)
    assert tentative.colours == first.colours
    white = choose(GREY, 15, tentative.memory)
    assert white.memory.cut
    assert white.colours == dict.fromkeys(range(6))


@pytest.mark.parametrize("colour", [(140, 160, 200), (0, 100, 255)])
def test_saturation_floor_preserves_hue(colour: RGB) -> None:
    selected = choose(raster([(32, colour)])).colours[0]
    assert selected is not None
    before_hue, before_saturation, _ = colorsys.rgb_to_hsv(*colour)
    hue, saturation, _ = colorsys.rgb_to_hsv(*selected)
    assert hue == pytest.approx(before_hue, abs=1 / 255)
    assert saturation == pytest.approx(max(0.8, before_saturation), abs=1 / 255)


@pytest.mark.parametrize("interval", [1, 2])
def test_back_and_forth_cut_with_two_confirming_images(interval: int) -> None:
    first = choose(VIOLET)
    tentative = choose(RED_ROOM, interval, first.memory)
    assert tentative.colours == first.colours
    repeated = choose(RED_ROOM, interval, tentative.memory)
    assert not repeated.memory.cut
    cut = choose(RED_ROOM, 2 * interval, repeated.memory)
    assert cut.memory.cut
    assert cut.memory.chosen[0] == 0
    back = choose(VIOLET, 3 * interval, cut.memory)
    assert not back.memory.cut
    again = choose(VIOLET, 4 * interval, back.memory)
    assert again.memory.cut
    assert again.colours == first.colours


def test_minimum_factor_smoothing_and_deadband() -> None:
    start = choose(DIM, minimum=42, factor=0.25)
    assert start.memory.brightness == 42
    gradual = choose(STREET, 1, start.memory)
    assert 42 < gradual.memory.brightness < 87
    within_deadband = choose(raster([(32, (93, 93, 93))]), 1, choose(GREY).memory)
    assert within_deadband.memory.brightness == choose(GREY).memory.brightness


# Synthetic 32 × 18 scenes from #79, with reproducible noise and exposure.
type Scene = Callable[[int, int, Random], tuple[float, float, float]]


def hsv(hue: float, saturation: float, value: float) -> tuple[float, float, float]:
    red, green, blue = colorsys.hsv_to_rgb(hue / 360, saturation, value)
    return 255 * red, 255 * green, 255 * blue


def image(scene: Scene, seed: int) -> bytes:
    random = Random(seed)
    return bytes(
        max(0, min(255, int(channel + random.gauss(0, 4))))
        for y in range(picture.ROWS)
        for x in range(picture.COLUMNS)
        for channel in scene(x, y, random)
    )


def neon(share: float) -> Scene:
    def scene(x: int, y: int, random: Random) -> tuple[float, float, float]:
        if random.random() < share:
            return hsv(random.choice([335, 350, 10, 25]), 0.75, 0.85)
        if y == 0 and 10 < x < 22:
            return (235, 235, 235)
        return hsv(230, 0.12, random.uniform(0.08, 0.22))

    return scene


def washed(scene: Scene) -> Scene:
    def lighter(x: int, y: int, random: Random) -> tuple[float, float, float]:
        red, green, blue = scene(x, y, random)
        lift = 0.55 * max(red, green, blue)
        return red * 0.45 + lift, green * 0.45 + lift, blue * 0.45 + lift

    return lighter


def club(x: int, y: int, random: Random) -> tuple[float, float, float]:
    if (x // 5 + y // 5) % 4 == 0:
        return hsv(285, 0.85, 0.5)
    return hsv(280, 0.15, random.uniform(0.06, 0.2))


def dark_club(x: int, y: int, random: Random) -> tuple[float, float, float]:
    if random.random() < 0.035:
        return hsv(285, 0.8, 0.35)
    return hsv(0, 0.05, random.uniform(0.1, 0.17))


def grey_sky(x: int, y: int, random: Random) -> tuple[float, float, float]:
    if (x - 20) ** 2 + (y - 5) ** 2 < 12:
        return hsv(48, 0.6, 0.85)
    return 125, 126, 128


def blue_sky(x: int, y: int, random: Random) -> tuple[float, float, float]:
    if y == 0 and 8 < x < 24:
        return (240, 240, 240) if x % 5 else hsv(325, 0.8, 0.9)
    return hsv(212, 0.55, 0.8) if y < 13 else hsv(40, 0.15, 0.45)


def snow(x: int, y: int, random: Random) -> tuple[float, float, float]:
    return 225, 232, 240


def looks(scenes: Iterable[Scene]) -> Iterable[live_picture.Look]:
    previous = None
    for index, scene in enumerate(scenes):
        look = choose(image(scene, seed=index + 1), time=2 * index, previous=previous)
        yield look
        previous = look.memory


@pytest.mark.parametrize(
    ("scene", "families", "min_fields"),
    [
        pytest.param(neon(0.06), {0, 1, 11}, 5, id="neon"),
        pytest.param(washed(neon(0.12)), {0, 1, 11}, 4, id="hdr-neon"),
        pytest.param(club, {9, 10}, 5, id="club"),
        pytest.param(dark_club, {9, 10}, 4, id="dark-club"),
        pytest.param(grey_sky, {NEUTRAL}, 5, id="grey-sky-with-sun"),
        pytest.param(blue_sky, {7}, 5, id="blue-sky-with-hud"),
        pytest.param(snow, {NEUTRAL}, 5, id="snow"),
        pytest.param(
            lambda x, y, random: hsv(12 + y * 2, 0.8 - 0.02 * y, 0.9 - 0.03 * y),
            {1, 2},
            5,
            id="sunset",
        ),
        pytest.param(
            lambda x, y, random: hsv(30, 0.25, random.uniform(0.08, 0.2)),
            {NEUTRAL},
            5,
            id="dark-film",
        ),
    ],
)
def test_four_frame_scenes(scene: Scene, families: set[int], min_fields: int) -> None:
    for look in looks([scene] * 4):
        assert look.memory.chosen[0] in families
        assert (
            sum(look.memory.chosen.get(field) in families for field in picture.FIELDS)
            >= min_fields
        )
        for field, family in look.memory.chosen.items():
            assert (look.colours[field] is None) == (family == NEUTRAL)


@pytest.mark.parametrize(
    "scenes",
    [
        pytest.param(
            [club, club, lambda x, y, random: (225, 225, 230)] * 4, id="white-flash"
        ),
        pytest.param([club, club, dark_club, dark_club] * 3, id="club-exposure"),
        pytest.param([neon(0.12), neon(0.03)] * 5, id="neon-coverage"),
    ],
)
def test_changing_frames_keep_colour(scenes: list[Scene]) -> None:
    for look in looks(scenes):
        assert all(look.colours.values())


def test_club_changes_to_white_on_the_second_snow_frame() -> None:
    *_, last_club, first_snow, second_snow = looks([club] * 4 + [snow, snow])
    assert first_snow.colours == last_club.colours
    assert not first_snow.memory.cut
    assert second_snow.memory.cut
    assert second_snow.memory.chosen == dict.fromkeys(AREAS, NEUTRAL)
    assert second_snow.colours == dict.fromkeys(AREAS)


@pytest.mark.parametrize(
    ("count", "red", "grey", "expected"),
    [
        (2, 255, 0, False),
        (3, 92, 0, False),
        (3, 255, 0, True),
        (3, 255, 73, False),
        (3, 255, 72, True),
    ],
)
def test_colour_needs_three_cells_share_of_non_black_and_strength(
    count: int, red: int, grey: int, expected: bool
) -> None:
    cells = picture.COLUMNS * picture.ROWS
    grid = bytes((red, 0, 0)) * count + bytes((32, 32, 32)) * grey
    grid += bytes((0, 0, 0)) * (cells - count - grey)
    assert ("m0_0" in live_picture.measure(grid, {0: AREAS[0]})) == expected


def test_beta12_live_state_loads_and_keeps_colour_on_one_white_frame() -> None:
    # beta.12 stored only hue families 0–11 and a neutral flag in level.
    state = load_state(
        {
            "revision": 1,
            "sources": {
                "screen": {
                    "fields": {"0": [255, 51, 51]},
                    "live": {
                        "votes": {"m0_0": [1.0, 0, 204]},
                        "chosen": {"0": 0},
                        "frame": {"m0_0": [0, 204, 255], "level": [200, 0, 0]},
                        "sequence": 0,
                        "captured": NOW.isoformat(),
                        "pending": None,
                        "smoothed": 80.0,
                        "brightness": 80,
                        "cut": False,
                    },
                },
            },
        }
    )
    previous = state.sources["screen"].live
    assert previous is not None
    look = choose(SNOW, time=2, previous=previous)
    assert look.colours[0] == (255, 51, 51)
    assert look.memory.pending == NEUTRAL
