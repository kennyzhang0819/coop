# The sim, for those who draw it or play it

`sim/world.gd` is all there is. Read anything, change nothing: whatever a player or an AI does goes through `World.command(owner, {...})`, which gives back why it cannot be, or `""`. Names on this page stay as they are; new ones are added here first.

## Commands

| `c` | Fields | What |
|---|---|---|
| `order` | `units` ids, `o` an order, `q` true to queue it | see Orders |
| `train` | `b` ids of houses, `k` kind | the house with the shortest queue takes it. Bowers: use `warp` |
| `warp` | `k`, `p` | grows a plant at `p`; `world.grow_error(owner, k, p)` says beforehand whether it can |
| `research` | `b` one id, `k` upgrade | |
| `cancel` | `b` one id, `i` place in the queue, -1 for the last | a queued thing: all back. An unfinished building: 75% back (and the beast that became it). A unit in its egg: 75% back, it stays what it was |
| `build` | `units` ids, `k`, `p`, `q` | the nearest free worker goes. `world.place_error(owner, k, p)` says beforehand |
| `rally` | `b` ids, `p`, `u` id of a resource or 0 | |
| `power` | `k`, `p` | `world.power_error(owner, k, p)` says beforehand |
| `let_out` | `b` id of a carrier, `u` id | one passenger gets out where the carrier is; the ability `unload` lets out all |
| `auto` | `units` ids, `a`, `on` | what a unit does by itself: `repair`, `heal`, `lock_on`. `world.auto_of(u)` gives `{name: on}` of all it has |

## Orders

`u.orders[0]` is what a unit does, the rest is its queue. `t` is one of:

| `t` | Fields | |
|---|---|---|
| `move`, `amove`, `patrol` | `p` | |
| `attack` | `u` | anybody who can be hit, also one's own, the ally's and what is nobody's but has health; also for armed structures, set units and a safehouse with people in it, if it is in reach. `world.attack_error(u, t)` says why not |
| `hold`, `stop` | | `stop` empties the queue and breaks off a channel, not a change of form |
| `follow`, `board`, `repair`, `construct` | `u` | `board` a transport or safehouse of one's own; `construct` goes on with an unfinished human building |
| `gather` | `u` | ore, or a finished gas building of one's own; `s` 0 going, 1 digging, 2 carrying home |
| `return` | | carries home what it has |
| `cast` | `a`, and `p` or `u` as the ability's `aim` says | `world.cast_error(u, a)`, `world.good_target(u, a, t)`, `world.point_error(u, a, p)`, `world.range_of(u, a)` |

The sim gives `build` and `flee` itself.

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
| `grew` | `u` | the hero gained a level |
| `raise`, `built` | `u` (`owner`, `kind`) | a building is begun, is done |
| `trained` | `u`, `owner`, `kind` | |
| `known` | `k`, `owner` | an upgrade is done |
| `dig` | | a worker's tool |
| `power` | `k`, `owner` | |
| `error` | `text`, `owner` | an order failed when it was its turn |
| `over` | | the game is lost or won |

## Zones

`world.zones`: areas that stay. `k`, `pos`, `r`, `from`, `until` (ticks), `team`, `owner`, `src` (id), and `on` (id) if it follows somebody.

`storm`, `ward`, `wall`, `warp` (time warp), `murk`, `nova` (a ball on its way to `to`), `trap` (unseen: draw it for its own team only), `canopy`, `reveal`, `charge` (goes off at `until`), `bile` (lands at `until`, thrown from `start`), `nuke` (falls at `until`), `haze` (plague round a flyer), `moss`, `rain` and `burn` (powers, with `tone`).

## Buffs

`u.buffs[name]` is `{until, v, by}`; `by` is the id of who did it, or 0.

| Holds or harms | |
|---|---|
| `stun`, `jam` | cannot act |
| `stasis` | cannot act and cannot be hurt |
| `fungus_hold` | rooted and hurt, `v` a second |
| `lift` | in the air, cannot act |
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
| `barrier`, `dewfall`, `saved` | shield on top (`u.extra`) |
| `ward` | takes 2 less from range |
| `cloak`, `canopy` | unseen |
| `aligned`, `locking` (`v` the target), `drinking`, `shaded` (`v` the shade) | |
| `quicken`, `inject` (`v` how many are waiting) | on buildings |
| `egg` | morphing, merging or growing in; `warping` with it for a plant that still needs its field |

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

## Teams

0 is the two players, 1 the enemy, 2 the neutral: nobody shoots at it unless told to, no splash hurts it, and `world.near` does not find it.

## A unit

`hp`, `hp_max`, `shield`, `shield_max`, `extra`, `energy`, `energy_max`; `d` its data; `built` 0 to 1; `channel` `{a, from, end, p, u}` what it is casting or changing into; `ab_cd[a]` the tick an ability is ready again; `queue` of a house `[{k, t, total, cost}]`; `larvae`, `warp_t`, `powered`; `cargo` ids, `inside` id of its host; `hidden` seconds inside a gas building; `mirage`; `dies` the tick its time is up; `cloaked` and `seen` (`cloaked and not seen` cannot be attacked).
