# The showcase

Two finished-looking styles, HD and Pixel, on the same maps in the same battle, to pick one. Plain is what the game looks like today. Where a map has HD land there is a fourth, Smooth: that land painted plainer, with today's models.

`godot --path . res://scenes/demo.tscn`

The menu at the left does everything with the mouse. `style=pixel map=moor scene=parade one=beasts two=plants many=200` starts elsewhere.

## Ten minutes

1. **Battle, as it opens.** Press `` ` `` a few times: the same fight goes on in the next style, from the same place. Which one do you want to keep looking at? Can you tell at a glance who is whose, and what each is?
2. **Units 200.** Is it still readable? Watch shots, hits and deaths, then 1/4 speed.
3. **March.** The camera goes along. Do feet slide? Do they look as if they had weight? In Pixel some have views from every side and the others face left or right only: does that bother you when they walk up or down?
4. **Parade**: the first in each row turns slowly, so watch how each style shows it from behind. All four factions with the arrows at Who, first All, then Near. Each stands, walks, shoots and dies in a row.
5. **Range.** One unit at one target. The Howitzer, sieged, and the Sun Reed are good to begin with.
6. **Base.** Does it look like a place where somebody works?
7. **Tour**, on every map in both styles. Then Hide and look at the land alone.
8. **Where**, in a battle, puts it on a bridge, a ramp, before the temple.
9. Play a little: select, attack-move, cast. The controls are the game's ([controls.md](controls.md)).
10. Last, the numbers: `godot --path . res://scenes/demo.tscn -- measure=1`. About five minutes, then one table on the screen; the line under it says where it was saved. Do not touch the window meanwhile.

What a style does not have yet stands in the menu, under the numbers ("Not made yet: ..."), and is lent by Plain meanwhile: do not judge the style by that. Red letters in the middle mean something is broken.

## Keys

| | |
| --- | --- |
| `` ` `` (left of 1), F5 F6 F7 | next style; HD, Pixel, Plain |
| F4 | the scene again from its start |
| `,` `.` | slower, faster: 1, 1/2, 1/4 |
| `/` | stops time; styles, camera and pictures go on working |
| F8 | the free camera: drag to turn, wheel to get near, W A S D over the land, Q E round, R F higher and lower, Z X nearer and further. The game takes no orders meanwhile. Escape ends it |
| F3 | the tour; any letter or click lets you look round where you are, Escape ends it |
| F9 | hides everything but the picture, and brings it back |
| F12 | a picture, into `coop-demo` in your Pictures folder |

On a Mac the F keys need Fn unless they are set to be F keys; the menu has all of them. On a trackpad two fingers zoom, in the free camera they turn, a pinch zooms.

**Place, Units** opens everybody: choose for whom, choose a unit, click on the land as often as you like, right click to stop. Clear all leaves the bases.

Pixel shows a texel as a whole number of screen pixels, so its picture may be a little nearer or further than the others, and its free camera does not go round: sprites have one side.

## For whoever makes a style

- A look is `view/demo/look_<name>.gd` and has four pieces: land, units, effects, light. What it lacks it takes from the plain look and names in `missing`; what is there but does not work goes into `broken`, which stands on the screen in red and fails the check. `look.gd` says what is called when.
- **HD.** Land and light: `Dresser` (docs/art-maps.md) wherever there is a `data/land/<map>.json`. Units: every `art3d/units_hd/<name>.json`.
- **Smooth.** The same land with `Kit.smooth` and the units of `art3d/units/`, on maps whose theme has all its ground tiles in `art3d/hd/smooth/` too.
- **Pixel.** After new views in `art/views/` run `tools/pixel3d/atlas.py`. Land: `KINDS` in `view/pixel3d/land.gd`, `MOODS` in `view/pixel3d/mood.gd` and `art3d/pixel3d/<map>.webp`; without all three it takes those of an old map (`LIKE` in `look.gd`). Units, effects and rings: docs/art-pixel3d.md.
- **Maps.** `data/maps/<map>.json`; until it is there, `data/art_maps/<map>.json`, else an old map in its place. `sights` in a map is what the tour visits (each may also say `span`, `yaw` and `pitch`), and battles can be put on those with `shot`. `yard` is the first piece of HD land, small and the most finished.
- Who is in it and in what numbers: `view/demo/roster.gd`. The scenes: `view/demo/stage.gd`.
- Check: `sh tests/demo.sh`, all parts of `tests/demo_check.gd` side by side. Pictures: `tools/demo_shot.gd`.
