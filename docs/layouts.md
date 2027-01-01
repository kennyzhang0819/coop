# The three large maps

`foundry`, `moor`, `mesa`: 176x160 cells each, written by `tools/maps.py` (`python3 tools/maps.py foundry`, two seconds). Plans with every name on them: [images/maps](images/maps) (`<name>-plan.png`). Check: `tests/layouts_check.gd`.

| | foundry | moor | mesa |
| --- | --- | --- | --- |
| shape | straight edges; a chasm right across with three bridges and a catwalk | water and long curves; a lake with a causeway | rock with canyons in it, all meeting in one basin |
| starts | side by side on a plateau in the north west, ramps south | one above the other on a ridge in the west, ramps east | side by side on the great mesa in the north, a ramp each to the side and one in the middle for both |
| big fights | the great yard south of the chasm | the fields round the lake | the basin before the temple |
| chokes | the bridges | the causeway, the bog road | the slot, the two shelves |
| enemy | south east on high ground, south west | east and south east | both ends of the dry river |
| rails | two, right across | | |

## The new ones, 240x240 (plans)

The owner (1 January 2027): "the maps still feel too small ... make the map scale/art changes", "make the maps 1:1". So twice the land, square, and new places rather than longer empty ways. `moor_wide`, `foundry_wide`, `mesa_wide` stand beside the old maps in the simple art until they are painted; then they take their place and names. Walk them: "Large moor" on the start page, or `-- map=moor_wide` (`foundry_wide`, `mesa_wide`).

| Old beside new, the white frame is one screen | Plan |
| --- | --- |
| ![](images/maps/moor_wide-beside.jpg) | [moor](images/maps/moor_wide-plan.jpg) |
| ![](images/maps/foundry_wide-beside.jpg) | [foundry](images/maps/foundry_wide-plan.jpg) |
| ![](images/maps/mesa_wide-beside.jpg) | [mesa](images/maps/mesa_wide-plan.jpg) |

Orange a Bull, violet a Hexer, red the Brothers.

| An Archer from the start | moor | foundry | mesa |
| --- | --- | --- | --- |
| first camp | 9 s | 9 s | 9 s |
| first expansion | 22 s | 21 s | 24 s |
| second expansion | 44 s | 38 s | 42 s |
| first place that matters | 29 s, the north bridge | 24 s, the upper track | 31 s, the western shelf |
| the middle | 45 s, the isle | 52 s, the middle bridge | 45 s, the temple |
| the nearer Blight base | 74 s | 57 s | 77 s |
| the Blight's heart | 95 s | 93 s | 92 s |
| ways to the heart that keep apart | 3 | 3 | 3 |

- **One start** in the north west on high ground, twice the building room of before. No place for a second commander: where he stood there are ruins.
- **Two expansions, no more** (the owner): a first close to home, a second further out behind camps. Eight patches and two vents each. Where the others were stand ruins: the ridge chapel, the king's stones, the furnaces, the quarry and so on.
- 14 camps, ten near home as before and four further out.
- **High ground between home and the heart**: on the moor the drowned wood's terrace, the cairn's bluff over the ford, the heath's bluff, gallows hill and the barrow; on the foundry the weighing platform over the upper track, the chasm's terrace, the loading stage, the slag bank over the lower track and the casting floor. Each by ramps.
- **Battlefields** on the mesa, 30x24 cells and more with nothing in them: before the temple, at the eastern gate, in the river's bend.
- Ways are 12 cells wide at their narrowest (ramps, the causeway; the moor's ford road 10), 16 and more elsewhere; on the foundry the catwalk is 8, as a fourth way over the chasm.
- Hardly a screen without something on it: `Wide.fill` puts small islands for props (`quiet` in `scenery`) where a screen would be empty.
- For who paints, in the JSON: `lanes` [{name, wide, line}], where armies go; `places` [{name, kind, at, r, what}], all that deserves a floor and a story (`start`, `expansion`, `crossroads`, `objective`, `camp`, `bridge`, `ramp foot`, `ruin`); `islands` [[x0, y0, x1, y1]], boxes of rock of at least 5x5 near starts and lanes, where tall things may stand. Pale lines and pink circles on the plans.
- What a tick costs with 200 units a side walking across and fighting: 5.2, 5.0, 5.0 ms against 4.7 on the old ones, 11.9 at worst (50 are allowed). Measured in the cloud, headless.

`python3 tools/maps_wide.py [moor|foundry|mesa] [compare]` (needs numpy, scipy, pillow) writes cells, camps and plans and prints ways, widths and empty screens. Check: `tests/wide_check.gd`. Night Freight still runs on the old foundry.

## What the JSON holds besides the known

- `sights`: 11 or 12 places worth a picture: `name`, `cell` (what the camera looks at; may lie over a chasm), `what` stands there, `shot` (true for the three best for a battle).
- `scenery`: unwalkable land with a purpose: `name`, `kind`, `box` [x0, y0, x1, y1], `what`. To it belong the **unwalkable** cells inside its box, none else. `chasm` and `water` lie low, `rock` and `ruin` stand up; `Looks.sunk` reads that.
- `objectives`: places with room for something a mission needs.

Whatever stands on `ruin` or `rock` south of a road hides it: height x 0.7 is how far it covers the ground behind. Tall things belong in the north of a region.

## Changing them

Cells changed later would move everybody's work: change only what is broken, and say so. What stands on them is in [land.md](land.md) and [painted.md](painted.md).
