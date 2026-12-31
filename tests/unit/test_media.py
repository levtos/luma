"""Where theater stands in the priority chain (LH §5.1, §5.3)."""

from datetime import UTC, datetime, timedelta

import pytest
from kaleido_sdk import FieldValue

from kaleido_luma.rules import chain
from kaleido_luma.rules.chain import Cause, Light
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.rules.media import Media, read_media
from kaleido_luma.settings import read_settings
from kaleido_luma.state import Departure, MediaHold

NOW = datetime(2030, 3, 1, 19, 0, tzinfo=UTC)
THEATER = Media("appletv", theater=True)
PAUSE = Media("appletv", theater=True, pause_light=True)
JUST_ON = NOW - timedelta(minutes=1)


def decide(
    media: Media,
    *,
    dark: bool | None = True,
    burning: datetime | None = None,
    where: Whereabouts = Whereabouts.HOME,
    sleeping: bool = False,
    departure: Departure | None = None,
) -> chain.Decision:
    return chain.decide(
        Presence(where),
        departure,
        dark,
        sleeping,
        burning,
        30,
        900,
        NOW,
        media,
        12,
        20,
    )


@pytest.mark.parametrize(
    ("dark", "burning"), [(True, None), (None, None), (False, JUST_ON)]
)
def test_theater_is_dark_also_during_the_minimum_burn_time(
    dark: bool | None, burning: datetime | None
) -> None:
    decision = decide(THEATER, dark=dark, burning=burning)
    assert (decision.light, decision.cause, decision.fade_s) == (
        Light.OFF,
        Cause.THEATER,
        12,
    )


def test_the_pause_light_switches_on_only_in_a_dark_room() -> None:
    assert decide(PAUSE).light is Light.ON
    assert decide(PAUSE).dim_percent == 20
    assert decide(PAUSE, dark=None).light is Light.HOLD
    assert decide(PAUSE, dark=False).cause is Cause.BRIGHT


@pytest.mark.parametrize(
    ("changes", "cause"),
    [
        ({"sleeping": True}, Cause.SLEEP),
        ({"where": Whereabouts.AWAY}, Cause.AWAY),
        ({"departure": Departure(NOW - timedelta(hours=1))}, Cause.LEFT),
        ({"dark": False}, Cause.BRIGHT),
    ],
)
def test_stronger_rules_come_before_media(
    changes: dict[str, object], cause: Cause
) -> None:
    assert decide(PAUSE, **changes).cause is cause  # type: ignore[arg-type]


@pytest.mark.parametrize(("hold_s", "held"), [(300, True), (0, False)])
def test_the_hold_keeps_the_pause_light_and_zero_switches_it_off(
    hold_s: int, held: bool
) -> None:
    settings = read_settings({"timing": {"media_hold_s": hold_s}})
    unknown = {
        "sleep.state_view": {
            "value": FieldValue(status="valid", value="awake")
        },  # LH R15
        "media.lead_device": {"value": FieldValue(status="unknown")},
    }
    result = read_media(unknown, settings, MediaHold("appletv", True), NOW)
    assert (result.theater, result.pause_light, result.held) == (held, held, held)


@pytest.mark.parametrize(("source", "held"), [("appletv", True), ("ps5", False)])
def test_unknown_playback_keeps_only_the_same_source(source: str, held: bool) -> None:
    settings = read_settings({"sources": {name: {} for name in ("appletv", "ps5")}})
    fields = {"value": FieldValue(status="valid", value=source)}
    result = read_media(
        {"media.lead_device": fields}, settings, MediaHold("appletv"), NOW
    )
    assert (result.theater, result.held) == (held, held)


@pytest.mark.parametrize(
    ("look", "picture", "unmapped"),
    [
        ("immersive", "immersive", False),
        ("Cinema", None, False),
        ("unassigned", None, True),
        ("winter", "winter", False),
    ],
)
def test_prisma_lead_menu(look: str, picture: str | None, unmapped: bool) -> None:
    settings = read_settings(
        {"sources": {"pc": {"menu": "theater"}}, "look_effects": {"Cinema": "standard"}}
    )
    fields = {
        "media.lead_device": {
            "value": FieldValue(status="valid", value="pc"),
            "playback": FieldValue(status="valid", value="menu"),
        },
        "media.pc.title_class": {"light_look": FieldValue(status="valid", value=look)},
        "media.ps5.title_class": {
            "light_look": FieldValue(status="valid", value="theater")
        },
    }
    result = read_media(fields, settings, None, NOW)
    assert (
        not result.theater and result.picture == picture and result.unmapped == unmapped
    )


@pytest.mark.parametrize("situation", ["idle", "unknown", "none"])
def test_s39_only_confirmed_tv_off_breaks_the_wait(situation: str) -> None:
    settings = read_settings({})
    fields = {
        "media.lead_device": {
            "value": FieldValue(status="unknown")
            if situation == "unknown"
            else FieldValue(
                status="valid", value="none" if situation == "none" else "ps5"
            ),
            "playback": FieldValue(status="valid", value="idle"),
        }
    }
    for power in [
        FieldValue(status="unknown"),
        FieldValue(status="held", value=False),
        FieldValue(status="valid", value=True),
    ]:
        fields["device.tv.power"] = {"value": power}
        result = read_media(fields, settings, MediaHold("ps5"), NOW)
        assert result.held
        assert result.deadline == NOW + timedelta(
            seconds=300 if situation == "unknown" else 30
        )
    fields["device.tv.power"] = {"value": FieldValue(status="valid", value=False)}
    assert not read_media(fields, settings, MediaHold("ps5"), NOW).held


def test_d11_priorities_and_configured_times() -> None:
    settings = read_settings({"timing": {"switch_on_s": 15, "media_end_s": 17}})
    assert settings.switch_on_s == 15
    inputs = {"media.lead_device": {"value": FieldValue(status="valid", value="none")}}
    wait = read_media(inputs, settings, MediaHold("ps5"), NOW)
    assert wait.deadline == NOW + timedelta(seconds=17)
    assert decide(wait).light is Light.KEEP
    assert decide(wait, dark=False).cause is Cause.BRIGHT
    assert decide(wait, sleeping=True).cause is Cause.SLEEP
    assert decide(wait, where=Whereabouts.AWAY).cause is Cause.AWAY
    assert decide(wait, departure=Departure(NOW)).cause is Cause.LEFT_GLOW
    assert not read_media(inputs, settings, wait.hold, wait.deadline).held


def test_device_setting_survives_prisma_field() -> None:
    settings = read_settings({"sources": {"pc": {"standard": "theater"}}})
    fields = {
        "media.lead_device": {
            "value": FieldValue(status="valid", value="pc"),
            "playback": FieldValue(status="valid", value="playing"),
        }
    }
    assert read_media(fields, settings, None, NOW).theater
    fields["media.pc.title_class"] = {
        "light_look": FieldValue(status="valid", value="winter")
    }
    assert read_media(fields, settings, None, NOW).picture == "winter"
    fields["media.pc.title_class"] = {
        "light_look": FieldValue(status="stale", value="winter")
    }
    result = read_media(fields, settings, None, NOW)
    assert not result.theater and result.picture is None
    del fields["media.pc.title_class"]
    assert read_media(fields, settings, None, NOW).theater
