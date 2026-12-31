# Effects

Everything a fight shows, in 3D. Pictures: [images/fx](images/fx), above all `battle_1.jpg`, `zones.jpg`, `states.jpg`.

| File | What |
| --- | --- |
| `view/fx3d.gd` | reads events, follows shots; bursts, deaths, powers, lights, shake. `_on_<event>` draws an event |
| `view/fx_looks.gd` | the tables: what each weapon, ability, state and area looks like. Look here first |
| `view/fx_pool.gd` | many of one small thing in one draw call |
| `view/zones3d.gd` | `world.zones`, and the fields of plants |
| `view/states3d.gd` | buffs, long casts, loads, eggs, ghosts, buildings that rise |
| `view/bars3d.gd`, `view/moss3d.gd` | bars; moss |
| `view/shaders3d/fx_*.gdshader` | how they move and look |

The board calls `fx.take(world)` once after each step (`clock.heard`, [speed.md](speed.md)) and `fx.show_all(...)` once a frame, after `units.show_all`.

## Switches

The board sets the first two from Alt and the selection. `marks3d.gd` draws fields by itself while placing, so `fields_shown` is not used yet.

| | |
| --- | --- |
| `board.fx.bars.all` | bars over everybody (Alt) |
| `board.fx.bars.selected` | id -> true: whoever is selected has a bar, energy and training included |
| `board.fx.bars.hurt` | the wounded show theirs (on) |
| `board.fx.zones.fields_shown` | the outline of plants' fields, while placing |
| `board.fx.shake` | the ground shakes (on). It moves only the lens (`h_offset`, `v_offset`) |

## How it stays cheap

- A `ring` pool is written once per thing, with the time it is born; the shader moves it from there and it is overwritten in turn. No node per bullet, nothing to put away, and a delay is a birth in the future.
- A `held` pool is filled anew each frame, for what follows somebody: shots, beams, signs over heads, areas.
- The transform of an instance is not one, but numbers for the shader: each shader's header says which.
- Caps: 2560 small things and 512 held, 512 streaks and 512 held, 320 marks and 256 held, 512 lumps, 256 skins, 64 areas, 768 bars, 8 lights without shadow. Above ten shots in a tick each effect gets thinner (`rich`).
- Who has a state or a bar to show is sorted out once a tick, not once a frame.

120 units at once: 823 draw calls, 816 without effects. 200 fighting for a minute, headless on a cloud machine: 0.5 ms for a tick's events, 1.4 to 1.6 ms for the first frame after a tick, 0.3 to 0.4 ms for each other. Graphics time has not been measured on a real machine.

## Rules

- Colours in the tables and shaders are written as seen (sRGB); the last line of a shader turns them to linear. Without that everything is pale.
- Humans fire and brass, Beasts bile and bone, Plants petals and light, the Blight purple. A shot of the Blight is purple whatever its `fx` says.
- An area has an edge in its owner's colour with a dark line inside it, and what it does in the middle.
- Shots are 1.3 times their size (`BIG`), or they are lost at the game's distance.
- Rings are thin and gone in a quarter of a second: thick ones hid the fight.
- Flat things follow the land through a picture of its heights (`fx_land.gdshaderinc`).
- Chance is the view's own (`_rng`), never the sim's.

## Something new

A new event, area or buff of the sim makes `tests/effects_check.gd` fail until it is in the tables, or in a `_NONE` list with the reason. A new `fx` of a weapon is a line in `SHOTS`.

`godot --headless --path . -s tests/effects_check.gd` (`-- part=tables`, `kinds`, `battle`, side by side in a minute). Pictures: `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/fx_shot.gd -- out=<folder> zones states battle`; the scenes are listed in the file.
