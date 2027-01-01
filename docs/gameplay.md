# The game: what we play

Like StarCraft II's co-op, with more micro and less macro. The owner's words (1 January 2027): no supply buildings, no workers, farming as in League of Legends' jungle, production that goes on until stopped, a rally point set by hand, and no slow first minutes. **Not wanted**: an army cap that grows with objectives, a key that moves the rally point.

Play it: `godot --path .` (the moor; `-- me=shepherd` or `me=gardener`, `map=mesa`). The moor and the mesa have ten camps each, the foundry none yet.

## The first two minutes

| | |
| --- | --- |
| 0:00 | The base stands: hall, two pumps, the first two or three houses. Eight or so soldiers wait before it (key 1). The houses are selected (key 2): press A and Archers are made from now on |
| 0:05 | The nearest camp, a Moor Bull, is six seconds' walk away |
| 0:10 | The first fight: he marks a circle on the ground, one steps out of it |
| 0:20 | +100 ore, +25 oil. New units have joined |
| 0:30 | The second Bull, at the foot of the ridge |
| 0:45 | A Bog Hexer. He calls for help; hit him hard, and nobody comes |

![Two seconds in](images/gameplay/start.jpg)

![Step out of the circle](images/gameplay/bull.jpg)

Pictures, and films with `clip=`: `tools/play_shot.gd`.

## Rules

| | |
| --- | --- |
| Army | At most 80, from the first second to the last (`army_cap`). An Archer counts 1, a Howitzer 3, a Cruiser 6 |
| Ore and oil | Each hall has its miners and pumps, and mines by itself: about 800 ore and 200 oil a minute. It never runs out. Miners are not selected, ordered or hurt; one harms the income only by bringing down a pump or the hall. A lost pump comes back by itself |
| Building | The player places the houses himself (the owner's decision, 1 January 2027). `B` from anywhere, a click within 15 cells of a hall, paid at once. It rises by itself. Beasts also wherever there is moss, Plants in any field. Called off: all comes back |
| Mending | Houses mend by themselves 5 s after the last hit (the Marshal's twice as fast). Units mend near a hall, or a pump one holds: 4% a second. So one goes home to heal, as to the fountain |
| A second base | A hall can stand anywhere one sees now, 400 ore. Miners and pumps come with it. The good places lie behind camps |
| Production | Press a unit once: the house makes it again and again. Press again: it stops. Several kinds take turns. With Shift or the right button only one. What a house cannot pay is kept aside for it, who has waited longest first, so that cheap units do not eat up the dear ones |
| Rally | Right click with houses selected: a place, or a unit, which the new ones join wherever it is by then |
| Bowers | Grow at the rally point if that lies in a field, else beside them, and send the units on. Shift and the key: one, where one points |

## The first five minutes in numbers

Played by a script (`tools/opening.gd`), whose army walks from camp to camp without any finer play. "Looks now and then": every house goes on making units, and it looks at its purse every ten seconds.

| Looks now and then | Second new house | Third | Fifth | Army after 1, 3, 5 min | Camps |
| --- | --- | --- | --- | --- | --- |
| Marshal | 0:30 | 1:30 | 1:50 | 21, 13 to 23, 35 to 46 | 10 to 11 |
| Shepherd | 0:10 | 0:30 | 1:20 | 18, 54 to 57, 80 | 12 to 13 |
| Gardener | 0:10 | 0:20 | 1:10 | 26, 64, 80 | 14 |

- The first new house can be paid at once, from the 450 ore at the start. Nobody has to stop his units to build: who does has the third house up to 50 s sooner.
- About 1,600 ore and oil a minute with camps, 1,000 without. Ore is hardly ever left over until the army is full.
- The cap of 80 is reached after four to five minutes by the Shepherd and the Gardener, and by the Marshal if he loses few; from then on ore piles up.
- The Marshal loses about 50 units in five minutes when he only attack-walks, the Gardener 8: fine play pays most for the Marshal.

## Camps

Guards mind nobody until one hits them or comes within 4.5 cells, and ours do not shoot at them by themselves. Who leaves is let go: they walk home and heal. **Both players are paid**, whoever did it. They come back stronger by 12% each time, double at most.

| | Pays | Back after | What to do |
| --- | --- | --- | --- |
| **Moor Bull** and wolves, 4 on each map | 100 ore, 25 oil | 1:15 | step out of his circle: 40 damage after 1.4 s |
| **Bog Hexer**, imps and wolves, 3 | 150 ore, 75 oil | 1:50 | he calls for 4 s, then three Runners come. 120 damage in that time breaks it off and he staggers |
| **Stone Brothers**, 3 | 200 ore, 200 oil, and a vent | 3:00 | side by side they take a third of the damage: pull them 7 cells apart |

The Brothers' vent gets a pump by itself, 120 oil a minute for both players, and one may build beside it. When the Brothers come back they go for it, with 15 s of warning: hold it or lose it.

Numbers: `data/rules.json`, `data/camps.json`. Code: `sim/economy.gd`, `sim/camps.gd`. What floats over houses and camps: `view/signs.gd`.

## Ideas, not built: the owner chooses

**Guards of the desert**, in place of the Bull, the Hexer and the Brothers on the mesa; pay and strength stay the same:

- **Dune Ram**: lowers his head and shows a long lane, then charges down it: step aside, and he hits the rock and stands dazed for 2 s. The circle again, but it asks for a sidestep, and for luring him. Rust-dark fleece full of sand.
- **Bell Scorpion**: rings his tail for 4 s, and the sand gives up three small ones; a hard blow breaks it off. The Hexer's rule in a desert body; his bell is of the temple's gold.
- **Gate Wardens**: two giants of pale cut stone, joined by a thread of turquoise light that burns who stands in it, and that shields them while they are near each other. Pull them apart, and do not stand between.

**What ore could be worth once the army is full**, without more macro:

- **Veterans**: a full army is not the end: ore raises the units one has, a star each, more life and damage. One button on the army; a star dies with its unit, so it pays to save it.
- **Hired guards**: ore pays a cleared camp's guards to fight for you for a while, over the cap. Clear it, pay, and a Bull leads your next attack.
- **Calls for ore**: the commander's powers can be used again before their time, for ore, dearer each time. What is left over becomes one big moment in a fight.

Of these Hired guards fits best: it turns farming into more fighting, and asks for no attention at the base. Its catch: they come over the cap, so a battle grows a little beyond it.

## Gone, and why

Workers and all they did (gathering, building, repairing); Cellars, Blowflies as supply, Glass Buds as supply and as power; pumps one builds; Loaders, Quicken, feeding the den (three buttons one had to remember every half minute; dens grow larvae faster instead); the rally button. The Glass Bud comes only from Seed a Field. The worker models live on as miners.

## Open

- [ ] Is 80 the right cap? 60 is easier to steer, 100 gives bigger battles
- [ ] Miners: walking workers, as now, or one machine that stays at the ore?
- [ ] Machines mend only at home or by the Field Repairs power. A Mechanic who walks with the army?
- [ ] Camps on the foundry, when its land is painted
- [ ] Stronger rewards than money: a buff for a minute, a level, a guard who joins you
