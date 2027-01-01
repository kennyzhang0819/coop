# The land

The sim's cells decide: no script here changes where one walks. Two kinds of maps:

| | Maps | Built by |
| --- | --- | --- |
| **dressed**, from a plan | moor (painted), mesa (painted, a trial), foundry (HD, until it is painted) | `view/hd/dresser.gd` or a dresser of its own, from `data/land/` |
| **by rule alone** | trains, nights, bell | `view/terrain3d.gd`, `scenery.gd`, `props3d.gd`, textures of `tools/ground3d.py` |

`Dresser.of(map, name, look)` picks the right one: the painted plan `data/land/painted/<map>.json` if there is one, else `data/land/<map>.json`. The plan names a theme (`data/land/themes/`), the theme may name a `dresser` of its own. The moor is described in [painted.md](painted.md), the maps' layouts in [layouts.md](layouts.md).

Checks: `sh tests/all.sh land mesa painted`. They hold every map to its cells, see that nothing large stands where one walks, and count what it costs.

## By rule alone

All from the cells of `data/maps/<name>.json`, at start, in about two seconds a map. Nothing is baked, so it cannot differ from what the sim walks on.

1. `view/ground.gd` puts a node every half metre and measures how far each is from low, high and any walkable ground. Ramps are relaxed between the 0 and the 2 they touch, so they find their own direction and join on every side.
2. The land is five layers: floor, upper ground, three steps of rock. A layer is where its field is above 0. High ground ends halfway to the low; rock starts 0.75 from where one walks. Measured distances, a little blurred, are what turns stairs of cells into curves.
3. `view/terrain3d.gd` cuts each layer's top out of the grid, follows its edge, evens it out and hangs a rock face from it. Every point of a face is held off walkable cells by its distance to them; a plain sheet behind it closes what gaps that leaves.
4. `sunk` in `view/looks3d.gd` lists where rock falls away (chasm, or water) instead of rising. Use it south of where one walks: what rises there hides the ground behind it. For the same reason high ground belongs in the north of a map, so that its cliffs and ramps face the camera: `Map.mirror` in `tools/maps.py` turns a map about.
5. A texel per node says where patches, paving, shade and rubble lie; `ground.gdshader` blends five textures by their heights. Rubble is always ground nobody walks on.
6. `view/roads3d.gd` lays trails where the sim would walk between starts, expansions and the places waves come from.
7. `view/scenery.gd` stands props on rock and at its foot, never where they would hide walkable ground from the camera. Meshes are made in `view/props3d.gd`.

Textures: `tools/ground3d.py` writes `art3d/ground/` in ten seconds. Change it and run it, never the files.

# Dressed land

`python3.13 -m pip install bpy numpy scipy pillow scikit-image` once. The scripts write `art3d/hd/`; never edit those files. `QUICK=1` bakes at half the size in under a minute.

| Map | Art | Plan |
| --- | --- | --- |
| foundry | `tools/hd_map/build.py` (some twelve minutes) | `tools/hd_map/foundry_plan.py` writes `data/land/foundry.json` |
| mesa | `tools/hd_mesa/build.py` (six minutes) | `data/land/mesa.json`, by hand |
| moor | `tools/hd_map/painted/build.py` | `tools/hd_map/painted/plan.py`, from `ways.json` and the crowns |

`tools/hd_map/kit.py` models with boxes, lathes, prisms and pipes; Cycles paints soft shadow, worn edges, rust and dirt into a sheet a set, all from the shape. `view/hd/kit.gd` reads `art3d/hd/` as bytes, packs textures to BC7, keeps them in `user://` and lets go of what only the map before had. A piece is named by file and name: `"painted/rocks/wall_a"`. Blender: x right, y away from the camera, z up, metres; a piece's front looks at the camera (-y). `tools/piece_shot.gd` shows pieces side by side.

## The theme

| Key | What |
| --- | --- |
| `ground` | a tile for each role: `earth` (under all), `loose` (gravel, at cliffs and rails), `crust`, `dark`, `rock` (heaped rock), `floor` (lies in whole plates of 1.5 m whose last ones are broken), `paving`, `junk` |
| `lay` | `low` and `high`: role -> [from, to, amount, always] of a slow noise from -1 to 1. `ramp`, `pad` (round halls): a role. `edge`, `ways`: [role, amount] on high ground. `foot`: loose at the foot of cliffs |
| `ground_look` | shader values: `lamp_col`, `wet` (0 to 1, puddles), `puddle`, `plate` |
| `dresser` | a script of its own that extends `view/hd/dresser.gd`, for a land whose rules differ (the painted moor, the mesa) |
| `overhead` | pieces one walks under, from 1.6 m up |
| `edges.upper` | the cliff between high and low. `style` `walls`: `modules` (3 m, their edge at z = 0, hanging down 2.35), `short` (1 m), `posts` [lit, plain] at every bend, `lit` (modules with light). `style` `cliffs`: `pieces` [[name, its height], ...], scaled to the cliff's height; `size` across, `depth`, `step` metres apart |
| `edges.rim` | where land falls into chasm or water: the same two styles (`deep` and `deep_post` hang below walls, `fall` is how far cliffs go down), `bank` (a slope into the water) or `none` |
| `edges.rock` | rock that rises: `pieces`, `upper` (second tier), `stones`, `spires` (what stands up: spires, trees) with `spires_many` (chance a cell), `stones_many` |
| `growth`, `growth_many`, `growth_high` | small plants where one walks; keep them under 0.45 m |
| `litter`, `treads` | how many marks lie about, 1 as much as usual; tracks of wheels where people go |
| `decals` | another sheet of 4 x 4, same order: 0 1 15 cracks, 2 3 stains, 4 treads, 5 scorch, 6 grate, 7 hazard, 8 sigil, 9 arrow, 10 11 dust, 12 rubble, 13 rust, 14 shade. `decals.sheet(name, functions)` makes one |
| `ore`, `vent` | pieces, colours (`look` sets `deep_col`, `body_col`, `core_col`), light |
| `acts` | what a piece does wherever it stands, places as [right, up, towards the camera]: `lamp`: place; `smoke`: [x, y, z, size, colour, rise]; `turns`: {piece, at, axis, speed, swing}; `slides`: {parts: [[piece, place]], way, speed}; `carries`: a crane that lifts a load, sets it down at the other end and later brings it back, {trolley, hook, load, rope: pieces, way: metres either side, rail, tall: of the load, every: seconds a trip}; `burst`: steam let out at once, [x, y, z, size, colour, rise, seconds from burst to burst]; `pours`: {piece, at (its axle), lip, floor, every}; `sparks`: [x, y, z, how high, how wide, seconds between bursts] |
| `groups` | name -> list of {piece, at: [x, z(, up)], turn, size}: things that stand together. A group may hold groups |
| `light` | as in `view/looks3d.gd`, colours without #. `calm`: how bright the ground is |
| `mist` | up to three sheets in a chasm: [height, strength, colour, metres of a wave] |
| `water_look`, `water_shader` | with `water` (its height) in `light` |
| `rails`, `pillar`, `wires`, `lamp`, `slag`, `motes`, `piece_look` | track piece, chunk for `pillars`, where wires hang on a mast, colours, dust on pieces, `flicker` of lit windows (0 to 1) |

## The plan

| Key | What |
| --- | --- |
| `theme` | which one |
| `spots` | [role, x, y, radius]: ground laid by hand; also `scorch`, and `bare` to clear |
| `listed` | {piece or group, at: [x, y(, height)], turn, tip: [x, z], size, dust}. Without a height it stands on the land |
| `runs` | what goes along a line where nobody walks: {pieces, gap, from, to: [x, y, height], speed, back: it returns, trains: how many on the line, light}. Nothing is scattered in its way |
| `scatter` | {region (a name of the map's `scenery`) or box, pieces or groups, many, size: [from, to], turn: degrees between ways it may look (0 any), edge: metres from where one walks}: only where nobody walks, nothing is hidden behind it, and nothing stands yet |
| `districts` | {box, modules}: other walls in a part of the map |
| `edges` | bends the theme's edges, e.g. where cliffs are one cell wide: `"upper": {"depth": 0.62, "push": 0.04, "slack": 0.16}` |
| `flats` | boxes without rock. Scenery of kind `ruin` is level by itself, unless named in `rugged` |
| `bridges` | {box: [x, y, wide, long], deck (one piece or several), length, wide, pier, every, along: x or y, beyond}: walked on, with no land under it |
| `pillars` | [x, y, foot, height]: rock standing in a chasm |
| `decals` | [kind, x, y, half its width, half its length, turn, strength] |
| `smoke`, `slag`, `wires`, `shafts`, `lights` | [x, y, height, size, colour, rise]; [x, y, reach, strength]; rows of masts [x, y, ground]; light from a window [from xyz, to xyz, half width, colour]; [x, y, height, colour, power, reach] |
| `light` | bends the theme's |

Turns are in degrees, 0 looks at the camera, 90 to the right.

## What the rules see to

- The sim's cells decide: nothing higher than 0.35 m stands where one walks, walls get thinner or go where there is no room, and chunks of rock are pushed back or left out. What you put in `listed` is **not** pushed: the check tells.
- Rock and `scatter` stay under the line of sight to the ground behind them. `listed` things do not: a height of 1 covers 0.7 m of ground to the north.
- Bright, saturated and glowing things belong where nobody walks. The ground's numbers: docs/painted.md.
- A whole map builds in 6 to 10 s.

## Keeping it cheap

- **By region.** One MultiMesh a kind, variant and region of 24 to 32 metres; one over the whole map is never culled, and its shadow pass neither. The camera shows about 35 by 25 metres.
- Merge what stands still and shares a material into one mesh a region: a draw call costs more than a thousand triangles.
- No shadow from what is lower than half a metre, or lies flat.
- A light with a shadow of its own costs its surroundings drawn again: the sun alone has one.
- The sun's shadow reaches as far as the camera sees (`view/light3d.gd`): do not set it to a map's size.
- Nothing per cell in `_process`. A map has 28 160 cells: a GDScript loop over them takes about 3 ms.

`Dresser` keeps what it built: `_build()` is the slow part and may make numbers and meshes only, no nodes or materials; `Kept.state(land)` and `Kept.state(builder)` hold it (`Kept` is `view/cache3d.gd` and comes with the parent; do not declare it again in a child, that does not parse). A dresser of its own does the same and names its folder and pieces in `built_from`. **What `_build` draws on and `built_from` does not name comes back old.**

# Foundry

`tools/hd_map/foundry.py` models what only this map has (four sheets: `walls2`, `steel`, `halls`, `lots`), `tools/hd_map/foundry_plan.py` writes its plan. 

| Place | What tells it apart |
| --- | --- |
| steelworks | casting hall with half a roof over channels of iron, a crane that runs, furnace and stoves behind |
| crane yard | two running gantries over containers |
| the stack | one great chimney between the starts |
| the furnaces (north east plateau) | walls with slag running down them |
| the chasm | pipes across it, chimneys, furnace mouths and slag in the mist; two road bridges and a catwalk |
| slag heap, wreck, north works | glowing cracks; a derailed train; halls, tanks and pipes along the edge |

What moves: a ladle that is emptied every 14 seconds, cranes that carry a container from one end to the other and back, trains of slag carts on a light railway through the chasm, automata with a glowing bar before the casting hall and in the crane yard, steam in bursts, lit windows that flicker. None of it stands or goes where units can.

Twelve kinds of wall, four of what hangs below them. Open ground is kept bare where armies meet. `kit.SEAMS` gives large sheets of metal their joints. `kit.WEAR` lays wear where it has a cause: rust and dirt run down from under what juts out, soot lies round what glows, and a piece may say where it is trodden bright (`feet`) and where oil was spilled (`oil`).

What still gives it away, worst first: the coal heaps are lumps; round shapes have too few sides near by; doors and people are missing.

## Modules on a smooth outline

Bending modules along the curve looks soft, and cells are not on a grid of modules. So the outline is thinned to straight runs within 0.32 m of the curve, each run gets whole modules stretched to fit, and an eight-sided post stands at each bend: one shape for inner and outer corners of any angle. Beside a ramp the same modules are sheared to its slope. Natural cliffs are chunks set along the curve that overlap, each pushed back until no point of it is over a cell one walks on, or left out.

The sim's cells decide everything, and nothing here changes them. Rock south of ground is kept below the sight line, so that it hides nothing.

# The mesa

A desert canyon in late sun: beds of sandstone, an old temple whose bell still hangs in its gate, a dry river, the edge of the land. Check: `tests/mesa_check.gd`.

It speaks the language above (plan, spots, listed, decals, flats) but has a dresser of its own: `"dresser"` in `data/land/themes/mesa.json` names `view/hd_mesa/dresser.gd`, which extends the general one, so who shows a land need not know. What it does differently, and what others could take:

| | |
| --- | --- |
| **Carved, not assembled** | `tools/hd_mesa/sculpt.py`: a form is a distance field in numpy (how far is a point outside it?), marching cubes make the fine mesh, Cycles bakes it onto a light one. Overhangs, split blocks, chipped corners, fluted columns, faces and ribs all come from adding and taking away such fields. A new piece is 5 to 30 lines, a few seconds |
| **Beds go through** | the table of beds (`BEDS`) hangs on height alone, so neighbouring cliffs carry on each other's lines |
| **Rock in tables** | `view/hd_mesa/land.gd` lifts the land behind a cliff in up to three steps, each with cliffs along its edge, never above the line of sight to ground one walks on |
| **Sand ties it together** | `mesa_sand.gdshaderinc`: every piece knows the land's height under it from a picture, so sand climbs a hand's width up its foot and lies on what is level, laid as the ground's own: no seam between a cliff's top and the land |
| **Steps** | a ramp inside a `stairs` box is flat ground to the sim; the ground's shader cuts it into slabs by height |
| **One mesh a set and region** | pieces of 24 x 24 m become one mesh with coarser forms: a sight takes 30 to 60 draws of land |

`python3.13 tools/hd_mesa/build.py [ground decals cliffs ledges stones walls temple bones yard cloth green]` writes `art3d/hd/mesa/` (some six minutes, `QUICK=1` one; `pip install scikit-image` besides the rest).

Keys of its plan beyond the general ones: `strokes` ([skin, half its width, points]: roads, the river's bed), `masonry` and `stairs` (boxes where the edge of high ground is built and its ramps have steps), `free` (boxes where nothing is strewn and no cliff stands), `bare` (no growth), `birds` ([x, y, height, radius, how many]), `blown` ([x, y, height, size]: sand off an edge). Skins: `pan`, `ripple`, `clay`, `gravel`, `rock`, `court`, `bed`, `red`.

Learnt in nine rounds: greyer beds and earth than one thinks; the tops of cliffs never set back more than a metre, or thin fins tear off; pieces read the ground's own sand at the ground's own place, or cliff tops look glued on; bare rock only by its true distance from cliffs; beams and gates thin enough not to hide units; birds smaller than any flyer.

## What still gives it away

1. On some mesas the slope behind a cliff shows bare, with its picture drawn out.
2. The abyss's lowest floor is still a sheet, seen between the shelves.
3. The court's flags repeat every 9 m, which shows where much of it lies open.
4. Statues and columns are simple shapes, well worn; near by they lack a sculptor.
