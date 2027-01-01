# Effects

Everything a fight shows, in two floors: `fx3d.gd` draws everything there is, `fx_hd.gd` extends it and is what the board makes; it draws shots, hits and deaths anew, and what it does not override falls through.

![States](images/fx/states.jpg)
![Areas](images/fx/zones.jpg)

| File | What |
| --- | --- |
| `view/fx3d.gd` | reads events, follows shots; bursts, deaths, powers, lights, shake. `_on_<event>` draws an event |
| `view/fx_looks.gd` | the tables: what each weapon, ability, state and area looks like. Look here first |
| `view/fx_pool.gd` | many of one small thing in one draw call |
| `view/zones3d.gd` | `world.zones`, and the fields of plants |
| `view/states3d.gd` | buffs, long casts, loads, eggs, ghosts, buildings that rise |
| `view/brood3d.gd` | models that are no units: eggs, larvae round a den, pods (16 at once) |
| `view/bars3d.gd`, `view/moss3d.gd` | bars, the whole width for health, with nothing of whose it is; moss |
| `view/shaders3d/fx_*.gdshader` | how they move and look |
| `view/shots_hd.gd` | the table: what flies, by who shoots it (`<kind>/<fx>` for who has two guns), else by the weapon's `fx`. Look here first |
| `view/fx_hd.gd` | `loose_<name>` lets go, `hit_<name>` hits, `_blow` strikes, `_die_<stuff>` dies, `hurt` is what comes off whom |
| `view/fx_bodies.gd` | the meshes that fly, and splinters, shards, leaves |
| `view/shaders3d/fxhd_*.gdshader` | sprite (films), trail (light, smoke, beam), scar (marks with relief), body, shell (shields) |
| `art3d/fx/`, by `tools/fx_hd/sheets.py` and `marks.py` | 16 films of 64 frames, as many as the shader can tell apart, 16 marks with their relief. Change the scripts, never the files. They need numpy, scipy and pillow |

The board calls `fx.take(world)` once after each step (`clock.heard`, [speed.md](speed.md)) and `fx.show_all(...)` once a frame, after `units.show_all`.

## Switches

The board sets the first two from Alt and the selection, `marks3d.gd` sets `fields_shown` while something is placed.

| | |
| --- | --- |
| `board.fx.bars.all` | bars over everybody: set by `bars.hold` when Alt is held alone for a quarter of a second, not with a click or a power's key |
| `board.fx.bars.selected` | id -> true: whoever is selected has a bar, energy and training included |
| `board.fx.bars.hurt` | the wounded show theirs (on) |
| `board.fx.zones.fields_shown` | the outline of plants' fields, while placing |
| `Fx.shake` | hits shake the camera (off; `shake=1`). It moves only the lens (`h_offset`, `v_offset`) |

## How it stays cheap

- A `ring` pool is written once per thing, with the time it is born; the shader moves it from there and it is overwritten in turn. No node per bullet, nothing to put away, and a delay is a birth in the future.
- A `held` pool is filled anew each frame, for what follows somebody: shots, beams, signs over heads, areas.
- The transform of an instance is not one, but numbers for the shader: each shader's header says which.
- Caps: 2560 small things and 512 held, 512 streaks and 512 held, 320 marks and 256 held, 512 lumps, 256 skins, 64 areas, 768 bars, 8 lights without shadow. Above ten shots in a tick each effect gets thinner (`rich`).
- Who has a state or a bar to show is sorted out once a tick, not once a frame.

200 fighting, headless in the cloud: about 1.0 ms for a tick's events, 2.5 to 2.9 ms for the first frame after it, 0.9 to 1.2 for each other; the worst of 1200 ticks 6 to 8 ms. 72 units fighting: 540 draws, about 14 of them effects. What they take of a real graphics card has not been measured apart.

The quality level (`quality3d.gd`) thins effects out: `THICK` and `LIT` in `fx3d.gd` are how much of each and how many lights (0, 6, 8). `some` thins what comes after the 260th small thing of a frame.

## Shots, hits and deaths

- **Films** hold heat, cover and light in red, green and blue. The shader colours the heat by a palette (`P_FIRE` and so on) and the smoke by the instance's colour, so one film is fire, green light or dust.
- **A wind-up** is the clip's `hit` time: the shot is held until the clip lets go, then flies faster, so that it arrives when the sim says. A blow waits up to 0.7 s for its clip, though the sim has long done the damage. The sim is not touched.
- **Trails** are pieces between where a thing was and is, each with the times it was passed, so they lie on the way it really took. `ribbons.trails` tells the pool that its columns are times.
- **Marks** are given by the radius they should fill; `FULL` makes good for the margin of each picture.
- **Who did it**: a death looks at `_what_killed`, since the sim tells of a death before the blow: `blast`, `burn`, `cut` or `pierce`.
- **Splashes** (`splash`): sparks and scales off metal, blood from mail and flesh, chips and sap from wood, strings and bubbles from the Blight, stones from the rest; each in three sizes, by the `power` of the blow.
- **Dust** (`earth`) has the mean colour of the ground it flies from, by what the land says lies there (`units.dresser.land.weights`) and `art3d/fx/ground.json`, which `tools/fx_hd/ground.py` writes; run it after a change to a painted ground. Without such land it is brown. On iron, stone and bridges (`_hard`) a shell leaves a broken, blackened plate, on earth a crater. Craters and gouges are tinted alike (`_soil`), and smoke hangs in the light of the theme.
- **Clouds are capped** (`_dusty`): a shell that falls where dust still hangs, or while four clouds hang, gives fire and stones only. Smoke without fire never covers more than 62 %, and bars are drawn over all of it.
- **Shells** throw who dies of them (`_hurl`), the lighter the further, never over an edge.
- **Burnt** bodies of baked units go black in patches (`charred` in their shaders), with crumbs of coal that come up and go out within two seconds (`coals`); those blown up half so, and hardly glowing. One number each per mesh.
- **Two barrels**: with a bone `tip2` the second missile leaves later (`LAG`), the landed guns fire together.
- **Whose**: the light of enemy shots leans to red (`whose`), that of the Blight is purple.
- **A shield** is hardly seen until it is struck, then the blow runs over its cells from where it fell.

## Clips

`units3d.gd` plays what the facts of a model list: `set` both ways, `work`, `heal`, `cast` (its `hit` falls as the wait ends), `s_walk` by `s_stride`. Every AnimationPlayer is `deterministic`, or bones a clip leaves out keep the last clip's pose. A Skyhawk goes down while it lands, flyers fall while they die, trains stand 0.35 up. `whip_worm`, `drill_nest` and `pitcher_pit` turn whole, the Guard Tower only its head (`turn3d.gd`, after the clip). `units.ring(id)` lets the Old Bell ring; nothing calls it yet, a mission has to.

`tests/clips_check.gd` holds every kind to its clips.

## Rules

- Colours in the tables and shaders are written as seen (sRGB); the last line of a shader turns them to linear. Without that everything is pale.
- Humans fire and brass, Beasts bile and bone, Plants petals and light, the Blight purple. A shot of the Blight is purple whatever its `fx` says.
- An area has an edge in its owner's colour with a dark line inside it, and what it does in the middle.
- Shots are 1.3 times their size (`BIG`), or they are lost at the game's distance.
- Rings are thin and gone in a quarter of a second: thick ones hid the fight.
- Flat things follow the land through a picture of its heights (`fx_land.gdshaderinc`).
- Chance is the view's own (`_rng`), never the sim's.
- An effect must not hide who fights: hits sit on the skin toward the shooter (`skin_of`), smoke is over in a second.
- No flat discs and no candy colours; what glows is small, brief and hot in the middle.
- More shots in a tick thin each effect out (`rich`), as does the quality level.

## Something new

A new event, area or buff of the sim makes `tests/effects_check.gd` fail until it is in the tables, or in a `_NONE` list with the reason. A new `fx` of a weapon is a line in `SHOTS`.

`sh tests/all.sh effects shots clips`: the tables, every weapon, ability, state and power, a minute's battle that leaves nothing behind, the clips. Pictures: `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/fx_shot.gd -- pack=0 out=<folder> zones states battle`; the scenes are listed in the file, and `strips` is motion, 0.2 s a frame (`--fixed-fps 20` before the `--`).

## What still gives it away

- Smoke does not know the ground or the units: where it meets them there is a soft but flat edge.
- The Blight, Archer, Sapper, Howitzer, Dire Wolf and Rhino are torn apart by a shell (`death2`). The others are thrown, and pieces in their colours fly, but the body stays whole.
- All guns of a row that open fire in the same tick look like one volley.
- The rush of air behind a club has fine notches where its pieces meet.

