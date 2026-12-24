"""Where theater stands in the priority chain (LH §5.1, §5.3)."""

from datetime import UTC, datetime, timedelta

import pytest

from kaleido_luma.rules import chain
from kaleido_luma.rules.chain import Cause, Light
from kaleido_luma.rules.gates import Presence, Whereabouts
from kaleido_luma.rules.media import Media
from kaleido_luma.state import Departure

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
