# The land

The sim's cells decide: no script here changes where one walks. Two kinds of maps:

| | Maps | Built by |
| --- | --- | --- |
| **dressed**, from a plan | moor (painted), mesa (painted), foundry (painted) | `view/hd_painted/painted.gd`, from `data/land/painted/` |
| **by rule alone** | trains, nights, bell | `view/terrain3d.gd`, `scenery.gd`, `props3d.gd`, textures of `tools/ground3d.py` |

`Dresser.of(map, name, look)` picks the right one: the plan `data/land/painted/<map>.json`. The plan names a theme (`data/land/themes/`). The moor is described in [painted.md](painted.md), the maps' layouts in [layouts.md](layouts.md).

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

`python3.13 -m pip install bpy numpy scipy pillow` once. The scripts write `art3d/hd/`; never edit those files. `QUICK=1` bakes at half the size in under a minute.

| Map | Art and plan, all in `tools/hd_map/painted/` |
| --- | --- |
| moor | `build.py`; `plan.py`, from `ways.json` and the crowns |
| mesa | `mesa_stones.py`, `mesa_plan.py`, `mesa_ground.py` |
| foundry | `foundry_stones.py`, `foundry_plan.py`, `foundry_ground.py` |

How they are painted: [painted.md](painted.md). `view/hd_painted/` puts them together and stands on `view/hd/`: `dresser.gd` reads plan and theme, `land.gd` cuts the land and finds its outlines, `builder.gd` sets pieces along them, `kit.gd` reads `art3d/hd/` as bytes, packs textures to BC7, keeps them in `user://` and lets go of what only the map before had. A piece is named by file and name: `"painted/rocks/wall_a"`. Blender: x right, y away from the camera, z up, metres; a piece's front looks at the camera (-y). `tools/piece_shot.gd` shows pieces side by side. `tools/hd_map/puff.py` makes the one sheet that is not a map's.

## The theme

| Key | What |
| --- | --- |
| `art` | the folder of a map's own ground, rock and stones; what grows is shared |
| `edges.upper`, `edges.rim` | the cliff between high and low, and where land falls into chasm or water. `style` `walls`: `modules` (3 m, their edge at z = 0, hanging down 2.35), `short` (1 m), `posts` [lit, plain] at every bend, `lit` (modules with light), `deep` (hangs below), `depth`, `push`, `slack`. Any other style: rock is set by the builder |
| `growth` | turf hangs over the edges |
| `layers` | sets of one name that are set together: brick, iron, brass, what glows |
| `steep`, `under`, `mist`, `haze` | colours: where land drops behind the pieces, of what hangs into an abyss, what the land ends in, the abyss |
| `vent` | what an oil well is made of |
| `light` | as in `view/looks3d.gd`, colours without #; `paint` is the one light of painted things, `tiers` lets wide rock rise a second time |

The plan is written by the map's script; its keys are in [painted.md](painted.md). `flats` are boxes without rock: scenery of kind `ruin` is level by itself, unless named in `rugged`.

## What the rules see to

- The sim's cells decide: nothing higher than 0.35 m stands where one walks (1 m about a camp), walls get thinner or go where there is no room, and chunks of rock are pushed back or left out. What is `listed` is **not** pushed: the check tells.
- Rock stays under the line of sight to the ground behind it. `listed` things do not: a height of 1 covers 0.7 m of ground to the north.
- Bright, saturated and glowing things belong where nobody walks. The ground's numbers: docs/painted.md.

## Keeping it cheap

- **By region.** One MultiMesh a kind, variant and region of 24 to 32 metres; one over the whole map is never culled, and its shadow pass neither. The camera shows about 35 by 25 metres.
- Merge what stands still and shares a material into one mesh a region: a draw call costs more than a thousand triangles.
- No shadow from what is lower than half a metre, or lies flat.
- A light with a shadow of its own costs its surroundings drawn again: the sun alone has one.
- The sun's shadow reaches as far as the camera sees (`view/light3d.gd`): do not set it to a map's size.
- Nothing per cell in `_process`. A map has 28 160 cells: a GDScript loop over them takes about 3 ms.

`Dresser` keeps what it built: `_build()` is the slow part and may make numbers and meshes only, no nodes or materials; `Kept.state(land)` and `Kept.state(builder)` hold it (`Kept` is `view/cache3d.gd` and comes with the parent; do not declare it again in a child, that does not parse). A dresser of its own does the same and names its folder and pieces in `built_from`. **What `_build` draws on and `built_from` does not name comes back old.**

## Modules on a smooth outline

Bending modules along the curve looks soft, and cells are not on a grid of modules. So the outline is thinned to straight runs within 0.32 m of the curve, each run gets whole modules stretched to fit, and an eight-sided post stands at each bend: one shape for inner and outer corners of any angle. Beside a ramp the same modules are sheared to its slope. Natural cliffs are chunks set along the curve that overlap, each pushed back until no point of it is over a cell one walks on, or left out.

The sim's cells decide everything, and nothing here changes them. Rock south of ground is kept below the sight line, so that it hides nothing.
