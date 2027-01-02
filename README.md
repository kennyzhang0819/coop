# coop

A co-op real-time strategy game for two, in Godot 4.8: how close can agents get to StarCraft II's co-op mode, with names, art and maps of our own? The 49 units come from Pixel Bonk (`screep`), where each was made to do the job of one StarCraft II unit.

![A crossroads on the moor](docs/images/painted/moor_34.jpg)

## Start

With [Godot 4.8](https://github.com/godotengine/godot/releases/tag/4.8-stable) (on a Mac without a `godot` command: `/Applications/Godot.app/Contents/MacOS/Godot`), in this folder:

    godot --path .                                  # the game's sandbox: build, train, fight. -- map=mesa me=shepherd ore=5000 oil=5000
    godot --path . res://scenes/demo.tscn           # the showcase: battles, parades and bases at the press of a button
    godot --path . res://scenes/sounds.tscn         # every sound by its name, one after the other; B marks a bad one
    sh tests/all.sh                                 # every check, about a minute (three the first time)

Nothing has to be imported or built. The first time a map opens it is built and its pictures are packed and kept, which takes up to two minutes; later it takes some seconds, and after an update a little more for what has changed.

## Play

The keys are StarCraft II's: drag a box, right click, A and click to attack-move, Ctrl and a digit for a group. All of them: [docs/controls.md](docs/controls.md). What to look at in the showcase: [docs/demo-guide.md](docs/demo-guide.md). What the game is: [docs/gameplay.md](docs/gameplay.md).

## State

- **In:** every unit, building, ability and upgrade of three commanders; an economy that runs by itself, camps to farm on the moor; controls and HUD; six maps; effects. About 90 frames a second in the painted demo on a MacBook M3 Pro.
- **The look is decided:** painted ([docs/painted.md](docs/painted.md)). Five units and the moor are painted so far; all else are stand-ins.
- **The first mission**, Night Freight, for one player: `godot --path . -- mission=freight` ([docs/missions.md](docs/missions.md)).
- **Not in, on purpose:** an ally, online play, more missions ([docs/plan.md](docs/plan.md)).

## Where things are

| | |
| --- | --- |
| `sim/` | the whole game state, without a single node: the same commands give the same game |
| `view/` | everything one sees and presses; `view/demo/` is the showcase |
| `data/` | numbers, maps, and what stands where on them |
| `art/`, `art3d/` | pictures of the HUD; models, land and effects, read as bytes |
| `tools/` | the scripts that make the art, and those that take pictures and times |
| `tests/` | one file a check |
| `docs/` | [the plan](docs/plan.md); the sim: [sim](docs/sim.md), [units](docs/units.md), [values](docs/values.md), [speed](docs/speed.md), [layouts](docs/layouts.md); the view: [board](docs/3d.md), [painted](docs/painted.md), [models](docs/models.md), [land](docs/land.md), [effects](docs/effects.md), [controls](docs/controls.md) |

An earlier state with other styles (pixel, smooth, HD) is on the branch `claude/archive-all-styles`.
