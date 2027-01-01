# The painted Plants

How each was made and what is weak about it. The look and its rules: [painted.md](painted.md). Scripts: `tools/models_painted/<name>.py`, `<name>_motion.py` for clips, and `plants_brush.py`, which they share: `wood`, `husk`, `blade` (leaves), `spike`, `amber` are the skins, `fronds` lays few broad leaves.

- Everything is a step greyer and darker in the scripts than it should look: saturation is raised twice on the way.
- Against the green of the moor: bark darker than the grass, leaves blue as pines are, pale dead wood and the owner's leaves on top.
- **`grow`** (3.6 s) is a clip of the Plants: it plays while a unit unfolds in a field (`_growing` in `view/units3d.gd`). Who has none is only made bigger.
- Look at them: `tools/lineup_shot.gd` (side by side on the moor, one start for many pictures), `tools/act_clip.gd` (what the sim lets them do, as frames).

## Ironbark

![Near by, in the game, and its shot](images/units/ironbark.jpg)

An old stag of a tree: bare boughs for antlers, a carved face with a beard of roots, the owner's leaves like a saddle, a pine on his rump. The log he carries ends in a bud: it closes round the light and bursts open with the shot, 0.17 s after the sim fires. He shakes his antlers and sets a root anew when idle. Deaths: kneels and withers; log, crown and antlers blown off; rears burning and falls on his side. Weak: from behind and far the pine hides the face; feet turn on the spot without stepping.
