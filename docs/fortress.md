# The fortress of the Last Stand

`data/maps/last_gate.json`, 128x128, from `tools/maps_stand.py`. The mode: [stand.md](stand.md).

![](images/maps/last_gate-plan.jpg)

Level ground; the mere shuts the south, so nobody comes from there. The outer ring encloses 72x68 cells, the inner one 34x34 with the keep in its north and an open court before it. Between the rings the yard is 16 cells wide, 13 in the south; round the keep 6 and more. The outer gates let 6 cells through, the inner ones 4.

| In the JSON | |
| --- | --- |
| `walls` | the pieces: {k, at, ring, side, run, face}. `ring` 1 is the outer one, 2 the inner, 3 the keep; `run` counts along a side, outwards from the gate; `face` is where it looks, in degrees as in the sim (0 east, 90 south). They are not rock in the cells: the ground goes on under them |
| `gates` | {name, at, ring, side, wide} |
| `roads` | {name, line}: north, west, east, from where the dead come to the keep |
| `places` | names with `kind`: `start` (the court), `yard`, `field` (the killing ground before a gate), `village`, `mouth` (where the dead come from) |
| `scenery` | boxes whose blocked cells are houses, groves, rocks, the mill, the mere; `field` is walkable |
| `fort` | the same pieces once more for who paints the ground: walls as boxes, gates, towers, keep, and `guns`, where guns and mortars are meant to stand |

| Piece | Cells | |
| --- | --- | --- |
| `fort_wall`, `old_wall` | 4x2 | of the outer and of the inner ring; along the west and the east they stand turned, 2x4, as kinds of their own ending in `_up` |
| `fort_gate`, `old_gate` | 8x2, 6x2 | the way through is 6 and 4 wide |
| `fort_tower`, `old_tower` | 4x4, 3x3 | beside the gates and at the corners |
| `fort_keep` | 9x9 | its front to the south |

## How it works

`Fort.lay(w, owner, health)` (`sim/fort.gd`) puts up the pieces once after `World.begin`, `health` ({"fort_gate": 3000}) where it is not that of `data/units.json`; `w.fort` is stepped by the world.

- A wall, a tower, the keep are buildings like others: at no health they are gone and their cells free. Only `fort_tower` shoots.
- **Gates**: the way through (`way` cells of the plot) is free for our side. An enemy's way leads through gates and walls at a price, `breach` in the data (docs/sim.md, A swarm): he breaks the gate on his road, and those who have no room wait behind. Whoever pushes in is pushed back while the gate stands (`_bar`). `u.open` says that one of ours walks through.
- **Yards** (`land_of`): nobody goes for a target in another yard that he cannot hit from where he is. An enemy who still has one behind a wall attacks the piece between, unless there is a breach within 12 cells.
- **Who stands on a wall** has `u.up`, his height (2.4 wall, 3.2 old tower, 4.0 tower). He does not move, reaches one cell further, and falls into the yard with a third of his health less when the piece breaks.
- `fort.state()`: {north, west, east: health of that gate in the ring that is held, keep, ring}, 0 to 1, for the HUD.

`fort.garrison` (`sim/garrison.gd`), the allies:

- `muster(w, kind, many, side, ring, where)` spawns some in their places; `post(w, u, side, ring, where, at)` gives a place to one who is there, and he walks to it. `where`: `wall`, `line` (close behind it), `gate` (rows behind the gate, a lane left free), or "" for what suits his weapon. `ring` 0: the one that is held now. What cannot walk (a gun) stays where it stands, `at`.
- They shoot from their places (order `post`), go for whoever gets in within 13 cells of theirs, and come back.
- `u.fleeing` is true while one falls back.
- **A side is given up** when it has a hole and, for three seconds, fewer than 35 % of its people are left or too many enemies are in its yard. Who is left goes to the next ring, archers on its walls. **A ring is lost** with its second side, or 25 s after the first if a dozen enemies are inside; the inner one with its first side. Then they stand before the keep.
- When no enemy is within 14 cells of a piece and nobody hit it for 4 s, those within 10 cells mend it, 0.15 % a second each, 2 % at most. What is broken stays broken. Wounds close after 6 s without a hit.

| Event | |
| --- | --- |
| `breach` | {kind, ring, side, half} a piece broke, at `pos`; `die` comes as for every unit, with its id |
| `side_lost` | {ring, side} |
| `ring_lost` | {ring} |
| `mend` | {u} the piece, once a second |
| `cheer` | {u} one who cheers, after `garrison.cheer(w)`: for the run to call when a boss is dead |
| a piece is hurt | no event: read `hp` and `hp_max` of the unit, whole above two thirds, cracked, broken under one third |

Check: `tests/fort_check.gd`.

## How it is seen

![](images/units/fortress-breaks.jpg)

`view/breaks3d.gd`, the models in `tools/models_painted/fort_*.py`, `old_*.py`, `wall_clips.py`; a picture: `tools/fort_shot.gd`.

- A piece is whole above two thirds of its health, cracked, and broken under one third; its rubble stays. **A broken one carries a tall dark pall of smoke**, the eight nearest to the camera: by that the player sees from afar what falls next.
- What stands between the camera and a hero of ours (`"hero"` in the data) has a round hole where he is (`hole` in `Hd.thinner`).
- Who is on a wall and has no target looks about (`watch`), falls back looking over his shoulder (`retreat`), and cheers (`cheer`), one a little after the other. Archer, Sapper; Howitzer and Ambulance only cheer.
- On `ring_lost` the bell in the keep's belfry rings.
