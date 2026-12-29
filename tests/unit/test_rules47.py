"""LH §5.1, §5.3 D4, §7.3, D2 R13–15, S25, S26, S31, S32."""

from datetime import timedelta

import pytest
from kaleido_sdk import FieldValue
from test_colouring import NOW, Room, configuration, fact, wished

from kaleido_luma import testmode
from kaleido_luma.rules.chain import Cause, decide
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.rules.media import Media, read_media
from kaleido_luma.settings import Settings, SourceChoice
from kaleido_luma.state import MediaOverride, TrialRun


class Split(Room):
    power: bool | None = True

    def _inputs(self) -> dict[str, dict[str, FieldValue]]:
        data = super()._inputs()
        for i in [1, 2]:
            data[f"lightgroup.slot_0{i}"] = {"members": fact({f"lamp_0{i}": False})}
        if self.power is not None:
            data["device.tv.power"] = {"value": fact(self.power)}
        return data


@pytest.mark.parametrize("extra", [True, False])
def test_groups_and_independent_bias(extra: bool) -> None:
    room = Split(
        configuration(
            bias_switch="switch_1",
            groups=[
                {"contract": "lightgroup.slot_01", "living": True},
                {"contract": "lightgroup.slot_02"},
            ],
            sources={
                "tv": {
                    "standard": "theater",
                    "groups": ["lightgroup.slot_02"] if extra else [],
                }
            },
        )
    )
    room.lead = "tv"
    result = room.run()
    assert wished(result, "lamp_01") == {"on": False}
    assert wished(result, "lamp_02")["on"] is not extra
    assert wished(result, "switch_1") == {"on": True}
    room.power = None
    assert "switch_1" not in room.run(1).desired
    room.power = False
    room.lead = None
    assert wished(room.run(1), "switch_1") == {"on": False}


def test_identity_pause_and_sleep() -> None:
    settings = Settings(sources={"tv": SourceChoice("theater")})
    data = {
        "media.lead_device": {
            "value": fact("tv"),
            "playback": fact("paused", NOW),
            "session_id": fact("one"),
            "title_key": fact("a"),
        },
        "sleep.state_view": {"value": fact("awake")},
    }
    original = MediaOverride("tv", "immersive", "a", "one")
    # LH R14: a delayed identification fills in missing values.
    for title, session in ((None, None), ("a", None), (None, "one")):
        partial = MediaOverride("tv", "immersive", title, session)
        assert read_media(data, settings, None, NOW, partial).override == original
    assert read_media(data, settings, None, NOW, original).override == original
    assert read_media(data, settings, None, NOW).deadline == NOW + timedelta(seconds=5)
    later = NOW + timedelta(seconds=6)
    assert read_media(data, settings, None, later).pause_light
    for status in ("pre_sleep", "waking", "sleep", "unknown"):
        data["sleep.state_view"]["value"] = fact(status)
        result = read_media(data, settings, None, later)
        assert not result.pause_light and result.deadline is None
    for key in ["title_key", "session_id"]:
        old = data["media.lead_device"][key]
        data["media.lead_device"][key] = fact("changed")
        assert read_media(data, settings, None, later, original).override is None
        data["media.lead_device"][key] = old


def test_work_and_clock() -> None:
    assert (
        decide(
            Presence(Whereabouts.HOME),
            None,
            True,
            False,
            None,
            30,
            900,
            NOW,
            Media(),
            12,
            20,
            work=True,
            waking=True,
        ).cause
        == Cause.WAKING
    )
    assert (
        len(testmode.MAIN_PHASES) == 12
        and testmode.MAIN_PHASES["early_night"] == "evening"
    )
    run = TrialRun(
        "simulation", NOW, NOW + timedelta(hours=1), NOW, values={"clock": "03:17"}
    )
    assert testmode.simulated_now(run, NOW + timedelta(seconds=4)) == NOW.replace(
        hour=3, minute=17, second=4
    )


def test_call_is_inert() -> None:
    class Ringing(Room):
        def _inputs(self) -> dict[str, dict[str, FieldValue]]:
            return super()._inputs() | {
                "communication.call.active": {"value": fact(True)}
            }

    assert Ringing().run() == Room().run()
