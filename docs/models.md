# Units as models

Every unit and house is made by a script. Three kinds of body, and the view takes the best there is ([painted.md](painted.md) says who has which):

| | Made by | Lies in | |
| --- | --- | --- | --- |
| **painted** | `tools/models_painted/<name>.py` over the HD script | `art3d/units_painted/` | the look of the game |
| **HD** | `tools/models_hd/` and a folder a faction: `models_hd_beasts`, `_plants`, `_blight` | `art3d/units_hd/` | a stand-in, and the source of the painted shapes and clips |
| **simple** | `tools/models/` | `art3d/units/` | a stand-in |

`view/hd.gd` loads the first two, `view/units3d.gd` the third and decides. `Units.facts_of(art)` is what is known of any: height, stride, clips.

## Building a baked unit

One command a unit, about a minute: `python3.13 tools/models_hd/build.py archer`. Once before: `python3.13 -m pip install bpy numpy scipy pillow embreex scikit-image xatlas`, and `godot` on the path (or `GODOT=`).

It bakes, compresses, makes the levels of detail and writes to `art3d/units_hd/`: `<name>.glb` (mesh, bones, clips), `.json` (facts), `.lod` and three `.dds`. About 5 MB on disk, 3 MB on the graphics card. Never edit those.

- `draft`: half the size and few rays, 10 to 15 s, for looking at shapes. `fast`: keeps the pictures, only mesh and clips. If shapes changed, build whole.
- `to=/tmp/x`: somewhere else; the picture tool finds it with `from=/tmp/x`.
- `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/unit_shot.gd -- out.jpg wolf close strip=walk game`: pictures of any unit; its header lists the rest. `game` is real size at the game's camera, and is the one to judge by.
- `godot --headless --path . -s tests/hd_check.gd -- wolf`: the contract.
- `paint`: the painted look.

## The contract

- Y is up, a unit is a cell, the origin is on the ground in the middle, the front is +X. Flyers have their own bottom at 0 and the view lifts them.
- Halls do not turn. Their gate looks at +Z, toward the camera, so the view puts them down unturned.
- A simple model has up to three materials: `body` and `team` (lit), `glow` (unlit). The colour is in the vertices; `team` is near white there, times its `albedo_color`, which the view replaces per owner.
- **Vertex colours are stored as sRGB**, against the letter of glTF, so whoever loads a model sets `vertex_color_is_srgb` on each of its materials (`view/units3d.gd`), or it looks washed out.
- One mesh on one skeleton. Simple: 2 or 3 surfaces, 6 to 18 bones. Baked: one surface, up to 20000 triangles (small units 6000 to 9000), 4.5 MB of pictures.
- Units have `idle`, `walk`, `attack`, `death`; halls `idle` and `death`. The Howitzer has `set` (play it backwards to pack up), `s_idle` and `s_attack` too. The Dew Lens's `attack` loops, as its beam goes on.
- A second form (`pre: "s_"` in `data/units.json`) adds `set`, `s_idle`, and `s_attack` and `s_walk` where it fires and walks (then `s_stride` in the index too). The Skyhawk's `set` begins at the height of a flyer and ends on the ground with its legs out: the view brings the node down to the ground while it plays.
- Clips only some have: `work` (Mechanic, Ore Beetle, and houses while something is in their queue; a loop; a wheel has to go all the way round in it), `hatch` (the egg, `hive_egg`), `heal` (Ambulance, a loop), `cast` (Cruiser, the colossal shot at `hit`), `open` (Pod). The Cruiser's `attack` loops. The Guard Tower attacks, and its bone `head` can be turned to its target.
- `tests/models_check.gd` reads from `data/units.json` which clips a model needs.
- glTF has no loop flag: the view sets `loop_mode` from `index.json`.
- The facts (`index.json` for simple ones, a `.json` beside each baked one): `height`, `wide`, `air`, `stride` (cells one `walk` covers: play it at speed / stride x its seconds, or feet slide), and per clip `seconds`, `loop`, `hit` (when the blow or shot falls, `hit2` the second). The sim does the damage the moment a weapon is ready; a blow whose `hit` is later than 0.3 s is therefore begun ahead, by what is left of the cooldown (`view/ahead3d.gd`, `tests/bosses_check.gd`).
- **An ability may have a clip that bears its name** (`stim_heavy`, `snipe`); without one `cast` is played. A set form has its own if there is one with its `pre` before the name (`s_load` of the rooted Seed Gate), or it would fall out of its pose. Who waits for it (channel) plays it so that `hit` falls as the wait ends, a loop goes round till then. `upper` in its facts names a bone: then the clip also plays over walking and shooting, on that bone and all that hangs from it (`view/layer3d.gd`). Its effect is `cast_<ability>` in `view/fx_humans.gd`, or a file like it for another faction. `tests/casts_check.gd` tries each.
- **A body may show how full of energy it is** (`view/fills3d.gd`, the Dew Still): `"fills": {"turn": [bones], "with": "shine", "any": [bones]}` in the facts. The bones of `turn` come one after the other, `with` grows with all of it and flares while it gives, those of `any` are there unless it is empty.
- **What a body bears may ripen with a cooldown** (`view/ripe3d.gd`): `"ripe": {"bone": "seed", "of": "nova_ball", "from": 2.3, "sinks": 0.34}` in the facts. The bone is gone at the clip's `hit`, a bud after `from` seconds, and whole when the ability is ready again; leave its size alone in that clip.
- What an animal does by itself (`view/habits3d.gd`): `born` plays once as it comes into the world; `attack2` takes turns with `attack` and hits at the same second; `"look": {"neck": 0.4, "head": 0.55}` in the facts lets these bones go ahead into a turn and watch whom it is after. `"dug": true`: under the ground it is shown as it is, with its heap of earth (bone `dirt`), not as a blue ghost.
- **Change into a kind with another picture** (Buggy, Flamer): the clip bears the ability's name and ends in the other one's first `idle` picture.
- **`RESET`**: a cross-fade is filled up with a little of the bones' rest. If the rest is no pose of the unit's, as with a machine that is built open and worn folded, parts flash; then give it a clip `RESET` of how it stands, and `Hd._stance` makes that the rest.
- `"stays": true` in the facts: a house that breaks in the clips `crack` and `breach` and whose rubble stays after `death` (`view/breaks3d.gd`); it has no coarser meshes, or its teeth and banners would go. `"fronts": true` turns it to `u.face`. `fires` are two places where flames belong, once it is cracked and once it is broken.
- `ruin`: of a wall that breaks in stages (Bone Hedge); it is not played but shown at the share of health that is lost. `"quarters": true` in the facts turns a house by quarters, by its id.
- `leap`: whoever walks over cliffs (`cliff` in `data/units.json`) plays it as the ground steps up or down under him. `carry`: the walk of a worker with a load.
- Trains (`battle_bus`, `night_mail`, `freighter`) have `idle`, `walk` and three deaths, no `attack`. They look along +X and stand with their flanges at 0; `RAILS` in `view/units3d.gd` lifts them onto the rails, which lie 0.72 from the middle (`GAUGE` in `tools/models_painted/blight_rails.py`, as in `view/scenery.gd`). `long` in their facts is the length from coupling to coupling (5.6 and 4.8): put the middles half of both apart and they touch. `stride` is one turn of the wheels. When a whole train falls they play `wreck` (the cars `wreck`, `wreck2`, `wreck3` in turn), [the set piece](images/units/derailing.jpg), without travel along the track, which `view/fx_trains.gd` adds. Loose parts with bones of their own: `stone0` to `stone2`, `plateL`, `plateR`, `bell`, `rod`, `wheelC` on the engine, `box0` to `box3` with `boxlid0` ... on a car; `gash` is the hole in the boiler, `bud` the lamp, which goes out last.
- An `attack` with `upper` in its facts goes over `walk` too, for who fires from a turret as he drives (Rover): name a bone under `turret`, not `turret` itself, which the view turns.
- `MOODS` in `view/units3d.gd`: while a buff lasts, clips with its letter before the name are played instead (`l_idle`, `l_walk`, `l_attack` while the Rover is locked on). `stagger`, if there is one, is played while a unit is stunned.
- `Pose.reach` in `tools/models_hd/model.py` used to turn a limb over when it was folded past a right angle. Mended; still baked with the fault, to be built again with `fast` (clips only) when their makers pass by: Dire Wolf and Moor Wolf `walk` (left hind leg), Nurse Bee `born`, `tumor`, `death`, `death3`, Snapper `born`.
- Burrowed (Snapper, Croc) `set` digs in. The heap of earth is a bone `dirt` that is tiny in every other clip; a part with `ghost=True` throws no painted shade. The Whip Worm has its clips with and without `s_`, as data/units.json gives it that prefix; `set` lets it rise out of the ground. The view turns it and the Dart Nest whole, toward whom they shoot.
- **A clip leaves out bones that do not move in it**, and Godot leaves those as the last clip had them: a wolf that stops keeps his legs in mid-step. Set `deterministic = true` on the AnimationPlayer, then they go back to rest.
- The Maggot is no kind in data/units.json; it is a model for the larvae round a den.
- The Hex Warlord has `cast` too, the Old Bell `ring` (three strokes, a wave of light with each).
- A bone named `tip` is where shots leave; the Thornblade's is the end of its blade, the Rhino's the end of its horn. The Wolf and the halls have none.

## Making a baked unit

**Where.** `tools/models_hd/` is the kit: use it, do not change it (ask instead, or keep what you need beside your units). A faction has a folder of its own, `tools/models_hd_beasts/`, `_plants/`, `_blight/`, with a file a unit: `wolf.py` holding a function `wolf(textures=True)` that ends in `m.build(textures)`. `build.py wolf` finds it. Nothing has to be registered anywhere, so nobody meets in one file.

**The contract** is that of the chapter above: Y up, a unit is a cell, on the ground in the middle, front +x (in the scripts z is up). Clips `idle`, `walk`, `attack`, `death`, and `death2` if you can; `hit=` seconds on every attack; `m.info["stride"]` cells a `walk` covers. A bone `tip` where shots leave, `tip2` for a second barrel. It is read as the shot goes off, before any recoil. `fades=[from, to]` on a death: colour and light go out of the body between those seconds (`life` in the shader). At most 20000 triangles, for small units rather 6000 to 9000; one surface; 4.5 MB of pictures.

**In this order.** Big shapes in `draft`, until the outline reads at the game's camera. Then values: which third is light, which dark. Only then detail. Then clips. After each round the three worst things.

### Something soft: the worked example

`tools/models_hd/example_soft.py`, 130 lines from nothing to two clips, uses all of what follows. ![What comes out](images/models/example-soft.jpg) It shows the way, not the standard: a unit wants a better idea of its shape.

1. **Clay** (`soft.py`): `Soft(blend)`, then `tube(path, radii, bones)` for limbs and trunks and `egg(at, radii, bone)` for muscles, skulls and bellies; `cut=True` takes away. They melt together, and the weights at the joints with them. `blend` is how far apart they begin to: 0.09 for a belly, 0.02 for a jaw that must stay apart.
2. **Sculpting**: `part(skin, tris, sculpt=fn)`, with `fn(p, n)` a height a point from `crease` and `ridge` along paths, `swell`, `wrinkles` (say `where`), `lumps`. A few long forms that lead the eye; folds only where skin folds.
   Cloth and crusts lie on clay with `Soft.drape(skin, over, region, tris, folds=fn)`: the body's skin lifted a little, only where `region(p)` is below 0. `bell(rings)` under it makes a hem hang free. The Archer's hood and mantle (one piece), the Mechanic's apron, scarf and cap are made so, the way the Brute's rag is. `snap(points)` finds places on the skin for stitches and studs, `hit(points, way)` where a line from outside meets it.
   Plates sit in a body with `Soft.fit(plate(...), out, up, at, rx, lift=)`: the flat plate is beaten onto the clay and keeps its outline, its thickness and its clean edges. So a man is made: one body of clay (`suit()` in `archer.py`, `clothes()` in `mechanic.py`, `suit()` in `sapper.py`), plates beaten onto it, cloth draped over both. Few, large folds: twelve small ones look like bark.
3. **Skin**: one or more of the stuffs below, mixed by any rule with `lay(a(c), b(c), where)`; `c.P` and `c.N` are each texel's place and normal, `c.noise` and `c.streak` (along the grain) its noise.
4. **What grows on it**: `scatter` strews places, `coat` lays copies of a tuft on them along the grain. Copies cost triangles but no texture. `seat(part, near)` finds the skin under an eye, ear or horn: without it they end up inside.
5. **Clips**: `stride_foot` gives a foot that does not slide, `reach` puts it there, `turn` and `move` the rest, `hang` lets tails, ears and cloth trail by themselves.

| Stuff (`paint.py`) | For |
| --- | --- |
| `fur(col, tip, root, below)` | hair along the grain; `team=1` for a mane in the owner's colour. For the outline add `lock`s |
| `hide(col, dark, below, size, veins, spots)` | bare skin, folds and pores |
| `flesh(col, dark, sore, rot, wet)` | the Blight's: sores, wet hollows |
| `bone`, `shell(col, dark, rings, gloss)` | tusks, horns, skulls; carapace and scales (on a `plate`, rings follow its outline) |
| `bark(col, dark, size, depth, moss, glow)`, `moss_` | trunks and roots; light in the cracks if wished |
| `foliage`, `petal` | on `leaf(length, width, bend, fold, curl, teeth)` |
| `steel`, `gold`, `raw`, `leather`, `cloth`, `rubber`, `light`, `ink` | what is made; `light` shines |

![The stuffs, on lumps](images/models/stuffs.jpg)

Seen on lumps: behind flesh twice, shell, bone, scales; bark, bark with moss, with light, moss, hide; in front leaves and petals.

| Shape | For |
| --- | --- |
| `Soft`, `lock`, `leaf`, `horn`, `claw` (`soft.py`) | what lives |
| `plate(outline, ...)` | armour, scales, shields: bent by `rx`, `ry`, folded by `keel` |
| `limb`, `loft`, `sheet`, `strap` | soft tubes, any closed or open skin, bands |
| `block`, `box`, `slab`, `lathe`, `ball`, `rivet` | what is made |

What a `Part` can be told with `set(...)`: `dens` (more texels a cell: 1.3 for a face, 0.5 for what is hidden), `use` (how much it is worn, a number or `f(points)`: paws, a snout, the rim of a shield), `through` (light through leaves, ears, wings: 0 to 1), `ghost` (throws no baked shade: what moves away), `alone` (takes none: what slides out). `add` melts hard parts into one; `lo=False` only bakes them on. `both` mirrors, and shares the texture; so does `copy().set(twin=first)`.

`Model(name, faction, size=1024)`: the size of the pictures. 512 is enough for what is smaller than a cell, 2048 only for a hall.

### Mistakes already made

- Small detail with strong contrast: the first fur looked like planks, the first weave flickered. The stuffs are tuned now; if something is too weak near by, look at `game` before making it stronger.
- Everything equally light. From above a unit needs one light mass, one dark one, and the owner's colour on top.
- Eyes, ears and horns lost inside the clay: `seat`.
- Thin things that stand upright (a bow, a blade, a wing) are a line from above: lay them over.

## How it works

| File in `tools/models_hd/` | |
| --- | --- |
| `shapes.py` | Every shape is made twice from one description: `lo` for the game, `hi` to bake from. `plate` (armour from an outline, bent, folded, with a rim), `limb`, `sheet` (cloth), `lathe`, `strap`, `block`, `slab` |
| `bake.py` | uv, packing, and rays from the low to the high version: place, normal, soft shade and light from above for every texel |
| `paint.py` | Skins (`steel`, `gold`, `leather`, `cloth`, `rubber`, `light`) with trim, rivets, engraved lines and seams as heights; then `finish` lays painted light, dirt, rain and dust over everything; edges wear where they stand out into the open, most where the part is used |
| `model.py` | Bones, clips, the file. `Pose.reach` puts a hand or foot where it belongs, `hang` lets cloth, pouches and aerials trail by themselves |
| `soft.py` | Clay that melts together, sculpting, fur, leaves, horns |
| `pack.gd` | Compression and levels of detail |

- One surface and one material a unit, so one draw and one more for its shadow. `view/hd.gd` loads it, `unit_hd.gdshader` or `unit_painted.gdshader` with `unit_ink.gdshader` draws it.
- Three pictures beside the `.glb`: `_a` colour, with the owner's mask in alpha (BC7); `_n` normal (BC5); `_m` at half the size: soft shade, roughness, metal over 0.5 and light that comes through under it, light (BC7).
- Two coarser meshes share the points of the full one. Godot takes them once a pixel covers 0.011 and 0.03 cells, that is about at the game's distance and when zoomed far out. The coarsest of a unit is cut to 1500 triangles by leaving out its smallest loose parts; houses are not cut, or they would lose roof and head. To make only these again, without baking: `godot --headless --path . -s tools/models_hd/pack.gd -- art3d/units_painted <name> ...`.
- `death2` is a second death, picked by the unit's number. `hit` of the Archer is 0.14 s: he draws first.
- Bones named `tread...` step from picture to picture instead of gliding (`Hd._steps`), or treads would run back at each link.
- The board has no reflections, and metal without any is black, so the shader brings a small sky of its own.

Baked with Embree directly: this way every texel's place, normal and position on its own plate come back as arrays, and trim and wear are painted from them. Only packing and tangents are Blender's.

The view plays `set`, 2.7 s as in the rules, when a Howitzer digs in, and backwards when it packs up (in the game).

## The Beasts

`tools/models_hd_beasts/`: wolf, quillback, rhino, moth, ore_beetle and great_den, a file for the shape and one for the moves each. All six are built with `build.py <name>`.

| | The one idea |
| --- | --- |
| Dire Wolf | its own ribs have grown out through its back; one broke and never healed |
| Quillback | a sunburst of quills behind a golden digger, a mask of bone grown over its face |
| Rhino | a horn as long as its shoulder is high, a back of slates, a flag on a rib |
| Brood Moth | wings that stare back, a belly hung with glowing young; the shot is one of them |
| Ore Beetle | a head that is a shovel, ore glowing in its shell |
| Great Den | something in the dark looks out of it; ribs through the roof as on the wolf |

What `beasts_kit.py` adds to the kit:

- `Clay`: lumps, muscles and boulders as one distance field, each with its bone and the way its hair runs. `part` cuts the left half out as the game mesh, unwraps it by limb, and mirrors it; normals come from the field, so the middle line does not show.
- `Clay.fur`: 2000 to 3500 clumps of hair laid along that flow like tiles, as real shapes, and baked. `lock` is a clump for the outline, in the game mesh.
- A skin may be `calm`: light then lies on the mass and not on each hair. Without it fur is salt and pepper from the game's distance.
- `beasts_gait.py`: feet led by their toes, one function for a foot in any gait, bodies that roll over on the ground.

**Three deaths**: wolf and rhino topple (`death`), are blown apart (`death2`) or burn (`death3`). Clay is not torn: what flies is what was stuck on, each on a bone of its own, the ribs and jaw of the one, the slates and great horn of the other. The rest have two, picked by number. A flyer says in `m.info["down"]` at which second of its `death` it meets the ground: the view lets it fall just so long.

What was learnt:

1. Fur needs shapes, not a texture; and then two thirds of its contrast taken out again.
2. The Quillback's quills stood all over its back, with three bands each. Alone it was the best picture so far, ten together were noise. Fewer rows, broader quills, one band and a bare golden front half cured it; and since pale shafts still looked like flowers in blue, they are now dark at the root and tan above. Judge packs before details.
3. What hangs over a moving leg (a mane) must be a `ghost`, or its painted shadow stays on the leg.
4. A horn whose path runs along its `up` turns inside out there; `horn` picks the axis by itself.
5. A dark mouth is not seen from above unless it has a black floor, and eyes in it have to lie at the sill and look up.
6. `ball(1).scale(...)` takes as much of the picture as a ball a cell wide, and everything else turns soft. `egg` does not.

## The Plants

Six of them: Thornblade, Ironbark, Dew Lens, Sun Reed, Root Mole and the hall, Bloomwood. Scripts in `tools/models_hd_plants/`, a file for shapes and one for clips each, and what they share in `plants_kit.py`.

| | The idea one remembers |
| --- | --- |
| Thornblade | a cloven seed for a helm, lit from within, between two horns; his blade is a leaf of light |
| Ironbark | a hollow log with a forge in it, under foliage cut in tiers (painted anew: [painted-plants.md](painted-plants.md)) |
| Dew Lens | a drop as large as a man that nothing touches, a wreath that turns round it |
| Sun Reed | a sunflower whose heart is a sun, on four reeds |
| Root Mole | a seed that has just sprouted: two halves of its coat on his back, the sprout between |
| Bloomwood | a heart-shaped door with a hearth behind it, under five clouds of blossom (made anew: [painted-plants.md](painted-plants.md)) |

**What makes them one side.** Dark bark in strands, polished husks with a pale rim, ivory thorns, few large leaves with veins, amber light in seeds and sap. The owner's colour is always on leaves or petals that lie flat on top.

`plants_kit.py`:

| | |
| --- | --- |
| `Limb`, `grown` | roots, trunks and arms melted into one body; only the high version has bark, whose strands wind round each limb. The marched shape is kept in the temporary folder, so a second draft is quicker |
| `follow`, `chain` | weights by the nearest bones, and along a leaf with several |
| `leaf(path, wide, out)` | leaves, petals, husks and blades along a path. Skins for it: `leafy` (`team=1` for the owner's), `heartwood` (rim, cut line, `sap` light in it) |
| `seed` | a pod with a lit cleft: the faction's face |
| `cushion`, `blossom` | a tier of foliage: a dome with leaves baked on, and real ones round its rim; flowers |
| `thorn`, `vine`, `stem`, `sappy` | the rest |

- The Bloomwood's pictures are 2048 (8 MB on the card), and its full bake takes five minutes; the others one or two.
- What shines is painted a step darker than seems right in `unit_shot.gd`: the map's light bleaches it. The Dew Lens needed that twice.
- In the withering deaths (`death`) colour and light go out: `fades` in the clip's facts says from and to which second, and the view does it.
- `tests/plants_check.gd` looks after the charge in a running board. The drop of the Dew Lens is turquoise like its beam: in blue it was lost among the owner's leaves.
- The Thornblade has a clip of his own, `charge`: `view/units3d.gd` plays it instead of `walk` while the buff `charging` is on him. `stride` stands in the clip's own facts.
- The Bloomwood's gate looks along +Z (-y in the scripts). Seven petals fall in its `idle` for ever, each a bone.

## The Humans

`tools/models_hd/` itself holds them.

| Unit | Triangles | Clips beside the four | Shots |
| --- | --- | --- | --- |
| Archer | 10.4k | `death2`, `death3`, painted `stim` | `tip`, 0.14 s |
| Sapper (painted 11.3k) | 10.1k | `death2`, `death3`, painted `stim_heavy` | `tip`, 0.17 s |
| Howitzer | 15.2k | `death2`, `death3`, `set`, `s_idle`, `s_attack` | `tip`, 0 s |
| Skyhawk (painted 7.8k, a hawk) | 6.6k | `death2`, painted `death3`, `s_death2`, `set`, `s_idle`, `s_walk`, `s_attack`, `s_death` | `tip` then `tip2`, 0 and 0.2 s; landed both at once, from the guns |
| Mechanic (painted 10.5k) | 11.5k | `death2`, `work`, painted `death3`, `carry` (the walk with a load) | hits at 0.2 s |
| Citadel | 11.4k | `idle` and `death` only | pictures of 2048, 12 MB |

- `men.py` holds what men share: the rig, a run, two ways to die, holding a tool with both hands, plated boots, tubes of armour.
- Units turn instead of jumping round. Who has a turret is said by the sim (`turret` in `data/units.json`, degrees a second) and where it looks by `world.aim_of(u)`; a model shows it with a bone named `turret` that carries all that turns with the weapon, `tip` and `tip2` too, and turns about the upright axis. The hull looks where it drives. The Howitzer, the Buggy, the Rover, the Thunderer and the Auto-gun have that bone, the Guard Tower one named `head`. **Still wanted on: Ironbark (the trunk with its arms), Sun Reed (the head).** Until then these turn whole to their target while they stand, and a turret that turns on the move is not seen. (`_steer` in `view/units3d.gd`, which finds the bone by its name.)
- A landed form may have deaths of its own: `s_death`, and `s_death2` and `s_death3` by what killed it.
- `m.zoom` makes a finished unit larger, its clips and stride with it.

**Blown apart**: `death2` of Archer, Sapper and Howitzer, for shells. `tear(p, s, torn, [(bone, velocity, spin, height, how it lies)])` in `model.py` throws the pieces. Clay stretches when bones part, so either the limb ends in a piece of its own, a ball in the joint (the Archer's gloves and boots), or the clay in a closed tube of armour hangs on a `flesh.` bone that stays behind, shrunk into the stump (the Sapper). `wound(at)` paints a red core with an end of bone, `torn(radius)` a hole in metal that still glows, both only where the whole body hides them: in the socket of a joint, inside a tube, under the turret.

Steel (`STEEL`, `STEEL_PALE`, `STEEL_DARK`) is dark and warm: pale blue steel outshone the owner's colour.

## The Blight

`tools/models_hd_blight/`: a file a unit and one for its clips, and what they share.

| File | |
| --- | --- |
| `blight_sculpt.py` | `Clay`: tubes, eggs and holes blended in a grid, then cut out fine (to bake from) and thinned (for the game). Which lump a point lies next to gives its bones. `mould` makes a part of it, `drape` lays cloth on it that follows its form, `crystal`, `spur` (horns, ribs, claws), `lace` (stitches) |
| `blight_skins.py` | `hide` with wounds, seams and the bruise round the growth; `growth`, `ember` (light), `bone`, `rust`, `stone`, `timber`, `shroud` |
| `blight_moves.py` | feet and hands that go where they are put (with a `reach` of its own: the kit's turns a limb about its length when it folds past a right angle), a twist shared by hand and forearm, `fly` for pieces torn off |

What holds them together: dark green-grey hide with calm places in it, a violet growth out of the back that is the brightest and most saturated thing on them, torn cloth in the owner's colour on the side seen from above, pale bone at the head. Each carries something of its own grave.

A third death, `death3` (burnt): who has all three dies by what killed him (`units.how`, set by `fx_hd.gd`): blown apart by `death2`, burnt by `death3`, else `death`. With two the unit's number picks.

| | The idea | |
| --- | --- | --- |
| Brute | carries his own headstone on a beam and drags it behind him | |
| Shambler (`basic`) | what grows out of his back arches over his head and lets a light dangle before his face: the corpse hangs from it like a puppet, and is pulled out of the ground by it | three looks from one file (`basic.py`, `_2`, `_3`), a habit each when they stand: the drowned one bats his light away; the hanged one, a sack over his head, is hitched up by his strings; the split one shoves his fallen head back. All must have the same clips, seconds and stride |
| Runner | on all fours, on blades of bone; a rod grows from its neck and holds the light a hand's breadth before its nose: it runs because it never gets there | `walk` is a gallop of 1.9 cells; standing, it snaps at the light; `death` goes head over heels in the direction it ran |
| Dread Hulk | a hill that walks: a graveyard has grown together on his back; he leans on the bell that tolled for all of it, and drags it | up to 25000 triangles and pictures of 2048 (`BIG` in `tests/hd_check.gd`). The chain is five bones strung between fist and bell (`hang_bell`). The blow falls at 0.62 s; at flyers he spits (`attack_air`, 0.3 s) |
| Ghoul | its wings are its own winding sheet, stretched over the fingers of the growth; the corpse hangs below on strings and swings after | no HD script: shapes and clips are `tools/models_painted/ghoul.py` and `ghoul_moves.py`. `sail` is what flies, `chest` hangs from it; `rise` begins 3 m below itself, in the ground |
| Bloater | he has swallowed the light that led him: the stalk runs down his throat, his belly glows with what else he ate, two barrel hoops hold him together | `tools/models_painted/bloater.py`, `bloater_moves.py`. Belly, chest, arms and legs are closed pieces, so that nothing stretches when he bursts, and all his deaths are bursts. `close`: a walk played from 3.5 cells off whom he is after (`CLOSE` in `view/units3d.gd`), swollen, arms in the air: the warning |
| Slinger (`basic_b`) | an old soldier in a kettle hat; his growth stands behind him like the arm of a catapult, and what he throws is his own light; another grows | `tools/models_painted/basic_b.py` on the Shambler's body. His shot is there after 0.2 s, so his `attack` begins with the throw (0.13 s) and ends with the stalk bent back for the next one; the Ghoul's likewise |
| Hex Warlord (`orc_warlord`) | the others follow one light, he is led by six: they hang from a chandelier's wheel that his growth holds round his head like a crown | `tools/models_painted/orc_warlord.py`, `orc_warlord_moves.py`. Bones `wheel` and `light1` to `light6`: his `attack` throws `light6` and turns the wheel on by 60°, so that it ends as the next one begins; `cast` whirls it |
| The Bellbreaker (`bellbreaker`) | the last bell he broke he broke with his head, and it is on him still, cracked, with his light for a clapper; his maul is the old one. Under the bell is a small skull with a cloth bound over its ears, which one sees when he dies | `tools/models_painted/bellbreaker.py`, `bellbreaker_moves.py`; what the foes with a name share: `blight_bosses.py`. Built at the size of a man and made large by `zoom`; nobody's, so nothing on him takes an owner's colour. `act0`, `act1`: what he does by data/missions/bosses.json, the `hit` of the clip falls with the circle (`view/acts3d.gd`, `tests/bosses_check.gd`); `throws`: when the stones leave his hand. To look at: `tools/boss_shot.gd` |
| The Tall One (`tall_one`) | the grave digger: thin as a post, in tall hat and tails, out of the hat the growth with his light; the spade is his stick, on his back he has his own coffin. `act0`: a long finger shows where, then the spade goes in to the tread. He dies by stepping into the coffin; the spade is left standing as his stone | `tools/models_painted/tall_one.py`, `tall_one_moves.py`. Hat, spade and coffin are bones of their own, which the moves take along (`ride`), since they outlast him |
| The Hunger (`hunger_it`; [in the hunt](images/units/hunger_it.jpg)) | the Long Hunger of the prepare page on the field: a maw under a shutter of horns on six black legs, its crown standing round the collar like rays, its back running out into spines. In front it burns, so front and back are told apart from any side. With its levels a second and a third crown come out | `tools/models_painted/hunger_it.py`, `hunger_it_moves.py`, horns and skins from `hunger.py`. Its skills (`leap`, `spew`, `swallow`, `famine`), `run`, `digs`, the light in its throat and who is swallowed going in are played by `view/hunt/it.gd`; `tools/it_shot.gd` shows each deed as a row of frames; `tests/hunger_body_check.gd` |
| The Gravekite (`gravekite`) | somebody made a kite of a dead giant, arms spread, winding sheets sewn over him, the bows of the tail of other people's; whoever held the string never let go and hangs there still. `act0`: it stands up on the wind, the throat swells, and it throws the rot. In its death the small one lets go at last, and the kite comes down over it like a cloth | `tools/models_painted/gravekite.py`, `gravekite_moves.py`. `what: "rot"` in a clip's facts says what it throws (`view/acts3d.gd`); a portrait of a part only: `PARTS` in `tools/hud/faces.gd` |
| The Swollen One (`swollen_one`) | he went to every funeral for the meal, and when the tables were empty he ate on; the hands of those he ate press against his waistcoat from within. He has been after the light before his mouth ever since, and spears with a table fork. He swells, the buttons fly, he bursts; who is left sits thin in a waistcoat as wide as a tent, and this time gets the light | `tools/models_painted/swollen_one.py`, `swollen_one_moves.py`. `bursts` in the facts of the death is `burst.wait` of data/missions/bosses.json (`tests/bosses_check.gd`) |
| The Howler (`howler`) | the chapel's dog, which howled with the organ at every burial and stayed on the organist's grave. The organ is in its back, its ribs are the bellows; it calls for one person, and everybody else comes. At the end of its leash there is still a hand. In its death the pipes fall, it lies down, and the hand comes and strokes its head | `tools/models_painted/howler.py`, `howler_moves.py`. `leash` in the moves lays the leash from the collar to wherever the hand is. Its howl over the land: `_wide_howl` in `view/fx_hd.gd` |
| Night Freight (`battle_bus`) | a train of the dead, and it too follows a light: the growth has come up the chimney like smoke and hangs a lamp before the giant's skull it wears for a face; the churchyard it was dug out of lies on the boiler | `tools/models_painted/battle_bus.py`, `battle_bus_moves.py`; what the trains share: `blight_rails.py`. `walk` is one turn of the great wheels, two bites. Skull, chapel, boiler and wheels are pieces of their own for the explosion |
| Night Mail (`night_mail`) | what is still written to the dead, and it is in a hurry: a horse's skull on a slim boiler with the lamp before it like a carrot, and that lamp alone among the Blight's is yellow; a blanket with a sealed letter, sacks where the freight has graves, a post horn for a bell | `tools/models_painted/night_mail.py`; bones and clips are those of Night Freight |
| Freight Car (`freighter`) | coffins under the owner's tarpaulin, a light on each corner; in one of them somebody is still at home | `tools/models_painted/freighter.py`, `freighter_moves.py`. Bones `lid` and `hand`: what its `idle` is about |
| Wound | where the lights come from: a grave torn open from below, roots that hold its rim, and over the glow the mother of all lamps, with small ones not yet given to anybody | `tools/models_painted/wound.py`, `wound_moves.py`. It looks at -y, as all houses do. Its end has an effect of its own, in step with the clip: `_house_of_the_dead` in `view/fx_hd.gd` |
| Blight Den (`dragon_nest`) | a giant who died on his knees and was never told: his ribs are the hall, his mouth the gate, a light beats where the heart was; now and then he tries to get up after his lamp | `tools/models_painted/dragon_nest.py`, `dragon_nest_moves.py`. His hands stay where they are whatever the back does (`hands_stay`). When the light of a house bursts and when it has come down: `ENDS` in `view/fx_hd.gd` |
| Blighted Tavern (`tavern`) | the growth has come up its chimney and hangs a light before its windows, and a house too goes after its light: it has pulled itself out of its footing and crouches on roots; one guest still sits at his table and drinks | `tools/models_painted/tavern.py`, `tavern_moves.py`; walls, thatch, windows, roots and stalk for all such houses: `blight_houses.py`. The roots hold on to the ground while the house moves over them (`legs`) |
| Blighted Shop (`chop_shop`) | the growth came up through a grocer's roof and has taken over the scales: on one side hangs its light, on the other the grocer's own head, and the light is always a little heavier; he stands below without it, his hat ready, and reaches | `tools/models_painted/chop_shop.py`, `chop_shop_moves.py`. Pan and light swing by themselves (`hang`), only then the head is laid in the pan and his arm aimed at it (`after`). In `death` the beam drops to his side and he puts it on, just in time |
| Grub Hole (`grub_hole`) | a grub has swallowed the bucket and the light in it: it shines through its belly, the rope still runs from its mouth to the windlass, and the growth turns the crank; too fat for the shaft, it comes up a little and slides back | `tools/models_painted/grub_hole.py`, `grub_hole_moves.py`. The rag stays at its place on the rope (`holds`), however long that is |
| The tower against who walks (`blight_spine`) | an angler who drowned at his own pond and fishes on: the growth is his rod, its light the bait, and in the basket is what has bitten so far, a helmet, a boot, a sword | `tools/models_painted/blight_spine.py`, `blight_spine_moves.py`. All but pond and jetty hangs from the bone `head`, which the view turns to whom he strikes (`HEADS` in `view/units3d.gd`). In `attack` the bait is tiny from 0.18 to 0.54 s: meanwhile `_line` in `view/fx_hd.gd` flies it. In `death` he goes into the pond, and his hat is left on the water |
| The tower against who flies (`blight_spore`) | a scarecrow that frightened nobody, until the growth came up inside its coat: thorns out of both sleeves now, a light from its hat; the crows on its arms, bones by now, have never moved | `tools/models_painted/blight_spore.py`, `blight_spore_moves.py`. `head` as above; `tip` and `tip2` are its hands |
| Old Bell (`last_bell`), nobody's | two stone keepers have carried it on one yoke since the first day, the Day with the sun for a hat and the Night with a crescent, and one of them is always awake; people have tied bibs round their necks (the badge) | `tools/models_painted/last_bell.py`, `last_bell_moves.py`. In `idle`, 14 s, they change the watch; the eyes shine behind stone lids, each pair a bone. `ring`: three strokes, the first at 0.25 s; `sound` is the ring one sees, `letters` lie under the floor until then. The bird is set on the yoke in every frame (`perch`) |
| Bog Hexer (`bog_hexer`), guard of a camp | an old one who drowned so long ago that the bog thinks he is part of it: cattails on his hump, a cloak of reeds, a lily pad for a hat and a frog that lives on it; one lantern on a crooked staff | `tools/models_painted/bog_hexer.py`, `bog_hexer_moves.py`; what the wild folk share (stone, moss, reed, amber and pale green light, nothing of an owner's): `wild_brush.py`. `call_pack` strikes as the 4 s end; `stagger` is played while he is stunned |
| Bog Imp (`bog_imp`), guard of a camp | a handful of mud that found an empty snail's shell and moved in: one pale green eye, frog's legs, a reed longer than itself | `tools/models_painted/bog_imp.py`, `bog_imp_moves.py`. It hides in its shell in `idle` and comes out of the mud so in `rise` |
| Stone Brothers (`stone_brother`, `_2`), guards of a camp | one standing stone that split, and both halves got up: each broken where the other belongs, half a ring cut into each, the lost arm three loose stones | `tools/models_painted/stone_brother.py` builds both, the second as a mirror image. The western one is broken on his left (`_which` in `view/units3d.gd`). `b_idle`, `b_walk`, `b_attack` while the buff `bond` lasts: the runes burn. The light between them, thinner the further they are apart: `state_bond` in `view/spells/states.gd` |

**`rise`**: who comes into the world near by climbs out of his grave, unless he has to walk or fight at once; the ground breaks open (`risen`, `_show_risen` in `fx_hd.gd`). **`attack_air`**: played in place of `attack` when the weapon that fired is one against flyers only. Any kind may have either; `tests/blight_check.gd` holds the Blight's to them. In every plain death the light goes out first, and only then does the body drop: it is a puppet.

Loops start at a place of their own by the unit's number (`view/units3d.gd`), so nobody is in step. On small bodies the folds of `hide` close into rings like cracked glaze; `fold=0.2` puts grain there instead. Creases only in places, muscles instead: everywhere they look like bark.

## What was learnt

1. The first build, with every part in place, already looked better than expected; most of what followed was proportion and value, not detail.
2. Weave, bolts close together and spots of rust look rich near and flicker far off. All three were taken out or thinned.
3. The Howitzer's sixth round was finer than the old model near and busier than it at the game's distance. What cured it was taking light away: a dark base, a middling hull, light only on turret, glacis and muzzle.
4. The bow had to lie across him in idle, or from above it was a line.
5. What slides out of or folds onto something must be baked `alone` or as a `ghost`, or it carries a black shadow about.

# Simple models

`python3.13 tools/models/build.py [name ...]` writes `art3d/units/<art>.glb` and its lines in `index.json`, a second a model; never edit those. It finds models by itself: any function in a file of `tools/models/` that bears the name of a kind (its `art`) in `data/units.json`. Only kinds without a baked body are left. `tests/models_check.gd` holds them to the contract.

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

`ramp(name, tones)` adds a ramp in the file that needs it. `Model.size` makes a whole model bigger, bones and moves with it. `lathe(..., hoop=True)` is a ring one can look through; without it a ring is a disc.

A clip is a function of t from 0 to 1 giving each bone a turn in degrees, a move and a scale. All bones have the model's own axes: turning about y by a negative angle swings a leg forward or lifts a gun. `step` is a leg in a walk, `curve` a value through keys, `mix` adds poses.

What makes it look painted is done for every part in `Model._mesh`: the tone comes from how far a face looks up, from soft shadow measured with rays (28 a corner), and cut edges take the ramp's lightest tone. So there are no textures.

## Designs worth keeping when they are made anew

- Look at the 2D drawing first and list its five features. Those are the model; leave the rest out.
- Seen from above, a head, a back and shoulders are the unit. Heads a fifth too big are right, and the team's colour belongs up there.
- Flat things (blades, bows, wings) must lie rather than stand, or from above they are a line. The Dew Lens's hoop lies for the same reason, though it stands in 2D.
- A light needs a white core in a coloured rim, as two shapes; one gradient over few points shows nothing.
- Many like plates in rows make a roof. Vary size, turn and tone.
- Soldiers in one army differ by one thing that is too big: a crane over the head, a hat's brim, a cowl's point, vanes. Colours come second, since the team's colour is the same on all.
- A house is told by its trade, not by its walls: put the sign of it (a target, scales, a padlock, a pot of iron) on the roof or lean it back in front of the door. What stands upright under an eave is not seen.
- A mask, an eye, a mouth that matters must look up at 30 degrees or more, or the player never sees it.

The five features of each stand in the docstring of its function. What keeps them apart in a crowd is one main colour and one outline each:

| Unit | Main colour | Outline from above | The team's colour |
| --- | --- | --- | --- |
| Root Mole | brown | small, striped nose, two leaves | flower on the rump |
| Thornblade | brown and green | horns, long bright blade | mantle |
| Bramble Strider | dark red briar | four wide legs, a gun | leaves on the back |
| Bulb Ward | pale husk | a star | the crown of petals |
| Glaive Fern | lime | long fronds behind, amber crescent in front | shoulders |
| Sporecaller | plum, pale spots | a round cap | its rim |
| Nightthorn | night grey | a teal blade wider than the body | scarf |
| Burstpod | wood | spines behind, a shining ball in front | two leaves |
| Ironbark | green and bark | a bush with a gun | flowers |
| Elder Bloom | wine red | a flower as wide as the unit | the middle ring of petals |
| Sun Reed | reed green, orange | four stilts, a sunflower | leaves on the back |
| Watchpod | amber | three turning leaves; set, a flower | heart of the rotor |
| Seed Gate | cream with red tips | a cocoon under four leaves; set, a star round an egg | collar, leaves |
| Kite Bloom | orange | a bird with a long beak | shoulders, tufts of the tail |
| Dew Lens | blue | a ball in a claw | fins |
| Snapvine | green and red | a bat with teeth | shoulders |
| Storm Lotus | lilac | a lotus between two horns | inner petals |
| Pollen Mother | gold | an enormous sunflower | petals round the seeds, leaves |
| Canopy Ark | green on brown | a ship under a tree | shields, blossoms, deck |
