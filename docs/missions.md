# Missions

A mission is numbers (`data/missions/<id>.json`) and a small script (`sim/missions/<id>.gd`) on top of two things every mission has: the frame (`sim/missions/mission.gd`) and the enemy (`sim/missions/foe.gd`). Play one: `godot --path . -- mission=freight difficulty=normal me=shepherd` (`seed=` for the same game again). Without `mission=` one is in the sandbox, which is as it was.

## Night Freight

The Blight moves its stock by night over our rails. On the large foundry, alone, from a hall, twelve workers and 50 ore.

- **Stop the trains.** Eight of them, the first at 4:00, then one about every two minutes, on the upper or the lower track, announced 40 s ahead. Six and seven come together. A train needs three minutes to cross and never stops. It is down when its engine is.
- **Let too many through and it is lost**: the fourth on Easy, the third on Normal, the second on Hard and Cruel. So it is when the last hall falls.
- **Won** when the last train is down, after 18 to 20 minutes.
- **Bonus**: two night mails at 9:30 and 13:45, nearly twice as fast and hardly guarded. 300 ore and 200 oil each.
- A train pays 150 ore and 100 oil. A car broken before its engine pays 40 and 25; what is still coupled when the engine falls burns with it.
- **Nothing is at the base before 3:30**, and that is one or two Shamblers. Then a full wave every two minutes or so and raids of half a wave between them, from four sides. On Easy and Normal the raids and seven tenths of each wave gather beside the tracks and go along with the next train; on Hard half, on Cruel a fifth. Each of the two Blight Dens that is destroyed takes a quarter of every later wave away.
- The wild camps are there as in the sandbox.

Numbers: `data/missions/freight.json`, times in seconds. Trains have `cross`, the seconds they need, and waves the second at which they **arrive**: when they set off, and what the notice says, is reckoned from the way to the nearest hall. Houses and spines of the Blight, tracks and gates come from the map. So the mission runs on any map with two tracks; only `gather` and `posts` are places.

### How hard it is, by a script

`tools/play_mission.gd` trains workers without a pause, takes a second base at 1:40 and a third at about 5:00, keeps three tenths of its army at home and sends the rest to the train nearest to getting away. It calls each power as it is ready, steps out of no circle, casts nothing and leaves the dens alone: better than a person with the economy, worse in a fight. No nodes. Two games each, against the Bile and the Flood (seeds 2 and 3); the Marshal four on Hard.

| Won | Marshal | Shepherd | Gardener | Houses lost in a game |
| --- | --- | --- | --- | --- |
| Easy, before the commanders were made anew | 2 of 2 | 2 of 2 | 2 of 2 | none |
| Normal | 2 of 2 | 2 of 2 | 2 of 2 | 1 to 3 |
| Hard | 3 of 4 | 2 of 2 | 1 of 2 | 1 to 9 |
| Cruel | 0 of 2 | 0 of 2, both at the last trains | 0 of 2 | 2 to 12 |

- **The Marshal** lost every game on Hard before he had his Standard, with 200 army: his is the slowest, and the tracks lie 80 cells apart. Troops that land where he fights were the answer.
- **The Bile**, which shoots, is the hardest mix.
- **One army cannot be everywhere**: a script that took all of it to each alarm lost on Normal. Some have to stay at home.
- **Who does nothing at all** has lost after 7:45, 5:53, 5:32 and 4:56 from Easy to Cruel.
- **Quiet**: nobody is hit in the first three and a half minutes, unless one goes for a camp; later at most 68 s.

## The enemy

`foe.gd`, for every mission. It gets nothing beyond its budget.

- **Budget** in ore: `grow` of `data/missions/armies.json`, 60 + 70 a minute + 20 a minute squared, times the difficulty's `budget` (`DIFF` in `sim/defs.gd`).
- **Mix**: one of three for the whole game, drawn by the seed: the Flood, the Bile, the Giants. Each kind has a weight and a minute from which it comes; the difficulty's `tier` moves that minute.
- **Waves** walk at the pace of the slowest until they meet somebody, then go for the nearest house.
- **Guards** keep a place. If one is hit or sees somebody, all come, up to 17 cells from it; when nobody is left there they go home and mend slowly.
- **Escorts** walk beside somebody. If he falls, they go for the base.
- **Casters** cast where at least three stand together.

## The frame

`World.begin({"game": "freight", ...})`. What the view needs, all of it in docs/sim.md: the events `goals`, `say` and `over`; `world.mission.goals(world)` gives objectives and clocks as `view/hud/goals.gd` takes them, `marks(world)` what the minimap shows besides what one sees (`what`: `train`, `mail`, `gate`; `p`, `life`), `score` what the page at the end shows.

A new mission: a JSON with at least `name`, `map`, `text`, and a script that fills in `_begin`, `_second`, `fell`, `goals`, and calls `finish(w, "won")`. If it ever brings units of a race other than the commanders' and `blight`, add that race to `_who_may_come` in `view/board3d.gd`, which loads their looks behind the loading picture; else the game halts when each is first seen.

## Trying it

`tools/play_mission.gd` plays one by a script in about half a minute: `-- me=marshal difficulty=hard seed=2 say=1`, `idle=1` does nothing. `tools/fight_shot.gd` takes pictures of one. `tests/mission_check.gd` is the check.
