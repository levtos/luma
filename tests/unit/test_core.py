from datetime import UTC, datetime

import pytest
from kaleido_sdk import Document, FieldValue, InputRef

from kaleido_luma import evaluate
from kaleido_luma.facts import Usability, read_fact
from kaleido_luma.settings import Settings, read_settings
from kaleido_luma.state import STATE_REVISION, State, load_state

NOW = datetime(2030, 1, 1, 12, 0, tzinfo=UTC)
REF = InputRef(contract="fixture.demo", field="value")


COMPLETE: Document = {"setup_complete": True}


def test_empty_evaluation_wishes_nothing_and_sets_no_deadline() -> None:
    result = evaluate({}, COMPLETE, {}, NOW, ())
    assert result.desired == {} and result.once == ()
    assert result.due_at is None
    assert [reason.rule_id for reason in result.reasons] == ["idle"]
    assert result.state == {"revision": STATE_REVISION}


def test_without_completed_setup_luma_is_active_but_wishes_nothing() -> None:
    configurations: tuple[Document, ...] = ({}, {"setup_complete": False})
    for configuration in configurations:
        result = evaluate({}, configuration, {}, NOW, ())
        assert result.desired == {} and result.once == ()
        assert result.due_at is None
        assert [reason.rule_id for reason in result.reasons] == ["setup_open"]
        assert result.state == {"revision": STATE_REVISION}


def test_evaluation_with_its_own_state_is_stable() -> None:
    first = evaluate({}, COMPLETE, {}, NOW, ())
    assert evaluate({}, COMPLETE, first.state, NOW, ()) == first


def test_settings_defaults_and_validation() -> None:
    assert read_settings({}) == Settings()
    assert Settings() == Settings(False, "present", 4000, 50)
    assert read_settings({"setup_complete": True, "unknown_presence": "away"}) == (
        Settings(True, "away")
    )
    bad_settings: tuple[Document, ...] = (
        {"setup_complete": 1},
        {"setup_complete": "yes"},
        {"unknown_presence": "unknown"},
        {"unknown_presence": None},
    )
    for bad in bad_settings:
        with pytest.raises(ValueError):
            read_settings(bad)


def test_state_loading() -> None:
    assert load_state({}) == State()
    assert load_state({"revision": 1}) == State()
    bad_states: tuple[Document, ...] = (
        {"revision": 0},
        {"revision": "1"},
        {"revision": True},
        {"x": 1},
    )
    for bad in bad_states:
        with pytest.raises(ValueError):
            load_state(bad)
    with pytest.raises(ValueError, match="newer"):
        load_state({"revision": STATE_REVISION + 1})


def test_a_newer_state_fails_the_evaluation_instead_of_being_overwritten() -> None:
    with pytest.raises(ValueError):
        evaluate({}, {}, {"revision": STATE_REVISION + 1}, NOW, ())


@pytest.mark.parametrize(
    ("status", "usability"),
    [
        ("valid", Usability.VALID),
        ("held", Usability.HELD),
        ("stale", Usability.STALE),
        ("unknown", Usability.UNKNOWN),
        ("unresolved", Usability.UNKNOWN),
        ("not_applicable", Usability.NOT_APPLICABLE),
        ("something_new", Usability.UNKNOWN),
    ],
)
def test_facts_map_the_envelope_status(status: str, usability: Usability) -> None:
    inputs = {REF.contract: {REF.field: FieldValue(value=1, status=status)}}
    assert read_fact(inputs, REF).usability is usability


def test_a_missing_field_is_unknown_and_unclear_values_are_not_passed_on() -> None:
    assert read_fact({}, REF).usability is Usability.UNKNOWN
    inputs = {REF.contract: {REF.field: FieldValue(value=7, status="unresolved")}}
    assert read_fact(inputs, REF).value is None
    inputs = {REF.contract: {REF.field: FieldValue(value=7, status="valid")}}
    assert read_fact(inputs, REF).value == 7
