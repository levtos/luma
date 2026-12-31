"""Calibration must send the exact colours that the core uses for playback."""

import json
import subprocess
from pathlib import Path

from kaleido_luma.design.catalogue import START, STRENGTHS, nuances


def test_browser_catalogue_matches_core() -> None:
    source = Path("ui/src/40-colors.mjs").read_text(encoding="utf-8")
    probe = """
console.log(JSON.stringify(Object.fromEntries(
  Object.entries(startColors).map(([key, [, ...rgb]]) =>
    [key, [rgb, ...variants(rgb, process.argv[1])]])
)))
"""
    assert len(START) == 10
    for strength in STRENGTHS:
        actual = json.loads(
            subprocess.check_output(["node", "--eval", source + probe, strength])
        )
        expected = {
            key: [list(rgb), *map(list, nuances(rgb, strength))]
            for key, (_, rgb) in START.items()
        }
        assert actual == expected, strength


def test_colour_controls_and_last_value() -> None:
    source = Path("ui/src/40-colors.mjs").read_text(encoding="utf-8")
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
// A stop waits for the send on its way, and nothing follows it.
const order=[]
const slow=liveQueue(v=>new Promise(done=>setTimeout(()=>{order.push(v);done()},30)),0)
slow.push("colour");slow.push("late")
slow.close().then(()=>order.push("stop"))
setTimeout(()=>assert.deepEqual(order,["colour","stop"]),80)
"""
    subprocess.run(["node", "--eval", source + probe], check=True)


def test_direction() -> None:
    source = Path("ui/src/60-manage.mjs").read_text(encoding="utf8")
    probe = """
const assert=require("node:assert/strict")
const areas=[[.2,0,.8,.34],[.66,0,1,.5],[.66,.5,1,1],[.2,.66,.8,1],[0,0,.34,1]]
assert.deepEqual(rotateAreas(areas),[[.2,.66,.8,1],[0,.5,.34,1],[0,0,.34,.5],[.2,0,.8,.34],[.66,0,1,1]])
assert.deepEqual(rotateAreas(rotateAreas(areas)),areas)
const pair=moveLamp(moveLamp([],"a",1,true),"b",1,true)
assert.deepEqual(moveLamp(pair,"a",2,true),[{lamp:"b",field:1},{lamp:"a",field:2}])
"""
    subprocess.run(
        [
            "node",
            "--eval",
            source[
                source.index("const rotateAreas") : source.index(
                    "function directionPage"
                )
            ]
            + probe,
        ],
        check=True,
    )


def test_beta9_setup_reset_preserves_choices() -> None:
    source = Path("ui/src/60-manage.mjs").read_text(encoding="utf8")
    probe = """
const assert=require("node:assert/strict")
const before={setup_steps:["lamps"],setup_complete:true,resources:[{template:"light"}],lamp_colour:{xy:{a:[.2,.3]}},colour_profiles:[{xy:{}}],room_controls:[{source:"abc"}]}
assert.deepEqual(freshSetup(before,false,false),{...before,setup_steps:[],setup_complete:false})
assert.deepEqual(freshSetup(before,true,true).resources,[])
assert.deepEqual(freshSetup(before,true,true).lamp_colour,{})
assert.ok(before.lamp_colour.xy)
"""
    subprocess.run(
        [
            "node",
            "--eval",
            source[
                source.index("function freshSetup") : source.index(
                    "function RestartSetup"
                )
            ]
            + probe,
        ],
        check=True,
    )
