# A piece of land as good as it gets

An experiment: how near to the maps of StarCraft II can scripts get? One piece of 56 x 40 cells, a foundry by a railway: a base on high ground with ore and vents, a ramp, low ground, a chasm with a bridge. Nothing of the three maps is touched.

`godot --path . res://scenes/art_map.tscn`: arrows or a middle drag pan, the wheel zooms, F5 shows the cost. `-- plain=1` draws the same cells with the land the other maps have, `-- crowd=200` adds an army.

Pictures in [images/art-maps](images/art-maps): `before-after-*` (left: today's land on the same cells), `game-*` (the game's camera), `close-*`, `whole`, `army`, `progress` and `round-*`.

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
| `ore` | `ore.glb` | crystals; their light is all in `hd_ore.gdshader` |

`tools/hd_map/kit.py` models with boxes, lathes, prisms and pipes in 17 materials. Cycles paints soft shadow, worn edges, rust and dirt into a sheet a set, all from the shape. **That bake does more than any amount of modelling.** A new prop is 10 to 40 lines and no painting.

In the game (`view/art_map.gd`, `view/hd/`):

- `land.gd` cuts the ground as `terrain3d.gd` does, heaps rock behind it, and says what lies where: rails want gravel, edges an iron walk, ways between places wear, spots come from a list. `hd_ground.gdshader` blends the eight by height, and iron in whole plates whose last ones are broken.
- `builder.gd` builds cliffs by rule along the outlines, then what is listed in `data/art_maps/foundry.look.json`.
- `air.gd`: sun, fill, lamps, smoke, gas, mist with slag under it, dust, wires, fans, grading.
- `kit.gd` reads `art3d/hd/` as bytes, packs textures to BC7 and keeps them in `user://`.

### Modules on a smooth outline

Bending modules along the curve looks soft, and cells are not on a grid of modules. So the outline is thinned to straight runs within 0.32 m of the curve, each run gets whole modules stretched to fit, and an eight-sided post stands at each bend: one shape for inner and outer corners of any angle. Beside a ramp the same modules are sheared to its slope. Natural cliffs are chunks set along the curve that overlap, each pushed back until no point of it is over a cell one walks on, or left out.

The sim's cells decide everything, and nothing here changes them. Rock south of ground is kept below the sight line, so that it hides nothing.

## Check

`godot --headless --path . -s tests/art_map_check.gd`: it builds; no point of a piece higher than 0.35 m stands over a cell one walks on (0.12 m of overhang is let through); heights are the sim's; and it keeps to a budget of draws, triangles, lights and textures. Ore and vents are left out of it, as they stand on cells of their own. Low growth is not checked.

Without a graphics card take pictures with `pack=0`: `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/shot_art_map.gd -- pack=0 out.png:22,18`. Software rendering unpacks BC7 so slowly that a frame takes half a minute. `tools/hd_sheet.gd` shows single pieces.

## What it costs

At the game's distance, 1600x900, shadows included, the same three views:

| | today's land | this land |
| --- | --- | --- |
| draws | 160 to 225 | 195 to 290 |
| triangles | 233 to 285 thousand | 334 to 464 thousand |
| with some 200 units | 1350 draws, 1.48 million | 1389 draws, 1.62 million |
| a frame in software | 0.64 to 0.70 s | 1.1 to 1.5 s |
| the same with 200 units | 0.97 s | 1.55 s |
| textures | not counted | 77 MB packed, 310 MB if not |
| lights without shadows | | 25 |
| built in | 1.5 s | 1.5 s; 22 s the very first time, while textures are packed |

**No real graphics card has drawn this yet**, so whether it stays far beyond 60 fps on an M3 Pro is not known. In software a frame costs 1.6 to 2.2 times today's; that is a hint about work per pixel, not a prediction. Draws, which the units dominate, hardly grow. If it is too slow, first turn off the soft shading in corners (SSAO), then the eight texture reads the fog of war takes each time a shader asks for it, then glow.

Packing needs an editor build of Godot: an export has to carry the packed files along.

## Against StarCraft II

At the game's distance it now belongs to the same kind of picture: made cliffs with depth, ground that tells what happened on it, a warm key against cool shade, something behind the edge of the map. What still gives it away, worst first:

1. **The units.** Flat colours and big facets on ground with grain, rust and wear: two styles. Land and units have to meet, and the unit style leads (docs/plan.md, Art direction). If units stay as they are, this ground must lose fine grain and contrast.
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
| `trains` | This is its tileset. Its look file (spots, some 60 to 100 listed props, chasm), more wall kinds, and the scene's code moved into `board3d.gd` with the sim's fog, units and picking |
| `nights`, `bell` | A tileset each: 5 to 6 new ground tiles, one new wall family or none, rocks in another shape, 15 to 20 props, water for `nights` |
| Larger maps | Three times as wide: the rules fill them by themselves, listed props do not. Build time grows with the area, so expect some ten seconds and split it, or keep the result |

How long: a look file, a tint or a light is **minutes**. A prop is minutes too. A new tileset is **a day of scripts, not minutes**: the scripts run fast, but every tile and every prop has to be looked at in the game's light and done again, six rounds here. Placing props so that they tell something is the part that no rule did well.

Advice: decide the unit style first. Then put one unit through this same bake (its own sheet, worn edges, soft shadow) on this map and judge the two together, before any second tileset.
