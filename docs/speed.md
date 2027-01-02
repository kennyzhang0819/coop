# Speed of the sim

Goal: 300 fighting units and two bases of 40 workers at 4 ms a tick or less on the cloud machine (Xeon, 2.1 GHz), and no spikes. **Reached for all but the goal scene itself, which stands at 4.7 ms.** The tick also runs beside the drawing now, so a frame rarely waits for it.

Milliseconds a tick. Before is `main` at 8322467, measured right before this branch on the same maps:

| Scene | Before: mean, p95, worst | Now: mean, p95, worst |
|---|---|---|
| `battle`: 300 fight, the fallen replaced | 32.9, 51.3, 63.0 | 4.0, 4.7, 5.2 |
| `goal`: the same and two bases of 40 workers | 34.6, 48.4, 73.1 | 4.7, 5.6, 7.8 |
| `march`: 300 down the ramps and through the pass | 18.8, 22.7, 32.3 | 2.7, 3.5, 5.3 |
| `economy`: two bases of 40 workers | 1.8, 2.5, 4.4 | 0.6, 0.9, 1.2 |
| `idle`: 300 stand about | 8.5, 12.8, 18.0 | 1.7, 2.1, 2.5 |
| `waves`: 60 enemies every 12 s across the map | 12.9, 18.0, 30.0 | 1.7, 2.5, 3.8 |

With a cap of 200 a player, 1 January 2027, `goal` with more on each side (`side=250`; two bases, all fight), four cores:

| Units in all | mean, p95, worst |
|---|---|
| 370 | 5.3, 6.3, 7.1 |
| 469 | 7.3, 8.7, 10.0 |
| 567 | 9.4, 11.2, 13.3 |

568 who march 6.2, 8.5, 10.6; 588 who stand about 3.6, 4.8, 6.2. 400 who walk in one order: 5.3 ms, 95% there after 15 s (200: 2.4 ms, 12 s). A tick may take 50.

The machine is shared and drifts by a fifth from run to run: compare two versions by turns, never with a number from yesterday.

## Measuring

- `tools/sim_bench.sh [ticks=400] [runs=2]`: all scenes, half a minute. One: `godot --headless --path . -s tools/sim_bench.gd -- goal`. The columns are the parts of `World.step()`; `World.probe` is told after each. The scenes are in `tools/sim_scenes.gd`; its places are those of `trains` before it was mirrored, turned by `at()`, so that old versions can be measured too.
- `tools/crowd_bench.gd`: how bodies behave in a crowd.
- `tools/paths_bench.sh`: how units walk, in numbers; `tests/paths_check.gd` holds them.
- `tests/speed_check.gd` (`part=same`, `walk`, `crowd`, `time`), `tests/clock_check.gd`.

## How it works

- **Packed arrays.** Every unit has a `slot` in arrays of `state.gd`: place, radius, whether it is a target (`_mask`), whom it pushes (`_layer`). `_enlist` renews them every fourth or eighth tick. Buckets are linked lists in two of them. Resources and neutrals have no slot; they are in `_nodes`, all else in `_doers`, buildings also in `_houses`.
- **Thinking every fourth tick** (`STRIDE`). `go`, `attack` and `_rest` set `u.wake`; until then a unit only goes on by `u.vel`, for `u.coast` ticks. Every eighth if no foe is within 12 cells (`u.alarmed`). Who waits for his weapon sleeps until it is ready, 8 ticks at most. A command wakes at once. Whatever does not set `wake` thinks each tick, so a new order is right without knowing of this.
- **`tick % n` in what a unit thinks** does not work, since it may sleep over that tick: use `_each(u, n)`.
- **What a kind says is copied** into the unit by `_facts` (`armed`, `aims`, `lively`). Whoever changes `u.d` himself calls it. Speed and reach (`pace`, `reach`) are renewed in `_wane`, every 32 ticks or while buffs cling.
- **Finding a target** goes ring by ring of buckets from the inside and stops when nothing further out can be nearer.
- **Ways are shared** by all who go from the same 8 by 8 cells to the same place (`_routes`, dropped when a building comes or goes). Only the corners are kept, and a group passes them side by side. `EFFORT` limits the search in a tick; the rest wait, a few ticks at most. A goal that cannot be reached is known before the search (docs/sim.md, How units move).
- **Sight** is drawn over six ticks, each unit once. Who stands below high ground draws rows without it (`_from_below`), kept for each cell and radius.
- **The class of a target** (docs/sim.md) lies in `_pen` and `_hurts`, renewed with the rest by `_enlist`; who shoots at a dangerous one in reach does not look again.

## Crowds

Pairs of neighbours are looked for every fourth tick and dealt with every second. What they do then: docs/sim.md, How units move. The table is of the first rewrite.

| | Before | Now |
|---|---|---|
| 60 walk to a point: standing, overlap then | 14.2 s, 8.1% | 10.7 s, 0.5% |
| 200 walk to a point | 25.6 s, 7.0% | 18.4 s, 3.8% |
| 40 fly to a point | 12.6 s, 17.7% | 8.7 s, 5.1% |
| 120 down the ramps | 15.0 s | 13.4 s |
| 40 through 40 | 9.6 s | 8.0 s |
| 24 wolves on a Brute: how many bite, overlap | 11, 21.3% | 12, 7.4% |

Overlap is the mean over all bodies of how deep each stands in its worst neighbour.

## A swarm

A hero in a fortress with three gates, 80 allies, 350 enemies kept up on three roads, gates that fall one by one, a blow that kills by the dozen (`tools/stand_scene.gd`): `godot --headless --path . -s tools/stand_bench.gd`. On four cores in the cloud, 441 bodies, 1700 ticks:

| ms a tick | mean | 95 of 100 | 99 of 100 | worst |
|---|---|---|---|---|
| ways that end at the wall, the crowd idle before it | 4.1 | 5.5 | 6.3 | 9.0 |
| all hit the gates, as first written | 8.0 | 11.2 | 12.7 | 14.1 |
| now | 4.4 | 5.8 | 7.5 | 9.0 |

What did it: who waits behind others sleeps up to four seconds; before a wall nobody looks round for a target at every step (`u.dull`); who cannot be got at is thrown out before it is measured; who goes for a gate keeps to it, and does not ask for his way to the keep in between.

In the real fortress (`land=1`: last_gate, 80 who hold the walls and fall back, 350 enemies, gates and walls that break by themselves, 509 bodies at most; `runs=3`, each tick by its quickest run): 5.6 mean, 8.2, 10.1, 12.2 worst, one tick of 2000 over 12. The peaks are the seconds after a piece fell, when everybody asks for a new way.

**What they cost to show** (`tools/swarm_view.gd`, 430 bodies, all in the picture, on the processor alone, ms a frame): with more than 120 bodies in the picture (`CROWD` in `view/units3d.gd`) small ones turn and move their limbs in every second frame, with more than 240 in every third, each in another one, by the time that went by. The hero, large ones and houses move in every frame, and all glide in every frame. Who walks or stands as before is not asked what to play.

| | all fight | all walk |
|---|---|---|
| before: choosing and placing, limbs and the rest | 17.5 + 9.5 | 16 + 7.5 |
| now | 12.5 + 4 | 6.5 + 3 |

Effects and bars take 2 more. Who dies by the dozen falls over the next pictures, twelve or a third of them in each (`FALL` in `view/fx3d.gd`), so sixty at once cost no frame more than 3 above the others.

**The run itself** (`tools/stand_cost.gd -- mode=stand me=hunger at=3,10,15,19`, `thick=140` waits for the thickest moment; the painted land, a bot plays), ms a frame without the tick, which runs beside the drawing:

| minute | enemies | half the frames under | 19 of 20 under | limbs and the engine | units | the HUD and the keys (`play3d`) | effects |
|---|---|---|---|---|---|---|---|
| 4 | 33 | 6.9 | 11.3 | 3.2 | 2.3 | 1.2 | 0.5 |
| 9 | 54 | 9.3 | 15.5 | 4.0 | 3.8 | 1.3 | 0.7 |
| 14 | 108 | 9.0 | 13.5 | 3.8 | 3.4 | 1.2 | 0.7 |
| 17 | 162 | 10.8 | 16.8 | 4.4 | 4.5 | 1.3 | 0.9 |

Not measured, as there is no card here: what the card takes for 400 bodies, each drawn twice for its ink and again for its shadow. `godot --path . res://scenes/main3d.tscn -- stress=400 seconds=30` and `tools/split3d.gd -- units=400` say it on a real machine.

## What it changed in the game

- **Workers earn more, and the same at every base**: 610 to 655 ore in the first minute on every map with every commander, where it was 385 to 675. The way to a patch used to end at any free cell beside it, for some bases on the far side.
- Loaders carry 7 instead of 10, so that two still bring about 225 ore (no Loaders any more: docs/values.md has the income).
- Units react up to 0.2 s later, and set out for a foe beyond their range up to 0.4 s later.

## The tick beside the drawing

`view/clock.gd` starts a tick that falls due in the next frame at `frame_pre_draw` and waits for it at `frame_post_draw`. No script of the main thread runs in between, so nobody can read or command half a tick, and nobody has to know of it. `_process`, `_input` and `_draw` are safe; code called by `RenderingServer` while it draws, or threads of one's own, may not touch the world. `clock.heard` is called once after every tick. `-- aside=no` turns it off, to compare.

It hides as much of a tick as the drawing takes, waiting for the screen included. On the cloud machine it can hardly be judged: 7 fps with software Vulkan, where only one of three ticks a frame can go aside (4.2 ms became 2.5). It has yet to be measured on the MacBook: `-- stress=200 seconds=30`, with and without `aside=no`.

## Rust?

Not needed now. An estimate, nothing was tried:

- **Gain**: screep's port made its fight over a hundred times as fast. Here `move`, `combat`, `state` and the loop of `world` would come to 0.1 to 0.3 ms. But casts, economy and powers would have to go along, or units be copied back and forth each tick, which costs some 0.3 to 0.5 ms alone.
- **Work**: `sim/` is 4100 lines, still changing daily; screep's fight is 11 000 lines of Rust with a checker that compares both after every tick, libraries for three systems, and every rule written twice from then on.
- **When**: once the rules stand still, if 300 units are not enough or if the game has to play itself quickly, for balance or an AI that looks ahead.

Cheaper before that: `STRIDE` 5 or 6, which gained 0.1 to 0.25 ms when tried.

For two machines in lockstep: sines and angles come from each system's own library and may differ in the last bit between macOS and Windows. That was so before, and has to be looked at in stage 5.
