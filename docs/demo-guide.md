# The showcase

The game's own units, land and effects, put on show: battles, parades, bases and marches at the press of a button, to look at and to measure. It is the real game underneath, so you can also play in it.

```
godot --path . res://scenes/demo.tscn
```

On a Mac without a `godot` command: `/Applications/Godot.app/Contents/MacOS/Godot --path . res://scenes/demo.tscn`

It opens with a battle on the ford road on the moor, the map that is painted. **The first time you open a map takes longest**: it is built and kept. A bar and a line say what it is doing.

The menu at the left does everything with the mouse. Its top line is frames a second, milliseconds a frame, and milliseconds of the graphics card.

## A round of ten minutes

1. **The battle, as it opens.** Whose is whose, and what is each, at a glance? Then Units 200, then Time 1/4: shots, hits, deaths.
2. **Parade.** The arrows at Who go through all four factions. Each unit stands (turning slowly), walks, shoots and dies in a row. Near takes you close. Painted so far are Archer, Howitzer, Thornblade, Shambler and Brute; the others here are HD stand-ins ([painted.md](painted.md)).
3. **March.** The camera goes along. Do they have weight? Do feet slide?
4. **Base.** Humans, Beasts and Plants each have one.
5. **The land.** Tour, then Hide (F9 brings the menu back). Foundry and mesa are HD until they are painted.
6. **Somewhere else.** In Battle the arrows at Where put the fight on a causeway, a ramp, before a temple.
7. **Range.** One unit at one target, as long as you like.
8. **Play a little.** Drag a box, right click, A and click ([controls.md](controls.md)).

Red letters mean something is broken: please send a picture (F12).

## Keys

| | |
| --- | --- |
| F4 | the scene again from its start |
| `,` `.` | slower, faster: 1/4, 1/2, 1 |
| `/` | stops time; camera and pictures still work |
| F3 | the tour of a map; Escape ends it, any letter or click lets you look round where you are |
| F8 | the free camera: drag to turn, wheel to get near, W A S D over the land, Q E round, R F up and down, Z X near and far. Escape ends it |
| F9 | hides everything but the picture, and brings it back |
| F12 | a picture, into `coop-demo` in your Pictures folder |

On a Mac press Fn with the F keys, or use the menu, which has all of them. On a trackpad two fingers or a pinch zoom.

**Place, Units** shows everybody: choose for whom, choose a unit, click on the land as often as you like, right click to stop. Clear all leaves the bases.

## Measure

```
godot --path . res://scenes/demo.tscn -- measure=1
```

200 units in an endless battle on each of the three maps, 20 seconds each, with armies of their own (`MEASURED` in `view/demo/roster.gd`) that stay as they are, so that numbers can be compared with older ones; with opening them some two minutes. Leave the window alone, on mains power. Then a table stands on the screen, and the line under it says which file has it. `seconds=5` is quicker and rougher; `quality=low` or `scale=0.6` beside it show what those bring, each in a file of its own.

**GPU ms** should stay below 13: 10 for land, light and units, 3 for effects. **Slowest 1%** is what one feels as a jerk: below 16 is smooth at 60. By eye it ran at about 90 frames a second on a MacBook M3 Pro.

## Straight to something

`-- map=mesa scene=parade one=beasts two=plants many=200`, in any order. Scenes: `base`, `march`, `battle`, `parade`, `range`. Who: `humans`, `beasts`, `plants`, `blight`. Words it does not know (`hd=1`, `paint=1`, `style=...` of older command lines) are passed over.

## How it is made

`view/demo/board.gd` is the game's board (`view/board3d.gd`) with `stage.gd` putting scenes on it, `roster.gd` saying who is in them and in what numbers, `panel.gd` the menu, `eye.gd` the free camera and the tour, `meter.gd` the measuring. `sights` in a map's JSON are what the tour visits (each may say `span`, `yaw`, `pitch`); those with `shot` are places for a battle. Check: `sh tests/all.sh demo`. Pictures: `tools/demo_shot.gd`.
