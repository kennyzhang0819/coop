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
| files | 2.7 MB | 2.8 MB |

## Building

- `python3.13 -m pip install bpy numpy scipy pillow embreex`, then `python3.13 tools/models_hd/build.py [draft] [fast] [name]`. About a minute a unit; `draft` bakes at half the size in 10 to 15 s, `fast` leaves the pictures alone and only writes mesh and clips.
- `godot --headless --path . -s tests/hd_check.gd` holds both to their contract.
- `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/hd_shot.gd -- out.jpg archer close game strip=walk` takes pictures; its header lists the rest.
- `godot --path . res://scenes/main3d.tscn -- hd=1` plays with them.

## How it works

| File in `tools/models_hd/` | |
| --- | --- |
| `shapes.py` | Every shape is made twice from one description: `lo` for the game, `hi` to bake from. `plate` (armour from an outline, bent, folded, with a rim), `limb`, `sheet` (cloth), `lathe`, `strap`, `block`, `slab` |
| `bake.py` | uv, packing, and rays from the low to the high version: place, normal, soft shade and light from above for every texel |
| `paint.py` | Skins (`steel`, `gold`, `leather`, `cloth`, `rubber`, `light`) with trim, rivets, engraved lines and seams as heights; then `finish` lays painted light, worn edges, dirt, rain and dust over everything alike |
| `model.py` | Bones, clips, the file. `Pose.reach` puts a hand or foot where it belongs, `hang` lets cloth, pouches and aerials trail by themselves |
| `lift.py` | gives a unit of `tools/models/` this kit's surface (below) |

The contract of [models.md](models.md) holds for scale, facing, origin, clips, `tip` and `index.json`. What differs:

- One surface and one material a unit, so one draw and one more for its shadow. `view/hd.gd` loads it, `view/shaders3d/unit_hd.gdshader` draws it.
- Three pictures of 1024 beside the `.glb`: `_a` colour, with the owner's mask in alpha; `_n` normal; `_m` soft shade, roughness, metal, light.
- `death2` is a second death, picked by the unit's number. `hit` of the Archer is 0.14 s: he draws first.
- Bones named `tread...` step from picture to picture instead of gliding (`Hd._steps`), or treads would run back at each link.
- The board has no reflections, and metal without any is black, so the shader brings a small sky of its own.

Baked with Embree directly, not with Cycles as was asked: Cycles casts the same rays with the same library, but this way every texel's place, normal and position on its own plate come back as arrays, and trim and wear are painted from them. Only packing and tangents are Blender's.

The view plays `set`, 2.7 s as in the rules, when a Howitzer digs in, and backwards when it packs up ([in the game](images/art-units/siege-on-the-board.jpg)).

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
- Levels of detail were made at load with `ImporterMesh.generate_lods`, 20 to 30 ms a unit, and need `mesh_lod_threshold` at 4 (at 1 they are never used from that distance). They are measured, not built in, and whether an exported game can make them is not checked; else `build.py` has to write them.
- **Memory is the real price**: three pictures of 1024 with mipmaps are 16 MB a kind as they are loaded now, 1.3 GB for 80 kinds. Compressed for the graphics card (BC7) 4 MB a kind, 320 MB; at 512, which is still more than the screen shows at the game's distance, 80 MB.
- No frame rate was measured: this machine has no graphics card.

## Advice

1. Go this way for the units, not only for heroes. It is the largest step in looks to be had, and near by it lifts the game out of its toy look.
2. First have somebody with a trained eye correct silhouettes and values of these two, before thirty more repeat their faults. Two hours of an artist's paint-over a unit would buy more than ten more rounds by an agent.
3. Then a faction at a time, Humans first, with one agent owning the kit. Do not mix: beside an HD unit today's models look worse than among themselves. Lift those that have to wait.
4. Before the tenth unit: pictures at 512 and compressed, levels of detail in the file, and a measurement with `stress=200 hd=1` on the owner's Mac.
5. For the last step to StarCraft II, sculpted base shapes (bodies, heads, a dozen plates) by a person or bought, used by this kit as parts, would close more of the gap than any amount of script.
