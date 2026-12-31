# A piece of land as good as it gets

An experiment: how near to the maps of StarCraft II can scripts get? One piece of 56 x 40 cells, a foundry by a railway: a base on high ground with ore and vents, a ramp, low ground, a chasm with a bridge. Nothing of the three maps is touched.

`godot --path . res://scenes/art_map.tscn`: arrows or a middle drag pan, the wheel zooms, F5 shows the cost, **F6 changes the look** (`-- look=smooth` or `look=detailed`). `-- plain=1` draws the same cells with the land the other maps have, `-- crowd=200` adds an army.

Pictures in [images/art-maps](images/art-maps): `three-*` first (today's land, smooth, detailed, on the same cells), then `smooth-*` and `detailed-*`; `progress` and `round-*` show the way there.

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

- **Settings, minutes, for all maps at once:** brightness and tint (`TONES` in `view/art_map.gd`), stains, dust, grain, number of marks.
- **Scripts run again, an hour or two of looking, for all maps at once:** the ramps and the edge in `kit.py` (`CLEAN`, `clean`, `MATERIALS`, `paint`) repaint every wall and prop on the same meshes. This is how SMOOTH was made: some 100 lines, no wall or prop modelled again.
- **Redone per tileset, a few hours each:** the eight ground tiles, and rock if its shape has to change.
- **Nothing per map:** layout, props, rules and spots stay. That is the answer to "how much is thrown away": hardly anything but tiles and rock.

## How it is made

`python3.13 tools/hd_map/build.py [step ...]` writes all of it (`pip install bpy numpy scipy pillow`). A full bake takes about twelve minutes on 4 cores, `QUICK=1` a minute a set. Never edit the files it writes.

| Step | Writes | What |
| --- | --- | --- |
| `map` | `data/art_maps/foundry.json` | the cells, in the format of `data/maps/`, with `bridge` boxes and `paths` |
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
- `builder.gd` builds cliffs by rule along the outlines, then what is listed in `data/art_maps/foundry.look.json`.
- `air.gd`: the board's own light (`light3d.gd`) and quality levels, lamps (on the ground from a baked picture, so only units and pieces meet real ones), smoke, gas, mist with slag under it, dust, wires, fans.
- `kit.gd` reads `art3d/hd/` as bytes, packs textures to BC7 and keeps them in `user://`.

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

## The moor

`godot --path . -- map=moor hd=1`. Without `hd=1` the moor wears the plain look as before. Pictures: [images/art-maps/moor](images/art-maps/moor), `whole` first; `round-*` show the way there.

The look is one entry in `DETAILED` in `view/board3d.gd`: `dress(look, map)` before the ground is measured, then `new(ground, look, map)` gives `node`, `materials` (fog lies on all), `land`, `count` and `brings` (ore and vents as the unit view stands them up). The board's fog, picking, units and effects are untouched.

| In `tools/hd_moor/` | Writes to `art3d/hd/` | What |
| --- | --- | --- |
| `ground.py` | `ground_moor_*`, `moor_clouds` | peat, grass, heath, mud, pebbles, rock, flags, litter; soft noise for clouds and mist |
| `decals.py` | `moor_decals` | 16 marks: puddles, ruts, leaves, stones, flags, moss, peat cuttings, roots, bones, a carved ring, a hut's foundation |
| `sculpt.py` | | parts melted into one, weathered, baked onto a light mesh with moss, lichen and wet streaks |
| `stones.py` | `moor_rocks` | slate: cliffs between low and high (`step_*`), behind (`cliff_*`), banks, boulders, menhirs, the vent |
| `ruins.py` | `moor_walls`, `moor_abbey` | masonry, quays, graves; nave, gable, gate, columns |
| `trees.py`, `plants.py` | `moor_trees`, `moor_leaves` | trunks with roots; painted cards for leaves, twigs, grass, reeds, lilies, ivy |
| `yard.py` | `moor_yard` | lanterns, stage, boat, fence, cart, brazier, bell |

About a minute and a half a set on 4 cores, `QUICK=1` some 20 seconds. `plants.py pieces` after `trees.py`.

`data/art_maps/moor.look.json` holds light, `paths` (what is worn), `built` (boxes where edges are masonry, slate elsewhere), `spots`, `flats` (rock kept down for ruins), `held` (kept clear of growth), `listed`, `decals`, `wisps`, `crows`.

By rule (`view/hd_moor/builder.gd`): cliffs, banks and quays along every edge; lanterns by busy ways; trees no taller than the sight line to the ground behind them allows; reeds, lilies and drowned wood in water; ruts along the ways.

- **Reflections are real pieces**: what stands by water is drawn once more upside down under it (`moor_mirror.gdshader`), seen through the surface. No second picture of the scene, no screen read.
- Lamps shine on the ground from a picture, and as lights only on pieces and units.
- The ground's stretches of straw and rust and the drifting shadows of clouds come from one soft texture.

Check: `tests/moor_check.gd` (ten seconds): cells, nothing over 0.35 m inside a walkable cell, branches at least 1.6 m up, budget, fog on every material.
