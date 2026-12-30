"""Calibration must send the exact colours that the core uses for playback."""

import json
import subprocess
from pathlib import Path

from kaleido_luma.design.catalogue import START, STRENGTHS, nuances


def test_browser_catalogue_matches_core() -> None:
    script = Path("ui/src/40-colors.mjs").read_text(encoding="utf-8")
    probe = """
console.log(JSON.stringify(Object.fromEntries(
  Object.entries(startColors).map(([key, [, ...rgb]]) =>
    [key, [rgb, ...variants(rgb, process.argv[1])]])
)))
"""
    assert len(START) == 10
    for strength in STRENGTHS:
        actual = json.loads(
            subprocess.check_output(["node", "--eval", script + probe, strength])
        )
        expected = {
            key: [list(rgb), *map(list, nuances(rgb, strength))]
            for key, (_, rgb) in START.items()
        }
        assert actual == expected, strength
