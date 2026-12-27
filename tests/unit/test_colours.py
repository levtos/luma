"""Catalogue, profiles and locks (LH §4.1, §4.2, §15 R19)."""

import pytest

from kaleido_luma.design.catalogue import (
    START,
    Catalogue,
    colours,
    following,
    nuances,
)
from kaleido_luma.design.colour import delta_e, rgb_to_lab, rgb_to_xy
from kaleido_luma.design.profiles import Profile, allowed, corrected

WHITE, BLACK, GREY = (255, 255, 255), (0, 0, 0), (128, 128, 128)


def test_the_start_set_has_ten_colours_with_three_nuances_each() -> None:
    assert len(START) == 10
    found = colours(Catalogue())
    assert len(found) == 40
    assert len(set(found.values())) == 40


def test_two_more_nuances_by_hand_make_sixty_at_most() -> None:
    manual = {f"{name}.{number}": (9, 9, 9) for name in START for number in (4, 5)}
    assert len(colours(Catalogue(manual=manual))) == 60


def test_automatic_nuances_follow_their_base_and_manual_ones_stay() -> None:
    before = Catalogue(manual={"red.2": (200, 40, 40)})
    after = Catalogue(base={"red": (220, 0, 60)}, manual=before.manual)
    old, new = colours(before), colours(after)
    assert new["red"] == (220, 0, 60)
    assert new["red.1"] != old["red.1"] and new["red.3"] != old["red.3"]
    assert new["red.2"] == (200, 40, 40)
    assert following(after, "red") == ("red.1", "red.3")


def test_subtle_nuances_are_closer_and_a_disabled_one_is_left_out() -> None:
    red = (255, 0, 0)
    for balanced, subtle in zip(nuances(red), nuances(red, "subtle"), strict=True):
        assert delta_e(red, subtle) < delta_e(red, balanced)
    assert "blue.1" not in colours(Catalogue(disabled=frozenset({"blue.1"})))


def test_an_added_base_colour_gets_nuances_too() -> None:
    found = colours(Catalogue(base={"rose": (255, 120, 150)}))
    assert {"rose", "rose.1", "rose.2", "rose.3"} <= found.keys()


# The source divided by zero at the white point D65 (LH §10).
@pytest.mark.parametrize("colour", [WHITE, BLACK, GREY])
def test_the_white_point_is_no_special_case(colour: tuple[int, int, int]) -> None:
    x, y = rgb_to_xy(colour)
    assert (x, y) == pytest.approx((0.3127, 0.329), abs=0.001)
    assert delta_e(colour, colour) == 0
    assert delta_e(colour, (255, 0, 0)) > 20
    assert rgb_to_lab(colour)[1:] == pytest.approx((0, 0), abs=0.05)


def test_colour_difference_matches_the_published_reference_pair() -> None:
    # Sharma, Wu, Dalal: sRGB red against blue.
    assert delta_e((255, 0, 0), (0, 0, 255)) == pytest.approx(52.88, abs=0.05)
    assert delta_e((255, 0, 0), (250, 0, 0)) < 2


def test_the_most_precise_correction_wins() -> None:
    found = colours(Catalogue())
    profiles = (Profile("strip", frozenset({"lamp_01", "lamp_02"}), {"red": GREY}),)
    single = {"lamp_02": {"red": WHITE}}
    assert corrected("red", "lamp_03", found, profiles, single) == found["red"]
    assert corrected("red", "lamp_01", found, profiles, single) == GREY
    assert corrected("red", "lamp_02", found, profiles, single) == WHITE


def test_a_locked_colour_is_replaced_by_the_next_allowed_one() -> None:
    found = colours(Catalogue())
    locked = frozenset(name for name in found if name.startswith("green"))
    profiles = (Profile("bulb", frozenset({"lamp_01"}), locked=locked),)
    wanted = (0, 195, 65)  # almost the catalogue green
    assert allowed(wanted, "lamp_02", found, profiles) == wanted
    replaced = allowed(wanted, "lamp_01", found, profiles)
    assert replaced is not None and replaced != wanted
    assert all(delta_e(replaced, found[name]) >= 10 for name in locked)


def test_a_lock_ignores_brightness() -> None:
    # Picture colours come at full brightness, catalogue colours need not.
    found = colours(Catalogue())
    locked = frozenset(name for name in found if name.startswith("green"))
    profiles = (Profile("bulb", frozenset({"lamp_01"}), locked=locked),)
    assert allowed((0, 255, 0), "lamp_01", found, profiles) != (0, 255, 0)
    assert allowed((0, 90, 0), "lamp_01", found, profiles) != (0, 90, 0)


def test_the_replacement_carries_the_correction_of_the_lamp() -> None:
    found = {"red": (255, 0, 0), "blue": (0, 0, 255)}
    profiles = (
        Profile("bulb", frozenset({"lamp_01"}), {"blue": GREY}, frozenset({"red"})),
    )
    assert allowed((250, 5, 0), "lamp_01", found, profiles) == GREY


def test_with_every_colour_locked_the_phase_white_is_left() -> None:
    found = {"red": (255, 0, 0)}
    profiles = (Profile("bulb", frozenset({"lamp_01"}), locked=frozenset({"red"})),)
    assert allowed((255, 0, 0), "lamp_01", found, profiles) is None
