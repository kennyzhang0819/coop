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

**What one learns**

| Node | Points | |
| --- | --- | --- |
| Tall Mast `m_far` | 1 | The Standard reaches to range 11 instead of 8. |
| Planted Deep `m_planted` | 1 | The Standard has no end: it stands until you plant it elsewhere, which you can every 30 s. |
| Hot Landing `m_hot` | 1 | New troops that drop from the sky deal 25 damage to all foes within range 2. |
| Field Dressings `m_kit` | 1 | Archers, Sappers and Raiders heal by themselves: 2.8 health a second, once nobody has hit them for 7 s. |
| Old Hands `m_stripe` | 1 | New Archers, Sappers and Marksmen come with one stripe already: +10% damage and health. |
| Double Rations `m_stim` | 1 | Archers and Sappers know Stim from the start: for 11 s they walk and attack 50% faster, for some health. |
| Nobody Left Behind `m_nobody` | 2 | Archers, Sappers and Marksmen who fall near the Standard drop back in after 12 s, with their stripes. Each of them once. |
| Double Shifts `m_shifts` | 1 | Motor Pools build two machines at a time. |
| Quick Anchors `m_anchor` | 1 | Howitzers set up for long range, and pack up again, in 0.7 s instead of 2.7 s. |
| Oiled Joints `m_servos` | 1 | Skyhawks, Bombers, Buggies, Flamers and Snap Mines change modes twice as fast, without the research Servos. |
| Welders `m_welders` | 1 | Ambulances also mend machines, not only soldiers. |
| The Iron Shift `m_iron` | 2 | Thunderers and Cruisers can be built without the research Heavy Works. Thunderers can use Barrage, which stuns, every 20 s instead of 50 s. |
| Doctors Aboard `m_wings` | 1 | Gunship Strike also brings two Ambulances, which heal your soldiers for 25 s. |
| Full Squadron `m_seven` | 1 | Gunship Strike brings seven Gunships instead of five. |
| Tar Rain `m_tar` | 1 | Shelling drops 30 shells instead of 20, and whom they hit is half as fast for 3 s. |
| Early Dawn `m_dawn` | 1 | The Daybreak can be called after 3 minutes instead of 5. |
| The Daybreak Stays `m_flag` | 2 | The Daybreak stays 120 s instead of 60 s, and can jump anywhere on the map. |

**Late units**

| Node | Points | |
| --- | --- | --- |
| Cruisers `u_cruiser` | 1 | Sky Yards can build Cruisers: great ships that fire while they fly. |
| Hackers `u_hacker` | 1 | Sky Yards can build Hackers: they see who hides, jam machines and weaken armor. |

**Mastery**, 30 points each

| Node | |
| --- | --- |
| Quick Hands `m_y_standard` | The Standard is ready again sooner, 1% a point |
| Thick Coats `m_y_soldiers` | Soldiers have more health, 0.5% a point |
| Short Drill `m_y_train` | Units are trained faster, 0.5% a point |
| Steady Aim `m_y_machines` | Machines attack faster, 0.5% a point |
| Deep Shafts `m_y_dig` | More ore and oil, 0.5% a point |
| Ready Crews `m_y_fire` | Gunship Strike and Shelling are ready again sooner, 1% a point |
| Fair Winds `m_y_dawn` | The Daybreak is ready again sooner, 1% a point |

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

**What one learns**

| Node | Points | |
| --- | --- | --- |
| They Stay `s_stay` | 1 | The Dire Wolves of Wild Pack stay until they fall. They count towards your army. |
| Born Runners `s_legs` | 1 | Dire Wolves are 60% faster from the start, without the research Long Legs. |
| Large Litters `s_litter` | 1 | Dire Wolves hatch in threes, for the price of two. |
| Endless Tide `s_tide` | 2 | For every three Dire Wolves that fall, two new ones hatch at your nearest den, for nothing. |
| Spring in His Legs `s_spring` | 1 | If Pack Alpha kills somebody with Leap, he can leap again at once. |
| Answered Roar `s_howl` | 1 | Pack Alpha's Roar, which makes foes flee, also calls four Dire Wolves for 20 s. |
| Old Scars `s_early` | 1 | Pack Alpha begins at level 3. |
| Feast `s_feast` | 1 | Pack Alpha heals 15 health for each foe that falls within range 8 of him. |
| The Mate `s_mate` | 2 | A second Pack Alpha hunts beside the first. They share one level, and each comes back 45 s after it falls. |
| Something Inside `s_last` | 1 | Snappers and Rhinos that fall leave two small biters, which fight on for 8 s. |
| The Whole Herd `s_six` | 1 | Stampede brings six Rhinos instead of four. |
| Old Blood `s_blood` | 2 | Rhinos and Pack Alpha heal by half of the damage their bites do. |
| Sticky Honey `s_sticky` | 1 | Foes on the ground are half as fast in a Honey Pool. |
| Broken Hive `s_wide` | 1 | A Honey Pool is larger: range 8 instead of 6. |
| Nectar `s_nectar` | 1 | Nurse Bees heal Beasts near them by themselves, 9 health a second, for as long as they have energy. |
| Low Clouds `s_cloud` | 1 | Bile Rain falls on a wider area: range 7 instead of 5.5. |
| Old Burrows `s_deep` | 1 | Your dens are Deep Dens from the start: Quillbacks, Glaive Bats and Sporecaps can hatch without that research. |

**Late units**

| Node | Points | |
| --- | --- | --- |
| Brood Nests `u_nest` | 1 | Dens can hatch Brood Nests: they stay behind and send Locusts again and again. |
| Bloodsuckers `u_mosquito` | 1 | Dens can hatch Bloodsuckers: they pull a foe over, blind crowds and poison flyers. |

**Mastery**, 30 points each

| Node | |
| --- | --- |
| Called by Name `s_y_wolves` | Wild Pack is ready again sooner, 1% a point |
| Hard to Kill `s_y_alpha` | Pack Alpha comes back sooner after he falls, 1% a point |
| Shaking Ground `s_y_stampede` | Stampede is ready again sooner, 1% a point |
| Ripe Combs `s_y_rain` | Honey Pool and Bile Rain are ready again sooner, 1% a point |
| Thick Hides `s_y_hide` | Beasts have more health, 0.5% a point |
| Good Digging `s_y_dig` | More ore and oil, 0.5% a point |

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

**What one learns**

| Node | Points | |
| --- | --- | --- |
| Two Seeds `g_seeds` | 1 | Seed a Field can be saved up: two can be ready at once. |
| Briar Beds `g_briar` | 1 | Foes on the ground are 35% slower in your fields. |
| Sudden Summer `g_summer` | 2 | Units you grow in a field stand there after 0.6 s instead of 3.6 s, with a 100 shield for 10 s. |
| Soft Ground `g_rest` | 1 | In your fields your units also heal, 3 health a second. |
| Deep Beds `g_wide` | 1 | The field round a Glass Bud is larger: range 8 instead of 6.5. |
| Glare `g_glare` | 1 | Whom Sunstrike hits is stunned for 1.5 s, but not the heaviest foes. |
| Every Window `g_morning` | 1 | Sunstrike strikes eight times instead of five. |
| Heavy Dew `g_dew` | 1 | Dewfall also gives 50 energy to all units that use energy. |
| Long Night `g_heavy` | 1 | Dewfall gives a 300 shield instead of 200. |
| Long Noon `g_noon` | 2 | The First Beam burns 16 s instead of 8 s, and your units in it heal 20 health a second. |
| Born Running `g_charge` | 1 | Thornblades run at foes and are faster, without the research Charge. |
| Morning Step `g_blink` | 1 | Bramble Striders can jump without the research Blink, and each jump gives back 40 shield. |
| Storm Season `g_storm` | 1 | Sporecallers can call a Spore Storm without research, and all your units begin with twice the energy. |
| Under the Branches `g_shelter` | 1 | When an Ironbark is hit and its barrier comes up, your units within range 4 get a 50 shield for 5 s. |
| Good Soil `g_thick` | 1 | Bowers are ready again 30% sooner from the start, without the research Fast Growth. |
| The Oath `g_oath` | 2 | The shield that saves a dying unit is ready again after 30 s instead of 60 s, and whom it saves deals 60 damage to all foes within range 3. |

**Late units**

| Node | Points | |
| --- | --- | --- |
| Snapvines `u_snapvine` | 1 | Ring Docks can grow Snapvines: they burn light foes, show who hides and lay traps. |
| The Canopy Ark `u_canopy` | 1 | The Bloomwood can grow the Canopy Ark: it hides your army, slows time and calls units home. Only one at a time. |

**Mastery**, 30 points each

| Node | |
| --- | --- |
| Green Thumb `g_y_field` | Seed a Field is ready again sooner, 1% a point |
| Light Roots `g_y_speed` | Plants walk and fly faster, 0.4% a point |
| High Summer `g_y_sun` | Sunstrike, Dewfall and First Beam are ready again sooner, 1% a point |
| Dew Skins `g_y_shield` | Plants have a stronger shield, 1% a point |
| Watchful `g_y_oath` | The shield that saves the dying is ready again sooner, 1% a point |
| Rich Veins `g_y_dig` | More ore and oil, 0.5% a point |

## The Long Hunger, It Ate Its Name First

Nobody knows what it was called; it ate its name first, and then whoever had known it. It walks in front. What hatches behind it is not its army but its table.

**The Hunger**: On the field from the start. Every kill of yours makes it grow, up to size 20, and what falls within range 8 of it counts twice. Lurks hatch from size 5 on, Old Horns from size 9 on.

- Every kill of yours makes the Hunger larger and stronger
- What falls within range 8 of it feeds it twice, and heals it
- It comes back 30 s after it falls, as large as it was

**What changes the base kit**: Larvae `larvae` (most 6)

**Strong**: One strong body that only gets stronger. Crowds are food. **Weak**: While it is dead, the rest is thin. Foes far from it feed it badly. **Units that shine**: Pack, Quill, Shellback, Old Horn.

| Power | First after | Again after | |
| --- | --- | --- | --- |
| Call the Pack | 30 s | 80 s | Ten of the Pack for 30 s. |
| Drool | 30 s | 60 s | For 12 s, foes in it are half as fast, and soft: the Hunger swallows them whole. |
| Gorge | 120 s | 150 s | The Hunger is whole again at once. If it is dead, it is back. |
| Famine | 240 s | 240 s | For 20 s, every bite of your army heals who bites, by half of the damage. |

**What one learns**

| Node | Points | |
| --- | --- | --- |
| They Smell It Too `e_stay` | 1 | The Pack you call stays until it falls. It counts towards your army. |
| Long Legs `e_legs` | 1 | Packs are 60% faster from the start, without the research. |
| Large Litters `e_litter` | 1 | Packs hatch in threes, for the price of two. |
| Nothing Wasted `e_waste` | 2 | Packs of yours that fall near the Hunger feed it as a foe would. |
| From Mouth to Mouth `e_leap` | 1 | If the Hunger kills somebody with Leap, it can leap again at once. |
| It Smells Further `e_smell` | 1 | What falls feeds the Hunger from further away: range 12 instead of 8. |
| Old Appetite `e_early` | 1 | The Hunger begins at size 4. |
| Ruins Taste Good `e_ruins` | 1 | Houses feed the Hunger five times as much. |
| A Wider Throat `e_gulp` | 2 | The Hunger swallows soft prey under 70% of its health instead of 40%. |
| Second Wind `e_wild` | 1 | After Gorge the Hunger walks and bites 40% faster for 10 s. |
| Never Full `e_again` | 1 | Gorge is ready again after 100 s instead of 150. |
| Blood for Blood `e_blood` | 2 | The Hunger and Old Horns always heal by half of the damage their bites do. |
| Sour Spit `e_acid` | 1 | Drool also burns foes, 15 damage a second. |
| A Lake of It `e_wide` | 1 | Drool covers more: range 8 instead of 6. |
| Tender Meat `e_tender` | 1 | Soft foes take 20% more damage from your whole army. |
| They Could Not Wait `e_lurk` | 1 | Lurks hatch from size 3 on, Old Horns from size 6 on. |
| The Lean Years `e_long` | 1 | Famine lasts 30 s instead of 20. |
| Closed Shells `e_hold` | 1 | Shellbacks have their +3 armor also beside the Hunger. |
| Its Own Kind `e_horns` | 1 | Old Horns count 4 in the army instead of 6. |

**Late units**

| Node | Points | |
| --- | --- | --- |


**Mastery**, 30 points each

| Node | |
| --- | --- |
| Louder Call `e_y_call` | Call the Pack is ready again sooner, 1% a point |
| It Always Comes Back `e_y_back` | The Hunger comes back sooner after it falls, 1% a point |
| Empty Again `e_y_gorge` | Gorge is ready again sooner, 1% a point |
| Wet Mouth `e_y_drool` | Drool and Famine are ready again sooner, 1% a point |
| Thick Hides `e_y_hide` | All your beasts have more health, 0.5% a point |
| Good Digging `e_y_dig` | More ore and oil, 0.5% a point |

## The tree

Each commander has one tree that spans out from a centre, some thirty nodes: each of his powers is one, round it lie the nodes that change it; others change units, open a late one, or are mastery. **One may take any node that touches one that is taken**, and some ways meet again. Centre and first power are given. What hangs on nothing any more when a node is given back goes with it.

Two kinds of points. **Levels 1 to 15** give 2 points and then one each, 16 at the end, where the trees cost 24 to 25: so one chooses. **After that each 100 experience is a mastery level**, 90 at most, each a point for a mastery node; 30 fit on one, and six such nodes are there. All can be taken back and laid anew between missions, for nothing.

| Level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Experience | 0 | 100 | 220 | 360 | 520 | 700 | 900 | 1120 | 1360 | 1620 | 1900 | 2200 | 2500 | 2800 | 3100 |

A victory brings 100 on Easy, 150 on Normal, 220 on Hard, 320 on Cruel, and 25 for each bonus goal. A defeat brings 40% of that, in full only after 15 minutes. Leaving brings nothing. With one bonus goal a game, level 15 takes 18 victories on Normal, 13 on Hard or 9 on Cruel; the 90 mastery levels 51, 37 or 26 more. A game is some 18 minutes.

The profile lies in `user://profile.cfg` (`view/profile.gd`). To try everything at once: the line in Settings, Controls, or `all_nodes=1` on the command line; `nodes=m_kit,m_y_dig:12` takes these for one start.

## How it is built

- A node is an upgrade known from the start: `player.up("m_kit")`. `World.begin` takes `nodes`: a Dictionary `{id: points}` is a whole profile, and what its tree has not opened stays shut (`player.shut`, and powers not in it are gone from his bar); an Array of ids is for checks and tools, these on top of everything open; `"all"` all with all points. In `data/nodes.json` `units` changes the numbers of a unit for that player (`world.d_of(owner, kind)`), `power` those of a power (`world.power_data(owner, k)`), `ups` are upgrades he need not research, `power_id` and `unit_id` say which power or late unit a node opens, `each` what a point of mastery brings (`power` cooldowns, `units` health, shield, speed or haste, `mod` a rule: `player.mod("dig")`). Whatever else a node does is asked for where the rule is.
- `world.power_left(owner, k)` says how long until a power can be called: one may be kept twice (`keep`), and the First Beam may be moved while it burns.
- Near the Standard and near the Alpha units are faster by `u.spur` and `u.spur_walk`, looked up every half second and not by a buff, or each of them would have to think every tick.
- Balance stands at level 1, with the first power alone; `nodes=` of `tools/play_mission.gd` shows what the rest adds.
- `tests/nodes_check.gd` runs each commander at level 1, with two trees laid at random and full of mastery, and with everything, through a fight.

## Measured

**At level 1**, the first power alone and no late unit, the script (`nodes=none early=1`) won all 18 games on Normal: each commander, the three missions, seeds 1 and 2 (2 January 2027, before drills dug by themselves). What follows is older, with all four powers open and the twelve nodes there were then.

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
