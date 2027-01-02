"""Writes docs/commanders.md from data/. python3 tools/commanders.py, after a change to commanders, powers, nodes or levels; tests/kits/leaders.gd sees that it was done."""
import json
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
c=json.load(open('data/commanders.json')); n=json.load(open('data/nodes.json')); p=json.load(open('data/powers.json')); u=json.load(open('data/units.json')); l=json.load(open('data/levels.json')); kits=json.load(open('data/kits.json'))
o=["""# The commanders

Each is a character with a way to play of its own, as in StarCraft II's co-op: something only that one can do, a hero or a calldown that matters, and rules that change how the army is built. Under all of them lies one base kit, the same for the three factions; what alters it is a piece of a commander's kit, and any piece can be given to any commander (`data/kits.json`, docs/sim.md, Kits). What is written here stands in `data/commanders.json`, `data/powers.json`, `data/nodes.json` and `data/levels.json`; the tables below are written by `tools/commanders.py` from it. Code: `sim/leaders.gd`, `sim/powers.gd`; tests: `tests/kits/leaders.gd`, `tests/kits/powers.gd`, `tests/profile_check.gd`.

| | In the first two minutes | What the hand does | What to avoid |
| --- | --- | --- | --- |
| Marshal | the Standard is ready after 20 s; the first troops land beside it | choose the ground, plant the Standard anew as the fight moves, pull back who has stripes | fight far from it |
| Shepherd | Pack Alpha comes after 45 s and clears a Moor Bull or a Bog Hexer alone | lead with the Alpha, leap, roar, eat; keep the pack within 8 cells of him | lose him |
| Gardener | the first field after 15 s, where one likes | seed ahead, grow units into the fight, step back into the field for shields | leave a dear unit in the open |
"""]
for k,d in c.items():
    o.append(f"## {d['name']}, {d['title']}\n\n{' '.join(d['who'])}\n\n**{d['signature']['name']}**: {d['signature']['text']}\n\n"+"\n".join('- '+r for r in d['rules'])+"\n\n**What changes the base kit**: "+"; ".join(f"{kits[x]['name']} `{x}`"+(f" ({', '.join(f'{a} {b}' for a,b in m.items())})" if m else '') for x,m in d['kit'].items())+f"\n\n**Strong**: {d['strong']} **Weak**: {d['weak']} **Units that shine**: {', '.join(u[x]['name'] for x in d['shine'])}.\n")
    o.append("| Power | First after | Again after | |\n| --- | --- | --- | --- |\n"+"\n".join(f"| {p[x]['name']} | {p[x]['first']} s | {p[x]['cd']} s | {p[x]['text']} |" for x in d['powers'])+"\n")
    for kind,head in (('change','What one learns'),('unit','Late units')):
        o.append(f"**{head}**\n\n| Node | Points | |\n| --- | --- | --- |\n"+"\n".join(f"| {q['name']} `{i}` | {q['cost']} | {q['text']} |" for i,q in n.items() if q['of']==k and q['kind']==kind)+"\n")
    o.append("**Mastery**, 30 points each\n\n| Node | |\n| --- | --- |\n"+"\n".join(f"| {q['name']} `{i}` | {q['text'].split(': now')[0].replace('%%','%')} |" for i,q in n.items() if q['of']==k and q['kind']=='mastery')+"\n")
cost={k:sum(q['cost'] for q in n.values() if q['of']==k and q['kind'] not in('centre','mastery') and 'given' not in q) for k in c}
o.append(f"""## The tree

Each commander has one tree that spans out from a centre, some thirty nodes: each of his powers is one, round it lie the nodes that change it; others change units, open a late one, or are mastery. **One may take any node that touches one that is taken**, and some ways meet again. Centre and first power are given. What hangs on nothing any more when a node is given back goes with it.

Two kinds of points. **Levels 1 to 15** give {l['first_points']} points and then one each, {l['first_points']+14} at the end, where the trees cost {min(cost.values())} to {max(cost.values())}: so one chooses. **After that each {l['mastery']['each']} experience is a mastery level**, {l['mastery']['most']} at most, each a point for a mastery node; 30 fit on one, and six such nodes are there. All can be taken back and laid anew between missions, for nothing.

| Level | """+" | ".join(str(i+1) for i in range(15))+" |\n|"+" --- |"*16+"\n| Experience | "+" | ".join(map(str,l['levels']))+" |\n")
w=l['win']
t=lambda need: [round(need/(w[x]+l['bonus'])) for x in ('normal','hard','brutal')]
a,b=t(l['levels'][-1]),t(l['mastery']['each']*l['mastery']['most'])
o.append(f"A victory brings {w['casual']} on Easy, {w['normal']} on Normal, {w['hard']} on Hard, {w['brutal']} on Cruel, and {l['bonus']} for each bonus goal. A defeat brings {int(l['loss']['share']*100)}% of that, in full only after {l['loss']['full_after']//60} minutes. Leaving brings nothing. With one bonus goal a game, level 15 takes {a[0]} victories on Normal, {a[1]} on Hard or {a[2]} on Cruel; the 90 mastery levels {b[0]}, {b[1]} or {b[2]} more. A game is some 18 minutes.\n")
o.append("""The profile lies in `user://profile.cfg` (`view/profile.gd`). To try everything at once: the line in Settings, Controls, or `all_nodes=1` on the command line; `nodes=m_kit,m_y_dig:12` takes these for one start.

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
""")
open('docs/commanders.md','w').write('\n'.join(o))
