# The commanders

Each is a character with a way to play of its own, as in StarCraft II's co-op: something only that one can do, a hero or a calldown that matters, and rules that change how the army is built. What is written here stands in `data/commanders.json`, `data/powers.json`, `data/nodes.json` and `data/levels.json`; the tables below are written by `tools/commanders.py` from it. Code: `sim/leaders.gd`, `sim/powers.gd`; tests: `tests/kits/leaders.gd`, `tests/kits/powers.gd`, `tests/profile_check.gd`.

| | In the first two minutes | What the hand does | What to avoid |
| --- | --- | --- | --- |
| Marshal | the Standard is ready after 20 s; the first troops land beside it | choose the ground, plant the Standard anew as the fight moves, pull back who has stripes | fight far from it |
| Shepherd | Pack Alpha comes after 45 s and clears a Moor Bull or a Bog Hexer alone | lead with the Alpha, leap, roar, eat; keep the pack within 8 cells of him | lose him |
| Gardener | the first field after 15 s, where one likes | seed ahead, grow units into the fight, step back into the field for shields | leave a dear unit in the open |

## The Marshal, Keeper of the Last Road

Forty years on the border, and he still walks every post himself before he sleeps. He chooses the ground, plants the Standard, and lets the enemy come to it.

**The Standard**: While it stands, new troops land beside it. Within 8 cells allies heal 2% a second, machines too, and attack 15% faster.

- New troops land at the Standard, or by pod at the rally point
- Soldiers and machines earn up to three stripes by their kills: each +10% damage and health, and heals 30%
- Archery Halls train two at a time

**Strong**: Holds any ground he chooses; the best guns at range. **Weak**: Slow on the move, and weak where the Standard is not. **Units that shine**: Archer, Howitzer, Ambulance, Thunderer.

| Power | First after | Again after | |
| --- | --- | --- | --- |
| The Standard | 20 s | 75 s | Stands for 60 s. New troops land there. Allies near it heal 2% a second, machines too, and attack 15% faster. |
| Gunship Strike | 120 s | 150 s | Five Gunships fight there for 25 s. |
| Shelling | 180 s | 120 s | Twenty shells, 50 damage each. |
| The Daybreak | 300 s | 300 s | A flagship fights there for 60 s. |

**The Line.** Foot soldiers who do not give way.

| Node | Points | |
| --- | --- | --- |
| Field Dressings `m_kit` | 1 | Archers, Sappers and Raiders heal themselves: 2.8 health a second, 7 s after the last hit. |
| Old Hands `m_stripe` | 1 | Archers, Sappers and Marksmen arrive with one stripe. |
| Planted Deep `m_planted` | 1 | The Standard stays until you plant it elsewhere, and is ready again after 30 s. |
| Nobody Left Behind `m_nobody` | 2 | Archers, Sappers and Marksmen who fall within 8 cells of the Standard come back by pod after 12 s, each once. |

**The Works.** Machines: more of them, sooner, mended in the field.

| Node | Points | |
| --- | --- | --- |
| Double Shifts `m_shifts` | 1 | Motor Pools build two at a time. |
| Quick Anchors `m_anchor` | 1 | Howitzers set up, and pack up again, in 0.7 s instead of 2.7 s. |
| Welders `m_welders` | 1 | Ambulances mend machines too, not only soldiers. |
| The Iron Shift `m_iron` | 2 | Heavy Works is known from the start, so Thunderers and Cruisers need no research. Barrage is ready again after 20 s instead of 50 s. |

**The Sky.** Pods, gunships and the flagship.

| Node | Points | |
| --- | --- | --- |
| Hot Landing `m_hot` | 1 | Whoever lands by pod or at the Standard deals 25 damage to all foes within 2 cells. |
| Doctors Aboard `m_wings` | 1 | Gunship Strike brings two Ambulances along, for the same 25 s. |
| Tar Rain `m_tar` | 1 | Shelling also slows whom it hits by half for 3 s, and lands 30 shells instead of 20. |
| The Daybreak Stays `m_flag` | 2 | The Daybreak stays 120 s instead of 60 s, and can use Far Jump. |

## The Shepherd, Who Walks With the Pack

Nobody tamed the beasts; the Shepherd only asked, and went hungry with them one winter. The Alpha goes first, the pack follows, and there are always more of them.

**Pack Alpha**: A hero, there after 45 s. Beasts within 8 cells of him move and attack 15% faster. Every kill of yours makes him grow, up to level 10.

- Beasts within 8 cells of Pack Alpha move and attack 15% faster
- Pack Alpha comes back 45 s after he falls
- Dens keep six larvae instead of three

**Strong**: Fast, cheap, and never out of bodies. Strongest while the Alpha lives. **Weak**: Thin skins. Without the Alpha the pack is only many. **Units that shine**: Pack Alpha, Dire Wolf, Snapper, Rhino.

| Power | First after | Again after | |
| --- | --- | --- | --- |
| Wild Pack | 45 s | 90 s | Twelve Dire Wolves for 45 s. |
| Honey Pool | 30 s | 60 s | For 20 s, allies in it heal 15 health a second. |
| Bile Rain | 180 s | 150 s | 400 damage in an area over 6 s, twice that to structures. |
| Stampede | 300 s | 240 s | Four Rhinos and the pack is 40% faster for 45 s. |

**The Alpha.** The hero: more leaps, more teeth, and a mate.

| Node | Points | |
| --- | --- | --- |
| Spring in His Legs `s_spring` | 1 | Leap is ready again at once if it kills somebody. |
| Answered Roar `s_howl` | 1 | Roar also calls four Dire Wolves to him for 20 s. |
| Feast `s_feast` | 1 | Pack Alpha heals 15 health for each foe that falls within 8 cells of him. |
| The Mate `s_mate` | 2 | A second Pack Alpha hunts beside the first. They share one level, and each comes back by itself. |

**The Pack.** Small beasts, and more of them than anybody can count.

| Node | Points | |
| --- | --- | --- |
| Large Litters `s_litter` | 1 | Dire Wolves hatch in threes, for the price of two. |
| Something Inside `s_last` | 1 | Snappers and Rhinos that fall leave two Mothlings, which live 8 s. |
| They Stay `s_stay` | 1 | The Dire Wolves of Wild Pack stay until they fall. They count towards the army. |
| Endless Tide `s_tide` | 2 | For every three Dire Wolves that fall, two hatch at your nearest den for nothing. |

**The Wilds.** Nurses, honey, and the great old beasts.

| Node | Points | |
| --- | --- | --- |
| Nectar `s_nectar` | 1 | Nurse Bees heal beasts near them by themselves, 9 health a second. |
| Sticky Honey `s_sticky` | 1 | Foes in a Honey Pool are half as fast. |
| Old Burrows `s_deep` | 1 | Your dens begin as Deep Dens, so Quillbacks, Glaive Bats and Sporecaps need no research. |
| Old Blood `s_blood` | 2 | Rhinos and Pack Alpha heal by half of the damage their bites do. |

## The Gardener, Whose Garden Has No Fence

The last of the sun's gardeners planted a forest to hide a village in, and then another. What is planted comes up where it is needed, and nothing that grows there falls at the first blow.

**Fields**: Seed a Field works anywhere you see. Units grow in any field, and your shields come back in it, 5 a second, even in a fight.

- Units grow beside any hall or Bower, and in any field
- In your fields your units' shields come back, 5 a second, even under fire
- Who would die gets a 100 shield for 5 s, once a minute

**Strong**: Few, strong units that appear anywhere and rarely fall. **Weak**: Each one is dear, and far from a field they wear down. **Units that shine**: Thornblade, Bramble Strider, Ironbark, Sporecaller.

| Power | First after | Again after | |
| --- | --- | --- | --- |
| Seed a Field | 15 s | 45 s | A Glass Bud grows at once, anywhere you see. |
| Sunstrike | 120 s | 60 s | Five strikes, 100 damage each. |
| Dewfall | 180 s | 150 s | 200 shield to all allied units for 20 s. |
| First Beam | 300 s | 240 s | Burns an area for 8 s, 1200 damage. Cast again while it burns, and it moves there. |

**The Beds.** Fields: more of them, and worse for foes.

| Node | Points | |
| --- | --- | --- |
| Briar Beds `g_briar` | 1 | Foes on the ground are 35% slower in your fields. |
| Two Seeds `g_seeds` | 1 | Seed a Field can be kept twice. |
| Soft Ground `g_rest` | 1 | In your fields units also heal, 3 health a second. |
| Sudden Summer `g_summer` | 2 | Whatever grows in a field of a Glass Bud stands there after 0.6 s instead of 3.6 s, with a 100 shield for 10 s. |

**The Grove.** The units and the guard that saves them.

| Node | Points | |
| --- | --- | --- |
| Born Running `g_charge` | 1 | Thornblades know Charge from the start. |
| Morning Step `g_blink` | 1 | Bramble Striders know Blink from the start, and each Blink gives back 40 shield. |
| Under the Branches `g_shelter` | 1 | When an Ironbark raises its barrier, allies within 4 cells get a 50 shield for 5 s. |
| The Oath `g_oath` | 2 | The guard is ready again after 30 s instead of 60 s, and whoever it saves deals 60 damage to all foes within 3 cells. |

**The Sun.** Storms, dew and the First Beam.

| Node | Points | |
| --- | --- | --- |
| Glare `g_glare` | 1 | Whoever Sunstrike hits is stunned for 1.5 s, but for the heaviest. |
| Storm Season `g_storm` | 1 | Sporecallers know Spore Storm from the start, and all units begin with twice the energy. |
| Heavy Dew `g_dew` | 1 | Dewfall also gives 50 energy to everybody who has any. |
| Long Noon `g_noon` | 2 | The First Beam burns 16 s instead of 8 s, and heals allies in it 20 health a second. |

## Levels

One point a level, twelve levels. Nodes of a branch are taken from the first to the last; the last is the large one and costs 2. All twelve cost 15, so at level 12 one has two whole branches and 2 points over, and has to choose. Points can be taken back and laid anew between missions, for nothing.

| Level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Experience | 0 | 100 | 220 | 360 | 520 | 700 | 900 | 1120 | 1360 | 1620 | 1900 | 2200 |

A victory brings 100 on Easy, 150 on Normal, 220 on Hard, 320 on Cruel, and 25 for each bonus goal. A defeat brings 40% of that, in full only after 15 minutes. Leaving brings nothing. So twelve levels take about fifteen victories on Normal, ten on Hard.

The profile lies in `user://profile.cfg` (`view/profile.gd`). To try everything at once: the line in Settings, Controls, or `all_nodes=1` on the command line; `nodes=m_kit,m_stripe` takes these for one start.

## How it is built

- A node is an upgrade known from the start: `player.up("m_kit")`. `World.begin({"nodes": [ids]})` gives each player those that are his; `"all"` all of them. In `data/nodes.json` `units` changes the numbers of a unit for that player (`world.d_of(owner, kind)`), `power` those of a power (`world.power_data(owner, k)`), `ups` are upgrades he need not research. Whatever else a node does is asked for where the rule is.
- `world.power_left(owner, k)` says how long until a power can be called: one may be kept twice (`keep`), and the First Beam may be moved while it burns.
- Near the Standard and near the Alpha units are faster by `u.spur` and `u.spur_walk`, looked up every half second and not by a buff, or each of them would have to think every tick.
- Balance stands without nodes: the scripted player (`tools/play_mission.gd`) wins Normal and Hard with each of the three and no node. `nodes=all` shows what they add.

## Decided on the way

- The Marshal lost most on Hard, so what he has of his own is for who is wounded: the Standard mends machines too, a stripe heals.
- Field Repairs went into the Standard; houses of the Marshal no longer mend twice as fast; the Gardener's twice the energy became a node (Storm Season): each was a rule nobody would have missed.
- Stripes are for who was built, not for who is called from the top bar.
- There is one Standard at a time; a new one takes the old one's place.
- Workers never land by pod.
