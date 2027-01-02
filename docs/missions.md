# Missions

A mission is numbers (`data/missions/<id>.json`) and a small script (`sim/missions/<id>.gd`) on top of two things every mission has: the frame (`sim/missions/mission.gd`) and the enemy (`sim/missions/foe.gd`). Play one: `godot --path . -- mission=freight difficulty=normal me=shepherd` (`seed=` for the same game again). Without `mission=` one is in the sandbox, which is as it was.

## Night Freight

The Blight moves its stock by night over our rails. On the foundry, alone, from a hall, six drills and 50 ore.

- **Stop the trains.** Eight of them, the first at 4:00, then one about every two minutes, on the upper or the lower track, announced 40 s ahead. Six and seven come together. A train needs three minutes to cross and never stops. It is down when its engine is.
- **Let too many through and it is lost**: the fourth on Easy, the third on Normal, the second on Hard and Cruel. So it is when the last hall falls.
- **Won** when the last train is down, after 18 to 20 minutes.
- **Bonus**: two night mails at 9:30 and 13:45, nearly twice as fast and hardly guarded. 300 ore and 200 oil each.
- A train pays 150 ore and 100 oil. A car broken before its engine pays 40 and 25; what is still coupled when the engine falls burns with it.
- **Nothing is at the base before 3:30**, and that is one or two Shamblers. Then a full wave every two minutes or so and raids of half a wave between them, from four sides. On Easy and Normal the raids and seven tenths of each wave gather beside the tracks and go along with the next train; on Hard half, on Cruel a fifth. Each of the two Blight Dens that is destroyed takes a quarter of every later wave away.
- The wild camps are there as in the sandbox.

Numbers: `data/missions/freight.json`, times in seconds. Trains have `cross`, the seconds they need, and waves the second at which they **arrive**: when they set off, and what the notice says, is reckoned from the way to the nearest hall. Houses and spines of the Blight, tracks and gates come from the map. So the mission runs on any map with two tracks; only `gather` and `posts` are places.

### How hard it is, by a script

`tools/play_mission.gd` puts a drill on every patch first, takes a second base at 1:40 and a third at about 5:00, keeps three tenths of its army at home and sends the rest to the train nearest to getting away. It calls each power as it is ready, steps out of no circle, casts nothing and leaves the dens alone: better than a person with the economy, worse in a fight. No nodes. Two games each, against the Bile and the Flood (seeds 2 and 3); the Marshal four on Hard.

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

## The Long Night

The moor, alone. **By day one goes out and burns, by night one holds.** `data/missions/long_night.json`, `sim/missions/long_night.gd`.

- **Won** when every house of the Blight is burned: 31, in ten hamlets and its heart. **Lost** when the last hall falls.
- **Three roads lead to the base, and each is fed by the hamlets beside it.** When the last house beside a road is burned, nobody comes that way any more. So one chooses which side falls silent first: the north is rich and far, the east short, the south winding.
- **By night** the swarm rises at the feet of the three roads, in a stream and not in one wave. Most of it goes where the army is, a part for the houses. At daybreak whatever is left of it burns. Burned houses take up to half of a night away, yet each night is worse than the one before.
- **The fifth night does not end** (20:20). The sun stays down, and with every minute the swarm grows as with a night before. So a game is mostly decided by 25 minutes, one way or the other; only a Shepherd on Cruel still held out at 26.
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
| 0:00 day 1 | one hall, six drills. The Bull below the hall; a first small hamlet at the mill, two houses and four Shamblers, can burn before dusk |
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

Select the bell and press Q, W or E: what each costs of its 4000 health stands red under it. The first time a fighter comes near, the player is told so. ([picture](images/gameplay/old_bell_tolls.jpg))

- **Three feeders**, a den with a garrison in each canyon's depth. A feeder destroyed halves everything that comes from its side, gives the bell 15% of its life back, and pays 200 ore and 150 oil. **All three: the bonus.** They grow stronger with the clock, so early is cheaper, and the army is away meanwhile.
- **The Bellbreaker** strikes the ground (a circle of 3.6 cells, 2.0 s) and throws three rocks at once (small circles, 1.3 s). He walks straight to the bell.

Minute by minute, on Normal:

| | |
| --- | --- |
| 0:00 | one hall, six drills; two Bulls at home. Four Shamblers stand at the temple, and who drives them off can ring |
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

With the commanders of 1 January 2027, their powers used and no nodes. Two games each on Normal and Hard (seeds 2 and 3: the Bile, the Flood), one on Easy and Cruel. The script goes for hamlets, lairs and feeders it thinks it can take, rings when it is worth it, and never steps out of a circle.

| Won | Marshal | Shepherd | Gardener | A won game ends at |
| --- | --- | --- | --- | --- |
| Long Night, Easy | 1 of 1 | 1 of 1 | 1 of 1 | 14:46 to 17:21 |
| Normal | 2 of 2 | 2 of 2 | 2 of 2 | 16:19 to 19:22 |
| Hard | 1 of 2 | 2 of 2 | 2 of 2 | 15:45 to 22:41 |
| Cruel | 0 of 1 | undecided at 26:00 | 0 of 1 | |
| Old Bell, Easy | 1 of 1 | 1 of 1 | 1 of 1 | 17:45, the bell at 85 to 87% |
| Normal | 2 of 2 | 2 of 2 | 2 of 2 | 17:50, the bell at 50 to 85% |
| Hard | 1 of 2 | 2 of 2 | 0 of 2 | 18:00 to 18:25 |
| Cruel | 0 of 1 | 0 of 1 | 0 of 1 | |

- Hard was played once more after bosses stand still while they draw back: The Long Night was then won 6 of 6, with its nights raised from 1.2 to 1.45 (`by`) 5 of 6. Six games say little; it is still on the easy side. Normal and Easy of both were won by every commander after it (The Long Night 15:52 to 19:19 on Normal, 14:33 to 17:06 on Easy; the bell at 85 to 87% on Easy). Cruel was not played again.
- Cruel with all twelve nodes, three games each (the commanders' session, before that change): Long Night, Marshal 1; Old Bell, Shepherd 3; the others none.
- **The Gardener loses The Old Bell on Hard, 8 of 8 counted over two sessions**, mostly to the last assault. Traced in one game: her bell is down to a quarter by then, and she has 16 to 21 dear units, some far off, against a crowd of cheap ones. It is the wear of the whole game and what the script builds, more than the last assault; nothing was changed for it.
- **Nobody is hit in the first three to five minutes** of the script's games: it takes no camp before the first night or assault. A person has camps, the mill (two houses, a few weak guards) and the picket at the temple.
- On Normal 2 to 6 houses of the base are lost in The Long Night, at most one in The Old Bell. A script that keeps three tenths of its army at home (`guard=0.3`) needs 19 to more than 26 minutes for The Long Night.
- A tick takes 2 to 3 ms, 15 to 40 at worst with four games side by side.
- Who does nothing loses on every difficulty (`part=idle` of the checks).

## The enemy

`foe.gd`, for every mission. It gets nothing beyond its budget.

- **Budget** in ore: `grow` of `data/missions/armies.json`, 60 + 70 a minute + 20 a minute squared, times the difficulty's `budget` (`DIFF` in `sim/defs.gd`).
- **Mix**: one of three for the whole game, drawn by the seed: the Flood, the Bile, the Giants. Each kind has a weight and a minute from which it comes; the difficulty's `tier` moves that minute.
- **Waves** walk at the pace of the slowest until they meet somebody, then go for the nearest house.
- **Guards** keep a place. If one is hit or sees somebody, all come, up to 17 cells from it; when nobody is left there they go home and mend slowly.
- **Garrisons sleep** (`sim/missions/sleepers.gd`): a guard with `g.sleeps = true` is no bodies at all while nobody of ours is within 34 cells of it and nobody looks there; within 26 it stands there again, in its places, with its wounds, before anybody can see it. While it lies, `g.ids` is empty: ask `Sleepers.count(g)`, and add men with `Sleepers.join`. 600 men in twelve garrisons cost 3.3 ms a tick asleep, 7.0 awake.
- **Escorts** walk beside somebody. If he falls, they go for the base.
- **Casters** cast where at least three stand together.

## The frame

`World.begin({"game": "freight", ...})`. What the view needs, all of it in docs/sim.md: the events `goals`, `say` and `over`; `world.mission.goals(world)` gives objectives and clocks as `view/hud/goals.gd` takes them, `marks(world)` what the minimap shows besides what one sees (`what`: `train`, `mail`, `gate`; `p`, `life`), `score` what the page at the end shows.

A new mission: a JSON with at least `name`, `map`, `text`, `aims`, `minutes`, `order` (the prepare screen reads them), and a script that fills in `_begin`, `_second`, `fell`, `goals`, and calls `finish(w, "won")`. If it ever brings units of a race other than the commanders' and `blight`, add that race to `_who_may_come` in `view/board3d.gd`, which loads their looks behind the loading picture; else the game halts when each is first seen.

## Foes with a name

![The Tall One, the Swollen One, the Gravekite, and the Bellbreaker: each marks a circle before the blow](images/gameplay/monsters.jpg)

`bosses.gd`, `data/missions/bosses.json`: what each does beside its weapon, `circle` (a mark on the ground, the blow after `wait`; `n` 1 under the thickest crowd, more under as many single ones) or `howl`; `back`: it keeps so far off; `burst`: where it falls. They are units of `data/units.json` with `like`, painted as the one they are like, and larger. The mission adds them (`bosses.add`), sends them and says what their death means.

`notes` in a mission's JSON tell a newcomer something at a second of the game, with a place the map shows; `_still` says whether it is still worth saying.

**Room to dodge**, measured with 60 mixed units in four crowds, slow Howitzers among them: with 3.6 cells and 2.0 s nobody is hit if each steps outwards at once, 4 if all are sent the same way, 8 if that comes 0.3 s late. With 4.2 cells and 1.6 s it was 20 of 80 and 36. Whoever's middle is out of the circle is out.

Places are named after the map's `places` with an offset (`mission.at`), and houses look for firm ground themselves (`mission.stand`), so a map can be changed without the mission's numbers.

## Trying it

`tools/play_mission.gd` plays one by a script in about half a minute: `-- me=marshal difficulty=hard seed=2 say=1`, `idle=1` does nothing. `tools/fight_shot.gd` takes pictures of one. `game=long_night`, `game=old_bell` play the others (`ring=0` never rings, `feeders=0` stays at the bell). `tests/mission_check.gd`, `long_night_check.gd`, `old_bell_check.gd` are the checks.

### On the lands to push into

`push=1` in the tools, `"on": {"<map>_push": {...}}` in a mission's JSON: the new plans of [strongholds.md](strongholds.md) on plain ground, to be tried before they are painted. Ore patches all hold 1800 there.

- **Every stronghold taken thins its road**: `hold_more` says which stands on which; all of a road's taken, half as many come by it. The game says so ("Fewer come along line 1 from now on: 75% of what came").
- **Night Freight**: eight trains on three lines, waves over the roads of the map. A train, a wave and a stronghold are never told of within the same five seconds: waves, warnings and trains wait for each other.
- **The Long Night**: one starts on the isle in the middle. The 40 houses stand inside the strongholds; the swarm comes by one road in the first night, two in the second, drawn by the seed (`open`), then by all four that still have houses.
- **The Old Bell**: the base lies behind two gates and the stairs to the bell. The feeders are the strongholds at the canyons' ends; one taken halves its side, mends the bell and counts for the bonus.

By the script, seed 1, without nodes:

| | Marshal | Shepherd | Gardener |
| --- | --- | --- | --- |
| Night Freight, Normal | won 19:51, 7 of 8 | won 22:02, 8 of 8 | won 21:05, 6 of 8 |
| Night Freight, Easy, Hard | Easy won 20:04 | Hard lost 21:27 | not played |
| The Long Night, Normal (`early=1`) | won 20:29 | won 15:32 | won 17:51 |
| The Long Night, Easy, Hard (`early=1`) | Hard won 20:52 | not played | Easy won 15:45 |
| The Old Bell, Normal | won 17:50, the bell at 75% | won 18:00, at 70% (`early=1`) | won 17:58, at 34% (`early=1`) |
| The Old Bell, Hard | lost 14:11 (`early=1`) | won 18:07, at 37% (`early=1`) | won 18:03, at 4% (`early=1`) |
| The Old Bell, Easy | not played | not played | won 17:52, at 90% (`early=1`) |

One game each, so they say little. The script rarely goes for a feeder; with `dare=0.6` the Shepherd took one of three.
