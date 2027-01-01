# Missions

A mission is numbers (`data/missions/<id>.json`) and a small script (`sim/missions/<id>.gd`) on top of two things every mission has: the frame (`sim/missions/mission.gd`) and the enemy (`sim/missions/foe.gd`). Play one: `godot --path . -- mission=freight difficulty=normal me=shepherd` (`seed=` for the same game again). Without `mission=` one is in the sandbox, which is as it was.

## Night Freight

The Blight moves its stock by night over our rails. On the foundry, alone: the second base is free land with ore and vents.

- **Stop the trains.** Eight of them, the first at 2:45, then one every two minutes, on the upper or the lower track, announced 30 s ahead. Six and seven come together. A train needs three minutes to cross and never stops. It is down when its engine is.
- **Let too many through and it is lost**: the fourth on Casual, the third on Normal, the second on Hard and Brutal. So it is when the last hall falls.
- **Won** when the last train is down.
- **Bonus**: two night mails at 7:45 and 12:00, twice as fast and hardly guarded. 300 ore and 200 oil each.
- A train pays 150 ore and 100 oil. A car broken before its engine pays 40 and 25; what is still coupled when the engine falls burns with it.
- Waves come from four sides, the first at 1:15. Each of the two Blight Dens that is destroyed takes a quarter of every later wave away.
- The wild camps are there as in the sandbox.

Numbers: `data/missions/freight.json`, times in seconds.

![Train 1 with its escort, the fog taken away](images/gameplay/freight.jpg)

### How hard it is, by a script

`tools/play_mission.gd` builds without a pause and sends its whole army to the train nearest to getting away. It steps out of no circle, casts nothing and uses no powers: better than a person with the economy, worse in a fight. Three games each (seeds 2, 3, 5: one against each mix), so this is a rough picture.

| Won | Marshal | Shepherd | Gardener |
| --- | --- | --- | --- |
| Normal | 3 of 3, no train missed | 3 of 3, none | 3 of 3, none |
| Hard | 1 of 3 | 2 of 3 | 2 of 3 |

An earlier, clumsier script won Casual with all three (one game each) and lost Brutal with all three (two games each). Who does nothing loses after 11:45, 8:06, 6:52 and 5:21 from Casual to Brutal. The Giants are the hardest mix. A game takes 16 to 18 minutes; a tick 1.0 to 1.5 ms, 25.7 at the very worst with four games side by side (50 are allowed).

## The enemy

`foe.gd`, for every mission. It gets nothing beyond its budget.

- **Budget** in ore: `grow` of `data/missions/armies.json`, 60 + 70 a minute + 17 a minute squared, times the difficulty's `budget` (`DIFF` in `sim/defs.gd`).
- **Mix**: one of three for the whole game, drawn by the seed: the Flood, the Bile, the Giants. Each kind has a weight and a minute from which it comes; the difficulty's `tier` moves that minute.
- **Waves** walk at the pace of the slowest until they meet somebody, then go for the nearest house.
- **Guards** keep a place. If one is hit or sees somebody, all come, up to 17 cells from it; when nobody is left there they go home and mend slowly.
- **Escorts** walk beside somebody. If he falls, they go for the base.
- **Casters** cast where at least three stand together.

## The frame

`World.begin({"game": "freight", ...})`. What the view needs, all of it in docs/sim.md: the events `goals`, `say` and `over`; `world.mission.goals(world)` gives objectives and clocks as `view/hud/goals.gd` takes them, `marks(world)` what the minimap shows besides what one sees (`what`: `train`, `mail`, `gate`; `p`, `life`), `score` what the page at the end shows.

A new mission: a JSON with at least `name`, `map`, `text`, and a script that fills in `_begin`, `_second`, `fell`, `goals`, and calls `finish(w, "won")`.

## Trying it

`tools/play_mission.gd` plays one by a script in about half a minute: `-- me=marshal difficulty=hard seed=2 say=1`, `idle=1` does nothing. `tools/mission_shot.gd` takes pictures of one. `tests/mission_check.gd` is the check.
