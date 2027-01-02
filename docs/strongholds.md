# Pushing in while the waves come

The owner, 2 January 2027: "too little enemies on the screen, enemies should have static defenses too, and they should have strong fortified areas just like sc2 coop missions. missions need to feel like you are trying to push into things while defending waves"; "maps always spawn player on top left, if you look at the coop maps they are creative - push in maps spawn in a corner and you have to push out, defense maps put you in the center ish with some choke points to defend, etc."

**The plans of the land**: the owner's "maps look ok", 2 January 2027. They are not cells yet; coordinates: `PLANS` in `tools/plans.py`, which draws the pictures. **Strongholds are built** (`sim/missions/holds.gd`, `data/missions/holds.json`, `tests/holds_check.gd`) and stand on today's foundry, in Night Freight and in the run `mission=two_ways`.

![A strong one on the foundry, with stand-ins for the new guns](images/gameplay/stronghold.jpg)

To put one up: a line in `holds` of a mission's JSON, `{name, at: [place, dx, dy], size, tier}`, and `boss`, `road`, `face` if wanted; `"holds": "map"` takes those of the map's `strongholds`. `hold_bodies` and `hold_pays` turn a whole mission. Who wants to know: the event `held`. Each takes what it finds: guns look for firm ground near their places, and a hedge that would shut the way is left out.

## Where one starts

| The Long Night, moor | The Old Bell, mesa | Night Freight, foundry |
| --- | --- | --- |
| ![](images/maps/moor-push.jpg) | ![](images/maps/mesa-push.jpg) | ![](images/maps/foundry-push.jpg) |
| **In the middle**, on a rise with water all round it. Three bridges and a ford are the gates, and by night all four are attacked | **Beside what one defends**: the bell in the middle, where three canyons meet, the base on a shelf south of it, with stairs to the bell and a gate at either end | **In the lower right corner**, with two ramps out. Three lines of rails, each behind stronger ground than the last |
| 16 strongholds all round; the Blight's houses stand in them. By day one picks a side and burns | 15, in depth along each canyon; at the far end of each its feeder | 15. Trains 1 to 3 roll on the nearest line, 4 to 6 beyond the chasm, 7 and 8 beyond the works' wall: who has not taken the bridges by then cannot reach them |
| First expansion inside the water, the second in the orchard, held by foes | The first on the shelf, the second in the west canyon, held by foes | The first under the west ramp, the second on the furnace height, held by foes |

## A stronghold

Level ground, its front toward our base, with a way through it.

| | Small | Strong | Heart |
| --- | --- | --- | --- |
| Across | 18 cells, half a screen | 28 cells, a whole screen | 40 cells |
| Bodies, Normal | 17 | 48 | 90 |
| Guns | 3 | 8 | 12 |
| Pays | 150 ore, 75 oil | 400 ore, 250 oil | the mission's goal |

- **In depth**: a hedge of bone with a gap in front, guns against ground and air behind it, the crowd between them, then mortars that reach further than most of ours, casters, a captain, and at the back a grub hole that sends a new body for each that fell until it is broken.
- **Asleep until somebody is near**; then those near answer together, and nobody follows further than about 17 cells. So one can take the front, go home and mend, and come again; what is broken stays broken, what fell is replaced only while the grub hole stands.
- **On the minimap once seen**, grey when taken, and it stays taken.
- Easy to Cruel by how many stand there, not by their health.

| New houses of the Blight | Against | Reach | |
| --- | --- | --- | --- |
| **Bone Hedge** | | | a wall, two cells, to be broken or walked round |
| **Tooth Row** | ground | 7 | bites fast; strong against the light, weak against armor |
| **Moth Lamp** | air | 9 | sees the hidden |
| **Grave Mortar** | ground | 12, nobody nearer than 4 | marks a circle and hits it 2 s later |

The Drowned Angler and the Scarecrow stay.

## The pulse

One wave, then a gap long enough for one stronghold. Each wave is announced 60 s ahead with its road; it is large enough that somebody must hold the gate: split the army, race home, or trust the houses for a moment.

| Minute | Normal | What one does in it |
| --- | --- | --- |
| 0 to 4 | nothing but a small raid | builds, clears a camp, looks at the first small stronghold |
| 4 to 9 | a wave every 2:30, one gate | two small strongholds, the first strong one |
| 9 to 14 | every 2:15, two gates from minute 11 | the second expansion, the deeper ground |
| 14 to the end | every 2:00, two or three gates | the last strong ones, the heart or the last goal |

In The Long Night the nights are the waves, in Night Freight the trains lie between them, in The Old Bell the waves go for the bell.

## The strongholds, place by place

Small ones have a radius of 9 cells, strong ones 14, the heart 20. How strong: 1 to 5.

**Moor**

| | Size | Middle | Strength |
| --- | --- | --- | --- |
| the mill | small | 42, 104 | 1 |
| the abbey | small | 178, 82 | 1 |
| the cairn | small | 62, 166 | 1 |
| the heath | strong | 200, 132 | 2 |
| the standing stones | small | 22, 78 | 2 |
| the orchard | strong | 46, 58 | 2 |
| the ferry | small | 92, 22 | 3 |
| the barrow | strong | 200, 38 | 3 |
| the chapel | small | 142, 36 | 2 |
| the bog | small | 28, 158 | 2 |
| gallows hill | strong | 52, 204 | 3 |
| the lower bridge | small | 104, 214 | 3 |
| the black pool | small | 216, 156 | 3 |
| the gate of the ring | strong | 180, 162 | 4 |
| the dead forest | small | 152, 214 | 4 |
| the heart of the Blight | heart | 208, 206 | 5 |

**Mesa**

| | Size | Middle | Strength |
| --- | --- | --- | --- |
| the broken stair | small | 80, 112 | 1 |
| the slot | small | 124, 74 | 1 |
| the columns | small | 164, 114 | 1 |
| the canyon's bend | strong | 36, 112 | 2 |
| the eastern gate | strong | 202, 114 | 2 |
| the western shelf | small | 72, 74 | 2 |
| the eastern shelf | small | 166, 66 | 3 |
| the last well | strong | 32, 166 | 3 |
| the sand pit | small | 58, 214 | 2 |
| the tombs | strong | 208, 166 | 3 |
| the quarry road | small | 178, 214 | 2 |
| the west feeder | strong | 34, 40 | 4 |
| the north feeder | strong | 102, 25 | 4 |
| the east feeder | strong | 212, 212 | 4 |
| the heart of the Blight | heart | 204, 30 | 5 |

**Foundry**

| | Size | Middle | Strength |
| --- | --- | --- | --- |
| the signal box | small | 158, 156 | 1 |
| the scales | small | 104, 170 | 1 |
| the western yard | strong | 46, 172 | 2 |
| the slag bank | small | 94, 216 | 2 |
| the eastern bridge | strong | 198, 114 | 2 |
| the middle bridge | strong | 120, 112 | 3 |
| the western bridge | small | 40, 112 | 3 |
| the coke ovens | small | 160, 98 | 2 |
| the wreck | small | 78, 98 | 3 |
| the furnace height | strong | 216, 76 | 3 |
| the long ramp | strong | 149, 47 | 4 |
| the cold ramp | strong | 95, 47 | 4 |
| the crane yard | small | 186, 30 | 4 |
| the north works | small | 122, 31 | 4 |
| the heart of the Blight | heart | 32, 30 | 5 |
