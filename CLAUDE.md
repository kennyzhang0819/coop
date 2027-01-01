# Coop

A co-op RTS modelled on StarCraft II's co-op mode. Stages and what is done: docs/plan.md. Tick off what you finish there.

- **The game is 3D, drawn with Forward+** (Metal or Vulkan). Compatibility draws 200 units at 7 fps on a MacBook M3 Pro, Forward+ at 138, so never go back to it; there is no browser version. The 2D board (`view/board.gd`, `scenes/main.tscn`) is only for debugging the sim.
- Pictures in a cloud session: `apt-get install -y mesa-vulkan-drivers`, then `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/shot3d.gd -- ...` (software Vulkan, about 30 s a picture). Its frame times mean nothing.
- Godot 4.8, GDScript. No `class_name`: `const X := preload("res://...")`. Static typing. Keep `.tscn` files minimal, build nodes in code.
- If Godot is missing: https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_linux.x86_64.zip
- `sim/` is all game state at a fixed 20 ticks a second (`TICK` in `sim/defs.gd`): plain `RefCounted`, no Node, input or clock, only the sim's seeded `rng`. The same commands on the same ticks must give the same game, since two machines will play in lockstep.
- The sim is one object in floors, each extending the one below: `state` (map, units, sight), `move`, `combat`, `casts` (abilities), `economy`, `powers` (top bar), `world` (tick and commands). A function a lower floor needs from a higher one is a stub there.
- `view/` only reads the sim. Everything a player or an AI does goes through `World.command(owner, {...})`, which returns why it cannot be, or "". What happened in a tick is in `world.events`.
- Owners: 0 and 1 are allies (team 0), 2 is the enemy (team 1), 3 is neutral.
- **On claude/demo: read docs/demo.md first.**
- **No missions, enemy waves, ally or online play yet**: the owner first verifies mechanics, art and foundation (docs/plan.md, Gate).
- Units and land share one style: the same size of detail, edges, contrast and saturation, the ground a step calmer than the units. The unit style leads and is not decided yet (docs/plan.md, Art direction); the maps are redone to fit it.
- Numbers live in `data/*.json`, in StarCraft II's terms (cells, seconds at Faster). `src` names the StarCraft II original: docs only, never show it to a player. Never use Blizzard's names, art, text or maps in the game.
- A unit's other form is a kind of its own (`howitzer_set`, with `like`).
- `data/maps/` and `art/maps/` are written by `tools/maps.py`: change it and run it, never the files. Art is copied from the screep repo by `tools/import_art.py`. `art/` has a `.gdignore` and is read as bytes (`view/art.gd`).
- The 3D board (`scenes/main3d.tscn`, `view/*3d.gd`, `view/ground.gd`): docs/3d.md. After a change there run `tests/view3d_check.gd` and take a picture with `tools/shot3d.gd`. `art3d/ground/` is written by `tools/ground3d.py`.
- The detailed land (`scenes/art_map.tscn`, `view/hd/`, `tools/hd_map/`) is an experiment on a map of its own: docs/art-maps.md, `tests/art_map_check.gd`. `art3d/hd/` and `data/art_maps/yard.json` are written by `tools/hd_map/build.py`.
- The mesa has a dresser of its own (`view/hd_mesa/`, `tools/hd_mesa/`, plan `data/land/mesa.json`): docs/art-maps.md, The mesa; `tests/mesa_check.gd` after a change there. `art3d/hd/mesa/` is written by `tools/hd_mesa/build.py`.
- Effects (`view/fx*.gd`, `zones3d`, `states3d`, `bars3d`, `moss3d`): docs/effects.md. After a change there, or a new event, zone, buff or weapon `fx`: `tests/effects_check.gd`, and pictures with `tools/fx_shot.gd`. Clips in `view/units3d.gd`: `tests/clips_check.gd`.
- After every change: `godot --headless --path . -s tests/foundation_check.gd` (exit code 1 on failure; a script that does not parse makes Godot hang, so use `timeout`). A new feature brings its own check in `tests/`. After a change to the view, take a picture and read it.
- Commands, orders, events, zones and buffs: docs/sim.md; a new name goes there first. Units beside their originals: docs/units.md.
- After a change to `sim/` or `data/`: `tests/abilities.sh` (seven seconds; one part: `-s tests/abilities_check.gd -- part=beasts only=fungus`). Tests of abilities are the `t_` functions in `tests/kits/`, on the empty field of `bench.gd`.
- Units think every fourth tick, not each: in what a unit does by itself use `_each(u, n)`, never `tick % n`, and after changing `u.d` call `_facts(u)`. docs/speed.md. After a change to `state`, `move`, `combat` or the tick: `tests/speed_check.gd` and `tools/sim_bench.sh`.
- Three ideas for a painted HUD (`hud=a`, `b`, `c`; `view/hud_ideas/`, art by `tools/hud/` into `art/hud/`): docs/hud-ideas.md; `tests/hud_ideas_check.gd` and `tests/controls_check.gd -- hud=a` after a change there.
- `view/clock.gd` runs the ticks, one of them beside the drawing; never call `world.step()` from the view.
- Shots, hits and deaths in the HD look (`view/fx_hd.gd`, `view/shots_hd.gd`, `view/shaders3d/fxhd_*`): docs/effects-hd.md. `art3d/fx/` is written by `tools/fx_hd/`. After a change there: `tests/shots_check.gd`, and strips with `tools/shots_shot.gd`.
- The pixel style (`style=pixel`, `view/pixel3d/`): docs/art-pixel3d.md. After a change there, or to what `units3d`, `fx3d`, `marks3d` or `camera3d` offer others: `tests/pixel3d_check.gd` and `tests/controls_check.gd -- style=pixel`.
- More views of the pixel units (`art/views/`, written by `tools/pixel/views/build.py`): docs/art-views.md. After a change there: `tests/views_check.gd`.
- The painted moor by day (`map=moor hd=1 paint=1`, `view/hd_painted/`, `tools/hd_map/painted/`, plan `data/land/painted/moor.json`): docs/painted.md; `tests/painted_check.gd -- paint=1` after a change there. `art3d/hd/painted/` is written by its tools.
- Comments: only where a dev would otherwise break something, one short plain line.

## Working side by side

Several agents work on this repo at once, each in its own cloud session. One coordinating session hands out the work and merges.

- Work on a branch `claude/<topic>` from the newest `main` and push that; never push to `main`. No pull request unless asked.
- Keep to your topic. Put new things in files of their own (`sim/missions/<name>.gd`, `view/<part>.gd`, `tests/<topic>_check.gd`), so that merges stay easy.
- Before the last push: merge `origin/main` into your branch, run every check in `tests/`.
- Report the branch, what works, what was checked and how, and what is not done.
