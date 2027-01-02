# The sim, for those who draw it or play it

`sim/world.gd` is all there is. Read anything, change nothing: whatever a player or an AI does goes through `World.command(owner, {...})`, which gives back why it cannot be, or `""`. Names on this page stay as they are; new ones are added here first.

## Commands

| `c` | Fields | What |
|---|---|---|
| `order` | `units` ids, `o` an order, `q` true to queue it | see Orders |
| `train` | `b` ids of houses, `k` kind, `n` how many, 1 if left out | each into the house that is free soonest, paid at once; "" if at least one went in. Five places a house (`PLACES`), one at a time. With a kit that changes it: as many as larvae (`world.hatches(b)`), `world.slots(b)` side by side; where `world.grows(b)` use `warp` |
| `warp` | `k`, `p` | with the piece `warp_in`: grows a unit of a troop house (`troops` in the data) at `p`; `world.grow_error(owner, k, p)` says beforehand whether it can |
| `research` | `b` one id, `k` upgrade | |
| `cancel` | `b` one id, `i` place in the queue, -1 for the last | a queued thing: all back. An unfinished building: 75% back (`scrap` in data/rules.json). A unit in its egg: 75% back, it stays what it was |
| `build` | `k`, `p`, `q` | it stands there at once and rises by itself. `world.build_why(owner, k, p)` says beforehand, with the money, `build_error` without; `place_error` is only about the ground. A drill takes the patch at `p`, a pump the vent. With `q` a drill or pump that cannot be paid yet waits: `players[i].plans` [{k, p}], begun in order as ore comes in |
| `unplan` | `p`, or nothing | calls off the drill that waits there, or all |
| `rally` | `b` ids, `p`, `u` id or 0 | new units attack their way to `p`, or to `u`: a unit of ours, which they join, or a house. `u` the house itself: none |
| `power` | `k`, `p` | `world.power_error(owner, k, p)` says beforehand, `power_left(owner, k)` how long it still takes, `power_data(owner, k)` its numbers and text with the player's nodes |
| `ping` | `p`, `k` `look`, `danger` or `coming` | a word to the other player; changes nothing. One every half second |
| `let_out` | `b` id of a carrier, `u` id | one passenger gets out where the carrier is; the ability `unload` lets out all |
| `auto` | `units` ids, `a`, `on` | what a unit does by itself: `heal`, `lock_on`. `world.auto_of(u)` gives `{name: on}` of all it has |

## Kits

What one commands is a faction with the base kit, changed by pieces: `kit` in `data/commanders.json`, numbers and words in `data/kits.json`. `players[i].kit` holds those he has; each can be given to any faction. `World.begin({"commanders": ["beasts"]})` (or `humans`, `plants`) is a faction with nobody in particular: no powers, no piece, the yardstick. `"kit": ["larvae"]` gives player 0 pieces on top. Most change the houses with `troops` in `data/units.json`: Archery Hall, Great Den, Bower.

| Piece | What | Asked by |
|---|---|---|
| `larvae` | troop houses keep up to `most`, one more every `every` seconds; all grow at once | `hatches(b)` |
| `warp_in` | their units grow in any field and within `near` of a hall or such a house; goes before larvae | `grows(b)` |
| `drop_pods` | new units land at the Standard or the rally point | `deliver` |
| `double_shift` | troop houses work at `slots` units side by side | `slots(b)` |

## Drills and pumps

Houses with `drill` or `gas` in the data. The patch stays a unit of its own beneath the drill (`u.patch` its id, its `tag` is "drilled"), the vent is taken by the pump and comes back when that falls. `u.digging` says that it brings something, `world.runs(b)` the same asked anew, `world.left_of(b)` what is still in the ground, `world.hall_of(owner, p)` the hall it belongs to, `world.stock_of(hall)` `{"drills": [standing, patches], "pumps": [standing, vents]}`. Rates: `drill_rate` and `pump_rate` in data/rules.json, a second.

## Orders

`u.orders[0]` is what a unit does, the rest is its queue. `t` is one of:

| `t` | Fields | |
|---|---|---|
| `move`, `amove`, `patrol` | `p` | |
| `attack` | `u` | anybody who can be hit, also one's own, the ally's and what is nobody's but has health; also for armed structures, set units and a safehouse with people in it, if it is in reach. `world.attack_error(u, t)` says why not |
| `hold`, `stop` | | `stop` empties the queue and breaks off a channel, not a change of form |
| `follow`, `board` | `u` | `board` a transport or safehouse of one's own |
| `cast` | `a`, and `p` or `u` as the ability's `aim` says | `world.cast_error(u, a)`, `world.good_target(u, a, t)`, `world.point_error(u, a, p)`, `world.range_of(u, a)` |

The sim gives `flee` itself. An `amove` may have `u`: to join somebody who walks about.

`aim` of an ability: none (at once), `point`, `enemy` (with `friend` also one's own side, on purpose), `ally`, `unit` (either), `hall` (a den), `own_building`. `only` narrows it down. `toggle` can be cast again to end it; so can `shade`. `to` changes the form, `grow` the kind in an egg, `channel` keeps the caster busy: any new order that is not queued breaks it off.

## Events

`world.events` holds what happened in the last tick, and in the commands given just before it (instant abilities and powers). Read it once after each `step()`: `e`, `pos` and

| `e` | More | When |
|---|---|---|
| `fire` | `u`, `t`, `w` weapon, `to`, `kind` | a weapon fires; `w.fx` says how it looks |
| `land` | `fx`, `was` | a flying shot arrives |
| `die` | `id`, `kind`, `r`, `face`, `structure`, `air`, `team` | somebody dies |
| `gone` | `id`, `kind`, `team` | somebody leaves without dying: a beast becomes a building, two merge, a shade is swapped, a warp-in fails |
| `cast` | `u`, `a`, `to`, `t` | an ability starts |
| `morph` | `u` | a unit has its new form or kind |
| `beam` | `to`, `color`, `wide` | a line for a moment |
| `landed` | `u`, `a` | who leapt comes down |
| `boom` | `r`, `tone` | a burst: `fire`, `cyan`, `purple`, `leaf`, `gold` |
| `ring` | `r`, `color` | a ring that spreads |
| `mend` | `r` | healing |
| `fungus` | `r` | roots on the ground |
| `nuke` | `r` | |
| `blink`, `tongue`, `spray` | `to` | a jump, a pull, a stream |
| `strike` | `r`, `tone` | a shell or ray of a power |
| `pod` | `u` | somebody drops in |
| `grow` | `u` | a plant starts to grow in a field |
| `saved` | `u` | the Gardener's guard kept somebody alive |
| `grew` | `u` | the hero gained a level, or somebody of the Marshal's a stripe |
| `raise`, `built` | `u` (`owner`, `kind`) | a building is begun, is done |
| `trained` | `u`, `owner`, `kind` | |
| `known` | `k`, `owner` | an upgrade is done |
| `dry` | `owner`, `what` `ore` or `oil` | the last patch near is used up, or a pump is empty (`u.left`) |
| `dig` | | a drill brings up a load |
| `roused`, `cleared`, `returned` | `k`; `ore`, `oil` | a camp wakes, is cleared and pays, is back |
| `stirs`, `lost_node` | `k` | the guards of a vent we hold are back in 15 s; the pump on it is lost |
| `broke` | `u` | a hard blow broke off what a guard was calling |
| `power` | `k`, `owner` | |
| `ping` | `k`, `owner` | one player shows the other a place |
| `error` | `text`, `owner` | an order failed when it was its turn |
| `act` | `u`, `i`, `to`, `wait` | one with a name begins what he does (number `i` of his `acts` in data/missions/bosses.json); it falls after `wait` s, and he stands until then |
| `held` | `id`, `name`, `size`, `n` | a stronghold of the Blight is taken, the `n`-th |
| `elite` | `u`, `trait` | Last Stand: an elite has come |
| `wave` | `n`, `roads` | the next half minute of the swarm, and on which roads |
| `boss` | `u`, `name` | a boss has come |
| `cracks`, `breaks` | `id`: north, west, east, keep; `ring` | a gate is at half its health; is broken |
| `ring_lost` | `ring`: 1 outer, 2 inner | all three gates of a ring are broken |
| `over` | | the game is lost or won: `world.state`; in a mission `world.mission.score` tells the rest |
| `goals` | | a mission's objectives or clocks changed: ask `world.mission.goals(world)` again |
| `say` | `text`, `k`, `bad` | a mission announces something, at `pos` if that is not zero. `k`: `start`, `train` (announced), `rolling`, `wave`, `mail` (bonus), `stopped`, `escaped`, `won`, `hall`, `night`, `day`, `assault`, `boss`, `nest` (a hamlet or feeder is gone), `lair`, `toll`, `note` (a word for a newcomer) |

## Zones

`world.zones`: areas that stay. `k`, `pos`, `r`, `from`, `until` (ticks), `team`, `owner`, `src` (id), and `on` (id) if it follows somebody.

`slam` (a guard's blow falls at `until`), `doom` (the same of one with a name, `ab` {r, dmg, house: times that for houses, ground: not for flyers}), `storm`, `ward`, `wall`, `warp` (time warp), `murk`, `nova` (a ball on its way to `to`), `trap` (unseen: draw it for its own team only), `canopy`, `reveal`, `charge` (goes off at `until`), `bile` (lands at `until`, thrown from `start`), `nuke` (falls at `until`), `haze` (plague round a flyer), `standard` (the Marshal's; new ones land there), `honey` (heals), `rain` and `burn` (powers, with `tone`).

`power` of a zone: whose it is of the top bar. `burn` may have `to`: it moves there.

Not buffs: `u.level` stripes, `u.spur` and `u.spur_walk` how much faster it attacks and walks near the Standard or Pack Alpha. `World.begin` takes `nodes`, ids of `data/nodes.json` or `"all"`: docs/commanders.md.

## What a mission tells

`world.mission`, or null in the sandbox. Ask, and change nothing:

| | |
|---|---|
| `goals(w)` | `[[{text, state, progress, bonus}], [{text, seconds, bad}]]` |
| `marks(w)` | places that show on the map wherever they are: `{what, p, life, name}`; `what`: `train`, `mail`, `gate`, `nest` (a hamlet still to burn), `lair`, `bell`, `feeder` |
| `attacks(w)` | foes on their way, and those announced: `{id, p, to, strength, n, when, home}`. `id` stays from the announcement to the last one's fall, `strength` 1 to 3, `when` seconds until they set out (0: under way), `home`: for the base |
| `strongholds(w)` | bosses and strong points: `{id, name, p, kind, alive, active, life}`, `kind` `boss` or `place`. A boss has `hp`, `hp_max` and `fights` too: he struck or was hit in the last 6 s |
| `dark(w)` | 0 day to 1 night |

The abilities `toll_stone`, `toll_mend`, `toll_call` of the `temple_bell` are done by the mission (`cast`).

## Buffs

`u.buffs[name]` is `{until, v, by}`; `by` is the id of who did it, or 0. The Hunger's: `soft` (it may be swallowed), `shut` (armor of a Shellback alone), `famine` (`v`: part of its damage it heals). Commands and events of the hunt: docs/hunt.md.

| Holds or harms | |
|---|---|
| `stun`, `jam` | cannot act |
| `stasis` | cannot act and cannot be hurt |
| `fungus_hold` | rooted and hurt, `v` a second |
| `lift` | in the air, cannot act |
| `leap` | on his way through the air, cannot act and cannot be hurt; `v` is `{from, to, a, since}`, he lands at `until` |
| `slow`, `warp` | speed times `v`; `warp` slows attacks too |
| `corrode` | -2 armor |
| `murk` | range 1 |
| `fear` | runs, cannot shoot |
| `plague`, `melt` | loses `v` health a second |
| `stop_work` | a structure that does nothing |
| `shown` | cannot hide |
| `control` | fights for another; `v` is its real owner |
| **Helps** | |
| `stim`, `rush`, `boost`, `charging` | faster |
| `heal` | gains `v` health a second |
| `barrier`, `dewfall`, `saved`, `bloom` | shield on top (`u.extra`) |
| `ward` | takes 2 less from range |
| `bond` | the Stone Brothers side by side: takes a third |
| `cloak`, `canopy` | unseen |
| `aligned`, `locking` (`v` the target), `drinking`, `shaded` (`v` the shade) | |
| `egg` | morphing, merging or growing in; `warping` with it for a plant that still needs its field |

## How units move

As in StarCraft II: they answer at once and at full speed, take the short way, hug corners, flow round one another, push idle friends aside, surround a target and stop without trembling. `sim/ways.gd` finds ways, `sim/move.gd` walks them. Held against numbers by `tests/paths_check.gd`; `tools/paths_bench.sh` prints them for 62 scenes, `tools/paths_clip.gd` films some.

**Body and rock.** A unit's radius `r` is for other bodies. From rock and houses its middle keeps `u.keep`: `r`, but 0.45 at most for small ones, and 0.85 `r` for large ones, whose shoulders may hang over an edge. `_out` puts back who comes nearer, so bodies slide along walls and round corners.

**Three girths** (`u.girth`): `r` to 0.5 passes a hole one cell wide, to 1.0 two cells, above that three. Each has a net of its own (`_nets`): cells, corners of cells, cells with free neighbours. `block` mends the nets round what changed. Who appears in, or is walled into, a yard between houses that is too tight for its girth is put out into the open land (`_way_out`), or a large one would stand there for good.

**Ways.** Which places hang together is known beforehand (`_part_of`, from the free stretches of each row, sorted anew when walls change and somebody asks), so a goal nobody can reach costs no search: they go to the nearest point they can reach (`reachable`). The path on the net is pulled taut as far as the body sees. All who go from about here to there share it (docs/speed.md). When a house comes or goes, everybody looks for his way anew, a few ticks at most after it.

**Groups.** Everybody gets a place round the goal by where he stands in the group (`_slots`). At a corner who is on the left stays on the left (`mid` and `room` of the order say where in the group it is). Who came round corners takes the furthest place still free when he arrives (`lot`, `_claim`), so nobody has to get past those who stand; who finds no room near his place stops after a second.

**Crowds** (`_part`). What bodies do that touch:

| | |
|---|---|
| both walk, about the same way | who has the other before him slows down and keeps beside him (`_yield`) |
| they meet | each sidesteps without stopping, to the side it is on already (`_aside`) |
| one stands idle, the other has far to go or walks alone | the idle one steps aside (`_shoo`); moved more than a cell, he comes back a second later |
| one stands and fights, or holds, or the walker is nearly there | the walker goes round him and keeps to the side it took (`_slip`). Who holds does not move; before a row of them it takes the side on which the row ends sooner (`_short_side`) |
| foes | never push one another aside |
| claws round a target | who finds friends before him looks for the nearest free place round it and goes there (`_beside`), or waits behind if there is none |

Pushes are spread over the next ticks, or bodies would shake. Who is shut in by friends for six seconds walks through them (`u.thin`): so nobody stays stuck for ever.

**A swarm** (`tests/swarm_check.gd`, `tools/stand_bench.gd`; what it costs: docs/speed.md). Gates and walls with `"breach": 8` in their data are shut to all, but the enemy's ways lead through them, as if they were so many cells longer for each of their own: a gate about 8, a wall about 40. So one "amove" to the keep is enough:

- Within twelve cells of the first one on its way (`u.bar`) an enemy turns on it (`u.sap`, `_break`). As many as have room hit it; the others stand behind, sleep, and try again after one to four seconds, later each time it was in vain. Two leaves of a kind side by side are one gate, and each takes the nearer.
- When it falls, all look for their way anew and pour through.
- Nobody picks an unarmed gate or wall as a target by himself. Behind one, who is out of reach is no target either, or claws would strain at those on the other side (`_land`).
- Gates our side walks through, and the yards behind them: docs/fortress.md.

- On the screen (`_calm` in `view/units3d.gd`) a small enemy who is shoved to and fro is drawn where he stands on the average, half a cell off at most, and his legs rest until he gets on. That takes 60 % of the trembling away.

**A hero** (`"hero"` in the data, `_stride`) passes through friends, and those who stand idle where he stops make room. Small foes (`r` under 0.8, not heavy) are pushed out of his way; large ones and bosses stop him, and he goes round them. His way is found in the tick he is told, whoever else waits for theirs.

**Drawn** (`view/units3d.gd`): bodies glide between two ticks and turn softly; legs go by the speed over the last tenth of a second, also of who is pushed.

Before this was rewritten (`main` at 02d97be) and after, means of two runs:

| | 95 % there, s | last one stands, s | way / shortest | jumps of direction a second | in rock, deepest | not there |
|---|---|---|---|---|---|---|
| 40 round a lake | 17.9 → 18.6 | 22.2 → 23.4 | 1.11 → 1.09 | 2.39 → 0.34 | 0.85 → 0.00 | 0.0 → 0.0 |
| 40 through a hole one cell wide | 14.7 → 14.6 | 18.8 → 16.8 | 1.08 → 1.05 | 1.43 → 0.61 | 0.45 → 0.00 | 0.0 → 0.0 |
| 20 against 20 in a lane five wide | 16.4 → 17.2 | 18.8 → 19.6 | 1.06 → 1.05 | 1.50 → 0.52 | 0.74 → 0.00 | 0.0 → 0.0 |
| 30 out of a walled base | 24.7 → 26.5 | 29.9 → 29.0 | 1.13 → 1.10 | 2.39 → 0.68 | 0.85 → 0.00 | 0.5 → 0.0 |
| 12 to a place walled in | 8.1 → 7.8 | 30.0 → 9.4 | 3.81 → 1.00 | 12.29 → 0.04 | 0.85 → 0.00 | 0.0 → 0.0 |
| large ones before a hole too small | 0.0 → 4.7 | 0.0 → 9.4 | 0.00 → 1.16 | 3.12 → 0.71 | 0.85 → 0.49 | 6.0 → 0.0 |
| a hole is shut on the way | 28.0 → 19.7 | 29.3 → 21.0 | 1.39 → 1.12 | 2.50 → 0.15 | 0.85 → 0.00 | 0.0 → 0.0 |
| a gate opens on the way | 20.7 → 15.2 | 25.8 → 16.7 | 1.53 → 1.14 | 0.77 → 0.15 | 0.42 → 0.00 | 0.0 → 0.0 |
| ordered anew every half second | 16.4 → 15.9 | 17.9 → 18.2 | 1.09 → 1.04 | 1.73 → 0.29 | 0.78 → 0.00 | 0.0 → 0.0 |
| 20 through idle friends | 17.7 → 14.2 | 19.1 → 16.0 | 1.09 → 1.01 | 0.77 → 0.11 | 0.00 → 0.00 | 0.0 → 0.0 |
| 20 past friends who hold | 17.7 → 16.6 | 19.1 → 19.0 | 1.09 → 1.09 | 0.77 → 0.51 | 0.00 → 0.00 | 0.0 → 0.0 |
| one across each of the six maps | 38.9 → 38.9 | 39.0 → 39.1 | 1.00 → 1.00 | 0.02 → 0.02 | 0.21 → 0.00 | 0.0 → 0.0 |
| 12 across each of the six maps | 39.6 → 40.1 | 41.2 → 41.3 | 1.03 → 1.03 | 0.51 → 0.14 | 0.61 → 0.07 | 0.0 → 0.0 |
| 40 across each of the six maps | 40.4 → 41.4 | 45.5 → 44.4 | 1.08 → 1.06 | 1.88 → 0.32 | 0.87 → 0.30 | 0.0 → 0.0 |
| 100 across each of the six maps | 41.9 → 42.6 | 61.4 → 51.9 | 1.20 → 1.11 | 4.40 → 0.84 | 0.85 → 0.36 | 0.0 → 0.1 |

Claws round a target: as many bite as before and they jump direction half as often, but the eighth begins 0.3 to 1.2 s later. Cost of a tick beside the same sim without it (medians of four, by turns): a battle of 300 3 % more, 300 who only walk 11 %, 300 who stand about 9 %. That buys pushes spread over ticks, bodies kept out of rock, and friends who step aside and come back.

Decided on the way: bodies may be slowed by one another but never sped up; the 0.85 for large bodies (theirs in StarCraft II are smaller against rock too); two groups of friends that meet pass through each other by sidestepping, not by one group waiting.

Not as it should be yet: a hundred out of a base through a gap two cells wide still jostle before it; the last of a large group comes 1.1 to 1.9 times later than alone.

## Whom a unit shoots at

As in StarCraft II, from memory where no source could be read; each line has its test in `tests/kits/targets.gd`. What is told goes before all of it.

| Class | Who |
|---|---|
| 1 | can hurt the one who looks; casts, heals, or can take a form with a weapon; a tower; a Safehouse with people in it |
| 2 | has a weapon, but none that hits the one who looks |
| 3 | does no harm: Gazers, Watchpods, carriers, eggs |
| 4 | a building without a weapon, one that is not done, has no power or is gummed up |

The best class within its look, in it the nearest from skin to skin. A copy of a Mirage counts as what it looks like.

| It | looks | and then |
|---|---|---|
| stands idle | as far as its longest weapon and 5 more | goes for it, 15 from its place at most, and comes back |
| attacks on the way (`amove`) | its weapon and up to 6 more | kills it, goes on; who runs out of its look is let go |
| patrols | its weapon and 5 more | the same |
| holds, or is a building, set up, or in a Safehouse | as far as each weapon reaches from there | does not stir |
| walks (`move`) | not at all | only Rovers, Cruisers, Kite Blooms, Pollen Mothers and the Daybreak shoot on the way |
| is told to attack | at nobody else | follows it. Lost in the dark: to where it was last seen, then the next order |
| is hit | at who did it, if it can hit and see him and has nobody better | goes for him |

| | |
|---|---|
| Keeps its target | as long as it can shoot at it; nobody who comes nearer changes that, only one of a better class |
| Changes it | on the way to one, for a nearer one (every 0.8 s); at once when it dies, hides, gets in, or nothing can hurt it |
| Claws that cannot get through | take somebody else after 0.8 s, for 2 s |
| No way there at all | for 5 s only who is in reach; it goes on with its order |
| Range | from skin to skin; to the edge of a building's square. Set Howitzers nobody nearer than 2, set Bombers only their circle |
| Two weapons | the one that hits the target; holding, whoever one of them reaches |
| Never by itself | the cloaked and dug in unseen, who is inside, in stasis, in the dark, spies, shades, one's own side, what is neutral. The lifted are flyers, the Sun Reed is both |
| High ground | nobody below sees up, but for flyers, who stands on a ramp, and zones with sight. Who fires from above shows himself. The enemy sees all |
| Suicide | ours wait when idle and go for a building only when told; the enemy's take it last |
| Guards of a camp that sleeps (`u.tame`) | nobody, unless told to |
| Call for help | who is hit and sees by whom: idle armed friends within 6 go for him, the ally's too, if they can hurt him and he is within 15 of their place; then home. Not who holds, works or has any order, and never against one's own side |
| Stepping away | idle ones without a weapon, hit by a foe: 4 cells away from him, and they stay there. Not one who is healing |
| Turrets | `turret` in `data/units.json`, degrees a second: Howitzer (set too), Thunderer, Rover, Buggy, Ironbark, Sun Reed, Auto-gun, Guard Tower. It turns to the target by itself and fires once it is within 12 degrees; the body stays as it stands. Without a target it looks forward. Only who shoots on the move (the Rover) also fires while it drives |
| Healers | the worst off in reach, one healer each; idle or on an attack walk they fly to the hurt within 9 and back |

## Shooting at one's own side

| | |
|---|---|
| On order | An `attack` on anybody of one's own side: followed and shot until he is dead, then on with the queue. Any other order ends it |
| By himself | Never: not idle, not on the way, not when hit, not what a shot leaves behind (Mothlings) |
| Who is shot by his own side | does not run, does not shoot back, and no alarm sounds |
| Splash, lines, bounces | hurt whom they always hurt: foes. Of one's own side only he who is meant |
| Armor, shields, bonuses, the Gardener's guard | as if a foe had done it |
| Afterwards | a loss for its owner, no kill and no level for the hero |
| Abilities on a foe | the ones that hurt may be cast on a friend: Steady Shot, Lock On, Barrage, Great Cannon, Caustic Spray, Backfire. Those that take over, lift, jam, eat or gum may not. No unit casts on a friend by itself |
| A building that falls | tech and production are gone, what was in its queue is paid back in full, whoever killed it. The last hall: one plays on; the last building: lost |

## Camps

`world.camps`: `{k, d, at, state, ids, back, times, pump}`. `d` is its entry in `data/camps.json`, `state` one of `ASLEEP`, `ANGRY`, `GOING_HOME`, `CLEARED` (`sim/camps.gd`), `back` the tick its guards return, `pump` the id of the pump on its vent. `world.add_camp(kind, at)` puts one up. What the game is like with them: [gameplay.md](gameplay.md).

## Teams

0 is the two players, 1 the enemy, 2 the neutral: nobody shoots at it unless told to, no splash hurts it, and `world.near` does not find it.

## A unit

`u.face` is where the body looks; `world.aim_of(u, part)` where its weapon does, `part` of a tick later, the same as `face` for who has no turret.

`hp`, `hp_max`, `shield`, `shield_max`, `extra`, `energy`, `energy_max`; `d` its data; `built` 0 to 1; `channel` `{a, from, end, p, u}` what it is casting or changing into; `ab_cd[a]` the tick an ability is ready again; `queue` of a house `[{k, t, total, cost}]`; `larvae`, `warp_t`, `rally`, `rally_u`; `cargo` ids, `inside` id of its host; `hidden` seconds inside a gas building; `mirage`; `dies` the tick its time is up; `cloaked` and `seen` (`cloaked and not seen` cannot be attacked).
