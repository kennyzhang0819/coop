# The fortress of the Last Stand

`data/maps/last_gate.json`, 128x128, from `tools/maps_stand.py`. The mode: [stand.md](stand.md).

![](images/maps/last_gate-plan.jpg)

Level ground; the mere shuts the south, so nobody comes from there. The outer ring encloses 68x64 cells, the inner one 34x34, the keep stands at 64, 74. Between the rings the yard is 12 to 15 cells wide, round the keep 11; gates are 6 wide.

| In the JSON | |
| --- | --- |
| `walls` | the pieces: {k, at, ring, side, run}. `ring` 1 is the outer one, 2 the inner, 3 the keep; `run` counts along a side, outwards from the gate. They are not rock in the cells: the ground goes on under them |
| `gates` | {name, at, ring, side, wide} |
| `roads` | {name, line}: north, west, east, from where the dead come to the keep |
| `places` | names with `kind`: `yard`, `field` (the killing ground before a gate), `village`, `crops`, `mouth` (where the dead come from) |
| `scenery` | boxes whose blocked cells are houses, groves, stones, the mill, the mere |

| Piece | Cells | |
| --- | --- | --- |
| `stand_wall` | 2x2 | a stretch of wall; a side is a row of them, each breaks by itself |
| `stand_tower` | 3x3 | beside each gate, and the corners of the inner ring |
| `stand_corner` | 4x4 | the corners of the outer ring |
| `stand_gate` | 3x3 | one leaf; two make a gate, and both burst together |
| `stand_keep` | 6x6 | |
