# How good can units get?

An experiment: two units, the Archer and the Howitzer, made as well as scripts and an agent could, to see how near StarCraft II's units that comes. They are not in the game unless it is started with `hd=1`. Their designs are our own; nothing of Blizzard's was looked up, traced or converted. The comparison is from general knowledge of its art, not from pictures side by side.

![On the board: today's above, HD below](images/art-units/on-the-board.jpg)

| | Archer | Howitzer |
| --- | --- | --- |
| near | [close](images/art-units/archer-close.jpg) | [close](images/art-units/howitzer-close.jpg) |
| at the game's camera, old above new, real size to the right | [game](images/art-units/archer-game.jpg) | [game](images/art-units/howitzer-game.jpg) |
| old beside new | [beside](images/art-units/archer-beside.jpg) | [beside](images/art-units/howitzer-beside.jpg) |
| clips | [moves](images/art-units/archer-moves.jpg) | [moves](images/art-units/howitzer-moves.jpg) |
| the rounds | [progress](images/art-units/archer-progress.jpg) | [progress](images/art-units/howitzer-progress.jpg) |
| parts of the game mesh, and with what is only baked on | 73, 149 | 153, 488 |
| triangles, and of the high version | 9266, 406 thousand | 18292, 343 thousand |
| bones | 33 | 44 |

## Building

One command a unit, about a minute: `python3.13 tools/models_hd/build.py archer`. Once before: `python3.13 -m pip install bpy numpy scipy pillow embreex scikit-image xatlas`, and `godot` on the path (or `GODOT=`).

It bakes, compresses, makes the levels of detail and writes to `art3d/units_hd/`: `<name>.glb` (mesh, bones, clips), `.json` (facts), `.lod` and three `.dds`. About 5 MB on disk, 3 MB on the graphics card. Never edit those.

- `draft`: half the size and few rays, 10 to 15 s, for looking at shapes. `fast`: keeps the pictures, only mesh and clips. If shapes changed, build whole.
- `to=/tmp/x`: somewhere else; the picture tool finds it with `from=/tmp/x`.
- `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/hd_shot.gd -- out.jpg wolf close strip=walk game`: pictures; its header lists the rest. `game` sets the old model beside it at real size, and is the one to judge by.
- `godot --headless --path . -s tests/hd_check.gd -- wolf`: the contract.
- `godot --path . res://scenes/main3d.tscn -- hd=1`: in the game.

## Making a unit

**Where.** `tools/models_hd/` is the kit: use it, do not change it (ask instead, or keep what you need beside your units). A faction has a folder of its own, `tools/models_hd_beasts/`, `_plants/`, `_blight/`, with a file a unit: `wolf.py` holding a function `wolf(textures=True)` that ends in `m.build(textures)`. `build.py wolf` finds it. Nothing has to be registered anywhere, so nobody meets in one file.

**The contract** is that of [models.md](models.md): Y up, a unit is a cell, on the ground in the middle, front +x (in the scripts z is up). Clips `idle`, `walk`, `attack`, `death`, and `death2` if you can; `hit=` seconds on every attack; `m.info["stride"]` cells a `walk` covers. A bone `tip` where shots leave, `tip2` for a second barrel. It is read as the shot goes off, before any recoil. `fades=[from, to]` on a death: colour and light go out of the body between those seconds (`life` in the shader). At most 20000 triangles, for small units rather 6000 to 9000; one surface; 4.5 MB of pictures.

**In this order.** Big shapes in `draft`, until the outline reads at the game's camera. Then values: which third is light, which dark. Only then detail. Then clips. After each round the three worst things.

### Something soft: the worked example

[`tools/models_hd/example_soft.py`](../tools/models_hd/example_soft.py), 130 lines from nothing to two clips, uses all of what follows. [What comes out](images/art-units/example-soft.jpg). It shows the way, not the standard: a unit wants a better idea of its shape.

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

[Seen on lumps](images/art-units/stuffs.jpg): behind flesh twice, shell, bone, scales; bark, bark with moss, with light, moss, hide; in front leaves and petals.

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
| `lift.py` | gives a unit of `tools/models/` this kit's surface (below) |

The contract of [models.md](models.md) holds for scale, facing, origin, clips, `tip` and the facts of `index.json` (here a file a unit). What differs:

- One surface and one material a unit, so one draw and one more for its shadow. `view/hd.gd` loads it, `view/shaders3d/unit_hd.gdshader` draws it.
- Three pictures beside the `.glb`: `_a` colour, with the owner's mask in alpha (BC7); `_n` normal (BC5); `_m` at half the size: soft shade, roughness, metal over 0.5 and light that comes through under it, light (BC7).
- Two coarser meshes share the points of the full one. Godot takes them once a pixel covers 0.011 and 0.03 cells, that is about at the game's distance and when zoomed far out.
- `death2` is a second death, picked by the unit's number. `hit` of the Archer is 0.14 s: he draws first.
- Bones named `tread...` step from picture to picture instead of gliding (`Hd._steps`), or treads would run back at each link.
- The board has no reflections, and metal without any is black, so the shader brings a small sky of its own.

Baked with Embree directly, not with Cycles as was asked: Cycles casts the same rays with the same library, but this way every texel's place, normal and position on its own plate come back as arrays, and trim and wear are painted from them. Only packing and tangents are Blender's.

The view plays `set`, 2.7 s as in the rules, when a Howitzer digs in, and backwards when it packs up ([in the game](images/art-units/siege-on-the-board.jpg)).

## The Beasts

`tools/models_hd_beasts/`: wolf, quillback, rhino, moth, ore_beetle and great_den, a file for the shape and one for the moves each. All six are built with `build.py <name>`; `tools/beasts_shot.gd` sets ten of one kind beside the Archer on the HD map.

| | The one idea | Pictures |
| --- | --- | --- |
| Dire Wolf | its own ribs have grown out through its back; one broke and never healed | [close](images/art-units/wolf-close.jpg), [moves](images/art-units/wolf-moves.jpg), [beside the old](images/art-units/wolf-game.jpg), [pack](images/art-units/wolf-pack.jpg), [rounds](images/art-units/wolf-progress.jpg) |
| Quillback | a sunburst of quills behind a golden digger, a mask of bone grown over its face | [close](images/art-units/quillback-close.jpg), [moves](images/art-units/quillback-moves.jpg), [game](images/art-units/quillback-game.jpg), [pack](images/art-units/quillback-pack.jpg), [rounds](images/art-units/quillback-progress.jpg) |
| Rhino | a horn as long as its shoulder is high, a back of slates, a flag on a rib | [close](images/art-units/rhino-close.jpg), [moves](images/art-units/rhino-moves.jpg), [game](images/art-units/rhino-game.jpg), [pack](images/art-units/rhino-pack.jpg) |
| Brood Moth | wings that stare back, a belly hung with glowing young; the shot is one of them | [close](images/art-units/moth-close.jpg), [moves](images/art-units/moth-moves.jpg), [game](images/art-units/moth-game.jpg) |
| Ore Beetle | a head that is a shovel, ore glowing in its shell | [close](images/art-units/ore_beetle-close.jpg), [moves](images/art-units/ore_beetle-moves.jpg), [game](images/art-units/ore_beetle-game.jpg) |
| Great Den | something in the dark looks out of it; ribs through the roof as on the wolf | [close](images/art-units/great_den-close.jpg), [moves](images/art-units/great_den-moves.jpg), [game](images/art-units/great_den-game.jpg) |

What `beasts_kit.py` adds to the kit:

- `Clay`: lumps, muscles and boulders as one distance field, each with its bone and the way its hair runs. `part` cuts the left half out as the game mesh, unwraps it by limb, and mirrors it; normals come from the field, so the middle line does not show.
- `Clay.fur`: 2000 to 3500 clumps of hair laid along that flow like tiles, as real shapes, and baked. `lock` is a clump for the outline, in the game mesh.
- A skin may be `calm`: light then lies on the mass and not on each hair. Without it fur is salt and pepper from the game's distance.
- `beasts_gait.py`: feet led by their toes, one function for a foot in any gait, bodies that roll over on the ground.

In battle: [on mesa and foundry](images/art-units/beasts-battle.jpg).

**Three deaths** ([strips](images/art-units/beasts-apart.jpg)): wolf and rhino topple (`death`), are blown apart (`death2`) or burn (`death3`). Clay is not torn: what flies is what was stuck on, each on a bone of its own, the ribs and jaw of the one, the slates and great horn of the other. The rest have two, picked by number. The moth's [fall](images/art-units/moth-fall.jpg) meets the ground at 1.02 s, which is what `Units.falls` makes of the old model's clip: change one and the other has to follow.

What was learnt:

1. Fur needs shapes, not a texture; and then two thirds of its contrast taken out again.
2. The Quillback's quills stood all over its back, with three bands each. Alone it was the best picture so far, ten together were noise. Fewer rows, broader quills, one band and a bare golden front half cured it; and since pale shafts still looked like flowers in blue, they are now dark at the root and tan above. Judge packs before details.
3. What hangs over a moving leg (a mane) must be a `ghost`, or its painted shadow stays on the leg.
4. A horn whose path runs along its `up` turns inside out there; `horn` picks the axis by itself.
5. A dark mouth is not seen from above unless it has a black floor, and eyes in it have to lie at the sill and look up.
6. `ball(1).scale(...)` takes as much of the picture as a ball a cell wide, and everything else turns soft. `egg` does not.

What still gives them away:

- Left and right are the same but for a few pieces. From above, on the rhino's slates and the den, one sees it.
- Faces are the weakest near by: no lids, no lips that part from the teeth, eyes that glow rather than being wet. Nothing blinks but the den.
- Weights are set by nearness, not by hand: hips and shoulders crease in the longest strides.
- Fat and muscle only swing where a bone was put for it (the rhino's belly, breath in the chest); the rest of the hide is stiff.
- Quills, locks and spikes have four to seven sides, which shows in close-ups.
## The Plants

Six of them: Thornblade, Ironbark, Dew Lens, Sun Reed, Root Mole and the hall, Bloomwood. Scripts in `tools/models_hd_plants/`, a file for shapes and one for clips each, and what they share in `plants_kit.py`. [The army beside the Archer at the game's camera](images/art-units/plants-army.jpg), [nearer](images/art-units/plants-map.jpg), [the hall and its moles](images/art-units/plants-town.jpg).

| | The idea one remembers | Pictures |
| --- | --- | --- |
| Thornblade | a cloven seed for a helm, lit from within, between two horns; his blade is a leaf of light | [near](images/art-units/thornblade-close.jpg), [game](images/art-units/thornblade-game.jpg), [clips](images/art-units/thornblade-moves.jpg), [rounds](images/art-units/thornblade-progress.jpg) |
| Ironbark | a hollow log with a forge in it, under foliage cut in tiers | [near](images/art-units/ironbark-close.jpg), [game](images/art-units/ironbark-game.jpg), [clips](images/art-units/ironbark-moves.jpg) |
| Dew Lens | a drop as large as a man that nothing touches, a wreath that turns round it | [near](images/art-units/dew_lens-close.jpg), [game](images/art-units/dew_lens-game.jpg), [clips](images/art-units/dew_lens-moves.jpg) |
| Sun Reed | a sunflower whose heart is a sun, on four reeds | [near](images/art-units/sun_reed-close.jpg), [game](images/art-units/sun_reed-game.jpg), [clips](images/art-units/sun_reed-moves.jpg) |
| Root Mole | a seed that has just sprouted: two halves of its coat on his back, the sprout between | [near](images/art-units/root_mole-close.jpg), [game](images/art-units/root_mole-game.jpg), [clips](images/art-units/root_mole-moves.jpg) |
| Bloomwood | a heart-shaped door with a hearth behind it, under five clouds of blossom | [near](images/art-units/bloomwood-close.jpg), [game](images/art-units/bloomwood-game.jpg), [clips](images/art-units/bloomwood-moves.jpg) |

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

- The Bloomwood's pictures are 2048 (12 MB on the card), and its full bake takes 5 to 8 minutes; the others one or two.
- What shines is painted a step darker than seems right in `hd_shot.gd`: the map's light bleaches it. The Dew Lens needed that twice.
- In the withering deaths (`death`) colour and light go out ([all six](images/art-units/plants-wither.jpg)): `fades` in the clip's facts says from and to which second, and the view does it.
- `tests/plants_check.gd` looks after the charge in a running board, `tools/plants_play.gd` takes pictures of [it](images/art-units/plants-charge.jpg) and of [Dew Lenses in red and blue](images/art-units/plants-lenses.jpg). The drop is turquoise like its beam: in blue it was lost among the owner's leaves.
- The Thornblade has a clip of his own, `charge`: `view/units3d.gd` plays it instead of `walk` while the buff `charging` is on him. `stride` stands in the clip's own facts.
- The Bloomwood's gate looks along +Z (-y in the scripts). Seven petals fall in its `idle` for ever, each a bone.
- `tools/plants_shot.gd` puts any units in rows on the art map at the game's camera.

**What still gives them away.** Outlines are a little angular near by: leaves have 24 to 70 triangles, horns 8 sides. The bark has furrowed and smooth stretches and lichen, but by rule: no scar or overgrown wound that somebody put there. The tiers of foliage are domes, and look it from the side. The drop of the Dew Lens is painted, so nothing is seen through it, and its light does not fall on the wood round it. Leaves do not bend, they only turn at their stalks, but for the Thornblade's cloak.

## The style, for whoever makes the land

What these two units look like, in numbers, and what the ground has to do to belong to them and still stay behind them. **Measured** are the units' files and one picture of the game (`trains`, 17 m away, with a ground that was not made for them); **for the land** is a proposal drawn from that, not yet tried. Value is brightness from 0 to 1 as on screen, saturation as in HSV. Pictures: [on the game's ground](images/art-units/on-the-board.jpg), on a neutral one [Archer](images/art-units/archer-game.jpg), [Howitzer](images/art-units/howitzer-game.jpg).

| | Units, measured | For the land |
| --- | --- | --- |
| Large shapes | 0.3 to 1 cell, one tone each: hood, shoulder, turret | patches of 1.5 to 4 cells, a step larger than any unit's |
| Middle shapes | plates, straps, folds, 0.1 to 0.3 cells | stones, slabs, cracks, 0.2 to 0.6 cells, few, in groups with rest between |
| Small detail | trims 0.02, rivets 0.01 cells: about a pixel or less at the game's camera, there for looking near | nothing below 0.05 cells in colour; what is smaller only in the normal map, faintly. Gravel grain and blades of grass one by one are what clashes |
| Contrast at that size (spread of value within 3 pixels) | 0.10 Archer, 0.14 Howitzer; today's ground 0.06 | 0.03 or less |
| Value on screen, darkest to lightest twentieth | 0.02 to 0.89, 0.10 to 0.90 | 0.18 to 0.45, middle about 0.3; no white, no black |
| Tone steps | three a material: shade (cool), body, lit (warm), soft between; dark below, light above | two, a quarter apart at most; the same cool shade and warm light |
| Edges | cut or rounded 0.01 to 0.03 cells, each with a thin lighter line, a dark seam beside it | broad and worn round, 0.03 to 0.08 cells; a soft lighter lip on stone and slabs, at half the units' strength; seams dark, never black |
| Saturation, middle and highest twentieth | 0.2 and 0.65 in the file: grey bodies, colour only in leather, gold, the owner's | middle 0.2 to 0.35, never over 0.45. Today's reach 0.42 and 0.59 on screen |
| Colours kept free | the owner's, on hood, shoulders, crest; cyan, only for what shines; gold trim | none of them: no pure blue, green or red, no cyan or gold, nothing that shines near where one walks |
| Roughness | cloth and leather 0.7 to 0.95, plate 0.35 to 0.5, metal up to 0.8 | 0.8 to 1, no metal; wet or polished only off the path |
| Painted light | soft shade in every corner, light from above, dust climbing a third of the way up | the same soft shade at the foot of rocks and in seams, and the dust's colour (`#4f4033`) somewhere in the ground, so that feet and treads belong to it |

In a sentence: the land is painted with the same brush, one size larger, at half the contrast and in the middle of the scale, so that the only light tops, dark gaps and clean colours on screen are units.

## What was learnt

1. The first build, with every part in place, already looked better than expected; most of what followed was proportion and value, not detail.
2. Weave, bolts close together and spots of rust look rich near and flicker far off. All three were taken out or thinned.
3. The Howitzer's sixth round was finer than the old model near and busier than it at the game's distance. What cured it was taking light away: a dark base, a middling hull, light only on turret, glacis and muzzle.
4. The bow had to lie across him in idle, or from above it was a line.
5. What slides out of or folds onto something must be baked `alone` or as a `ghost`, or it carries a black shadow about.

## The Humans of the demo

[On the board](images/art-units/humans-on-the-board.jpg), [Archer, Sapper and Howitzer old above new](images/art-units/humans-game.jpg), [how they move](images/art-units/humans-moves.jpg), [the Citadel](images/art-units/citadel.jpg).

| Unit | Triangles | Clips beside the four | Shots |
| --- | --- | --- | --- |
| Archer | 10.4k | `death2`, `death3` | `tip`, 0.14 s |
| Sapper | 10.1k | `death2`, `death3` | `tip`, 0.17 s |
| Howitzer | 15.2k | `death2`, `death3`, `set`, `s_idle`, `s_attack` | `tip`, 0 s |
| Skyhawk | 6.6k | `death2`, `set`, `s_idle`, `s_walk`, `s_attack`, `s_death` | `tip` then `tip2`, 0 and 0.2 s; landed both at once, from the guns |
| Mechanic | 11.5k | `death2`, `work` | hits at 0.2 s |
| Citadel | 11.4k | `idle` and `death` only | pictures of 2048, 12 MB |

- `men.py` holds what men share: the rig, a run, two ways to die, holding a tool with both hands, plated boots, tubes of armour.
- HD units turn instead of jumping round. One with a bone `turret` looks with that first; the hull follows only when it drives, or when the turret is far round. A sieged Howitzer keeps its hull still. (`_steer` in `view/units3d.gd`.)
- A landed form may have a death of its own: `s_death`.
- `m.zoom` makes a finished unit larger, its clips and stride with it.

**In battle:** [against the Blight](images/art-units/humans-battle.jpg), [against each other](images/art-units/humans-mirror.jpg).

**Blown apart** ([strip](images/art-units/humans-apart.jpg)): `death2` of Archer, Sapper and Howitzer, for shells. `tear(p, s, torn, [(bone, velocity, spin, height, how it lies)])` in `model.py` throws the pieces. Clay stretches when bones part, so either the limb ends in a piece of its own, a ball in the joint (the Archer's gloves and boots), or the clay in a closed tube of armour hangs on a `flesh.` bone that stays behind, shrunk into the stump (the Sapper). `wound(at)` paints a red core with an end of bone, `torn(radius)` a hole in metal that still glows, both only where the whole body hides them: in the socket of a joint, inside a tube, under the turret.

**The second pass** ([old beside new](images/art-units/humans-second.jpg), [on the three maps, old above new](images/art-units/humans-maps.jpg)): bodies of clay and draped cloth for Archer and Mechanic; the Sapper's joints, neck and gauntlets; steel (`STEEL`, `STEEL_PALE`, `STEEL_DARK`) a good deal darker and warmer for all, because pale blue steel outshone the owner's colour; the Howitzer's skirts, legs, exhausts and roof run together into fewer, larger shapes.

## How near is it?

StarCraft II's units as 10, today's models about 3: **the Archer about 6.5, the Howitzer about 6** near by; at the game's distance about 7.5 and 7. What still gives them away:

- **Shapes are assembled, not sculpted.** Every plate is an outline bent round a cylinder. A sculptor's plates flow into one another, vary in thickness and lead the eye; ours sit on the body like stickers on a mannequin. This is the largest gap, and scripts will close it slowly.
- **Design.** The parts are the ones anybody would think of, evenly spread. There is no idea in them that one remembers, and the Howitzer's turret is still a smooth dome with plates on it.
- **Paint is even.** Wear, dirt and light follow rules, so every edge is worn alike. A painter puts it where it tells something.
- The hands, the boots and the cloth where it meets the armour are plain near by. At the Howitzer's size 1024 is soft close up.
- Movement is the part that surprised: weight, reach and trailing cloth hold up. It lacks a personal touch, not craft.

## What it costs

**Work.** The kit is 1750 lines and is done. A unit is 510 (Howitzer) to 640 lines (Archer) of shapes and clips. Both, with the kit, took one agent about an hour of the clock and seven rounds each. A further infantryman or vehicle of the Humans: 20 to 30 minutes, since straps, fists, boots, pouches, wheels, treads and skins are there. The first beast and the first plant need their own shapes and skins (skin, fur, bark, leaves) and will take longer. These are estimates; only the two were made. Looking and judging is the part that does not shrink.

**What sharing gives.** One set of skins is why the two look like one army. The bake is the same for all. Trim sheets and tiling materials would save memory, not work, and only matter with many units.

**Lifting today's models by script.** [Tried on the Rhino](images/art-units/lift-rhino.jpg) (old, lifted, each twice): `python3.13 tools/models_hd/lift.py rhino`, half a minute, no new modelling, same bones and clips. It takes away the look of plastic, and folds in the hide and wear on the shell help near by. The shapes stay as simple as they were, and from the game's camera little changes. Worth it as a stopgap; perhaps 3 to 4 on the scale above. Its output is not in the repo.

**200 units.** Counted in Godot with 200 copies in view, without shadows, which come to as much again:

| | triangles | with levels of detail at 34 m |
| --- | --- | --- |
| 200 Archers | 1.85 million | 0.68 million |
| 200 Howitzers | 3.66 million | 1.83 million |

- Draws go down: 2 a unit with its shadow, against 4 to 6 today. In the picture at the top, land included and only some of the units in HD: 146 draws against 182, 371 against 214 thousand triangles.
- Levels of detail are in the files and were seen to switch: 40 Archers are 371 thousand triangles at 15 m, 185 at 34 m, 46 at 60 m.
- Pictures are 3 MB a kind on the card: 240 MB for 80 kinds. A Mac with Apple's chip reads BC7 too; that is not tried here.
- No frame rate was measured: this machine has no graphics card.

## Advice

1. Go this way for the units, not only for heroes. It is the largest step in looks to be had, and near by it lifts the game out of its toy look.
2. First have somebody with a trained eye correct silhouettes and values of these two, before thirty more repeat their faults. Two hours of an artist's paint-over a unit would buy more than ten more rounds by an agent.
3. Then a faction at a time, Humans first, with one agent owning the kit. Do not mix: beside an HD unit today's models look worse than among themselves. Lift those that have to wait.
4. Before the tenth unit, a measurement with `stress=200 hd=1` on the owner's Mac.
5. For the last step to StarCraft II, sculpted base shapes (bodies, heads, a dozen plates) by a person or bought, used by this kit as parts, would close more of the gap than any amount of script.

## The Blight

`tools/models_hd_blight/`: a file a unit and one for its clips, and what they share.

| File | |
| --- | --- |
| `blight_sculpt.py` | `Clay`: tubes, eggs and holes blended in a grid, then cut out fine (to bake from) and thinned (for the game). Which lump a point lies next to gives its bones. `mould` makes a part of it, `drape` lays cloth on it that follows its form, `crystal`, `spur` (horns, ribs, claws), `lace` (stitches) |
| `blight_skins.py` | `hide` with wounds, seams and the bruise round the growth; `growth`, `ember` (light), `bone`, `rust`, `stone`, `timber`, `shroud` |
| `blight_moves.py` | feet and hands that go where they are put, a twist shared by hand and forearm, `fly` for pieces torn off |

`tools/blight_shot.gd` stands a horde on the HD map before three Archers and a Howitzer; `old=1` puts today's models in the same places.

What holds them together: dark green-grey hide with calm places in it, a violet growth out of the back that is the brightest and most saturated thing on them, torn cloth in the owner's colour on the side seen from above, pale bone at the head. Each carries something of its own grave.

A third death, `death3` (burnt): who has all three dies by what killed him (`units.how`, set by `fx_hd.gd`): blown apart by `death2`, burnt by `death3`, else `death`. With two the unit's number picks.

### Brute

He carries his own headstone on a beam and drags it behind him. [Close, and beside today's](images/art-units/brute-close.jpg), [horde, today's left](images/art-units/brute-horde.jpg), [clips](images/art-units/brute-moves.jpg).

| Round | The three worst | Mended by |
| --- | --- | --- |
| 1 | a well-fed ogre; the headstone edge on, a sledgehammer; cloth too large, growth too pale | starved belly, ribs, half a bare skull; the stone's face up; growth half as many and twice as large |
| 2 | mouth curves into a grin; fallen pieces sink into the ground; hide in patches | underbite and slanted brow; pieces turn flat as they land; fewer tones |
| 3 | shroud like plastic; pale stitches look like fingers; eyes flat | folds with sharp valleys, dirty hem; dark cord; eyes sunk in |
| 4 | gilt on the shroud breaks up the red; back pale; stone brighter than the head | taken away; darker; darker |
| 5 | creases everywhere, like bark; growth scratched and dead in the shade | creases only in places, muscles instead; a tone a facet and a little light of its own |
| 6 | flaws in the growth swirl | gone |

What still gives him away: hands and feet are soft lumps near by; the hide has no pores at 1024 a unit; his legs are plain. The severed head and arm have no torn flesh inside. Burnt, he does not turn black: that would be the effects' work.

### Shambler (`basic`)

What grows out of his back arches over his head and lets a light dangle before his face: the corpse hangs from it like a puppet. Three looks from one file, `basic.py`: hair and shawl, a hanged man's sack and noose, a split skull and one arm that ends in its own bone. [The three](images/art-units/basic-close.jpg), [horde, today's left](images/art-units/basic-horde.jpg), [clips](images/art-units/basic-moves.jpg).

- About 4000 triangles; levels of detail near 2000 and 500 (sack 900). 3 MB of pictures a look.
- `Hd.pick(art, n)` gives the n-th unit its look: `<name>`, `<name>_2`, `<name>_3`, as many as there are files. All must have the same clips, seconds and stride.
- Nobody is in step: each look limps on its own leg and at its own moment, and the view starts loops at a place of their own by the unit's number.

| Round | The three worst | Mended by |
| --- | --- | --- |
| 1 | from above the arch is a scratch and the light is lost; it kinks; heads and cloth too small and dark | arch and light twice as thick, softer weights, heads a sixth larger, brighter dye |
| 2 | arch like a toy caterpillar; light without a core; its baked shadow a spot on the skull | fibres and scabs of old hide; white core; `ghost` |
| 3 | arch still breaks where it stands upright; light in two hard tones; sleeves end in balloons, veins like worms | `up` across the arch; one soft run; sleeves cut off, veins fainter |

What still gives them away: faces are small and soft near by, feet are flat, and blown apart only head and light come off.

### Runner

It goes on all fours, on blades of bone where its hands were; the spine has burst into a sail of growth, and the sheet it was buried in streams behind it in the owner's colour. [Close, and beside today's](images/art-units/runner-close.jpg), [horde, today's left](images/art-units/runner-horde.jpg), [clips](images/art-units/runner-moves.jpg). 5600 triangles, 1400 far off. `walk` is a gallop of 1.9 cells; `death` goes head over heels in the direction it ran.

| Round | The three worst | Mended by |
| --- | --- | --- |
| 1 | round eyes in a pale egg of a head, an otter; sail too narrow from above; back of the head as light as the bone | slits under a slanting brow, horns swept back; splinters larger and leaning out by turns; darker hide |
| 2 | horns float; veins like worms | set deeper; fainter |

What still gives it away: hind feet are plain, the tails are stiff sheets near by, and the hide shines alike everywhere.

### Dread Hulk

A hill that walks: a graveyard has grown together on his back round one great spire, his chest stands open like a church door with the light inside, and he drags the bell that tolled for all of it. [Close, and beside today's](images/art-units/hulk-close.jpg), [with the rest of the Blight, today's left](images/art-units/hulk-horde.jpg), [clips](images/art-units/hulk-moves.jpg). 23700 triangles, 2800 far off; as a boss he may have 25000 (`BIG` in `tests/hd_check.gd`).

- The chain is five bones strung between fist and bell in every picture (`hang_bell`), so the bell can lead, drag or fly.
- `attack` lasts 1.4 s, the blow falls at 0.62. Three deaths: he sinks to one knee, the other, looks up once and falls (2.6 s); or what is inside gets out and the pieces fly; or he burns, and folds over his own knees.

| Round | The three worst | Mended by |
| --- | --- | --- |
| 1 | large raw places compete with the owner's red; the lead on his shoulder sank in; an iron cross like a twig, graves lost | nearly all taken away; raised, pale; a length of railing instead, stones half as large again |
| 2 | stains like a leopard's; hide like wet rubber in the shade; pink chain | three times as large; rougher; darker iron |

What still gives him away: the bell lies near the forearm when it drags.

### The last round, all four together

[Against the HD Humans on foundry and moor](images/art-units/blight-battle.jpg), in the demo's own battle. The two armies tell apart at a glance on both grounds.

- **Hulk**: the Shamblers' light leads him too. One arch over his head dangles it before his eyes, two more grow down into his shoulders and hold him by them. 24400 triangles.
- **Shamblers**: shawl and mantle wider, the sack dyed whole (dyed by half it was a bathing cap). The arches differ: one round, one reared high and leaning, one snapped, its light at the shoulder.

**After it**, near by ([faces](images/art-units/blight-faces.jpg)):

- Shambler and Runner have shinbones, sinews, toes one by one and rounder eyes with a hot core. On small bodies the folds of `hide` closed into rings like cracked glaze; `fold=0.2` puts grain there instead. Grain stretched along an axis looks woven: it is turned askew.
- The hulk has pictures of 2048 (12 MB on the card, he alone may), a sleeve of the same cloth on his left, and a third death, so that shells tear him apart and fire burns him, as with the others.
- Neck and arms end in raw flesh with the bone standing out, hidden until they are torn off (`neck bone`, `arm bone`). They are dark, for they were baked while covered.

What still gives them away: the rags at the Shamblers' hips and the Runner's tails are stiff sheets near by; hands are plain; stumps are dark. No frame rate was measured, there was no graphics card.
