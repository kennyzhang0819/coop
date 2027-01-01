"""Writes docs/values.md: our numbers beside StarCraft II's. python3 tools/values.py
Ours are read from data/. Theirs stand here, and only where they differ; where nothing stands here, ours is theirs.
tests/values_check.gd compares the page with the data: after a change to the data run this again."""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
load = lambda n: json.load(open(f'{ROOT}/data/{n}.json', encoding='utf8'))
U, UP, AB = load('units'), load('upgrades'), load('abilities')

HEAD = """
# Values: ours beside StarCraft II's

The owner's word (1 January 2027): StarCraft II's values, economy and prices to start with; we balance from there. This page is written by `tools/values.py` from `data/`, and `tests/values_check.gd` sees that it is up to date. How units behave differently: [units.md](units.md).

- **Patch**: versus play of 5.0.17 (7 October 2026), which takes most of 5.0.16 back to 5.0.15. Cells, and seconds at Faster.
- **How sure**: Liquipedia and Blizzard's pages cannot be opened from our sessions, so values were asked of a web search that quotes them. *Read* names what it gave back for a line. **Everything else is from memory** and was only looked over; where memory and ours agreed, nothing was marked.
- **In brackets** stands StarCraft II's number where ours is another. A line without brackets has theirs, as far as we know.
- Plants' times are the Warpgate's for what Bowers grow. What grows out of another unit (Puffer, Bile Toad, Burrower, Brood Moth) shows the price of the change alone.

## The economy

| A minute, one base | StarCraft II | Ours, measured |
|---|---|---|
| Ore, 8 patches, 16 workers | 925 | 930 |
| Ore, 8 patches, 24 workers | 1140 | 1120 |
| Ore, more than that | no more | 1155 with 30 |
| Oil, one pump, 3 workers | 163 | 156 |
| Oil, a camp's vent | 163 for one geyser | 162, without workers |
| A patch, a vent | 1800 and 900, 2250 | the same |
| A start | 12 workers, 50 ore | the same |

StarCraft II's income is Liquipedia's (Resources), as a search quotes it; that the patches hold 1800 and 900 and the vents 2250 stands in the notes of patch 5.0.17. What its co-op maps hold was not to be found. Ours: `tools/income.gd`, on the moor, hall and ore as far apart as there; on the mesa, whose ore lies north of the hall, a tenth more.

To get there workers mine at 0.4 of their speed on the short way (`mine_pace`): in StarCraft II they never get up to full speed on it, ours have no such start and stop.

**Not StarCraft II's, by the owner's decision**: no supply houses, an army of 200 from the start, houses without a builder, what camps pay. One research house a faction, which learns three things side by side, and no houses for defence.

## Twelve minutes, by a script

`tools/opening.gd` on the moor, seed 1: workers without a pause, a second base after the first house, a third at 40 workers, camps from 8 army on. Nobody attacks it.

| A minute, ore and oil | 2:00 | 4:00 | 6:00 | 8:00 |
|---|---|---|---|---|
| Marshal | 960 with 21 workers | 1610 with 37 | 2850 with 52 | 4160 with 66 |
| Shepherd | 1180 with 29 | 2410 with 52 | 3690 with 66 | 4930 with 66 |
| Gardener | 970 with 21 | 1590 with 37 | 2910 with 55 | 4450 with 66 |

Means over the two minutes before, so each stands a minute back; camps are in it. Reckoned for StarCraft II, three full bases of 16 and two pumps with three each bring 925 x 3 + 163 x 6 = 3750 a minute without camps.

- **The army is full after 6 to 9 minutes**, and then ore piles up: 200, with 66 workers among them, is soon reached by who forgets nothing.
- First great unit: Cruiser 6:04, Rhino 6:39, Pollen Mother 7:48.
"""

# what a search gave back from Liquipedia or Blizzard's notes; all else is from memory
READ = {
    'marksman': 'army, health, damage, range', 'rover': 'ore, oil, time, health, speed', 'thunderer': 'ore, oil, time, health, speed',
    'bomber': 'ore, oil, time, health, speed, sight', 'hacker': 'ore, oil, time, health, speed', 'cruiser': 'ore, oil, time, health, speed',
    'skyhawk': 'ore, oil', 'snapmine_set': 'splash', 'wolf': 'speed, cooldown', 'puffer': 'ore, oil, time, army, health, speed', 'croc': 'health, armor',
    'croc_set': 'damage', 'nurse': 'ore, health', 'rhino': 'ore, oil, army', 'moth': 'speed', 'thornblade': 'speed, range, cooldown',
    'ironbark': 'ore, oil, range, cooldown', 'sun_reed': 'damage', 'dew_lens': 'ore, oil, army, time, health, shield, speed, range, cooldown',
    'snapvine': 'ore, oil, army, time, health, shield, armor, speed', 'storm_lotus': 'ore, oil, army, time, health, shield, armor, speed, range, cooldown',
    'pollen_mother': 'ore, oil, army, time, health, shield, armor, speed', 'canopy_ark': 'ore, oil, army, health, shield, speed', 'burstpod': 'ore, oil, army, health, shield, armor',
    'citadel': 'ore, time, health', 'gun_locker': 'ore, oil, time, health', 'motor_pool': 'ore, oil, time, health, armor', 'vault': 'ore, oil, time',
    'great_den': 'ore, health', 'flue': 'ore, oil, time, health', 'loom': 'ore, oil, time, health, shield', 'dew_still': 'health, shield', 'drill_nest': 'damage',
    'h_attack': 'cost', 'h_armor': 'cost', 'h_range': 'cost, time', 'fast_rotors': 'cost, time', 'big_guns': 'cost, time', 'b_armor': 'cost',
    'p_attack': 'time', 'p_armor': 'cost, time', 'p_shield': 'cost of the first, time', 'puffer_roll': 'cost, time', 'plating': 'cost, time',
    'storm': 'all', 'stasis': 'life', 'lock_on': 'range, wait, time', 'snipe': 'damage, energy, range',
}
# key -> {field: theirs}, and the reason
DIFF = {
    'nurse': ({'speed': 1.31}, 'We have no creep: she walks twice as fast, and begins with 50 energy instead of 25'),
    'locust': ({'speed': 2.62}, 'We have no creep, on which theirs is 40% faster'),
    'mechanic': ({}, 'Mines at 0.4 of its speed near a hall: see The economy'),
    'ore_beetle': ({}, 'Mines at 0.4 of its speed near a hall: see The economy'),
    'root_mole': ({}, 'Mines at 0.4 of its speed near a hall: see The economy'),
    'rover': ({}, 'The range is the least certain number of the page'),
    'thunderer': ({}, 'Keeps the older stun gun (Barrage)'),
    'gazer': ({'ore': 150, 'time': 30}, 'Theirs is an Overlord (100 ore, 18 s) and its change (50/50, 12 s). Ours hatches directly: half of the Overlord\'s ore was for supply, which we do not have'),
    'blowfly': ({}, 'Out of the game; nobody can make one'),
    'pack_alpha': ({}, 'The hero, our own numbers'),
    'canopy_ark': ({}, 'Canopy is cast, not always on'),
    'pollen_mother': ({}, 'Always 8 drones, which cannot be shot'),
    'elder_bloom': ({}, 'Price is that of two Sporecallers'),
    'cellar': ({'ore': 100}, 'No supply: nobody builds one'),
    'glass_bud': ({'ore': 100}, 'No supply; comes only from Seed a Field'),
    'great_den': ({}, 'Houses of the Beasts are without the Drone they cost in StarCraft II (50 ore): ours spend no worker'),
    'p_attack': ({}, 'One line for all weapons, theirs has ground and air apart'),
    'h_attack': ({}, 'One line for all weapons. Infantry\'s price; their vehicles and ships pay more'),
    'h_armor': ({}, 'One line for all. Infantry\'s price'),
    'b_attack': ({}, 'One line for all weapons, theirs has three'),
    'b_armor': ({}, 'One line for all, theirs has ground and air apart'),
    'p_armor': ({}, 'One line for all'),
    'big_guns': ({}, 'Ours lets it be set 2 farther off; theirs 3, if the source is right'),
    'hive1': ({}, 'Theirs 150/100, 57 s. With it the Hydralisk Den, Infestation Pit and Spire, which we do not build any more'),
    'hive2': ({}, 'Theirs 200/150, 71 s. With it the Ultralisk Cavern'),
    'h_heavy': ({}, 'Ours: in place of Armory and Fusion Core'),
    'p_old': ({}, 'Ours: in place of Robotics Bay and Fleet Beacon'),
    'bat_speed': ({}, 'Ours: they have none like it'),
}
AB_DIFF = {
    'nuke': 'Needs no building to arm it; 120 s of waiting instead',
    'barrage': 'The Strike Cannons of an older patch',
    'jump': '3 s of charging, in which it can be hurt',
    'sprout': 'The Infested Terran of older patches',
    'fungus': 'Holds, theirs only slows',
    'ward': '12.9 s since 5.0.12 by one report; not taken',
    'mirage': 'Two copies of an ally; theirs makes any kind',
    'canopy': 'Cast; theirs is always on',
    'leap': 'Our hero\'s', 'roar': 'Our hero\'s', 'devour': 'Our hero\'s',
    'nova_ball': 'Flies to a place, is not steered',
    'hatch': 'Locusts walk, theirs fly for a while',
    'storm': '5.0.17: 110 over 6 s. Before, ours was the old 80 over 3 s',
}
SKIP = {'yamato_free', 'storm_hex', 'slam', 'call_pack'}
FIELDS = [('ore', 'Ore'), ('oil', 'Oil'), ('army', 'Army'), ('time', 'Time'), ('health', 'Health'), ('shield', 'Shield'), ('armor', 'Armor'), ('speed', 'Speed')]


def n(x):
    return f'{x:g}'


def whole(k):
    d = U[k]
    return {**U[d['like']], **d} if 'like' in d else d


def ours(d):
    return {'ore': d['cost'][0], 'oil': d['cost'][1], 'army': d.get('supply', 0), 'time': d['time'], 'health': d['hp'], 'shield': d.get('shield', 0),
            'armor': d.get('armor', 0), 'speed': d.get('speed', 0)}


def weapons(d):
    out = []
    for w in d.get('w', []):
        hit = n(w['d']) + ''.join(f' +{n(b)} {a}' for a, b in w.get('b', {}).items()) + (f' x{w["n"]}' if w.get('n', 1) > 1 else '') + (f' x{w["drones"]}' if 'drones' in w else '')
        out.append(f'{hit}, {n(w["cd"])} s, range {n(w["r"])}' + {'g': '', 'a': ' (air)', 'ga': ''}[w['t']])
    return '<br>'.join(out) or '-'


def row(k, house=False):
    d = whole(k)
    mine = ours(d)
    theirs, why = DIFF.get(k, ({}, ''))
    cells = [d['src'], f'{d["name"]} `{k}`']
    for f, _ in FIELDS:
        if house and f in ('army', 'speed'):
            continue
        cells.append(n(mine[f]) + (f' ({n(theirs[f])})' if f in theirs else ''))
    if d.get('shelf'):
        why = ('On the shelf: nobody can build it for now. ' + why).strip()
    return cells + [weapons(d), READ.get(k) or '-', why]


def table(head, rows):
    return ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(r) + ' |' for r in rows] + ['']


def main():
    out = [HEAD.strip(), '']
    for race, name in (('humans', 'Humans'), ('beasts', 'Beasts'), ('plants', 'Plants')):
        kinds = [k for k in U if whole(k).get('race') == race and whole(k).get('src')]
        out += [f'## {name}: units', ''] + table(['Theirs', 'Ours'] + [h for _, h in FIELDS] + ['Weapon', 'Read', 'Why different'], [row(k) for k in kinds if 'b' not in whole(k)])
        out += [f'## {name}: houses', ''] + table(['Theirs', 'Ours'] + [h for f, h in FIELDS if f not in ('army', 'speed')] + ['Weapon', 'Read', 'Why different'], [row(k, True) for k in kinds if 'b' in whole(k)])
    ups = []
    for k, d in UP.items():
        cost = [d['cost']] + [[c + s * i for c, s in zip(d['cost'], d.get('step', [0, 0]))] for i in range(1, d.get('levels', 1))]
        time = [d['time'] + d.get('step_time', 0) * i for i in range(d.get('levels', 1))]
        ups.append([f'{d["name"]} `{k}`', ', '.join(f'{n(c[0])}/{n(c[1])}' for c in cost), ', '.join(n(t) for t in time), READ.get(k) or '-', 'On the shelf' if d.get('shelf') else DIFF.get(k, ({}, ''))[1]])
    out += ['## Upgrades', ''] + table(['Ours', 'Ore/oil', 'Seconds', 'Read', 'Why different'], ups)
    rows = []
    for k, d in AB.items():
        if k in SKIP:
            continue
        say = lambda f: n(d[f]) if isinstance(d.get(f), (int, float)) else '-'
        rows.append([f'{d["name"]} `{k}`', say('energy'), say('cd'), say('range') if d.get('range') != 999 else 'anywhere', say('time'), say('dmg'), '/'.join(map(n, d['cost'])) if 'cost' in d else '-', READ.get(k) or '-', AB_DIFF.get(k, '')])
    out += ['## Abilities', ''] + table(['Ours', 'Energy', 'Wait', 'Range', 'Lasts or takes', 'Damage', 'Ore/oil', 'Read', 'Why different'], rows)
    open(f'{ROOT}/docs/values.md', 'w', encoding='utf8').write('\n'.join(out).rstrip() + '\n')


main()
