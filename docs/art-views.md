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
| `aims`, `tip`, `s_tip` | where shots leave, from the middle of the cell: one per turn, or one for all |

Clips are those of `art/kinds.json`: `idle walk wind hit rest hold`, with `s_` for the other form and `set` for the change into it. New are `work` (workers, over and over) and `death` (once, two ticks a frame, the last frame is what lies there; only in `side`, for all views). Every view has every clip its unit needs, so nobody falls back in the middle of a fight.

`view/pixel3d/views.gd` is the one table that is read: `pick(kind, face, had)` gives the view, `sheet`, `clips`, `turn`, `tip`, `foot` and `death` the rest. `tools/pixel3d/atlas.py` packs the views as `"<kind>/<view>*1"` with normals like all others; **run it after a pull**, the atlas of this branch is not committed, so that it does not clash with others. Until then everybody shows his side.

## How they are drawn

`tools/pixel/rich/` is a copy of screep's brushes, `tools/pixel/views/unit_<kind>.py` a unit. A pose is written once, in the unit's own space (forward, right hand, up), and `Way` in `space.py` turns it to each view, so that feet, arms and weapons are right in all of them; what is far is drawn first. What gives a unit its face is drawn by hand for each view, in letters or plates: head, back, chest. Light comes from above and a little from the right, as in the originals; a mirrored sprite mirrors its light, also as in the originals.

- `tools/pixel/views/look.py out.png <kind> [zoom] [clips] [views]`: the old pictures and the new, side by side.
- `tools/pixel/views/world.gd`: in the pixel world and in motion: walking in a circle, a group turning and shooting, everybody in all views, a fall.
- `tests/views_check.gd`: the index, the clips, the pictures.
