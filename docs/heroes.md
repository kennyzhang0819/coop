# One hero

What the modes with a single hero share (docs/stand.md). Rules: `sim/missions/heroes.gd`, numbers and the trees: `data/heroes.json` (`Defs.HEROES`).

## The data

`heroes.<id>` (`hunger`, `regard`, `underneath`): `name`, `title`, `play` (one line for the page), `text`, `colors` [first, second, light], `kind` (data/units.json: `hunger_it`, `regard`, `underneath`), `nature` {name, icon, text} (what it does by itself), `unit` (its numbers in this mode), `skills` {q, w, e, r}, `tree`.

A skill: {name, icon, text, cd, shape, range, r, wait (seconds from the command to the blow), time, dmg, dps, ...}. Shapes: `leap`, `cone` (arc), `unit`, `around`, `line` (wide), `blink`, `lead` (follows the pointer), `point`, `ring`.

A node: {id, col: q w e r or hero, step, side (0, or 1 and 2: of two that exclude each other one may be taken), name, icon, text, cost, do}. It needs the step before it in its column. 22 a hero, one of each pair: 2,230 Essence. `do` changes numbers ("q.dmg": times; a cooldown, range, radius or time: added; "=3": set to); a node without it is asked for where the rule is, `has("q3a")`.

## What the mission says (world.mission)

| | |
| --- | --- |
| `hero_told(w)` | {id, art, name, kind, level, part, hp, hp_max, back} |
| `skills(w)` | [{k, icon, name, text, cd, left, range, r, arc, wide, shape, wait, err, n: charges or -1}] |
| `tree(w)` | [{id, col, step, side, name, icon, text, cost, state: taken, can, poor, locked, shut}] |
| `resource(w)` | {name, icon, n} ; also players[0].ore |
| `nature(w)` | {name, icon, text, n: Puffs, eyes or size} |

## Commands

`{c: "skill", k, p}`, `{c: "lead", p}` (where the pointer is, while the Regard's R lasts), `{c: "node", k: id}`. Orders as ever.

## Events

| | | |
| --- | --- | --- |
| `skill` | pos, u, hero, k, to, wait, r, range | the command; the blow falls `wait` seconds later (a leap lands after `flight`) |
| `blow` | pos, u, hero, k, r, to | the blow itself |
| `sprout` | pos, u | a Puff has grown |
| `puffed` | pos, r | a Puff has exploded |
| `fed` | pos, u | an enemy died near the Hunger |
| `paid` | pos, ore | summed over half a second and a place |
| `node` | k | bought |
| `grew`, `pod`, `die` | | as ever: a level, the hero rises, somebody dies |

Buffs: `gazed` (in the Regard's gaze), `stared`, `rooted` (Roots), `famine`, `soft`. Areas in `world.zones` with `hero: id`: `pool` (Crater), `roots`, `ring`, `great_light` (moves), `famine` (moves with it), each {k, pos, r, from, until}.

## How it feels

From a click to the first picture that shows it, at 60 pictures and 20 ticks a second (`tools/lag_bench.gd`; the screen's own delay is not in it): he turns and steps after 25 ms, 42 at worst; a skill's wind-up is on his body after 8, in the very picture that read the click. He is drawn ahead of the last tick on his way (`_led` in `view/units3d.gd`), and `play3d.gd`, `tell`, lets his body hear of a skill at once (`bodies_hear` in `view/fx3d.gd`); its lights and blows come with the tick.
