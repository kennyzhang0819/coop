# 3D models

Nine units and three halls, made by scripts in Blender as a trial of 3D against 2D. Pictures: [images/3d-units](images/3d-units), above all `beside-2d.jpg` (each next to its drawing) and `line-up.jpg` (the game's camera at its real size, 1080 lines).

## Building

- `python3.13 -m pip install bpy`, then `python3.13 tools/models/build.py [name ...]`. It writes `art3d/units/<art>.glb` and its lines in `art3d/units/index.json`, a second a model. Never edit those files.
- `godot --headless --path . -s tests/models_check.gd` holds every file to the contract below.
- `xvfb-run -a godot --path . -s tools/models_shot.gd -- sheet out.png howitzer` shows one from all sides and in its clips; `line`, `beside` and `play` (with `clip=walk`) show many. Judge in these, never in Blender: Godot lights and colours differently.

## The contract

- Y is up, a unit is a cell, the origin is on the ground in the middle, the front is +X. Flyers have their own bottom at 0 and the view lifts them.
- Halls do not turn. Their gate looks at +Z, toward the camera, so the view puts them down unturned.
- Up to three materials: `body` and `team` (lit), `glow` (unlit). The colour is in the vertices; `team` is near white there, times its `albedo_color`, which the view replaces per owner.
- **Vertex colours are stored as sRGB**, against the letter of glTF, so whoever loads a model sets `vertex_color_is_srgb` on each of its materials (`view/units3d.gd`, `tools/models_shot.gd`), or it looks washed out.
- One mesh on one skeleton: 2 or 3 surfaces, 6 to 18 bones.
- Units have `idle`, `walk`, `attack`, `death`; halls `idle` and `death`. The Howitzer has `set` (play it backwards to pack up), `s_idle` and `s_attack` too. The Dew Lens's `attack` loops, as its beam goes on.
- glTF has no loop flag: the view sets `loop_mode` from `index.json`.
- `index.json`: `height`, `wide`, `air`, `stride` (cells one `walk` covers: play it at speed / stride x its seconds, or feet slide), and per clip `seconds`, `loop`, `hit` (when the blow or shot falls, `hit2` the second).
- Trains (`battle_bus`, `freighter`) have `idle`, `walk` and `death`, no `attack`. They look along +X and stand on the rails, not on the ground: the rails' heads are 0.35 up and 0.72 from the middle (`RAIL`, `GAUGE` in `blight_town.py`, as in `view/scenery.gd`). `long` in `index.json` is the length from coupling to coupling (5.6 and 4.8): put the middles half of both apart and they touch. `stride` is one turn of the wheels.
- The Hex Warlord has `cast` too, the Old Bell `ring` (three strokes, a wave of light with each).
- A bone named `tip` is where shots leave; the Thornblade's is the end of its blade, the Rhino's the end of its horn. The Wolf and the halls have none.

## The kit (`tools/models/kit.py`)

A `Part` is one shape in one ramp of five tones on one bone. A `Model` gathers parts, bones and clips.

| Shape | For |
| --- | --- |
| `hull(points, both=True)` | the block round some points, bevelled: armour, helms, heads. The most useful one |
| `tube(path, radii)` | limbs, horns, trunks; `ridge` flutes it like bark |
| `lathe(profile)` | barrels, wheels, towers |
| `slab(outline, depth)` | plates, blades, banners |
| `leaf`, `tuft`, `dome` | leaves, fur, petals, whole crowns laid like tiles |
| `fuse(parts)` | melts tubes into one skin, with weights blended at the joints: beasts' bodies |
| `rock`, `box`, `both` | boulders, blocks, the mirror image (`.L` to `.R`) |

A clip is a function of t from 0 to 1 giving each bone a turn in degrees, a move and a scale. All bones have the model's own axes: turning about y by a negative angle swings a leg forward or lifts a gun. `step` is a leg in a walk, `curve` a value through keys, `mix` adds poses.

What makes it look painted is done for every part in `Model._mesh`: the tone comes from how far a face looks up, from soft shadow measured with rays (28 a corner), and cut edges take the ramp's lightest tone. So there are no textures.

## The Blight and the missions' things

`blight_units.py` and `blight_town.py`. What makes all of it one side: rotten yellow-green skin, violet growth on every back and roof with a violet light in it, broken bone, eyes as red slits, the team's colour in torn cloth over the shoulders. From above it is the growth and the cloth that tell it from the three player factions, on grass too. The Bloater alone glows amber: it bursts. Acid green is for what it throws and for lit windows.

Shambler and Slinger come by the hundred: 1000 and 1200 triangles, 8 and 10 bones, no elbows or knees.

Pictures: `blight-beside-2d`, `blight-line`, `blight-walk`, `blight-attack`, `blight-death`, `blight-crowd`, `blight-town`, `blight-train` in [images/3d-units](images/3d-units).

`models_shot.gd` has softer light than the game: pale things (the bell's marble) burn out on a real map, so look at them there too.

## What was learnt

1. Look at the 2D drawing first and list its five features. Those are the model; leave the rest out.
2. Seen from above, a head, a back and shoulders are the unit. Heads a fifth too big are right, and the team's colour belongs up there.
3. Flat things (blades, bows, wings) must lie rather than stand, or from above they are a line. The Dew Lens's hoop lies for the same reason, though it stands in 2D.
4. Bevel everything that was made by hands, with the edge lit. It does more than any detail.
5. Dark ramps look better than they seem in the numbers: at first all came out as pale toys.
6. A light needs a white core in a coloured rim, as two shapes; one gradient over few points shows nothing.
7. Many like plates in rows make a roof. Vary size, turn and tone.
8. Parts that move apart (a barrel that slides out) need something in between that is hidden at rest.
9. Shapes that stick out far decide `wide`; the body has to fit `r`, weapons and tails may reach over.
