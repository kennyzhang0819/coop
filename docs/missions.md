# Missions

A mission is numbers (`data/missions/<id>.json`) and a small script (`sim/missions/<id>.gd`) on top of two things every mission has: the frame (`sim/missions/mission.gd`) and the enemy (`sim/missions/foe.gd`). Play one: `godot --path . -- mission=freight difficulty=normal me=shepherd` (`seed=` for the same game again). Without `mission=` one is in the sandbox, which is as it was.

## Night Freight

The Blight moves its stock by night over our rails. On the foundry, alone, as the sandbox: the place of a second base is a free expansion with ore and vents (`ally=gardener` puts him there).

- **Stop the trains.** Eight of them, the first at 2:15, then one about every two minutes, on the upper or the lower track, announced 30 s ahead. Six and seven come together. A train needs three minutes to cross and never stops. It is down when its engine is.
- **Let too many through and it is lost**: the fourth on Easy, the third on Normal, the second on Hard and Cruel. So it is when the last hall falls.
- **Won** when the last train is down.
- **Bonus**: two night mails at 7:45 and 12:00, twice as fast and hardly guarded. 300 ore and 200 oil each.
- A train pays 150 ore and 100 oil. A car broken before its engine pays 40 and 25; what is still coupled when the engine falls burns with it.
- Waves come from four sides. The first sets off at 0:20 and needs a minute and a half to arrive; small raids, a third to a half of a wave, fill the quiet between them. On Easy and Normal the raids and seven tenths of each wave gather beside the tracks and go along with the next train. Each of the two Blight Dens that is destroyed takes a quarter of every later wave away.
- The wild camps are there as in the sandbox.

Numbers: `data/missions/freight.json`, times in seconds.

![Train 1 with its escort, the fog taken away](images/gameplay/freight.jpg)

### How hard it is, by a script

`tools/play_mission.gd` builds without a pause and sends its whole army to the train nearest to getting away. It steps out of no circle, casts nothing, uses no powers, buys fallen workers again but no fallen houses, and leaves the dens alone: better than a person with the economy, worse in a fight. Three games each, one against each mix (seeds 2, 3, 5), so this is a rough picture.

| Won | Marshal | Shepherd | Gardener | Houses of the base lost in a game |
| --- | --- | --- | --- | --- |
| Easy | 3 of 3 | 3 of 3 | 3 of 3 | none |
| Normal | 3 of 3 | 3 of 3 | 3 of 3 | 0 or 1 |
| Hard | 1 of 3 | 3 of 3 | 3 of 3 | 0 to 11 |
| Cruel | 0 of 3 | 0 of 3 | 0 of 3 | 4 to 12 |

- **Needed**: an army that stays at home loses. Who does nothing at all: after 12:03, 10:03, 7:09 and 5:45 from Easy to Cruel. A won game takes 15 to 18 minutes.
- **Quiet**: at most 55 s in which nobody is hit, with the camps; once 109 s on Hard, in a game that was being lost.
- **The base** has no towers, so on Easy and Normal it must not become a chore: small raids go beside the tracks instead, and of each wave only three tenths come to the base. On Hard all of it does. Every attack on the base is announced; it needs 75 to 86 s to get there, from the south west 51 to 60. From the middle of the lower track an army needs some 50 to 60 (reckoned from the length of the way, not measured), so there is little to spare from the south west.
- Pumps on the vents of camps fall to the Brothers when they come back; that is no attack on the base, and not counted above.
- **The last two trains** are stronger on Easy and Normal than the step before, as the army is full by then.
- **The dens are worth the trip, and no must**: told to go there between two trains (`dens=1`), the script's Shepherd won 3 of 3 on a slightly harder Hard with 190 army left, instead of 2 with half of it. For the Marshal, who loses more on the way, and the Gardener it was no gain.
- **The escort is a fight of its own**: nearly always all of it falls before the engine does.
- A tick takes 1.0 to 1.5 ms, 25.7 at the very worst with four games side by side (50 are allowed).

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
