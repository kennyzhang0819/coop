# The fortress of the Last Stand

`data/maps/last_gate.json`, 128x128, from `tools/maps_stand.py`. The mode: [stand.md](stand.md).

![](images/maps/last_gate-plan.jpg)

Level ground; the mere shuts the south, so nobody comes from there. The outer ring encloses 72x68 cells, the inner one 34x34 with the keep in its north and an open court before it. Between the rings the yard is 16 cells wide, 13 in the south; round the keep 6 and more. The outer gates let 6 cells through, the inner ones 4.

| In the JSON | |
| --- | --- |
| `walls` | the pieces: {k, at, ring, side, run, face}. `ring` 1 is the outer one, 2 the inner, 3 the keep; `run` counts along a side, outwards from the gate; `face` is where it looks, in degrees as in the sim (0 east, 90 south). They are not rock in the cells: the ground goes on under them |
| `gates` | {name, at, ring, side, wide} |
| `roads` | {name, line}: north, west, east, from where the dead come to the keep |
| `places` | names with `kind`: `start` (the court), `yard`, `field` (the killing ground before a gate), `village`, `mouth` (where the dead come from) |
| `scenery` | boxes whose blocked cells are houses, groves, rocks, the mill, the mere; `field` is walkable |
| `fort` | the same pieces once more for who paints the ground: walls as boxes, gates, towers, keep, and `guns`, where guns and mortars are meant to stand |

| Piece | Cells | |
| --- | --- | --- |
| `fort_wall`, `old_wall` | 4x2 | of the outer and of the inner ring; along the west and the east they stand turned, 2x4, as kinds of their own ending in `_up` |
| `fort_gate`, `old_gate` | 8x2, 6x2 | the way through is 6 and 4 wide |
| `fort_tower`, `old_tower` | 4x4, 3x3 | beside the gates and at the corners |
| `fort_keep` | 9x9 | its front to the south |
