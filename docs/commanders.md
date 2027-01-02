# The commanders

Each is a character with a way to play of its own, as in StarCraft II's co-op: something only that one can do, a hero or a calldown that matters, and rules that change how the army is built. Under all of them lies one base kit, the same for the three factions; what alters it is a piece of a commander's kit, and any piece can be given to any commander (`data/kits.json`, docs/sim.md, Kits). What is written here stands in `data/commanders.json`, `data/powers.json`, `data/nodes.json` and `data/levels.json`; the tables below are written by `tools/commanders.py` from it. Code: `sim/leaders.gd`, `sim/powers.gd`; tests: `tests/kits/leaders.gd`, `tests/kits/powers.gd`, `tests/profile_check.gd`.

| | In the first two minutes | What the hand does | What to avoid |
| --- | --- | --- | --- |
| Marshal | the Standard is ready after 20 s; the first troops land beside it | choose the ground, plant the Standard anew as the fight moves, pull back who has stripes | fight far from it |
| Shepherd | Pack Alpha comes after 45 s and clears a Moor Bull or a Bog Hexer alone | lead with the Alpha, leap, roar, eat; keep the pack within 8 cells of him | lose him |
| Gardener | the first field after 15 s, where one likes | seed ahead, grow units into the fight, step back into the field for shields | leave a dear unit in the open |

## The Marshal, Keeper of the Last Road

Forty years on the border, and he still walks every post himself before he sleeps. He chooses the ground, plants the Standard, and lets the enemy come to it.

**The Standard**: While it stands, new troops land beside it. Within range 8 allies heal 3% a second, machines too, and attack 20% faster.

- New troops drop in at the Standard or the rally point
- Up to 3 stripes by kills: each +10% damage and health
- Archery Halls train two at a time

**What changes the base kit**: Drop Pods `drop_pods`; Two at a Time `double_shift`

**Strong**: Holds any ground he chooses; the best guns at range. **Weak**: Slow on the move, and weak where the Standard is not. **Units that shine**: Archer, Howitzer, Ambulance, Thunderer.

| Power | First after | Again after | |
| --- | --- | --- | --- |
| The Standard | 20 s | 75 s | Stands for 60 s. New troops land there. Allies near it heal 3% a second, machines too, and attack 20% faster. |
| Gunship Strike | 120 s | 150 s | Five Gunships fight there for 25 s. |
| Shelling | 180 s | 120 s | Twenty shells, 50 damage each. |
| The Daybreak | 300 s | 300 s | A flagship fights there for 60 s. |

**The Line.** Foot soldiers who do not give way.

| Node | Points | |
| --- | --- | --- |
| Field Dressings `m_kit` | 1 | Archers, Sappers and Raiders heal by themselves: 2.8 health a second, once nobody has hit them for 7 s. |
| Old Hands `m_stripe` | 1 | New Archers, Sappers and Marksmen come with one stripe already: +10% damage and health. |
| Planted Deep `m_planted` | 1 | The Standard has no end: it stands until you plant it elsewhere, which you can every 30 s. |
| Nobody Left Behind `m_nobody` | 2 | Archers, Sappers and Marksmen who fall near the Standard drop back in after 12 s, with their stripes. Each of them once. |

**The Works.** Machines: more of them, sooner, mended in the field.

| Node | Points | |
| --- | --- | --- |
| Double Shifts `m_shifts` | 1 | Motor Pools build two machines at a time. |
| Quick Anchors `m_anchor` | 1 | Howitzers set up for long range, and pack up again, in 0.7 s instead of 2.7 s. |
| Welders `m_welders` | 1 | Ambulances also mend machines, not only soldiers. |
| The Iron Shift `m_iron` | 2 | Thunderers and Cruisers can be built without the research Heavy Works. Thunderers can use Barrage, which stuns, every 20 s instead of 50 s. |

**The Sky.** Pods, gunships and the flagship.

| Node | Points | |
| --- | --- | --- |
| Hot Landing `m_hot` | 1 | New troops that drop from the sky deal 25 damage to all foes within range 2. |
| Doctors Aboard `m_wings` | 1 | Gunship Strike also brings two Ambulances, which heal your soldiers for 25 s. |
| Tar Rain `m_tar` | 1 | Shelling drops 30 shells instead of 20, and whom they hit is half as fast for 3 s. |
| The Daybreak Stays `m_flag` | 2 | The Daybreak stays 120 s instead of 60 s, and can jump anywhere on the map. |

## The Shepherd, Who Walks With the Pack

Nobody tamed the beasts; the Shepherd only asked, and went hungry with them one winter. The Alpha goes first, the pack follows, and there are always more of them.

**Pack Alpha**: A hero, there after 45 s. Beasts within range 8 of him move and attack 15% faster. Every kill of yours makes him grow, up to level 10.

- Beasts near Pack Alpha move and attack 15% faster
- Pack Alpha comes back 45 s after he falls
- Dens hatch from larvae: up to six at once

**What changes the base kit**: Larvae `larvae` (most 6)

**Strong**: Fast, cheap, and never out of bodies. Strongest while the Alpha lives. **Weak**: Thin skins. Without the Alpha the pack is only many. **Units that shine**: Dire Wolf, Snapper, Quillback, Rhino.

| Power | First after | Again after | |
| --- | --- | --- | --- |
| Wild Pack | 45 s | 90 s | Twelve Dire Wolves for 45 s. |
| Honey Pool | 30 s | 60 s | For 20 s, allies in it heal 15 health a second. |
| Bile Rain | 180 s | 150 s | 400 damage in an area over 6 s, twice that to structures. |
| Stampede | 300 s | 240 s | Four Rhinos and the pack is 40% faster for 45 s. |

**The Alpha.** The hero: more leaps, more teeth, and a mate.

| Node | Points | |
| --- | --- | --- |
| Spring in His Legs `s_spring` | 1 | If Pack Alpha kills somebody with Leap, he can leap again at once. |
| Answered Roar `s_howl` | 1 | Pack Alpha's Roar, which makes foes flee, also calls four Dire Wolves for 20 s. |
| Feast `s_feast` | 1 | Pack Alpha heals 15 health for each foe that falls within range 8 of him. |
| The Mate `s_mate` | 2 | A second Pack Alpha hunts beside the first. They share one level, and each comes back 45 s after it falls. |

**The Pack.** Small beasts, and more of them than anybody can count.

| Node | Points | |
| --- | --- | --- |
| Large Litters `s_litter` | 1 | Dire Wolves hatch in threes, for the price of two. |
| Something Inside `s_last` | 1 | Snappers and Rhinos that fall leave two small biters, which fight on for 8 s. |
| They Stay `s_stay` | 1 | The Dire Wolves of Wild Pack stay until they fall. They count towards your army. |
| Endless Tide `s_tide` | 2 | For every three Dire Wolves that fall, two new ones hatch at your nearest den, for nothing. |

**The Wilds.** Nurses, honey, and the great old beasts.

| Node | Points | |
| --- | --- | --- |
| Nectar `s_nectar` | 1 | Nurse Bees heal Beasts near them by themselves, 9 health a second, for as long as they have energy. |
| Sticky Honey `s_sticky` | 1 | Foes on the ground are half as fast in a Honey Pool. |
| Old Burrows `s_deep` | 1 | Your dens are Deep Dens from the start: Quillbacks, Glaive Bats and Sporecaps can hatch without that research. |
| Old Blood `s_blood` | 2 | Rhinos and Pack Alpha heal by half of the damage their bites do. |

## The Gardener, Whose Garden Has No Fence

The last of the sun's gardeners planted a forest to hide a village in, and then another. What is planted comes up where it is needed, and nothing that grows there falls at the first blow.

**Fields**: Seed a Field works anywhere you see. Units grow in any field, and your shields come back in it, 5 a second, even in a fight.

- Units grow beside any hall or Bower, and in any field
- Shields come back in your fields, even in a fight
- Who would die gets a 100 shield, once a minute

**What changes the base kit**: Growing Anywhere `warp_in`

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
| Two Seeds `g_seeds` | 1 | Seed a Field can be saved up: two can be ready at once. |
| Soft Ground `g_rest` | 1 | In your fields your units also heal, 3 health a second. |
| Sudden Summer `g_summer` | 2 | Units you grow in a field stand there after 0.6 s instead of 3.6 s, with a 100 shield for 10 s. |

**The Grove.** The units and the guard that saves them.

| Node | Points | |
| --- | --- | --- |
| Born Running `g_charge` | 1 | Thornblades run at foes and are faster, without the research Charge. |
| Morning Step `g_blink` | 1 | Bramble Striders can jump without the research Blink, and each jump gives back 40 shield. |
| Under the Branches `g_shelter` | 1 | When an Ironbark is hit and its barrier comes up, your units within range 4 get a 50 shield for 5 s. |
| The Oath `g_oath` | 2 | The shield that saves a dying unit is ready again after 30 s instead of 60 s, and whom it saves deals 60 damage to all foes within range 3. |

**The Sun.** Storms, dew and the First Beam.

| Node | Points | |
| --- | --- | --- |
| Glare `g_glare` | 1 | Whom Sunstrike hits is stunned for 1.5 s, but not the heaviest foes. |
| Storm Season `g_storm` | 1 | Sporecallers can call a Spore Storm without research, and all your units begin with twice the energy. |
| Heavy Dew `g_dew` | 1 | Dewfall also gives 50 energy to all units that use energy. |
| Long Noon `g_noon` | 2 | The First Beam burns 16 s instead of 8 s, and your units in it heal 20 health a second. |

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
- Balance stands without nodes; `nodes=all` of `tools/play_mission.gd` shows what they add.
- `tests/nodes_check.gd` runs every full branch, and all twelve, through a fight.

## Measured

Night Freight as it is now (the large foundry, from one hall and twelve workers), by the scripted player: he attacks on the way, leaves a third of the army at home, calls each power as it is ready. 1 January 2027, seeds 1 to 3, games won of three:

| | Normal | Hard | Hard, all nodes |
| --- | --- | --- | --- |
| Marshal | 3 | 2 | 3 |
| Shepherd | 3 | 3 | 2 |
| Gardener | 3 | 1 | 3 |

So Normal stands without nodes. Three games are few, and say about Hard only where to look: the Gardener has the smallest losses and is late at the trains; the Shepherd with all nodes fills his 200 with wolves that come for nothing (They Stay, Endless Tide), where dear units would do more.

The Long Night and The Old Bell, the same script with its whole army in the field, games won; on Hard without nodes, on Cruel with all of them:

| | Long Night, Hard | Old Bell, Hard | Long Night, Cruel | Old Bell, Cruel |
| --- | --- | --- | --- | --- |
| Marshal | 2 of 4 | 2 of 4 | 1 of 3 | 0 of 3 |
| Shepherd | 4 of 4 | 4 of 4 | 0 of 3 | 3 of 3 |
| Gardener | 0 of 4 | 0 of 4 | 0 of 3 | 0 of 3 |

Two of the four Hard games of The Long Night are of the missions session ([missions.md](missions.md)); Normal was won by all three in both, in each game played.

This script saves for houses and dear units before it buys a cheap one, and that hurts the Gardener most: her Bower stands at 1:40, her first Thornblade came at 6:00. With `early=1` it keeps a small army from 2:30 on. Hard again, no nodes, seeds 1 to 4, in brackets without `early`:

| | Night Freight | Long Night | Old Bell |
| --- | --- | --- | --- |
| Marshal | 4 (3) | 3 (2) | 2 (2) |
| Gardener | 3 (2) | 3 (0) | 0 (0) |

So in The Long Night she was held back by the script. **In The Old Bell she was not only that**: with early units she gets through seven assaults of eight and loses the bell to the last in all four games, with an army of 170 to 200 and few losses. Why is not known: too weak against that assault, or standing elsewhere. Cruel was not played with `early=1`.

The Marshal on Hard on the mission's older, smaller map, seeds 1 to 10:

| | Won | Units lost a game | Foes killed |
| --- | --- | --- | --- |
| before this design (no powers called) | 8 | 203 | 475 |
| with the Standard at 2% and 15% | 8 | 195 | 424 |
| as it is now: 3%, 20%, stripes sooner | 9 | 187 | 431 |

That is within chance: **the script does not show that he is better off**. It does not choose ground or save veterans, which is what his rules are for, so a hand has to judge.

**Drills instead of workers** (2 January 2027): each commander once in each mission, seed 2. Normal: nine of nine won, as before. Units lost on Normal, with workers and with drills:

| | Night Freight | Long Night | Old Bell |
| --- | --- | --- | --- |
| Marshal | 166, 70 | 156, 99 | 102, 88 |
| Shepherd | 183, 65 | 205, 76 | 121, 72 |
| Gardener | 83, 18 | 123, 22 | 11, 6 |

So the game became easier: the 200 are all fighters now, where some 66 of them were workers, and no worker falls in a raid. Hard: eight of nine, the Marshal lost The Old Bell at the last assault; the Gardener, who had won none of eight there, won it. The foes were not made stronger for it yet.

Two switches against it, both off, for the owner to choose from: `cap=150` and `waves=1.33` on the command line (a third more foes, in points). The same nine games with each, games won and units lost in all nine:

| | Normal | Hard |
| --- | --- | --- |
| as it is | 9 of 9, 516 lost | 8 of 9, 967 lost |
| an army of 150 | 9 of 9, 495 | 9 of 9, 884 |
| waves a third stronger | 9 of 9, 700 | 4 of 9, 1120 |

**A smaller army changes nothing** that can be seen here; the script hardly ever needs more than 150. Stronger waves bite, on Hard too much, on Normal hardly. So if it is too easy: stronger waves on Normal alone. One game a cell.

## Decided on the way

- The Marshal lost most on Hard, so what he has of his own is for who is wounded: the Standard mends machines too, a stripe heals 30% at once.
- Field Repairs went into the Standard; houses of the Marshal no longer mend twice as fast; the Gardener's twice the energy became a node (Storm Season): each was a rule nobody would have missed.
- Stripes are for who was built, not for who is called from the top bar.
- There is one Standard at a time; a new one takes the old one's place.
