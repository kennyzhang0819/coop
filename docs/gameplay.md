# The game: what we play

Like StarCraft II's co-op, with more micro and less macro. The owner's words (1 January 2027): no supply buildings, nobody who has to look after workers, farming as in League of Legends' jungle, production by hand with a queue, a rally point set by hand, and no slow first minutes. **Not wanted**: an army cap that grows with objectives, a key that moves the rally point, production that repeats by itself (tried, then replaced by a queue).

Play it: `godot --path .` (the moor; `-- me=shepherd` or `me=gardener`, `map=mesa`). The moor and the mesa have ten camps each, the foundry none yet.

## The first two minutes

| | |
| --- | --- |
| 0:00 | The base stands: hall, two pumps, the first two or three houses. Eight or so soldiers wait before it (key 1). The houses are selected (key 2): each A puts an Archer into a queue, Shift+A five |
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
| Army | At most 200 a player, from the first second to the last (`army_cap`; the owner's decision). An Archer counts 1, a Howitzer 3, a Thunderer, Cruiser or Rhino 6, a Pollen Mother 6, the Canopy Ark 8 |
| Ore and oil | Each hall has its miners and pumps, and mines by itself: about 800 ore and 200 oil a minute. It never runs out. A lost pump comes back by itself |
| Workers | One a patch and pump; they start by themselves, and nobody ever has to look after them. But they can be selected and ordered like troops (the owner's decision), only not to attack, as they have no weapon. Who is sent away stays there, and his patch rests, until `G` (Back to Work) or a right click on ore, a pump or the hall. Sent to a patch that has a miner, the two change places, so the income cannot be raised that way. A box with troops in it takes only the troops, and Select Army never takes them. Foes and guards shoot them, after whoever fights; guards leave alone who is at work. One who dies is replaced for nothing after 12 s. If a hall falls they stand about until the next one takes them |
| Building | The player places the houses himself (the owner's decision, 1 January 2027). `B` from anywhere, a click within 15 cells of a hall, paid at once. It rises by itself. Beasts also wherever there is moss, Plants in any field. Called off: all comes back |
| Mending | Houses mend by themselves 5 s after the last hit (the Marshal's twice as fast). Units mend near a hall, or a pump one holds: 4% a second. So one goes home to heal, as to the fountain |
| A second base | A hall can stand anywhere one sees now, 400 ore. Miners and pumps come with it. The good places lie behind camps |
| Production | By hand, with a queue, as in StarCraft II (the owner's decision, in place of production that repeats). Each press puts one unit into the queue, Shift+key five. Five places a house, units and research together; an Archery Hall works at two at once. Paid as it is queued, taken out all comes back. What cannot be paid is refused and says what is missing. Of several houses the one that is free soonest takes it. Each unit of a den needs a larva |
| Rally | Right click with houses selected: a place, or a unit, which the new ones join wherever it is by then |
| Bowers | Have no queue: the key takes a unit in hand, a click grows it beside any hall or Bower, or in a field; Shift several. Then the Bower rests |

## What ore and oil buy

Units, houses and upgrades, and nothing else: late in the game they go into dear units (the owner's decision). Whether that holds, in numbers, by a script (`tools/opening.gd`) that looks at its houses every five seconds, saves for the dearest unit it can have, attack-walks from camp to camp and has no enemy but the camps. Dear: 300 ore and oil or more.

| To minute 12 | First dear unit | Army at 4, 8, 12 min | Of it dear at 8, 12 min | Ore lying about | Army at the end |
| --- | --- | --- | --- | --- | --- |
| Marshal | Thunderer 4:32 | 20, 49, 105 | 76%, 78% | 300 to 510 | 11 Thunderers, 18 Archers |
| Shepherd | Rhino 7:03 | 61, 126, 198 | 26%, 58% | 240 to 740 | 19 Rhinos, 32 Snappers, 7 Quillbacks, 8 Dire Wolves, Pack Alpha |
| Gardener | Canopy Ark 5:28 | 34, 60, 138 | 73%, 88% | 290 to 550 | 3 Sun Reeds, 3 Pollen Mothers, 6 Ironbarks, 4 Dew Lenses, 4 Storm Lotuses, 6 Thornblades |

- **Only the Shepherd reaches 200**, after ten and a half minutes. Ore does not pile up, so costs and income are as they were.
- **Oil is what is short**, not ore: 200 a minute from the base. A Cruiser needs 300, a Thunderer 200. In this game the Marshal never got to a Cruiser.
- Tried and not taken: a miner's trip of 8 oil instead of 5 (320 a minute). Then the Marshal has the first Thunderer at 3:07 and a Cruiser at 6:53, and 150 in his army at minute 12, all of them dear; the Shepherd is full at 9:35, the Gardener at 11:05.
- Who plays better loses fewer and is sooner full: this Marshal lost 109 units at the camps.

## Camps

Guards mind nobody until one hits them or comes within 4.5 cells, and ours do not shoot at them by themselves. Who leaves is let go: they walk home **with the wounds they have**, and heal slowly at their post, 1% a second once nobody has hit them for 5 s: from nearly dead to whole in about a minute and a half. So a camp can be worn down in several goes. Hit on the way home they turn and fight, and whoever shoots from beyond their reach is gone after up to 22 cells from the camp. **Both players are paid**, whoever did it. They come back stronger by 12% each time, double at most.

| | Pays | Back after | What to do |
| --- | --- | --- | --- |
| **Moor Bull** and wolves, 4 on each map | 100 ore, 25 oil | 1:15 | step out of his circle: 40 damage after 1.4 s |
| **Bog Hexer**, imps and wolves, 3 | 150 ore, 75 oil | 1:50 | he calls for 4 s, then three Runners come. 120 damage in that time breaks it off and he staggers |
| **Stone Brothers**, 3 | 200 ore, 200 oil, and a vent | 3:00 | side by side they take a third of the damage: pull them 7 cells apart |

The Brothers' vent gets a pump by itself, 120 oil a minute for both players, and one may build beside it. When the Brothers come back they go for it, with 15 s of warning: hold it or lose it.

![Five Mechanics sent out of the base](images/gameplay/workers.jpg)

Numbers: `data/rules.json`, `data/camps.json`. Code: `sim/economy.gd`, `sim/camps.gd`. What floats over houses and camps: `view/signs.gd`.

## Ideas, not built: the owner chooses

**Guards of the desert**, in place of the Bull, the Hexer and the Brothers on the mesa; pay and strength stay the same:

- **Dune Ram**: lowers his head and shows a long lane, then charges down it: step aside, and he hits the rock and stands dazed for 2 s. The circle again, but it asks for a sidestep, and for luring him. Rust-dark fleece full of sand.
- **Bell Scorpion**: rings his tail for 4 s, and the sand gives up three small ones; a hard blow breaks it off. The Hexer's rule in a desert body; his bell is of the temple's gold.
- **Gate Wardens**: two giants of pale cut stone, joined by a thread of turquoise light that burns who stands in it, and that shields them while they are near each other. Pull them apart, and do not stand between.

## Gone, and why

What workers had to be told (gathering, building, repairing); Cellars, Blowflies (the Gazer now hatches directly, 100 ore and 50 oil), Glass Buds as supply and as power; pumps one builds; Loaders, Quicken, feeding the den (three buttons one had to remember every half minute; dens grow larvae faster instead); the rally button. The Glass Bud comes only from Seed a Field.

## Open

- [ ] More oil, so that late armies are made of dear units sooner? See What ore and oil buy
- [ ] Machines mend only at home or by the Field Repairs power. A Mechanic who walks with the army?
- [ ] Camps on the foundry, when its land is painted
- [ ] Stronger rewards than money: a buff for a minute, a level, a guard who joins you
