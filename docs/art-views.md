# More views of the pixel units

A sprite of screep only faces right. Here are the views it lacks, drawn by script with the same brushes: `art/views/<kind>_<view>.png`, all in one index, `art/views/index.json`. Never edit those: `python3 tools/pixel/views/build.py [kind ...]` writes them.

| View | The unit faces | Shown when it goes |
| --- | --- | --- |
| `side` | right | within 22 degrees of level. The pictures are the old ones, `art/kinds/`; here is only what they lack: `death`, `work` |
| `back` | away and to the right (45) | up the screen |
| `up` | straight away (90) | steeper than 67 degrees; small units only |
| `front` | toward us and to the right (-45) | down the screen |
| `down` | straight at us (-90) | steeper than 67; small units only |

Whoever goes left is mirrored, as before: eight directions with `up` and `down`, six without. A kind or a view that is not in the index falls back to `side`; without `up`, `back` is shown all the way to 90.

## The index

`index[kind][view]`, in the terms of `art/kinds.json`:

| Field | |
| --- | --- |
| `cell` | a frame is `cell` x `cell` texels, all frames in one row. A texel is as big as in `art/kinds/` (scale 1, 1/24 m). Views of a kind may have different cells |
| `foot` | how far under the middle of the cell the picture ends that stands on the ground: put this on the ground, not the lowest pixel, since the near foot of a turned unit is drawn lower. The middle column is the middle of the unit |
| `facing` | degrees, 0 right, 90 up the screen |
| `anims` | clip -> [first frame, frames] |
| `turns` | degrees of each way it aims, if it has clips `wind@0`, `wind@1`, ...; take the nearest. `side` has 60, 30, 0, -30, -60 as ever |
| `whole` | only for a `side`: it has every clip and takes the place of the old picture. The Mechanic, for his `work`; the Ore Beetle and the Root Mole, whose old picture has one clip and a heap of ore grown onto it |
| `aims`, `tip`, `s_tip` | where shots leave, from the middle of the cell: one per turn, or one for all |

Clips are those of `art/kinds.json`: `idle walk wind hit rest hold`, with `s_` for the other form and `set` for the change into it. New are `work` (workers, over and over) and `death` (once, two ticks a frame, the last frame is what lies there; only in `side`, for all views). Every view has every clip its unit needs, so nobody falls back in the middle of a fight.

`view/pixel3d/views.gd` is the one table that is read: `pick(kind, face, had)` gives the view, `sheet`, `clips`, `turn`, `tip`, `foot` and `death` the rest. `tools/pixel3d/atlas.py` packs the views as `"<kind>/<view>*1"` with normals like all others; run it after a change here.

## How they are drawn

`tools/pixel/rich/` is a copy of screep's brushes, `tools/pixel/views/unit_<kind>.py` a unit. A pose is written once, in the unit's own space (forward, right hand, up), and `Way` in `space.py` turns it to each view, so that feet, arms and weapons are right in all of them; what is far is drawn first. What gives a unit its face is drawn by hand for each view, in letters or plates: head, back, chest. **Every view has a small bright mark of where the front is**, since that is read first at game size: an eye that shows past the cheek from behind, a snout between the ears, the lit muzzle, the blade. A new view needs one too.

Light comes from above and a little from the right, as in the originals; a mirrored sprite mirrors its light, also as in the originals.

- `tools/pixel/views/look.py out.png <kind> [zoom] [clips] [views]`: the old pictures and the new, side by side.
- `tools/pixel/views/world.gd`: in the pixel world and in motion: walking in a circle, a group turning and shooting, everybody in all views, a fall.
- `tests/views_check.gd`: the index, the clips, the pictures.

## Does it cure the facing? (all 19 of the roster)

**Yes.** In motion one sees at a glance who comes and who goes, who aims where, and shots leave the barrel. [In eight facings](images/art-views/world_four.jpg), [eight more](images/art-views/world_eight.jpg), [the last seven](images/art-views/world_seven.jpg); [walking in circles](images/art-views/four_circle.mp4); groups that turn and shoot: [1](images/art-views/four_turn.mp4), [2](images/art-views/eight_turn.mp4), [3](images/art-views/seven_turn.mp4); [a crowd up and down the screen](images/art-views/crowd.mp4); [a mixed battle](images/art-views/battle.jpg); [falls](images/art-views/falls.mp4). A sheet of each unit lies beside them, the old side on top.

What still gives it away:

- Big units have six directions: going straight up they show their back from the left or right, and swap when they cross the vertical.
- A mirrored unit is left-handed. The original did that too, but a club that changes hands shows more from behind.
- Views change at once, there are no frames between them.
- Falls are drawn from the side only, so whoever dies facing us turns first.
- Rounds of looking and mending: five for the Archer, three for the Wolf, Zombie, Thornblade, Rhino and Sapper, one to three for the others, not five for all.

What it costs a unit: 100 to 330 lines of script and 60 to 200 frames; a small one on two legs is a page of letters on `walker.py`, a new beast or machine takes a body of its own. All 19 made the atlas grow from 4096x3240 to 4096x4464, so its two textures from 106 to 146 MB of video memory, and 9.5 MB in the repo.

**All 49** are realistic, and by the same way: about 15 are small walkers and beasts for which the tools are there, the rest big or flying ones that need a design of their back each. Reckon with an atlas of about 4096x7800 then (255 MB for both textures), so pack by map or by faction, or drop frames nobody plays, before going on. Rendering 3D models into sprites was not tried: drawing by script did not disappoint.
