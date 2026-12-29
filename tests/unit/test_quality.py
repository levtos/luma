"""The quality matrix is complete, consistent and follows the decisions (L0.3)."""

from collections import Counter
from dataclasses import fields
from pathlib import Path

import pytest
from kaleido_sdk import FieldValue, InputRef, Reason

from kaleido_luma.facts import Fact, Usability, read_fact
from kaleido_luma.quality import (
    ASSUMPTIONS,
    BEHAVIOUR_TEXT,
    INPUTS,
    MATRIX,
    RESTART_TEXT,
    RULES,
    Behaviour,
    describe,
    render_markdown,
    resolve,
    row_for,
)
from kaleido_luma.settings import Settings

ROOT = Path(__file__).parents[2]
REF = InputRef(contract="fixture.quality", field="value")
ALL_USABILITY = tuple(Usability)

# Rules of lastenheft §5, section by section. Every one needs its own matrix rule.
SECTION_5 = {
    "5.0": {"day_phase_wish"},
    "5.1": {
        "sleep_off", "night_path", "waking", "room_override", "work_light",
        "bias_light", "away_off",  # LH D2, R13, S32
        "private_time", "homeoffice", "presence_sim",
        "media_choice", "day_phase_wish", "group_release",
    },
    "5.2": {"dark_gate"},
    "5.3": {"media_choice", "theater_switch", "pause_light"},
    "5.4": {"manual_exception", "reset_bounds", "room_override", "night_path", "work_light"},
    "5.5": {"sleep_off", "waking"},
    "5.6": {"presence_gate", "departure_lock", "presence_sim", "presence_record", "away_off"},
    "5.7": {"hallway", "bathroom"},
}  # fmt: skip


def fact(usability: Usability, value: object = None) -> Fact:
    return Fact(REF, usability, value)


def test_every_rule_and_every_input_it_reads_has_exactly_one_row() -> None:
    wanted = Counter((rule.id, name) for rule in RULES for name in rule.reads)
    assert all(count == 1 for count in wanted.values()), "a rule reads an input twice"
    present = Counter((row.rule, row.input) for row in MATRIX)
    assert present == wanted


def test_rules_and_inputs_are_unique_and_declared() -> None:
    ids = [rule.id for rule in RULES]
    assert len(ids) == len(set(ids))
    for rule in RULES:
        assert rule.reads, rule.id
        assert set(rule.reads) <= INPUTS.keys(), rule.id
        Reason(rule_id=rule.id, message="x")  # valid rule ID for SDK and journal
    read = {name for rule in RULES for name in rule.reads}
    assert read == INPUTS.keys(), "an input nobody reads, or one that is undeclared"


def test_rows_state_all_five_usabilities_a_restart_and_a_source() -> None:
    for row in MATRIX:
        for usability in ALL_USABILITY:
            assert isinstance(row.behaviour(usability), Behaviour)
        assert row.restart in RESTART_TEXT
        assert row.source.strip()
        assert Usability.VALID not in row.proposed, "a valid value needs no proposal"
        assert row.behaviour(Usability.VALID) is Behaviour.USE


def test_every_behaviour_has_a_text_and_every_assumption_a_function() -> None:
    assert set(BEHAVIOUR_TEXT) == set(Behaviour)
    for row in MATRIX:
        if Behaviour.ASSUME_CONFIGURED in {row.behaviour(u) for u in ALL_USABILITY}:
            assert row.input in ASSUMPTIONS


@pytest.mark.parametrize("section", sorted(SECTION_5))
def test_all_rules_of_lastenheft_section_5_are_covered(section: str) -> None:
    assert SECTION_5[section] <= {rule.id for rule in RULES}


def test_no_calendar_day_type_is_an_input() -> None:
    # Benni, 19.12.2026: the calendar day type "away" is no substitute for presence.
    for name, info in INPUTS.items():
        words = f"{name} {info.label}".lower()
        assert "calendar" not in words and "kalender" not in words
        assert "tagesart" not in words


def test_an_unclear_value_never_reaches_a_rule() -> None:
    settings = Settings()
    for row in MATRIX:
        for usability in ALL_USABILITY:
            result = resolve(row.rule, row.input, fact(usability, "secret"), settings)
            if result.behaviour is Behaviour.USE:
                assert result.value == "secret"
            elif result.behaviour is Behaviour.ASSUME_CONFIGURED:
                assert result.assumed and result.value in {"home", "away"}
            else:
                assert result.value is None and not result.assumed


def test_unknown_pairs_are_refused() -> None:
    with pytest.raises(KeyError):
        row_for("dark_gate", "presence")
    with pytest.raises(KeyError):
        resolve("no_rule", "presence", fact(Usability.VALID), Settings())


# --- Benni's rules for the matrix (luma#3 and luma#1, 19.12.2026) ---------------


@pytest.mark.parametrize("usability", [Usability.UNKNOWN, Usability.STALE])
@pytest.mark.parametrize(
    ("configured", "expected"), [("present", "home"), ("away", "away")]
)
def test_unknown_presence_counts_as_configured_default_present(
    usability: Usability, configured: str, expected: str
) -> None:
    settings = Settings(unknown_presence=configured)  # type: ignore[arg-type]
    result = resolve("presence_gate", "presence", fact(usability), settings)
    assert (result.behaviour, result.value, result.assumed) == (
        Behaviour.ASSUME_CONFIGURED,
        expected,
        True,
    )
    assert Settings().unknown_presence == "present"


def test_a_valid_presence_is_never_overruled_by_the_assumption() -> None:
    result = resolve(
        "presence_gate", "presence", fact(Usability.VALID, "away"), Settings()
    )
    assert (result.value, result.assumed) == ("away", False)


def test_the_departure_lock_survives_an_unknown_presence() -> None:
    for usability in (Usability.UNKNOWN, Usability.STALE, Usability.HELD):
        result = resolve("departure_lock", "presence", fact(usability), Settings())
        assert result.behaviour is Behaviour.KEEP, usability
        assert not result.assumed
    # Only a confirmed value, or a newer arrival, can lift the lock.
    assert row_for("departure_lock", "presence").valid is Behaviour.USE
    assert row_for("departure_lock", "presence_arrival").valid is Behaviour.USE


def test_destructive_resets_need_a_confirmed_value() -> None:
    for rule, name in [
        ("reset_bounds", "presence"),
        ("reset_bounds", "sleep_transition"),
        ("sleep_off", "sleep_state"),
        ("waking", "sleep_state"),
    ]:
        row = row_for(rule, name)
        assert {row.held, row.stale, row.unknown} == {Behaviour.KEEP}, (rule, name)


def test_a_lamp_with_unclear_origin_or_state_is_protected() -> None:
    for rule, name in [
        ("manual_exception", "lamp_origin"),
        ("sleep_off", "lamp_origin"),
        ("manual_exception", "lamp_state"),
        ("execution", "lamp_state"),
        ("execution", "lamp_reachable"),
    ]:
        row = row_for(rule, name)
        assert row.stale is row.unknown is Behaviour.PROTECT, (rule, name)


def test_media_does_not_fall_back_to_other_sources() -> None:
    # R14: an unknown lead device keeps the last decision; other sources never count.
    assert row_for("media_choice", "media_lead").unknown is Behaviour.KEEP
    assert row_for("pause_light", "media_playback").unknown is Behaviour.INACTIVE
    assert row_for("theater_switch", "title_key").unknown is Behaviour.INACTIVE


def test_screen_and_source_chain_end_in_a_fallback() -> None:
    assert row_for("screen_harmony", "screen_colours").stale is Behaviour.FALLBACK
    assert row_for("light_source", "cover").unknown is Behaviour.FALLBACK


def test_events_are_never_played_back() -> None:
    for row in MATRIX:
        if row.input in {"button_events", "motion_events"}:
            assert row.held is row.stale is row.unknown is Behaviour.NO_REPLAY


def test_restart_rows_for_deadlines_and_discarded_pictures() -> None:
    assert row_for("dark_gate", "room_dark").restart.value == "deadline"
    assert row_for("screen_harmony", "screen_colours").restart.value == "discard"
    assert row_for("presence_record", "lamp_state").restart.value == "discard"


# --- facts and the generated document -------------------------------------------


def test_facts_feed_the_matrix_without_an_own_freshness_calculation() -> None:
    inputs = {REF.contract: {REF.field: FieldValue(value="dusk", status="stale")}}
    result = resolve("day_phase_wish", "day_phase", read_fact(inputs, REF), Settings())
    assert result.usability is Usability.STALE
    assert result.behaviour is Behaviour.LAST_VALID_THEN_NEUTRAL


def test_describe_names_the_input_and_what_luma_does() -> None:
    sentence = describe("day_phase_wish", "day_phase", Usability.UNKNOWN)
    assert sentence.startswith("Tagesphase ist unbekannt:")
    assert BEHAVIOUR_TEXT[Behaviour.LAST_VALID_THEN_NEUTRAL] in sentence
    assert describe("dark_gate", "room_dark", Usability.VALID).startswith(
        "Raum dunkel ist gültig"
    )


def test_the_matrix_document_is_up_to_date() -> None:
    document = (ROOT / "docs" / "qualitaetsmatrix.md").read_text(encoding="utf-8")
    assert document.replace("\r\n", "\n") == render_markdown(), (
        "Run: uv run python scripts/render_quality_matrix.py"
    )


def test_the_document_marks_proposals_and_lists_every_rule() -> None:
    document = render_markdown()
    assert "†" in document
    for rule in RULES:
        assert f"## `{rule.id}`" in document
    assert {f.name for f in fields(Fact)} == {"ref", "usability", "value", "since"}
