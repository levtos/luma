"""LH §8, §9 and R22. Only synthetic identifiers and pictures."""

from datetime import timedelta
from typing import Any

from kaleido_sdk import ColorGrid, ColorSample, Context, Event, snapshot
from test_colouring import BLUE, NOW, RED, Room, configuration, fact

from kaleido_luma import evaluate, measure_colors, select_data
from kaleido_luma.design import live_picture
from kaleido_luma.design.framing import layout
from kaleido_luma.design.picture import FIELDS


def test_save_shift_reset_and_source_isolation() -> None:
    fields = {
        "media.lead_device": {"value": fact("tv"), "title_key": fact("opaque_001")}
    }
    config: Any = {
        "screens": {"screen": {"width_cm": 100, "height_cm": 50, "cm": [1, 2, 3, 4]}}
    }
    area: Any = [list(v) for v in FIELDS.values()]
    area[-1] = [0.7, 0, 1, 1]
    command = Event(
        source="view",
        stream="framing",
        epoch="test",
        sequence=1,
        order=1,
        event_id="update",
        kind="framing",
        payload={
            "source": "screen",
            "action": "save",
            "areas": area,
            "cm": [10, 0, 0, 0],
        },
        occurred_at=NOW,
        valid_until=NOW + timedelta(seconds=30),
    )
    args = snapshot(fields, Context(events=(command,)))
    asked = select_data(args, config, {}, NOW, ()).tables["titles"]
    assert len(asked) == 1 and "opaque" not in asked[0]
    saved = evaluate(args, config, {}, NOW, ())
    assert saved.writes["titles"][asked[0]]["margins"] == [0.1, 0, 0, 0]
    data = snapshot(fields, Context(data=saved.writes))
    assert layout(data, config, "screen")["areas"] == area
    grid = ColorGrid(
        sample=ColorSample(state="ready"),
        pixels=(bytes(RED) * 16 + bytes(BLUE) * 16) * 18,
    )
    screen = measure_colors("screen", grid, data, config, {})
    pc = measure_colors("pc", grid, data, config, {})
    assert live_picture.choose(screen, None, NOW, None, 15, 1).colours[5] == BLUE
    assert live_picture.choose(pc, None, NOW, None, 15, 1).colours[5] == RED
    reset = command.model_copy(
        update={"payload": {"action": "reset", "source": "screen"}}
    )
    result = evaluate(
        snapshot(fields, Context(data=saved.writes, events=(reset,))),
        config,
        {},
        NOW,
        (),
    )
    assert result.writes["titles"] == {asked[0]: {}}
    fields["media.lead_device"]["title_key"] = fact("opaque_002")
    assert layout(snapshot(fields, Context(data=saved.writes)), config, "screen")[
        "margins"
    ] == [0.01, 0.04, 0.03, 0.08]
    assert not evaluate(
        snapshot({}, Context(events=(command,))), config, {}, NOW, ()
    ).writes


def test_why_for_two_distinct_groups() -> None:
    class Two(Room):
        def _inputs(self) -> Any:
            return super()._inputs() | {
                "lightgroup.slot_01": {"members": fact({"lamp_01": False})},
                "lightgroup.slot_02": {"members": fact({"lamp_02": False})},
            }

    room = Two(
        configuration(
            groups=[
                {"contract": "lightgroup.slot_01", "living": True},
                {"contract": "lightgroup.slot_02"},
            ],
            sources={"tv": {"standard": "theater"}},
        )
    )
    room.lead = "tv"
    need: Any = room.run().reasons[0].need
    rows = need["per_lamp"]
    assert (
        rows["lamp_01"]["contract"] == "media.lead_device"
        and rows["lamp_01"]["value"] == "tv"
        and rows["lamp_01"]["rule"] == "media_choice"
    )
    assert (
        rows["lamp_02"]["contract"] == "day.phase"
        and rows["lamp_02"]["value"] == "evening"
        and rows["lamp_02"]["on"]
    )
    assert all(r["reason"] for r in rows.values())


def test_margins_and_racing_change() -> None:
    # LH §9. Edge strip excluded from the global sample, no carryover.
    data = {"media.lead_device": {"value": fact("tv"), "title_key": fact("opaque_002")}}
    config: Any = {"screens": {"screen": {"cm": [20, 0, 0, 0], "width_cm": 40}}}
    grid = ColorGrid(
        sample=ColorSample(state="ready"),
        pixels=(bytes(RED) * 16 + bytes(BLUE) * 16) * 18,
    )
    frame = measure_colors("screen", grid, data, config, {})
    assert live_picture.choose(frame, None, NOW, None, 15, 1).colours[0] == BLUE
    key = select_data(data, config, {}, NOW, ()).tables["titles"][0]
    cmd = Event(
        source="view",
        stream="framing",
        epoch="test",
        sequence=1,
        order=1,
        event_id="update",
        kind="framing",
        payload={
            "source": "screen",
            "action": "save",
            "binding": key,
            "cm": [20, 0, 20, 0],
        },
        occurred_at=NOW,
        valid_until=NOW + timedelta(seconds=30),
    )
    failed = evaluate(snapshot(data, Context(events=(cmd,))), config, {}, NOW, ())
    assert not failed.writes and "kein Bild" in failed.reasons[-1].message
    data["media.lead_device"]["title_key"] = fact("opaque_003")
    assert not evaluate(snapshot(data, Context(events=(cmd,))), {}, {}, NOW, ()).writes
