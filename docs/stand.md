# Last Stand: one hero, and a fortress that is falling

The owner, in the night to 3 January 2027, word for word:

> * make single hero mode feel nice, and build only for a defense mission, so there are already in place ally defenses, and the zombie is destined to overwealm slowly, but with the player's hero, thats not the case anymore. focus on this mode.
> * make hero upgrades deterministic ones the player can pick to upgrade in bottom right corner.
> * depending on how good this feels i might abandon my coop project and make it just "Random hero defense" idea. so make sure you present something well. good ally defense forces and structures (like a seemingly strong defense that slowly falls over 15-20min), good enemy swarms attack with elite and boss attacks
> * heroes should have no more than 4 manual cast abilities. so spawning troops needs to be tied to that, or just automatic. for now, make resources purely spend on the skill tree / upgrade tree, not to spawn troops.
> * build 3 example heroes for me to tryout

Said before and still true: a key takes a skill in hand, a LEFT CLICK casts it, no quick cast; enemy, ally, unit in every text; no screen shake; no blue on units; filled red on the ground is danger from enemies and nothing else; one red dot a wave on the minimap; strong colours.

**This mode is the game tonight** (`mode=stand`, and the first thing behind Play). Missions, the hunt of strongholds and the other commanders rest as they are.

## The run, 20 minutes

One fortress, allies in it who fight by themselves, three roads on which the dead come. One hero, steered by the player. No building, no production, no camera on two places: everything happens within two screens of the keep.

- **It looks strong.** Outer wall with three gates, towers, guns, mortars, some 60 to 80 allied units on the walls and behind them, an inner ring, the keep. For the first minutes it holds without the player, and that is a sight.
- **It is doomed.** Measured by a script whose hero stands still, on Normal: the first gate breaks at minute 5 to 7, the outer ring is lost by 10 to 12, the inner ring by 14 to 16, the keep falls between 15 and 20. Each loss is seen and told: cracks, fire, a gate that bursts, survivors who fall back to the next ring.
- **The hero turns it.** With him a fair player reaches the last boss and wins on Normal more often than not; what he saves stays saved. He is the strongest thing on the field from the first minute, and feels like it.
- **Allies matter.** They hold what he cannot be at. They mend walls between waves, and a few come after each boss, so that saving a gate pays for the rest of the run.

| Minute | What comes |
| --- | --- |
| 0:00 | ten seconds to look, the first swarm is already on the road |
| 0 to 5 | swarms on one road, then two; the first elite at 3:00; **boss 1 at 5:00** |
| 5 to 10 | two roads at once, throwers and bloaters, elites with every wave; **boss 2 at 10:00** |
| 10 to 15 | all three roads, hulks; a minute of quiet before **boss 3 at 15:00** |
| 15 to 20 | the flood: hundreds, elites in packs; **the last boss at 19:00**; who still has a keep when he is dead has won |

- **Swarms**: many and cheap, 150 to 300 on the field at the height. They break over walls, pile up at gates, and die by dozens under a good skill. Never a second with nothing to hit.
- **Elites**: an ordinary kind, larger, with one trait one reads at once (Armored, Swift, Exploding, Healer of others, Shielded, Caller of more). They change whom one hits first.
- **Bosses**: Swollen One, Howler, Gravekite, Tall One, Bellbreaker. Each goes for something (a gate, the mortars, the keep) and has one blow one must walk out of.

## The hero

- **Steering**: right click walks and attacks, attack-move, stop. He turns and starts at once, never stands behind his own allies (they step aside, he passes them), hits while moving on. The camera can follow him (a key and a setting; on at the start).
- **Four skills at most, Q W E R**, strong, often ready (Q 4 to 6 s, W 8 to 10, E 10 to 14, R 60 to 80). Everything else he does by himself. What he calls up comes by itself, or by one of the four.
- **Falls** and rises again at the keep after 8 s, a little longer each time. The fortress pays for it meanwhile.

| | The Long Hunger | The Regard | Underneath |
| --- | --- | --- | --- |
| What | a maw on six legs, in the middle of them | a great eye that floats, far behind the wall | a walking mushroom, never alone |
| Colours | black, red, ember | ivory, teal | black green, acid green |
| By itself | grows with kills; eats the dead to heal | everybody it looks at takes more damage from all, allies too; small eyes shoot beside it | its Puffs grow where enemies die, fight and burst |
| Q | Pounce | a beam through a whole row | a cap that lands and bursts, leaves a Puff |
| W | Spew | Blink: gone here, there again, dazzled those near | roots that hold a crowd |
| E | Swallow | Stare: one enemy, an elite or boss, cannot act | a ring of caps that heals allies and hurts enemies |
| R | Famine | the Whole Attention: a great light from above, led by the pointer | the Great Fruiting: thirty at once |
| For who likes | to be in the thick of it | to aim | to drown them |

## The tree

- **One resource**, from kills (elites and bosses pay well), and spent ONLY on the hero's tree. No cards, no luck: the same tree every run, the player decides.
- **At the lower right, always there**, small enough to read in a fight: a column for each skill and one for the hero himself; what can be bought lights up, one click buys, tooltip with what changes. Never a pause, never a window over the fight.
- About 20 to 24 nodes a hero: each skill three steps, the third a CHOICE of two that exclude each other and change how it plays; the hero's own column health, damage, and his nature (more Puffs, a second look ...). In one run one affords about two thirds, so two runs differ.
- The first buy within the first minute, then one every 30 to 50 seconds.

## The place

A land of its own, small: about 128 by 128 cells, in the moor's look (green ground, grey stone: violet enemies and all three heroes read on it). The keep a little south of the middle, the inner ring round it, the outer wall with a gate to the north, the west and the east, a road from each to the edge. Village houses, fields, a mill between the walls and the edge, which the dead overrun first. Plain ground first, cells frozen EARLY, then painted tonight.

## The screen

Top: the time and what comes next; the boss's bar; the three gates and the keep as four small bars. Bottom middle: the hero, his health, four skills. Bottom right: the tree and the resource. Bottom left: the minimap. Nothing else. The page before: three heroes as large living figures, Random as a fourth tile, how hard, Start. The page after: how long, what stood, what was killed, again.

## Who does what

| Session | Part |
| --- | --- |
| Commanders | LEAD. The mode, the three heroes' rules and trees, how steering feels, tuning with a script that plays and one that stands still |
| Missions | the run: swarms, roads, elites, bosses, what the allies are and where, when what falls |
| Gameplay | the land's cells; allies that hold, mend, fall back; walls and gates in the sim and in the paths |
| Pathfinding | three hundred enemies without a stutter: the sim's time, crowds at gates, the hero who is never stuck |
| Map | the land painted; fire, smoke and ruin where the fortress breaks |
| Humans' artist | the fortress: walls, gates, towers, keep, each in whole, cracked, broken; the allies |
| Beasts' artist | the Long Hunger on the field and on the page |
| The Blight's artist | the Regard on the field and on the page; then elites |
| Plants' artist | Underneath on the field and on the page, its Puffs |
| Effects | the twelve skills, elites' traits, deaths by the dozen |
| HUD | everything of The screen |
| Targeting | SOUND: there is none in a fight yet |

Everybody merges main often, pushes small steps, and keeps the suite green. Until 21:00 UTC: playable, rough, all three heroes, plain art where it must be. Then the good art and the feel. From 02:00 UTC nothing new, only what makes it better and safe.

## The run as it is built

`sim/missions/stand.gd`, every number in `data/missions/stand.json`, elites in `sim/missions/elites.gd`; the fortress and its garrison: [fortress.md](fortress.md), the heroes: [heroes.md](heroes.md).

- `garrison`, `court`, `guns`: who stands where, by gate and ring. `health`: of each kind of piece. `relief`: who comes after a boss that was killed.
- `swarm`: lines of [second, enemies a minute, open roads, kinds with their weight], from one line to the next without a jump; in the first half of each `beat` of 30 s more come than in the second. Which road is first is drawn by the seed. While the hero is within `shy` cells of a road's mouth they come by another: the fight is at the walls.
- `elites`: from 3:00 one every 40 s, at last every 16, from 15:00 in threes. `traits`: Armored takes 5 less from each hit, Swift, Exploding marks a circle and goes off 1.4 s later, Healer, Shielded (comes back after 6 s without a hit), Caller (four more every 8 s).
- `bosses`: the Swollen One walks to a gate and bursts there, which breaks it (`ram`); killed before, it brings relief instead. The Howler stays behind the others. The Gravekite goes for the howitzers, the Tall One for a gate, the Bellbreaker for the keep; when he is dead and the keep stands, it is won.

- **For the hero**, all in `sim/missions/danger.gd` and `danger`: elites come for him within `scent`; throwers mark a small red circle under him; every boss has one blow at him (`blows`: 1.5 to 1.8 s to walk out, 30 to 45% of his health). `bite`: a hit takes at least that share of his health for each point of its damage, so that armor alone does not save him.
- **Never alone**: `least` is how many there are within `around` cells of him; who are missing come on his road. Where no one is near for 2 s, some come out of the ground (`dig`). Neither happens without a hero, so the doomed run stays what it is.

Measure it: `tools/stand_run.gd` (nobody plays, or `hero=` with the script of `tools/hero_bot.gd`, `bad=1` for a clumsy first run). Check: `tests/stand_check.gd`.
