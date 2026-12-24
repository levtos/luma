"""Measurement plan and export in Prisma's calibration format (LH §5.2, R10)."""

import pytest

from kaleido_luma.design.calibration import (
    LEVELS,
    Reading,
    Step,
    Unit,
    curves,
    export,
    plan,
)


def test_the_plan_starts_dark_and_measures_one_unit_after_the_other() -> None:
    steps = plan((Unit(("lamp_a",)), Unit(("lamp_b",), switch_only=True)))
    assert steps[0] == Step()
    assert steps[1:] == (
        *(Step(("lamp_a",), level) for level in LEVELS),
        Step(("lamp_b",), 255),
    )


def test_a_curve_holds_what_the_lamps_add_to_the_dark_reference() -> None:
    readings = (
        Reading(("lamp_b", "lamp_c"), 255, 130.0),
        Reading(("lamp_a",), 255, 82.04),
        Reading(("lamp_a",), 1, 1.5),
    )
    assert curves(2.0, readings) == [
        {
            "lamps": ["lamp_a"],
            "points": [{"level": 1, "lux": 0.0}, {"level": 255, "lux": 80.0}],
        },
        {"lamps": ["lamp_b", "lamp_c"], "points": [{"level": 255, "lux": 128.0}]},
    ]


@pytest.mark.parametrize(
    "readings",
    [
        (Reading(("lamp_a",), 255, 10), Reading(("lamp_a", "lamp_b"), 128, 10)),
        (Reading(("lamp_a",), 255, 10), Reading(("lamp_a",), 255, 11)),
        (Reading(("lamp_a", "lamp_a"), 255, 10),),
        (Reading((), 255, 10),),
        (Reading(("lamp_a",), 0, 10),),
        (Reading(("lamp_a",), 255, float("nan")),),
        (Reading(("lamp_a",), 255, -1.0),),
    ],
)
def test_readings_prisma_would_reject_are_rejected(
    readings: tuple[Reading, ...],
) -> None:
    with pytest.raises(ValueError):
        curves(0.0, readings)


def test_the_export_names_prismas_measurement_sources() -> None:
    readings = (Reading(("lamp_a",), 255, 20),)
    assert set(export("living", {"primary": (0.0, readings)})) == {"room", "primary"}
    assert set(export("hall", {"primary": (0.0, readings)})) == {"room", "hall"}
    for room, source in (("bath", "primary"), ("hall", "secondary")):
        with pytest.raises(ValueError):
            export(room, {source: (0.0, readings)})
