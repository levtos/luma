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


def test_colour_controls_and_last_value() -> None:
    script = Path("ui/src/40-colors.mjs").read_text(encoding="utf-8")
    probe = """
const assert=require("node:assert/strict")
for(const rgb of [[255,0,0],[255,128,0],[40,255,170],[255,255,255]]){
 const xy=xyOf(rgb)
 assert.equal(hex(tint(...hueSat(rgbOf(xy)))),hex(rgb))
}
const sent=[]
const q=liveQueue(v=>sent.push(v),20)
q.push(1);q.push(2);q.push(3)
assert.deepEqual(sent,[1])
setTimeout(()=>{assert.deepEqual(sent,[1,3]);q.close()},60)
"""
    subprocess.run(["node", "--eval", script + probe], check=True)
