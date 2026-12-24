"""Manual exceptions against old values, matching and colour (LH §15.2 R41, R43)."""

from datetime import UTC, datetime, timedelta

import pytest

from kaleido_luma.design.colour import kelvin_to_xy
from kaleido_luma.execution import reached
from kaleido_luma.observations import Lamp
from kaleido_luma.rules import manual
from kaleido_luma.rules.manual import Protection
from kaleido_luma.state import Goal, ManualException

SWITCHED = datetime(2030, 3, 1, 15, 0, tzinfo=UTC)
BUTTON = SWITCHED + timedelta(hours=1)


def lamp(**changes: object) -> Lamp:
    values: dict[str, object] = {
        "on": False,
        "reachable": True,
        "modes": frozenset({"color_temp"}),
    } | changes
    return Lamp("lamp_01", "light", **values)  # type: ignore[arg-type]


def test_a_reset_button_ends_the_exception_and_the_old_value_stays_old() -> None:
    # The button of L2.1 is one more reset time; the lamp still reports "manual".
    stored = {"lamp_01": ManualException(SWITCHED)}
    old = lamp(origin="manual", origin_at=SWITCHED)
    after = manual.update(stored, None, (BUTTON,), (old,), {})
    assert after.exceptions == {} and after.blocked == {}
    assert after.reset_at == BUTTON
    newer = lamp(origin="manual", origin_at=BUTTON + timedelta(seconds=1))
    again = manual.update({}, after.reset_at, (), (newer,), {})
    assert again.blocked == {"lamp_01": Protection.MANUAL}


@pytest.mark.parametrize(
    ("origin", "observation", "blocked"),
    [
        (None, "observation_1", {"lamp_01": Protection.ORIGIN}),
        (None, None, {}),  # nothing observed yet, e.g. after a Prisma restart
        ("automatic", "observation_1", {}),
    ],
)
def test_only_an_observed_change_can_have_an_unclear_origin(
    origin: str | None, observation: str | None, blocked: dict[str, Protection]
) -> None:
    observed = lamp(origin=origin, observation_id=observation)
    assert manual.update({}, None, (), (observed,), {}).blocked == blocked


@pytest.mark.parametrize(
    ("observed", "blocked"),
    [
        (SWITCHED, {}),  # before the bound: free like a manual exception
        (BUTTON + timedelta(seconds=1), {"lamp_01": Protection.ORIGIN}),
        (None, {"lamp_01": Protection.ORIGIN}),  # no time, no proof
    ],
)
def test_unclear_origin_ends_at_the_same_bounds_as_a_manual_exception(
    observed: datetime | None, blocked: dict[str, Protection]
) -> None:
    unclear = lamp(observation_id="observation_1", origin_at=observed)
    result = manual.update({}, None, (BUTTON,), (unclear,), {})
    assert result.blocked == blocked and result.exceptions == {}


@pytest.mark.parametrize(
    ("brightness", "kelvin", "expected"),
    [(219.0, 4000, True), (208.0, 4080, True), (190.0, 4000, False),
     (219.0, 3800, False), (None, None, True)],
)  # fmt: skip
def test_reached_tolerates_device_rounding(
    brightness: float | None, kelvin: int | None, expected: bool
) -> None:
    actual = lamp(on=True, brightness=brightness, kelvin=kelvin)
    assert reached(actual, Goal(True, 86, 4000), 5) is expected


@pytest.mark.parametrize(
    ("kelvin", "x", "y"),
    [(2700, 0.4599, 0.4106), (4000, 0.3805, 0.3767), (6500, 0.3135, 0.3237)],
)
def test_colour_lamps_approximate_white_on_the_planckian_locus(
    kelvin: int, x: float, y: float
) -> None:
    assert kelvin_to_xy(kelvin) == pytest.approx((x, y), abs=0.001)
