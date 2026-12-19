"""Replay of every scenario file, one file per case (design §8.2)."""

from pathlib import Path

import pytest
from kaleido_sdk import Manifest
from kaleido_sdk.replay import Scenario, replay

from kaleido_luma import evaluate

CASES = sorted(Path(__file__).parent.glob("*.json"))


def test_there_is_at_least_one_replay_case() -> None:
    assert CASES


@pytest.mark.parametrize("path", CASES, ids=lambda path: path.stem)
def test_replay_case(path: Path, manifest: Manifest) -> None:
    case = Scenario.model_validate_json(path.read_bytes())
    results = replay(evaluate, case.frames, case.starting_state, manifest=manifest)
    assert len(results) == len(case.frames)
    # Every frame must pin state, deadline and rule IDs, not only the output.
    assert all(frame.checkpoint and frame.checkpoint.rule_ids for frame in case.frames)


def test_replay_detects_a_wrong_expectation(manifest: Manifest) -> None:
    case = Scenario.model_validate_json((CASES[0]).read_bytes())
    checkpoint = case.frames[0].checkpoint
    assert checkpoint is not None
    wrong = case.frames[0].model_copy(
        update={
            "checkpoint": checkpoint.model_copy(
                update={"rule_ids": ("something_else",)}
            )
        }
    )
    with pytest.raises(AssertionError, match="rule IDs mismatch"):
        replay(evaluate, [wrong], case.starting_state, manifest=manifest)
