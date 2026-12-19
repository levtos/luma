"""Replay cases for the quality matrix: Benni's rules for unclear facts (L0.3).

The SDK replay (``test_replay.py``) rejects inputs a manifest does not declare, and
L0.2 declares none. Until L1 declares them, these cases drive the matrix and the
wish basis directly, with the same fact statuses Kaleido delivers.
"""

import json
from pathlib import Path
from typing import Any

import pytest
from kaleido_sdk import FieldValue, InputRef

from kaleido_luma.design.wish import choose_basis, neutral_wish
from kaleido_luma.facts import read_fact
from kaleido_luma.quality import resolve
from kaleido_luma.settings import read_settings

CASES = sorted((Path(__file__).parent / "quality").glob("*.json"))


def test_there_are_quality_cases_for_every_decision() -> None:
    names = {path.stem.split("_", 1)[1] for path in CASES}
    assert {
        "presence_unknown_counts_as_present",
        "presence_unknown_switched_to_away",
        "calendar_day_type_is_no_presence",
        "departure_lock_survives_unknown_presence",
        "day_phase_unknown_neutral_wish",
    } <= names


@pytest.mark.parametrize("path", CASES, ids=lambda path: path.stem)
def test_quality_case(path: Path) -> None:
    case: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    settings = read_settings(case["configuration"])
    config = case["configuration"].get("neutral_wish")
    assert path.stem.startswith("q") and case["description"]
    for step in case["steps"]:
        ref = InputRef(contract="fixture.quality", field=step["input"])
        inputs = {
            ref.contract: {
                ref.field: FieldValue(value=step.get("value"), status=step["status"])
            }
        }
        expect = step["expect"]
        if expect.get("refused"):
            with pytest.raises(KeyError):
                resolve(step["rule"], step["input"], read_fact(inputs, ref), settings)
            continue
        result = resolve(
            step["rule"],
            step["input"],
            read_fact(inputs, ref),
            settings,
            last_valid=step.get("last_valid"),
        )
        assert result.behaviour.value == expect["behaviour"], step
        assert result.value == expect["value"], step
        assert result.assumed == expect.get("assumed", False), step
        if "basis" in expect:
            assert choose_basis(result).value == expect["basis"], step
        if "wish" in expect:
            wish = neutral_wish(settings)
            assert {
                "kelvin": wish.kelvin,
                "brightness_percent": wish.brightness_percent,
            } == expect["wish"]
            if config:
                assert expect["wish"] == config
