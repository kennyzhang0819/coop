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
    for b in d['branches']:
        o.append(f"**{b[1]}.** {b[2]}\n\n| Node | Points | |\n| --- | --- | --- |\n"+"\n".join(f"| {q['name']} `{i}` | {q['cost']} | {q['text']} |" for i,q in n.items() if q['of']==k and q['branch']==b[0])+"\n")
o.append("## Levels\n\nOne point a level, twelve levels. Nodes of a branch are taken from the first to the last; the last is the large one and costs 2. All twelve cost 15, so at level 12 one has two whole branches and 2 points over, and has to choose. Points can be taken back and laid anew between missions, for nothing.\n\n| Level | "+" | ".join(str(i+1) for i in range(12))+" |\n|"+" --- |"*13+"\n| Experience | "+" | ".join(map(str,l['levels']))+" |\n")
w=l['win']
o.append(f"A victory brings {w['casual']} on Easy, {w['normal']} on Normal, {w['hard']} on Hard, {w['brutal']} on Cruel, and {l['bonus']} for each bonus goal. A defeat brings {int(l['loss']['share']*100)}% of that, in full only after {l['loss']['full_after']//60} minutes. Leaving brings nothing. So twelve levels take about fifteen victories on Normal, ten on Hard.\n")
o.append("""The profile lies in `user://profile.cfg` (`view/profile.gd`). To try everything at once: the line in Settings, Controls, or `all_nodes=1` on the command line; `nodes=m_kit,m_stripe` takes these for one start.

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

Workers who build, and the base kit with its pieces (2 January 2027): each commander once in each mission on Normal, seed 2, all nine won before and after. The Shepherd's and the Gardener's games are the same to the last unit with their pieces as with the old rules. The Marshal, whose pumps run by themselves now, before and after: units lost 116 and 166 on Night Freight, 170 and 156 in The Long Night, 73 and 102 at The Old Bell; his smallest army after five minutes 59 to 63 before, 78 to 80 after. So he is earlier, not safer. The factions alone, with no commander, each won Night Freight on Normal too, letting none to two trains through: **on Normal a commander is not needed to win it**.

## Decided on the way

- The Marshal lost most on Hard, so what he has of his own is for who is wounded: the Standard mends machines too, a stripe heals 30% at once.
- Field Repairs went into the Standard; houses of the Marshal no longer mend twice as fast; the Gardener's twice the energy became a node (Storm Season): each was a rule nobody would have missed.
- Stripes are for who was built, not for who is called from the top bar.
- There is one Standard at a time; a new one takes the old one's place.
- Workers never land by pod.
""")
open('docs/commanders.md','w').write('\n'.join(o))
