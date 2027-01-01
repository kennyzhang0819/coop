# The showcase: which style?

One battle, one world, two finished styles to pick from. **HD** is modelled units on modelled land. **Pixel** is our drawn sprites, lit, in a world of pixels. You switch between them while the fight goes on. This page takes five minutes to read, the round below about twenty.

## Start

With Godot 4.8, in the folder of the repo, on branch `claude/demo`:

```
godot --path . res://scenes/demo.tscn
```

On a Mac without a `godot` command: `/Applications/Godot.app/Contents/MacOS/Godot --path . res://scenes/demo.tscn`

A battle opens on the foundry in HD. **The first time you open a map in a style takes longest**: it is built and kept, and later starts take a second or two. A bar and a line say what it is doing. To have that behind you, open each map once in both styles before you start judging.

The menu at the left does everything with the mouse. The top line is frames a second, milliseconds a frame, and milliseconds of the graphics card.

## The round

1. **The battle, as it opens.** Press `` ` `` (left of 1) or click HD and Pixel in turn. The same fight goes on, from the same place. *Which do you want to keep looking at?*
2. **Can you read it?** Units 200. *Whose is whose, and what is each, at a glance?* Then Time 1/4, and watch shots, hits and deaths.
3. **Parade.** The arrows at Who go through all four factions. Each unit stands (turning slowly), walks, shoots and dies in a row. Near takes you close. *Which faction is best, which is weakest, in each style?*
4. **March.** The camera goes along. *Do they have weight? Do feet slide? In Pixel, do the turns between side, front and back look right?*
5. **Base.** Humans, Beasts and Plants each have one. *Does it look like a place where somebody works?*
6. **The land.** On Foundry, Moor and Mesa: Tour, then Hide (F9 brings the menu back). *Do units and land look like one game?*
7. **Somewhere else.** Back in Battle, the arrows at Where put the fight before a temple, on a bridge and so on.
8. **Play a little.** Drag a box, right click, A and click to attack-move. It is the real game underneath ([controls.md](controls.md)).

It helps to write down for each style: what you liked at once, the three worst things, and whether you would still like it after an hour.

### Be fair to both

- Compare at the game's own distance first. HD gains when you go near, but nobody plays from there.
- Pixel shows each of its pixels as a whole number of the screen's, so its picture is often a little nearer or further than HD's, and its free camera does not go round: sprites have no such side.
- **Plain** is what the game looks like today, to see how far both have come. **Smooth** is HD land painted plainer with today's models, a side road. Moor does not have it; the menu says so. **Yard** is a small first piece of HD land; in Pixel it borrows another map's.
- "Not made yet" in the menu names what a style still borrows. Red letters mean something is broken: please send a picture (F12).

In Pixel the button Coloured lines draws units with a line in their owner's colour, as it was before. `lines=1` does so from the start, `shake=1` lets hits shake the camera in every style.

## Keys

| | |
| --- | --- |
| `` ` `` | next style |
| F5 F6 F7 | HD, Pixel, Plain |
| F4 | the scene again from its start |
| `,` `.` | slower, faster: 1/4, 1/2, 1 |
| `/` | stops time; styles, camera and pictures still work |
| F3 | the tour of a map; Escape ends it, any letter or click lets you look round where you are |
| F8 | the free camera: drag to turn, wheel to get near, W A S D over the land, Q E round, R F up and down, Z X near and far. Escape ends it |
| F9 | hides everything but the picture, and brings it back |
| F12 | a picture, into `coop-demo` in your Pictures folder |

On a Mac press Fn with the F keys, or use the menu, which has all of them. On a trackpad two fingers or a pinch zoom, in Pixel from one whole size to the next.

**Place, Units** shows everybody: choose for whom, choose a unit, click on the land as often as you like, right click to stop. Clear all leaves the bases.

## Measure

Looks are half of it; the other half is whether your machine draws them. Nobody has seen these styles on a real graphics card yet, so these numbers are news to us too.

```
godot --path . res://scenes/demo.tscn -- measure=1
godot --path . res://scenes/demo.tscn -- measure=1 bake=0
```

The first plays 200 units on every map in every style, 20 seconds each: six to eight minutes, longer if the maps were never opened. Leave the window alone, full size, on mains power. Then a table stands on the screen, and the line under it says which file has it. Send us that file.

The second does the same with Pixel working out its ground anew each frame instead of keeping it. Only the Pixel rows matter: if they are not slower than in the first, the kept ground is not worth its memory. `seconds=5` makes either run shorter and rougher.

What to look at: **GPU ms** at 200 units should stay below 13 (10 for land, light and units, 3 for effects). **Slowest 1%** is what one feels as a jerk: below 16 is smooth at 60.

If HD is too slow, try `quality=low` or `scale=0.6` after the `--` and look whether you would miss anything.

## Straight to something

`-- style=pixel map=moor scene=parade one=beasts two=plants many=200`, in any order, leaves out the clicks. Scenes: `base`, `march`, `battle`, `parade`, `range` (one unit at one target). Who: `humans`, `beasts`, `plants`, `blight`.
