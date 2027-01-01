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

## The Long Night

The large moor, alone. **By day one goes out and burns, by night one holds.** `data/missions/long_night.json`, `sim/missions/long_night.gd`.

- **Won** when every house of the Blight is burned: 31, in ten hamlets and its heart. **Lost** when the last hall falls.
- **Three roads lead to the base, and each is fed by the hamlets beside it.** When the last house beside a road is burned, nobody comes that way any more. So one chooses which side falls silent first: the north is rich and far, the east short, the south winding.
- **By night** the swarm rises at the feet of the three roads, in a stream and not in one wave. Most of it goes where the army is, a part for the houses. At daybreak whatever is left of it burns. Burned houses take up to half of a night away, yet each night is worse than the one before.
- **The fifth night does not end** (20:20). The sun stays down, and with every minute the swarm grows as with a night before. So a game is over by about 23 minutes, one way or the other.
- When all three roads are silent the heart still sends its own, half as many.
- **The night's monsters.** Four there are, three come in a game, in an order the seed draws: one from the second night on, one more each night. Driven off by night it is back the next one, with the wounds it had. By day it sleeps in its lair, which the map shows once it has come: who goes there kills it for good, 200 ore and 150 oil. **That is the bonus, 3 of 3.**

| Monster | What it does | The answer |
| --- | --- | --- |
| **The Swollen One** | walks slowly at the houses; where it falls a circle swells for 1.6 s, and then it bursts; five times as hard on houses | shoot it far from home, then step back |
| **The Howler** | keeps behind the swarm and howls: all round it run and bite 40% faster | go out to it, or outrange it |
| **The Gravekite** | flies; drops rot on the thickest crowd, a circle 1.5 s before | something that hits flyers, and no crowds |
| **The Tall One** | strikes the ground, a wide circle, and hits like a ram | step out, shoot on |

Minute by minute, on Normal:

| | |
| --- | --- |
| 0:00 day 1 | one hall, 12 workers. The Bull below the hall; a first small hamlet at the mill, two houses and four Shamblers, can burn before dusk |
| 3:20 | "Night in 60 seconds" and from which sides |
| 4:20 night 1 | 75 s: a dozen or two weak ones, one after the other |
| 5:35 day 2 | 2:30 long, as each day. One or two hamlets, a first expansion |
| 8:05 night 2 | the first monster |
| 9:30 day 3 | the army is worth something: two or three hamlets, or one and a lair |
| 12:00 night 3 | the second monster, and the first large ones of the mix |
| 13:35 day 4 | the heart, if two sides are silent |
| 16:05 night 4 | all three; twice night 3 |
| 17:50 day 5 | the last day |
| 20:20 | the long night: who still has half of it before him loses |

![The first night](images/gameplay/long_night.jpg)

**Why again**: three mixes of foes, four monsters in another order each game and with other lairs, and the choice of the side.

## The Old Bell

The large mesa, alone. **Hold the temple in the middle, strike at what feeds the assault, and choose when to ring.** `data/missions/old_bell.json`, `sim/missions/old_bell.gd`.

- **Won** when eight assaults are beaten; the eighth brings **the Bellbreaker**. **Lost** when the bell breaks, or the last hall falls.
- Assaults come down three canyons, west, south and east: one at first, then two, in the end all. Each is announced 60 s ahead, with its sides. They go for the bell and not for the base; only on Hard and Cruel small raids go there.
- **The bell is the player's, and ringing it cracks it.** Each toll takes a part of its life; it mends only slowly. 20 s between two tolls.

| Toll | Costs | Does |
| --- | --- | --- |
| **of Stone** | 12% | every foe within 16 stands still for 5 s. The great ones only stagger, for 2 |
| **of Mending** | 8% | all of ours within 16, flesh, wood and iron, get back 40% of their life in 8 s |
| **of Calling** | 5% | the whole army stands by the bell, wherever it was. So one may dare to be far away |

- **Three feeders**, a den with a garrison in each canyon's depth. A feeder destroyed halves everything that comes from its side, gives the bell 15% of its life back, and pays 200 ore and 150 oil. **All three: the bonus.** They grow stronger with the clock, so early is cheaper, and the army is away meanwhile.
- **The Bellbreaker** strikes the ground (a wide circle, 1.6 s) and throws three rocks at once (small circles, 1.3 s). He walks straight to the bell.

Minute by minute, on Normal:

| | |
| --- | --- |
| 0:00 | one hall, 12 workers; two Bulls at home. Four Shamblers stand at the temple, and who drives them off can ring |
| 4:30 | 1st assault, one side, a handful of weak ones |
| 6:15, 8:00 | 2nd, 3rd: another side, then two at once |
| 7:00 to 9:30 | the first good chances for a feeder |
| 9:45, 11:30 | 4th: one side, heavy. 5th: two |
| 13:15, 15:00 | 6th: all three. 7th: two, heavy |
| 16:45 | 8th: the Bellbreaker from the heart of the Blight, and all three sides with him |
| about 18:00 | the end |

![The Toll of Stone: who has stars round his head stands still](images/gameplay/old_bell.jpg)

**Why again**: which sides come when is drawn by the seed, and three mixes; whether one plays with the bell (many tolls, no feeder) or with the clock (three feeders, no toll) are two different games, and the three commanders want different ones.

### How hard the two are, by the script

Two games each on Normal and Hard (seeds 2 and 3: the Bile, the Flood), one on Easy and Cruel. The script meets assaults, goes for hamlets, lairs and feeders it thinks it can take, rings when it is worth it, and never steps out of a circle.

| Won | Marshal | Shepherd | Gardener | A won game |
| --- | --- | --- | --- | --- |
| Long Night, Easy | 1 of 1 | 1 of 1 | 1 of 1 | 14:30 to 17:00 |
| Normal | 2 of 2 | 2 of 2 | 2 of 2 | 17:00 to 20:00 |
| Hard | 1 of 2 | 2 of 2 | 0 of 2 | 15:30 to 21:00 |
| Cruel | 0 of 1 | 0 of 1 | 0 of 1 | |
| Old Bell, Easy | 1 of 1 | 1 of 1 | 1 of 1 | 17:45, the bell at 86 to 100% |
| Normal | 2 of 2 | 2 of 2 | 2 of 2 | 18:00, the bell at 26 to 77% |
| Hard | see below | | | 18:00 |
| Cruel | 0 of 1 | 0 of 1 | 0 of 1 | |

- The Old Bell on Hard: with assaults (`by`) at 0.86 of the usual budget 2 of 6 were won, at 0.79 5 of 6. It stands at 0.83 between them, which was not played.
- **Nobody is hit in the first four to five minutes** of the script's games: it takes no camp before the first night or assault. A person has camps, the mill (two houses, a few weak guards) and the picket at the temple.
- On Normal 0 to 7 houses of the base are lost in The Long Night, none in The Old Bell.
- A tick takes 2 to 3 ms, 15 to 40 at worst with four games side by side.
- Who does nothing loses on every difficulty (`part=idle` of the checks).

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

A new mission: a JSON with at least `name`, `map`, `text`, `goals_text`, `minutes`, `order` (the prepare screen reads them), and a script that fills in `_begin`, `_second`, `fell`, `goals`, and calls `finish(w, "won")`. If it ever brings units of a race other than the commanders' and `blight`, add that race to `_who_may_come` in `view/board3d.gd`, which loads their looks behind the loading picture; else the game halts when each is first seen.

## Foes with a name

`bosses.gd`, `data/missions/bosses.json`: what each does beside its weapon, `circle` (a mark on the ground, the blow after `wait`; `n` 1 under the thickest crowd, more under as many single ones) or `howl`; `back`: it keeps so far off; `burst`: where it falls. They are units of `data/units.json` with `like`, painted as the one they are like, and larger. The mission adds them (`bosses.add`), sends them and says what their death means.

Places are named after the map's `places` with an offset (`mission.at`), and houses look for firm ground themselves (`mission.stand`), so a map can be changed without the mission's numbers.

## Trying it

`tools/play_mission.gd` plays one by a script in about half a minute: `-- me=marshal difficulty=hard seed=2 say=1`, `idle=1` does nothing. `tools/fight_shot.gd` takes pictures of one. `game=long_night`, `game=old_bell` play the others (`ring=0` never rings, `feeders=0` stays at the bell). `tests/mission_check.gd`, `long_night_check.gd`, `old_bell_check.gd` are the checks.
