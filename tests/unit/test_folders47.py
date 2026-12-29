"""LH §4.3 D5 O26, R7 R18 R34."""

from pydantic import JsonValue
from test_colouring import NOW, fact

from kaleido_luma import select_data
from kaleido_luma.design import sources
from kaleido_luma.settings import read_settings


def test_free_ranking_and_rotation() -> None:
    ranking: list[JsonValue] = [
        {"name": f"special_{n}", "source": ""} for n in range(13)
    ]
    ranking.append({"name": "new", "source": "demo"})
    settings = read_settings(
        {
            "light_sources": {
                "occasions": ranking,
                "weekly": {"winter": ["one", "two"]},
            }
        }
    )
    setup = settings.colour_sources
    assert len(setup.occasions) == 14
    choices = sources.candidates(setup, "winter", ("special_1", "new"), week=2)
    assert [c.source for c in choices] == ["demo", "two", "standard"]
    assert sources.candidates(setup, "winter", (), week=3)[0].source == "one"
    assert len(read_settings({}).colour_sources.occasions) == 17


def test_once_loop_and_fallback() -> None:
    first = sources.prepared("spring", 0)
    assert first and first.frame and first.frame.count > 1
    assert sources.prepared("spring", first.frame.count * 15000) == first
    last = sources.prepared("sunrise", 3600000, False)
    assert (
        last
        and last.frame
        and last.frame.remaining_ms == 0
        and last.frame.index == last.frame.count - 1
    )
    assert sources.prepared("emergency", 0)
    picks = select_data(
        {"season.meteorological": {"value": fact("winter")}}, {}, {}, NOW, ()
    ).sequences
    assert picks["fallback"].key == "standard"
