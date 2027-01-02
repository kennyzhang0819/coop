# The hunt

A mode of its own beside the ordinary game: a monster, an army called out of the ground, no economy. A trial, asked for by the owner on 2 January 2027
("more focused on just unit fighting and like allocation and like casting skills or summoning units"). Start: `godot --path . -- mode=hunt [difficulty=normal]`.
Rules: `sim/missions/hunt.gd`, every number: `data/missions/hunt.json`, boons: `data/boons.json`, the view: `view/hunt/`.

## How it is played

- One steers **the Hunger** (docs/roster.md 4). Each kill of the army makes it larger and stronger, and what falls near it counts twice and heals it. It comes back at the Maw 18 s after it falls, as large as it was.
- **Skills**, always at the pointer, whoever is selected. Soft prey under 40% of its health is swallowed whole by any bite; Spew and the Quills make soft.

| | Skill | Every | |
| --- | --- | --- | --- |
| Q | Pounce | 6 s | leaps up to 11, over walls and chasms; damage and a stun where it lands |
| W | Spew | 9 s | a cone in front: damage, slow, soft |
| E | Swallow | 14 s | the foe nearest to the pointer is gone, or badly hurt if it is massive; it heals a fifth |
| R | Famine | 75 s | 7 s: all near are dragged to its mouth, the army heals by half of what it bites |

- **Calls**, 1 to 5: they come up after 2 s near it, or near the Maw; who points further gets the edge of the reach. Each costs ore and has charges that come back. Lurks from its size 4, Old Horns from size 7. At most 100 supply.
- **Ore** comes from kills, camps and strongholds; a trickle so that nobody is stuck.
- **The army goes where it goes** by itself. Who is told to go somewhere without it stays there, until G calls all back. So one can leave some at home.
- **Strongholds** send out more as long as they stand. One taken, a boss slain or certain sizes of its own bring **three boons, take one**: nothing stops, a sign waits until C opens the cards.
- **The Maw** must stand. From 2:30 on a wave comes for it every 2 minutes. B digs home in 5 s with all near, and B at the Maw goes back to where it was.
- Won when the heart of the Blight burns. The other strongholds, the Western Den and the Tall One are not needed for it, but pay and bring boons.

| Key | |
| --- | --- |
| Q W E R, 1 to 5 | takes it in hand and shows where; a left click casts it at the pointer. Right click, Escape or the same key puts it away. No quick cast: the owner wants the click |
| A, S, H | attack walk, stop, hold |
| D or F2 | all in hand |
| G | all come to it |
| F | it in hand, and the camera goes with it; any other move of the camera ends that |
| B, C | home and back; the cards |
| F1 to F4 | the groups 1 to 4 (Ctrl and a number keeps one) |

## For those who build on it

- Commands: `{c: "skill", k: "q".."r", p}`, `{c: "summon", k: kind, p}`, `{c: "boon", k}`, `{c: "home"}`, `{c: "heel"}`. Orders are as ever; build, train, research and powers are refused.
- For the HUD: `mission.skills(w)`, `troops(w)`, `hero_told(w)`, `offers[0]`, `taken`, `BOONS`.
- Events: `skill` {u, k, to}, `rises` {kind, wait}, `risen` {u}, `gulp` and `fed` {u: who eats}, `paid` {ore}, `digs_home` {u, wait}, `home` {u, to}, `offer`, `boon` {k}. Buffs: `soft`, `famine`, `shut` (Shellbacks: armor).
- A boon is an upgrade known from then on, `p.up("b_ring")`. What it changes stands where the rule is; `tests/hunt_check.gd` sees that each is asked for somewhere.
- `tools/play_hunt.gd` plays it, `tools/hunt_shot.gd` takes pictures.

## Measured

The script `tools/hunt_bot.gd` looks twice a second and aims at the middle of a crowd; a person aims better and thinks longer. Six games on Normal:

| | |
| --- | --- |
| won | 5 of 6, after 12:08, 13:58, 14:33, 15:36 and 18:14; the sixth stood before the heart at 20:00 |
| the Hunger fell | 1 to 3 times, the first time mostly at the second stronghold, about 4:00 |
| Easy | won at 9:35, it never fell |
| Hard | six of seven taken at 20:00 |
| who only waits at the Maw | earned 520 ore in 6 minutes, who pushes 6,500 |
| who never goes home | had lost the Maw at 4:02 |
| the monster alone, without calls | took four of seven, and lost |

The last three were played before the last change of the numbers.
