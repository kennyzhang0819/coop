# The pixel style

Our 2D sprites, lit, in a 3D world of pixel textures. It is a style of the playable sandbox: `godot --path . -- style=pixel map=mesa` (`foundry`, `moor`, `mesa`, `trains`, `nights`, `bell`), or Ctrl+Shift+F6 while playing. The sim, the controls and the HUD do not know of it. Pictures and clips: [images/pixel-demo](images/pixel-demo); how it began, with two other looks beside it: [images/art-pixel3d](images/art-pixel3d) and commit 65fd0ee.

## How it is made

`board3d.gd` calls `style.gd`: `dress` puts everything below in place of the 3D parts, `leave` gives them back. Who asks `board.units`, `board.fx`, `board.cam` or `play.marks` finds the same functions.

| `view/pixel3d/` | stands in for | |
| --- | --- | --- |
| `units.gd` | `units3d.gd` | who shows which frame, how he falls. A bare node a unit says where he is; `finish` turns all into one batch after the effects had their say |
| `batch.gd` | | twenty numbers a sprite (`sprite.gdshaderinc`), one buffer drawn as bodies, shadows, marks, and outlines of those behind something |
| `views.gd` | | which side one sees: docs/art-views.md |
| `fx.gd`, `snap.gd` | `fx3d.gd` | **the same effects**: `snap.gd` rewrites their shaders as they load, so that each works in texels, few tones and a dither. A new effect there is in pixels here by itself |
| `brood.gd` | `brood3d.gd` | eggs, larvae, pods as sprites |
| `marks.gd`, `paper.gdshader` | `marks3d.gd` | rings, orders, ranges, plots in the ground's texels |
| `land.gd` | `terrain3d.gd`, `scenery.gd` | blocks, bridges, props, landmarks, what gives light and smoke |
| `mood.gd` | `light3d.gd` | sun, haze, lamps, weather and mist of each map; native resolution and 4x MSAA always |
| `camera.gd` | `camera3d.gd` | 48 degrees, lens 13, zoom by whole pixels a texel |

- **One texel**, 1/24 of a metre, square on screen: what lies is drawn 1/sin longer, what stands 1/cos taller (`texel.gdshaderinc`). So heights over a head are in that taller world too: `units.up`.
- Sprites are flat to the screen but as deep as if they stood upright: nothing is squashed, and they sort right with each other and with cliffs.
- Light comes in few steps and is looked up once a texel, so shadows have pixels too. Normals come from the drawings.
- **Whose it is**: the ring on the ground, and the red cloth of Humans dyed. Round a unit there is only a thin line of ink. In a heap of one faction's units that is little; `rings=2` tries rings twice as wide on tinted ground.
- **Lines in the owner's colour** round units were the default before: `lines=1`, `Batch.lines`, or Coloured lines in the demo's menu. They show only against the ground, over another body there is ink. That is the stencil: `LIVE` in `batch.gd` says who writes what. Lines must be blended, not scissored, or they are drawn before it is written. Small holes of ground between bodies get ink too: `crowd.gd` draws all bodies in white into a picture with a pixel a texel, and `open_at` looks there for some eight free texels. Without lines none of it is drawn.
- **Hidden ones**: behind land, a building or a landmark they are a dim dark shape on it (with `lines=1` their outline, and every other texel of them). Nobody shows through another unit: whoever stands behind a giant is hidden, but for his health bar.
- **The ground is drawn once** (`bake.gd`): the tops of the land, a pixel a texel, 68 MB for a big map, and then only looked up. It takes the place of the worked-out ground a frame after the map opens and looks the same; `bake=0` leaves it out. Without a screen the shader works it out as before, but then without the marks.
- **High ground** is lighter; an edge that looks away from the camera has a bright lip, and the ground beyond it lies in shade.
- **Ends** (`_fall`): a drawn fall where there is one, else topple, giants with a thud and dust, flyers come down, tanks stay as charred wrecks, plants wilt, buildings sink.

## Maps

In `land.gd`: `KINDS` is what grows and lies about, `BIG` which landmarks stand in which region of the map's `scenery`, `MOVES`, `SHINES`, `SMOKES` which of them move, give light, smoke. A landmark finds its own place, as far north in its region as it may stand without hiding ground one walks on; a region's only one may hide a little. Ruins stand on level ground, narrow ways over a chasm or water get a deck and posts. Light and weather: `MOODS` in `mood.gd`.

Single places are in `places.gd`, where the HD plan (`data/land/`) has the same things:

- `STAND`: a prop at a cell, or as near to it as there is room beside where one walks; with a fifth number it stands in water or a chasm, so many metres over the water. What finds no room is in `land.missed`, and the check fails.
- `LIE`: marks on the ground, painted into it by `bake.gd`, so one walks over them and they cost nothing afterwards: mosaics, scorches, ruts, puddles, drawings in the sand. `SCATTER` puts more of them over the open land, never two alike beside each other.
- `BASES`: round every start and expansion a border, a way in from the side without ore, and a few things at the rim of its plateau, never on ground one builds on.
- What stands in water has a foam line and a picture upside down (`water()` in `scenes.py`: a new thing in water goes into `WET`).
- `ZONES`: what grows on open ground, another mix in each part of the map, in clumps with nothing between them.

Who walks behind something tall is in `land.covered` and shows through it. Every sight and region of a map in one picture: [foundry](images/pixel-demo/places-foundry.jpg), [moor](images/pixel-demo/places-moor.jpg), [mesa](images/pixel-demo/places-mesa.jpg), made with `tools/pixel3d/places.sh <folder> [maps]`.

## Scripts that write art

Never edit `art3d/pixel3d/`. `tools/pixel3d/atlas.py` packs all sprites with normals (20 seconds; after `tools/import_art.py`, `tools/pixel/views/build.py` or a change of `scale` in units.json), `props.py`, `landmarks.py` and `scenes.py` shape rocks, trees and buildings in three dimensions so that their normals are exact, `land.py` the grounds. Each but the first run alone writes a sheet to look at.

## What it costs

At 1600x900, shadows included, software rendering: **no frame rate was measured on a real graphics card.** `stress=200 seconds=30` with and without `style=pixel` compares.

| | pixel | 3D models |
| --- | --- | --- |
| a fight on a map, about 45 units | 41 to 52 draws, 65 to 190 thousand triangles | |
| 200 fighting | about 50 draws | about 1300 draws, 1.3 million triangles |
| units and effects a frame, headless | 4 ms | |

The atlas is 4096x3584 and takes 44 MB; it was 146. A texel is three bytes and not eight: the drawings have about a thousand colours, so 11 bits name one of a palette, which also knows what glows and what is dyed, and 5 and 5 bits are the normal, whose steps are the 31 it always had. Nothing is lost by it: every frame was held against the old atlas. `atlas.py` also leaves out what nobody plays (kinds without a unit, clips `clips()` in `views.gd` does not ask for, the old side of a kind with a `whole` one, sheets and colours of `art/fx/` that `fx.gd` does not draw) and packs to 93% full. Whoever plays a new clip, sheet or colour adds it to the lists on top of `atlas.py`; `tests/pixel3d_check.gd` says if a frame is missing. Shaders read it by `color_at`, `glow_at` and `bump_at` alone (`sprite.gdshaderinc`): four small reads a texel in place of two, not measured on a graphics card. It is not split by faction: at this size that would save little and cost draw calls. In software drawing the kept ground takes a fifth to a third off the whole frame. What to measure first on a Mac: `bake=0` against without, at native resolution, which the 3D style may scale down and this one may not.

## What still gives it away

- Kinds without views (all but the demo's roster) face left or right only.
- A crowd of big ones hides the small ones among them, and nothing shows that they are there but their health bars. Everybody is darker towards the feet, so that heads stand out from who is behind; more would mean smaller giants.
- Light on a sprite is a trick: a lamp behind somebody lights his face a little too.
- The HUD's letters are smooth, for the sake of reading; its lines and stones are as big as the world's texels (`Kit.texels`).
- Glows of fire, and what the lens blurs at the far edge, are the softest things on the screen.

## Checks

`tests/pixel3d_check.gd` (pictures, clips, heights on every map, all kinds and their ends, a battle, changing styles), `tests/controls_check.gd -- style=pixel` (every control in this style), `tests/views_check.gd`. Pictures and clips: `tools/pixel3d/shot.gd`; `tools/fx_shot.gd` and `tools/hud_shot.gd` take `style=pixel` too.
