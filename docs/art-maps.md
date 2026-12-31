# The detailed land

Any map in the cell format, dressed by scripts. Which map wears what is said in two files; the code is the same for all.

- `godot --path . -- map=foundry hd=1` is the board with it (fog, grid, effects, everything). It is used when `hd=1` and `data/land/<map>.json` exists.
- `godot --path . res://scenes/art_map.tscn -- map=moor` opens the same land without sim or fog, for looking at. F5 cost.
- Pictures: `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/shot3d.gd -- map=moor hd=1 pack=0 out.png:56,60` (cell, then distance). **`pack=0` always**, or software rendering takes half a minute a frame.
- Check: `godot --headless --path . -s tests/art_map_check.gd -- map=moor`.

## Making a tileset, in order

`moor` and `mesa` have starters in `data/land/` that already run, wearing the foundry's pictures: change one thing at a time and look.

1. **Ground.** Eight tiles of 6 m, one for each role below. `import textures as T; T.target("moor")`, then write functions like those in `tools/hd_map/textures.py` ending in `T.save("moss", colour, height, rough)`: that gives `art3d/hd/moor/ground_moss.webp` and `_n`. `Tile` has `noise`, `cells`, `stones`. Name them in the theme's `ground`.
2. **Rock.** `import kit, rocks; kit.target("moor"); rocks.bake_rocks("rocks", [(name, rocks.cliff(seed, wide, high), triangles), ...], tone={...})`. `rocks.STONE` lists the colours; `layers` 3 is bedded, 1 is not. Ten to fifteen kinds of cliff, 2.5 to 4 m high.
3. **Props and walls.** `kit.Piece(name)` with `box`, `lathe`, `pipe`, `beam`, `prism`; then `kit.bake("props", [pieces])` after `kit.target`. `kit.material(name, spec)` adds a material, `kit.STAIN` is what grows on things (rust here, moss elsewhere). Look at them with `tools/hd_sheet.gd -- out.png moor/props`.
4. **Theme**, `data/land/themes/<name>.json`: rules for the whole tileset.
5. **Plan**, `data/land/<map>.json`: what stands where on this map.

Put your scripts in `tools/hd_map/<name>/`, with `sys.path` pointing one up, and your art in `art3d/hd/<name>/`. Everything here is shared by three maps: use it, do not change it; if something is missing, say so to whoever keeps it (the `foundry` agent).

`QUICK=1` bakes at half the size in under a minute. A piece is named by file and name: `"moor/rocks/cliff_a"`. Blender: x right, y away from the camera, z up, metres; a piece's front looks at the camera (-y). One sheet of 2048 a file, so put things of like size together.

## The theme

| Key | What |
| --- | --- |
| `ground` | a tile for each role: `earth` (under all), `loose` (gravel, at cliffs and rails), `crust`, `dark`, `rock` (heaped rock), `floor` (lies in whole plates of 1.5 m whose last ones are broken), `paving`, `junk` |
| `lay` | `low` and `high`: role -> [from, to, amount, always] of a slow noise from -1 to 1. `ramp`, `pad` (round halls): a role. `edge`, `ways`: [role, amount] on high ground. `foot`: loose at the foot of cliffs |
| `ground_look` | shader values: `lamp_col`, `wet` (0 to 1, puddles), `puddle`, `plate` |
| `dresser` | a script of its own that extends `view/hd/dresser.gd`, for a land whose rules differ (the moor) |
| `overhead` | pieces one walks under, from 1.6 m up |
| `edges.upper` | the cliff between high and low. `style` `walls`: `modules` (3 m, their edge at z = 0, hanging down 2.35), `short` (1 m), `posts` [lit, plain] at every bend, `lit` (modules with light). `style` `cliffs`: `pieces` [[name, its height], ...], scaled to the cliff's height; `size` across, `depth`, `step` metres apart |
| `edges.rim` | where land falls into chasm or water: the same two styles (`deep` and `deep_post` hang below walls, `fall` is how far cliffs go down), `bank` (a slope into the water) or `none` |
| `edges.rock` | rock that rises: `pieces`, `upper` (second tier), `stones`, `spires` (what stands up: spires, trees) with `spires_many` (chance a cell), `stones_many` |
| `growth`, `growth_many`, `growth_high` | small plants where one walks; keep them under 0.45 m |
| `litter`, `treads` | how many marks lie about, 1 as much as on the test piece; tracks of wheels where people go |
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
- Bright, saturated and glowing things belong where nobody walks. The ground's numbers: docs/art-units.md; `tools/hd_measure.py` measures.
- A whole map builds in 6 to 10 s.

# Foundry

`tools/hd_map/foundry.py` models what only this map has (four sheets: `walls2`, `steel`, `halls`, `lots`), `tools/hd_map/foundry_plan.py` writes its plan. Pictures: [images/art-maps/foundry](images/art-maps/foundry); all twelve sights in `sights.jpg`, what moves in `moving.jpg`, a clip along the chasm in `chasm.mp4`.

Its second paint (`smooth.jpg`) goes with the smooth models: `scenes/art_map.tscn -- map=foundry look=smooth`; the board itself opens the detailed one. The road bridges are a step too bright in it.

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

With 200 units fighting on it: 1040 draws, 1.16 million triangles in view. The land packs to 117 MB of textures. Never measured on a real graphics card.

# The test piece: how near can scripts get?

An experiment: how near to the maps of StarCraft II can scripts get? One piece of 56 x 40 cells, a foundry by a railway: a base on high ground with ore and vents, a ramp, low ground, a chasm with a bridge. Nothing of the three maps is touched.

`godot --path . res://scenes/art_map.tscn -- map=yard`: arrows or a middle drag pan, the wheel zooms, F5 shows the cost, **F6 changes the look** (`-- look=smooth` or `look=detailed`). `-- plain=1` draws the same cells with the land the other maps have, `-- crowd=200` adds an army.

Pictures in [images/art-maps](images/art-maps): `three-*` first (today's land, smooth, detailed, on the same cells), then `smooth-*` and `detailed-*`; `progress` shows the way there.

## Two looks on one land

The owner's complaint was that units look smooth and maps rough. So the same land comes in two looks, each with the units it is made for. Cells, layout, modules and rules are the same.

| | SMOOTH, with today's models | DETAILED, with the HD Archer and Howitzer |
| --- | --- | --- |
| A surface | one tone, one light edge, soft shade | stone, rust and wear, nothing in colour under 0.05 cells |
| Rock | plain cut blocks, a mesh of its own | beds, worn and baked from a fine mesh |
| Ground | few tones, big stones and flags | the rules of docs/art-units.md at half the units' contrast |
| Marks | few, unworn | stains, cracks, rubble |

The Citadel has no HD version, so on the detailed land today's stands there and does not fit.

`tools/hd_measure.py` holds pictures against the rules. Three boxes of open ground, by this tool's own measure (it reads lower than the one in docs/art-units.md, so compare only within the table):

| | today's land | smooth | detailed | wanted |
| --- | --- | --- | --- | --- |
| spread of value within 3 pixels | 0.064 to 0.079 | 0.007 to 0.025 | 0.021 to 0.028 | 0.03 at most |
| value, middle | 0.43 to 0.61 | 0.32 to 0.44 | 0.35 to 0.43 | about 0.3 |
| value, lightest twentieth | 0.63 to 0.84 | 0.39 to 0.52 | 0.49 to 0.58 | 0.45 |
| saturation, highest twentieth | 0.37 to 0.65 | 0.31 to 0.44 | 0.33 to 0.49 | 0.45 |

What was changed from the proposed rules: followed to the letter (blurred at 0.05 cells) the ground looked out of focus, so stones and cracks keep sharp outlines, and only their number and contrast went down. Both looks are still a little lighter than wanted.

### If the unit style changes

- **Settings, minutes, for all maps at once:** brightness and tint (`light` in the theme), stains, dust, grain, number of marks.
- **Scripts run again, an hour or two of looking, for all maps at once:** the ramps and the edge in `kit.py` (`CLEAN`, `clean`, `MATERIALS`, `paint`) repaint every wall and prop on the same meshes. This is how SMOOTH was made: some 100 lines, no wall or prop modelled again.
- **Redone per tileset, a few hours each:** the eight ground tiles, and rock if its shape has to change.
- **Nothing per map:** layout, props, rules and spots stay. That is the answer to "how much is thrown away": hardly anything but tiles and rock.

## How it is made

`python3.13 tools/hd_map/build.py [step ...]` writes all of it (`pip install bpy numpy scipy pillow`). A full bake takes about twelve minutes on 4 cores, `QUICK=1` a minute a set. Never edit the files it writes.

| Step | Writes | What |
| --- | --- | --- |
| `map` | `data/art_maps/yard.json` | the cells, in the format of `data/maps/`, with `bridge` boxes and `paths` |
| `textures` | `ground_*.webp` | eight tiles of 6 m, painted by numpy: stones laid one by one, plates, flags, cracks |
| `decals` | `decals*.webp`, `puff.webp` | 16 marks on one sheet: cracks, stains, treads, scorch, grate, paint, rubble |
| `rocks` | `rocks.*` | blocks laid in beds, melted into one, worn, baked onto a light mesh |
| `walls` | `walls.*` | made cliffs, 3 m a module |
| `works`, `yard` | the same | large and small props |
| with `SMOOTH=1` | `smooth/` | the same sets, painted for the smooth look; `textures_smooth.py` has its tiles |
| `ore` | `ore.glb` | crystals; their light is all in `hd_ore.gdshader` |

`tools/hd_map/kit.py` models with boxes, lathes, prisms and pipes in some 20 materials. Cycles paints soft shadow, worn edges, rust and dirt into a sheet a set, all from the shape. **That bake does more than any amount of modelling.** A new prop is 10 to 40 lines and no painting.

In the game (`view/art_map.gd`, `view/hd/`):

- `land.gd` cuts the ground as `terrain3d.gd` does, heaps rock behind it, and says what lies where: rails want gravel, edges an iron walk, ways between places wear, spots come from a list. `hd_ground.gdshader` blends the eight by height, and iron in whole plates whose last ones are broken.
- `builder.gd` builds cliffs by rule along the outlines, then what is listed in the plan, `data/land/yard.json`.
- `air.gd`: the board's own light (`light3d.gd`) and quality levels, lamps (on the ground from a baked picture, so only units and pieces meet real ones), smoke, gas, mist with slag under it, dust, wires, fans.
- `kit.gd` reads `art3d/hd/` as bytes, packs textures to BC7 and keeps them in `user://`. When a map stands it lets go of what only the one before had (`begin`, `tidy`, called by the dresser): under 120 MB are held, however many maps were open.

### Modules on a smooth outline

Bending modules along the curve looks soft, and cells are not on a grid of modules. So the outline is thinned to straight runs within 0.32 m of the curve, each run gets whole modules stretched to fit, and an eight-sided post stands at each bend: one shape for inner and outer corners of any angle. Beside a ramp the same modules are sheared to its slope. Natural cliffs are chunks set along the curve that overlap, each pushed back until no point of it is over a cell one walks on, or left out.

The sim's cells decide everything, and nothing here changes them. Rock south of ground is kept below the sight line, so that it hides nothing.

## Check

`godot --headless --path . -s tests/art_map_check.gd`: it builds; no point of a piece higher than 0.35 m stands over a cell one walks on (0.12 m of overhang is let through); heights are the sim's; and it keeps to a budget of draws, triangles, lights and textures. Ore and vents are left out of it, as they stand on cells of their own. Low growth is not checked.

Without a graphics card take pictures with `pack=0`: `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/shot_art_map.gd -- pack=0 out.png:22,18`. Software rendering unpacks BC7 so slowly that a frame takes half a minute. `tools/hd_sheet.gd` shows single pieces.

## What it costs

The owner's Mac drew today's land with 200 units in 6.5 ms of GPU at 1600x900. **Neither look has been on a real graphics card yet.** To measure:

- `godot --path . res://scenes/art_map.tscn -- crowd=200 seconds=30` (and with `look=detailed`; `scale=`, `quality=` as on the board) prints frame, GPU, draws and p99. The army stands and breathes, it does not fight.
- `... -- cost=1` takes away one part at a time and prints what each takes: SSAO, glow, shadow, normals, marks, pieces, lamps, smoke, mist, shafts, motes.

Counted, 1600x900, quality high, shadows included, three views:

| | today's land | smooth | detailed |
| --- | --- | --- | --- |
| draws | 161 to 225 | 224 to 309 | 190 to 248 (fewer, one-draw units) |
| triangles, thousand | 233 to 285 | 393 to 514 | 583 to 809 (HD units, no levels of detail) |
| texture reads a pixel of ground | about 25, by the shader's text | 18 on average, 22 at most | the same |
| textures of the land, packed | not counted | 45 MB | 77 MB |

Eight of those reads are the fog of war. Normals are some 2 to 4, and go at quality low, as do the lamps and two of three sheets of mist; medium has 10 lamps, high 22. In software rendering a frame of either look takes some two to two and a half times today's; that says little about a real card, except that pieces, shadow and SSAO weigh most and marks and shafts little.

Packing needs an editor build of Godot: an export has to carry the packed files along. The first start packs for some 20 s.

## Against StarCraft II

At the game's distance it now belongs to the same kind of picture: made cliffs with depth, ground that tells what happened on it, a warm key against cool shade, something behind the edge of the map. What still gives it away, worst first:

1. **Style.** Smooth is a clean toy world of its own, consistent but not StarCraft II's. Detailed is nearer to it, but only two units exist for it.
2. **Hand.** Baked wear is even everywhere. An artist puts the scratch where the cart hits the wall and leaves the rest quiet.
3. **Rock tops** beyond the edge are still strewn evenly, and near rock is soft: its sheet has too few texels for its size.
4. **Repeats.** Five walls and four cliffs show after a while; there would have to be ten to fifteen of each.
5. **The low ground** is brown on brown away from the listed spots.
6. Little moves: smoke, gas, mist, fans, dust. No sparks, birds, swinging hook, blinking lamp.
7. The fog of war is in every shader here but was only ever run fully lifted.

## Bringing it to the three maps

Shared as it is: `kit.py`, all shaders, `land.gd`, `builder.gd`, `air.gd`, decals, puffs, crystals, vents, crates, lamps, and rocks under another tint.

| | What it takes |
| --- | --- |
| `trains` | This is its tileset, in both looks. Its look file (spots, some 60 to 100 listed props, chasm), more wall kinds, and the scene's code moved into `board3d.gd` with the sim's fog, units and picking |
| `nights`, `bell` | A tileset each: 5 to 6 new ground tiles, one new wall family or none, rocks in another shape, 15 to 20 props, water for `nights` |
| Larger maps | Three times as wide: the rules fill them by themselves, listed props do not. Build time grows with the area, so expect some ten seconds and split it, or keep the result |

How long: a look file, a tint or a light is **minutes**. A prop is minutes too. A new tileset is **a day of scripts, not minutes**: the scripts run fast, but every tile and every prop has to be looked at in the game's light and done again, six rounds here. Placing props so that they tell something is the part that no rule did well.

Advice: choose between the two looks by the units one can afford. SMOOTH is ready for all of today's models and could go on the maps now. DETAILED looks richer, but every unit has to be made anew first; mixing the two is the one thing to avoid.

# The mesa

`godot --path . -- map=mesa hd=1`. A desert canyon in late sun: beds of sandstone, an old temple whose bell still hangs in its gate, a dry river, the edge of the land. Pictures: [images/art-maps/mesa](images/art-maps/mesa). Check: `tests/mesa_check.gd`.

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

## The rounds

[On one sheet](images/art-maps/mesa/rounds.jpg): the great ramp after rounds 1, 2, 4 and 6. Each time the three worst things were written down and mended.

| | Worst things | What helped |
| --- | --- | --- |
| 1 | one orange for all; every mesa only a rim; steps were lines across flags | greyer beds and earth, three tables, each step its own slabs |
| 2 | thin torn fins on cliffs; half the canyon black; marks shone in the shade | tops never set back more than a metre; a higher sun, more sky; marks take shade |
| 3 | cliff tops another colour than the land they meet; splinters for stones; raw walls round what is built | pieces read the ground's own sand at the ground's own place |
| 4 | a hall in shards; ledges behind their backing; stones like snails | thinned less far; ledges have a massive bed for a cap |
| 5 | bare rock too loud on ramps where armies walk; slabs lying about; dull light | rock lies there in patches; a lower, more golden sun colour |
| 6 | the river's stones in rows; the abyss cut like paper; pale birds | another size and slant of the tile, a lip of ledges along the edge |
| 7 | cliff tops with cut edges; rings in bare rock; mushy carving; plain stretches east and west | tops nearly level with the land go under it; beds run through the tile; cut half as deep again; ruined floors, a tone for each part of the map |
| 8 | raised swirls on open sand: bare rock leaked over the whole map; no cool colour; the gate's beam hid units; birds as large as flyers | rock only by its true distance from cliffs; turquoise glaze, patina, faded indigo, green by the river's bones; a thinner beam; small birds, off the battle place |
| 9 | the gate and three other things hid ground one walks on; the abyss a flat sheet; slabs with a cut end | the gate at two thirds, the bell still large; [broken shelves, haze between them, rock needles](images/art-maps/mesa/abyss.jpg); a cliff moves away from where the land drops beside it |

[All sights](images/art-maps/mesa/sights.jpg). Played on: [an army](images/art-maps/mesa/army.jpg), a battle ([picture](images/art-maps/mesa/battle.jpg), [six seconds of it](images/art-maps/mesa/battle.mp4)), [fog of war](images/art-maps/mesa/fog.jpg).

## What still gives it away

1. On some mesas the slope behind a cliff shows bare, with its picture drawn out.
2. The abyss's lowest floor is still a sheet, seen between the shelves.
3. The court's flags repeat every 9 m, which shows where much of it lies open.
4. Statues and columns are simple shapes, well worn; near by they lack a sculptor.

**No graphics card has drawn it.** Counted at the game's distance: 60 to 100 draws and 220 to 770 thousand triangles without an army, shadows included. The first opening takes 10 to 17 s, later ones 2 to 7 s.

# The moor

`godot --path . -- map=moor hd=1`. Pictures: [images/art-maps/moor](images/art-maps/moor), `whole` first; `round-*` show the way there.

Its plan and theme are read like any map's. The theme names a `dresser` of its own, `view/hd_moor/moor.gd`, which extends `view/hd/dresser.gd`: the kit's rules had no word for mirrored water, soft growth, drowned wood or peat. Whoever opens a map says `Dresser.of(...)`, which picks the right one.

| In `tools/hd_map/moor/` | Writes to `art3d/hd/moor/` | What |
| --- | --- | --- |
| `ground.py` | `ground_*`, `clouds` | peat, grass, heath, mud, pebbles, rock, flags, litter; soft noise for clouds and mist |
| `decals.py` | `decals` | 16 marks: puddles, ruts, leaves, stones, flags, moss, peat cuttings, roots, bones, a carved ring, a hut's foundation |
| `sculpt.py` | | parts melted into one, weathered, baked onto a light mesh with moss, lichen and wet streaks |
| `stones.py` | `rocks` | slate: cliffs between low and high (`step_*`), behind (`cliff_*`), banks, boulders, menhirs, the vent |
| `ruins.py` | `walls`, `abbey` | masonry, quays, graves; nave, gable, gate, columns |
| `trees.py`, `plants.py` | `trees`, `leaves` | trunks with roots; painted cards for leaves, twigs, grass, reeds, lilies, ivy |
| `yard.py` | `yard` | lanterns, stage, boat, fence, cart, brazier, bell; what lies where one walks: stump, sheaves, sunk cart, firewood |
| `forms.py` | `forms` | four large forms for open ground |

About a minute and a half a set on 4 cores, `QUICK=1` some 20 seconds. `plants.py pieces` after `trees.py`.

What its plan (`data/land/moor.json`) has besides the usual: `spots` name the moor's own tiles (`peat`, `mud` ...), `decals` go by name (`DECALS` in `view/hd_moor/builder.gd`), `paths` are worn, `built` are boxes where edges are masonry instead of slate, `held` [x, y, radius] is kept clear of growth, `wisps` [x, y, how many, how far apart], `crows` [x, y, how many].

What moves: water, mist, wisps, crows, growth, clouds' shadows (`air.gd`), and in one draw call leaves, sparks and moths (`moor_drift.gdshader`). Quality low leaves smoke and drift out.

The slow part (`_build`) is kept with `Cache.keep`: some 7 s the first time, under a second after. A clip: `tools/clip3d.gd`.

By rule: cliffs, banks and quays along every edge; lanterns by busy ways; trees no taller than the sight line to the ground behind them allows; reeds, lilies and drowned wood in water; ruts along the ways.

- **Reflections are real pieces**: what stands by water is drawn once more upside down under it (`moor_mirror.gdshader`), seen through the surface. No second picture of the scene, no screen read.
- The ground's stretches of straw and rust and the drifting shadows of clouds come from one soft texture.
- `overhead` in the theme lists what one may walk under: branches, from 1.6 m up.

Checks: `tests/art_map_check.gd -- map=moor`, and `tests/moor_check.gd` for what only it has.

Large forms on open ground (a lane, a ditch, furrows, a ring; `forms.py`, `forms` in the plan) and `footing_*`, walls worn down to 0.3 m, are what the wide fields have instead of anything that stands: no cell there may be blocked. Between high ground and low the turf ends where one walks no more, and `ledge_*` step down over the whole gap. The fill light from behind touches units only (`air.gd`), pieces lie on a layer of their own.

Measured with `tools/hd_measure.py` on open ground of three pictures: value 0.13 to 0.49, middle 0.24 to 0.34 (wanted 0.18 to 0.45, about 0.3); spread 0.026 at most (0.03); saturation 0.42 at most (0.45). **No graphics card has drawn it yet**, so no frame time is known.

What still gives it away, worst first:

1. The fields are flat in outline: their forms are painted, what stands on them is low.
2. Pale cloud patches in the water have edges a little too plain.
3. The same 16 marks come back, though no large one twice on a screen.
4. The grass tile shows its tufts as a pattern on large stretches.
5. The forest round the edge is still fairly even from high above.
6. Plain models beside it are another style.
