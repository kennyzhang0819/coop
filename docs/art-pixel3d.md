# Pixel art in a 3D world

An experiment: could our 2D sprites be the style of the 3D game? `godot --path . res://scenes/pixel3d.tscn -- map=nights` (`trains`, `nights`, `bell`; `look=b`, `stress=200`, `pitch=48`, `lens=13`). It plays the live sim, and everything of it is in files of its own. Pictures and clips: [images/art-pixel3d](images/art-pixel3d).

| Key | |
| --- | --- |
| 1 2 3 | look A sprites in a 3D world, B models turned into pixels, C as main3d |
| Q E, Z X | A: flatter or steeper, longer or wider lens |
| wheel | zoom; in A by whole pixels a texel |
| V, O, R, H | A: depth of field, outlines, rings; the help |
| F1 to F5, arrows, right click | as in main3d: map, fog, cost, pan, send everybody |

## A: sprites in a 3D world

- **One texel**, 1/24 of a metre. Buildings, drawn small and shown at 1.2 to 3 times that, are redrawn with more pixels by script (Scale2x twice, then cut down), not enlarged. Texels are square on screen at any angle: what lies is drawn 1/sin longer and what stands 1/cos taller (`texel.gdshaderinc`).
- **Sprites are flat to the screen but as deep as if they stood upright** (`sprite.gdshader`): nothing is squashed or leans at the sides, and they sort right among each other and with cliffs. What is drawn under the foot lies on the ground.
- **Light.** Normals come from the drawings: round at the rim, lighter is nearer. Sun, lamps and explosions light them in few steps, with a bright edge toward the sun. Light and shade are looked up once a texel, so shadows have pixels too. Shadows are thrown by a second set of the same sprites turned to the sun.
- **Whose it is**: an outline and a ring in the owner's colour, and red cloth and paint of Humans dyed in it. Buildings have corners instead of a ring, flyers a dark spot with a small ring under them.
- **Land** (`land.gd`): the heights of `view/ground.gd` where one walks, blocks of half a metre round it. Rock is kept so low that nobody north of it is hidden from 40 degrees or steeper. Ramps are steps.
- **Batches**: an instance of one MultiMesh is twenty numbers, not a transform; the same buffer is drawn as bodies, shadows, marks and health.
- Clips follow the sim: `wind` before a shot, `hit` after, `hold` or `rest` between, `walk` by the way gone, `set` when a kind changes its form, one of five aims.

Made by scripts, never edit the files in `art3d/pixel3d/`: `tools/pixel3d/atlas.py` (all sprites and normals, 6415 frames, 15 seconds; run it after `tools/import_art.py` or a change of `scale` in units.json), `props.py` (trees, rocks, ore), `land.py` (ground).

## B: models turned into pixel art

The 3D board through a second, orthographic camera into a picture a third as wide and high, whose grid stands still in the world: the camera moves by whole texels and the enlarged picture by the rest. Units stand on texels, face 16 ways and change pose 10 times a second. `ink.gdshader` draws lines where depth or slope breaks and cuts the picture to few tones. It takes whatever models main3d has.

## Which is best

**A.** It has a face of its own, and it was the easiest of the three to read in a crowd, since every body has an outline in its owner's colour. **B** is the runner-up, and the one to take if units must face every way: calmer than C, but small units turn to crumbs and the two teams blur together sooner.

What A lacks against true 3D, for an RTS:

- **Facing.** Left or right only. Whoever walks up or down the screen goes sideways like a crab, and one cannot see whether an army comes or flees except by its movement. The worst loss.
- **Aiming.** 13 of 136 kinds have five aims; the others shoot level, whatever they shoot at.
- **High ground** reads by its cliff face when it lies north, and only by a bright edge when it lies south.
- **Crowds** overlap more, as sprites are tall and all show their side; small ones vanish behind big ones.
- **Forms** work: `set` has its frames, but does not turn either.
- **Death**: no fall, they come apart in pixels.

## The angle

48 degrees and a lens of 13, against 56 and 27.8. For the same height of view (16.8 m) and flat ground:

| Degrees | Ground from top to bottom | Hidden behind a cliff of 2 m |
| --- | --- | --- |
| 35 | 29.3 m | 2.9 m |
| 48 | 22.6 m | 1.8 m |
| 56 | 20.3 m | 1.3 m |

So a flatter view shows more ground and hides more of it, and squeezes ranks together: at 35 degrees armies are a wall. As sprites are never squashed here, 56 works as well and spreads crowds best; it only looks less like a place. The zoom steps by whole pixels a texel, so at 900 lines one sees 18.8 m, at 1080 lines 22.5 or 15.

## What it costs

At 1600x900, shadows included. Software rendering: **no frame rate was measured on a real graphics card.**

| | A | B | C |
| --- | --- | --- | --- |
| 200 units fighting | 38 to 42 draws, 0.12 to 0.21 million triangles | 1330 draws, 1.3 million | 1296 draws, 1.3 million |
| a base | 41 draws | 270 | 297 |
| placing 200 units, headless | 2 to 4 ms a frame | 2 to 3 | 2 to 3 |

A needs native resolution and 4x MSAA and holds two textures of 4096x3240, 106 MB together; its ground shader does most of the work and is what to measure first. The atlas could drop its unused frames, or be packed by mission.

Panning, two frames of plain ground laid on each other differ by 0.0 levels in B, and by about 2 in A where the contrast is 21: A glides between pixels, B cannot shimmer.

## Rounds

1. Light burnt out; everything leaned at the sides; buildings stood in their own shadow.
2. White flashes hid big units; ramps could not be seen; rings round ore.
3. The ground repeated; cracks between blocks; lamps swayed in the wind.
4. Teams alike in a crowd; glows ate their sprites; no air in the picture. In B the ground was noise.
5. Owner's colours pale; light from fire washed sprites out; flyers out of focus.
6. Haze and glow too strong; 8 ms a frame to place sprites.
7. The trains map too dark.

## To make the whole game so

All sprites exist. Missing: a second view (from behind) for the kinds that matter, which is the only real answer to facing and roughly doubles the frames of each; aims for more shooters; zones, buffs and beams of abilities as pixel effects (now only events and shots are drawn); bridges and mission objects; a HUD in the same texel; selection. The sim runs through `view/clock.gd` as in the sandbox. To compare speed: `stress=200 seconds=30` with `look=a`, `b` and `c`; in B go by the frame time, as its CPU and GPU lines are those of the empty main picture. The scene has its own bare board (`base.gd`), not the sandbox's, so it has neither its controls nor its HUD; the way in is to give `board3d.gd` look A's land and sprites in place of its own.

`tests/pixel3d_check.gd` checks pictures, clips, heights and a battle in all three looks. `tools/pixel3d/shot.gd` takes pictures and clips.
