# Effects in the HD look

`view/fx_hd.gd` extends `fx3d.gd` and draws shots, hits and deaths anew where `Units.hd` is on (`hd=1`, the demo's HD style, or `tools/shots_shot.gd`). What it does not override falls through to [effects.md](effects.md); the plain look is not touched. Pictures: [images/fx-hd](images/fx-hd), `battle.webp` moves.

| File | What |
| --- | --- |
| `view/shots_hd.gd` | the table: what flies, by who shoots it, else by the weapon's `fx`. Look here first |
| `view/fx_hd.gd` | `loose_<name>` lets go, `hit_<name>` hits, `_blow` strikes, `_die_<stuff>` dies, `hurt` is what comes off whom |
| `view/fx_bodies.gd` | the meshes that fly, and splinters, shards, leaves |
| `view/shaders3d/fxhd_*.gdshader` | sprite (films), trail (light, smoke, beam), scar (marks with relief), body, shell (shields) |
| `art3d/fx/`, by `tools/fx_hd/sheets.py` and `marks.py` | 13 films of 64 frames, 16 marks with their relief. Change the scripts, never the files. They need numpy, scipy and pillow |

## How it works

- **Films** hold heat, cover and light in red, green and blue. The shader colours the heat by a palette (`P_FIRE` and so on) and the smoke by the instance's colour, so one film is fire, green light or dust.
- **A wind-up** is the clip's `hit` time: the shot is held until the clip lets go, then flies faster, so that it arrives when the sim says. A blow waits up to 0.7 s for its clip, though the sim has long done the damage. The sim is not touched.
- **Trails** are pieces between where a thing was and is, each with the times it was passed, so they lie on the way it really took. `ribbons.trails` tells the pool that its columns are times.
- **Marks** are given by the radius they should fill; `FULL` makes good for the margin of each picture.
- **Who did it**: a death looks at `_what_killed`, since the sim tells of a death before the blow: `blast`, `burn`, `cut` or `pierce`.
- **Burnt** bodies of the HD units go black with coals in the folds (`charred` in `unit_hd.gdshader`, one number per mesh), those blown up half so.
- **Two barrels**: with a bone `tip2` the second missile leaves later (`LAG`), the landed guns fire together.
- **Whose**: the light of enemy shots leans to red (`whose`), that of the Blight is purple.
- **A shield** is hardly seen until it is struck, then the blow runs over its cells from where it fell.

## Rules

- An effect must not hide who fights: hits sit on the skin toward the shooter (`skin_of`), smoke is over in a second or two and never more than half covering.
- No flat discs and no candy colours; what glows is small, brief and hot in the middle.
- More shots in a tick thin each effect out (`rich`), as does the quality level.

## Looking at it

`tools/shots_shot.gd` puts one weapon or death on the HD map and writes a strip; `battle`, `calm` and `marks` are scenes too. Its header has the command.

`tests/shots_check.gd` (`-- part=data`, `kinds`, `battle`): every weapon, ability, state and power draws in the HD look, nothing is left after a minute's battle, the sim is the same.

## Costs

- 72 units fighting on the HD map: 540 draws, about 14 of them effects.
- Software Vulkan, 1600x900, that battle: 1275 ms a picture with effects, 1218 without, 5 % more. **Not measured on a real graphics card**, so the 3 ms are not proven.
- 200 fighting, headless in the cloud: about 1.0 ms for a tick's events (plain 0.45), 2.5 to 2.9 ms for the first frame after it (plain 1.7), 0.9 to 1.2 for each other (plain 0.6).
- 2 MB of pictures; packed as S3TC when loaded.

## What still gives it away

- The Moth's larva bursts into something like a flower, and its colour is close to skin.
- Splashes are the same film for every body, so many small hits on one target look alike.
- Smoke does not know the ground or the units: where it meets them there is a soft but flat edge.
- The Dew Lens's hit is a glow more than heat eating into something.
- The rush of air behind a club has fine notches where its pieces meet.
- The Blight, Archer, Sapper, Howitzer, Dire Wolf and Rhino are torn apart by a shell (`death2`); the others fall as one of their clips does, whatever killed them.
- The stain under the Blight is red, not purple.
- `tip` of the dug-in Howitzer stays where it is while the barrel jumps back; `_siege` makes up for it with a fixed step.
