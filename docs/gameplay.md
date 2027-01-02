# The game: what we play

Like StarCraft II's co-op, with a little less to look after: no supply buildings, buildings that place themselves without a worker, farming as in League of Legends' jungle, production by hand with a queue, a rally point set by hand. One plays alone for now ("just do no ally, focus on single player").

The owner changed their mind about the first minutes later on 1 January 2027: "we can be similar to sc2 speed. meaning that player would have to build worker count up ... remove the limits on workers per base, if worker overflow its just no more efficiency, like sc2. but people can still make more and transfer to new bases. so tldr, follow sc2." That replaces the quick start with a base that stood already, the workers that came by themselves, and the limit of one a patch.

**Not wanted**: an army cap that grows with objectives, a key that moves the rally point, production that repeats by itself (tried, then replaced by a queue).

Play it: `godot --path .` (the moor; `-- me=shepherd` or `me=gardener`, `map=mesa`, `map=foundry`). Each of the three maps has fourteen camps.

## The first minutes

| | |
| --- | --- |
| 0:00 | A hall and twelve workers, who dig already. 50 ore: the first worker goes into the queue. The hall is selected |
| 0:20 | The first house |
| 0:40 | The first pump, and three workers for it |
| 1:40 | The second base; the first soldiers come out |
| 2:00 | 20 workers, 830 ore and oil a minute |
| 4:00 | 35 workers, 1300. Strong enough for the first camp |
| 6:00 | 50 workers on three bases, 2400 |

By a script that forgets nothing (`tools/opening.gd`); a person is slower.

![Step out of the circle](images/gameplay/bull.jpg)

Pictures, and films with `clip=`: `tools/play_shot.gd`.

## Rules

| | |
| --- | --- |
| Army | At most 200 a player, workers included, from the first second to the last (`army_cap`; the owner's decision). A worker or an Archer counts 1, a Howitzer 3, a Thunderer, Cruiser or Rhino 6, a Pollen Mother 6, the Canopy Ark 8 |
| Ore and oil | Eight patches and two vents a base. One worker digs at a patch at a time, the next waits or takes a free one: 16 bring 920 a minute, 24 bring 1140, more bring nothing. A pump takes three, 158 a minute. 5 ore and 4 oil a trip. Patches hold 1800 and 900 in turn, a vent 2250; a patch used up is gone, a pump run dry says so |
| Workers | 50 ore, 12 s, at any hall, as many as one likes. New ones go to the ore of their hall by themselves, unless its rally point says otherwise: on ore or a pump they work there. Sent to ore as a group they spread over its patches. They take what they dig to the nearest hall, so a new base needs somebody sent to it. Whoever has nothing to do stands about, and the strip counts them (`F4`). Foes and guards shoot them after whoever fights; guards leave alone who is at work. They build, and repair nothing |
| Building | By workers, as in StarCraft II (the owner, 2 January 2027: "put building back on the workers"). A worker's card has Build (`B`) and Build Advanced (`V`): what needs another house first is advanced (`late` in the data). He walks there, lays the foundation, pays then, and is free again at once; the house rises by itself. One rule for all three factions. Shift gives him several and the way back to his ore. Anywhere one has been and there is room: no distance to a hall. Our own who stand there step aside, a foe or who is dug in does not. If he dies on the way nothing was paid; if the place is taken or the ore gone when he comes, he says so. `B` with no worker selected takes one near by, who goes back to work by himself. Called off while it rises: 75% comes back |
| Houses | Few (the owner's decision, 1 January 2027). Humans: Citadel, Archery Hall, Motor Pool, Sky Yard, and the War College to learn in. Beasts: Great Den and Bone Altar. Plants: Bloomwood, Bower, Loom, Ring Dock and Spore House. No houses for defence for now: towers, the Safehouse and the Dew Still are on the shelf |
| Learning | One house a faction teaches everything, three things side by side, five places in its queue; a second one learns three more. What does not fit on its card takes the cell of something that is known or still locked. The Beasts' den itself grows twice (Deep Den, Ancient Den) |
| Great units | Come late: Thunderer and Cruiser need Heavy Works, Sun Reed, Storm Lotus, Pollen Mother and Canopy Ark need Old Growth, each 150/150 and 60 s. Beasts' middle ones need the Deep Den (200/150, 80 s), Rhino, Brood Moth and Bloodsucker the Ancient Den (300/300, 115 s) |
| Mending | Houses mend by themselves 5 s after the last hit. Units mend near a hall, or a pump one holds: 4% a second. So one goes home to heal, as to the fountain |
| A second base | Each map has two places for one: a first near home, a second further out. A hall can stand anywhere one sees now, 400 ore (Great Den 275). It comes with nobody: workers are sent, pumps are built (75 ore, the Bile Pump 25) |
| Production | **The base kit, the same for all three factions** (the owner, 2 January 2027): halls train workers, houses train units, each from a queue of five, one at a time, and what comes out walks to the rally point; pumps need three workers. By hand, as in StarCraft II: each press puts one unit into the queue, Shift+key five. Paid as it is queued, taken out all comes back. What cannot be paid is refused and says what is missing. Of several houses the one that is free soonest takes it |
| Rally | Right click with houses selected: a place, a unit, which the new ones join wherever it is by then, or a thing: ore, a vent, a pump, a house; they go and stand beside it, workers go to work there. On the house itself: no rally point. What falls leaves the point where it was |
| Kits | What changes that is a piece of a commander's kit (`data/kits.json`, docs/commanders.md): larvae, growing anywhere, drop pods, pumps without workers, two at a time. Who grows units anywhere has no queue in those houses: the key takes a unit in hand, a click grows it, Shift several; then the house rests |

## What ore and oil buy

Units, houses and upgrades, and nothing else: late in the game they go into dear units (the owner's decision). Prices, times and income are StarCraft II's to start with (the owner, 1 January 2027: "model after sc2 value, economy, and prices"); we balance from there. All of them, side by side, and what a script reaches in twelve minutes: [values.md](values.md). In short: the first Cruiser stands after 6 to 8 minutes, the first Brood Moth after 7, the first Pollen Mother before 5; the Shepherd fills his 200 after nine to ten minutes.

## Camps

Guards mind nobody until somebody hits them or casts at them, then the whole camp wakes (the owner's decision); one can walk right through. Ours do not shoot at them by themselves either: attack one, or attack-move to a point in the camp, within 6 cells of its middle. An attack-move that only passes lets them be. Who leaves is let go: they walk home **with the wounds they have**, and heal slowly at their post, 1% a second once nobody has hit them for 5 s: from nearly dead to whole in about a minute and a half. So a camp can be worn down in several goes. Hit on the way home they turn and fight, and whoever shoots from beyond their reach is gone after up to 22 cells from the camp. The player is paid at once. They come back stronger by 12% each time, double at most.

| | Pays | Back after | What to do |
| --- | --- | --- | --- |
| **Moor Bull** and wolves, 5 on each map | 100 ore, 25 oil | 1:15 | step out of his circle: 40 damage after 1.4 s |
| **Bog Hexer**, imps and wolves, 3 | 150 ore, 75 oil | 1:50 | he calls for 4 s, then three Runners come. 120 damage in that time breaks it off and he staggers |
| **Stone Brothers**, 3 | 200 ore, 200 oil, and a vent | 3:00 | side by side they take a third of the damage: pull them 7 cells apart |

The Brothers' vent gets a pump by itself, 160 oil a minute. When the Brothers come back they go for it, with 15 s of warning: hold it or lose it.

Numbers: `data/rules.json`, `data/camps.json`. Code: `sim/economy.gd`, `sim/camps.gd`. What floats over houses and camps: `view/signs.gd`.

## Ideas, not built: the owner chooses

**Guards of the desert**, in place of the Bull, the Hexer and the Brothers on the mesa; pay and strength stay the same:

- **Dune Ram**: lowers his head and shows a long lane, then charges down it: step aside, and he hits the rock and stands dazed for 2 s. The circle again, but it asks for a sidestep, and for luring him. Rust-dark fleece full of sand.
- **Bell Scorpion**: rings his tail for 4 s, and the sand gives up three small ones; a hard blow breaks it off. The Hexer's rule in a desert body; his bell is of the temple's gold.
- **Gate Wardens**: two giants of pale cut stone, joined by a thread of turquoise light that burns who stands in it, and that shields them while they are near each other. Pull them apart, and do not stand between.

## Gone, and why

**On the shelf** (`"shelf": true` in `data/units.json` and `upgrades.json`): cannot be built or learned, but numbers, pictures and models stay, so taking the word away brings one back: Gun Locker, Smelter, Vault, Brood Pit, Puffer Pit, Warren, Kennel, Milk Den, Flue, Rhino Cavern, Lattice, Mirror Court, Recall Lotus, Halo Shrine, Sundial, First Light; Guard Tower, Safehouse, Whip Worm, Dart Nest, Pitcher, Dew Still; Watch Drills.

Repairing by workers; Cellars, Blowflies (the Gazer now hatches directly, 100 ore and 50 oil), Glass Buds as supply and as power; Loaders, Quicken, feeding the den (three buttons one had to remember every half minute; dens grow larvae faster instead); the rally button. The Glass Bud comes only from Seed a Field.

## Open

- [ ] The small patches are used up after seven minutes with two workers each. That is StarCraft II's way of driving one to the next base; with three bases and a mission of twenty minutes it may be a chore. 1800 in every patch would take it out (`patch` in `data/rules.json`)
- [x] Helped by the Standard and stripes, [commanders.md](commanders.md): the Marshal has the smallest army after twelve minutes and loses the most units: see values.md
- [ ] Machines mend at home, at the Marshal's Standard, or with the node Welders by Ambulances. Enough?
- [ ] Stronger rewards than money: a buff for a minute, a level, a guard who joins you
