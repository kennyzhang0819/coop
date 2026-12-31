# The three large maps

`foundry`, `moor`, `mesa`: 176x160 cells each, written by `tools/maps.py` (`python3 tools/maps.py foundry`, two seconds). Plans with every name on them: [images/maps](images/maps) (`<name>-plan.png`), and as the plain board shows them (`<name>.jpg`). Check: `tests/layouts_check.gd`.

| | foundry | moor | mesa |
| --- | --- | --- | --- |
| shape | straight edges; a chasm right across with three bridges and a catwalk | water and long curves; a lake with a causeway | rock with canyons in it, all meeting in one basin |
| starts | side by side on a plateau in the north west, ramps south | one above the other on a ridge in the west, ramps east | side by side on the great mesa in the north, a ramp each to the side and one in the middle for both |
| big fights | the great yard south of the chasm | the fields round the lake | the basin before the temple |
| chokes | the bridges | the causeway, the bog road | the slot, the two shelves |
| enemy | south east on high ground, south west | east and south east | both ends of the dry river |
| rails | two, right across | | |

## What the JSON holds besides the known

- `sights`: 11 or 12 places worth a picture: `name`, `cell` (what the camera looks at; may lie over a chasm), `what` stands there, `shot` (true for the three best for a battle).
- `scenery`: unwalkable land with a purpose: `name`, `kind`, `box` [x0, y0, x1, y1], `what`. To it belong the **unwalkable** cells inside its box, none else. `chasm` and `water` lie low, `rock` and `ruin` stand up; `Looks.sunk` reads that.
- `objectives`: places with room for something a mission needs.

Whatever stands on `ruin` or `rock` south of a road hides it: height x 0.7 is how far it covers the ground behind. Tall things belong in the north of a region.

## In the board

`godot --path . -- map=foundry`. Until a map has its own look it wears an older one's textures and props (`skin` in `view/looks3d.gd`).

Cells changed later would move everybody's work: change only what is broken, and say so.
