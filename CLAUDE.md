# Coop

A co-op RTS modelled on StarCraft II's co-op mode. README.md says what there is and where; docs/plan.md the stages, docs/gameplay.md the rules of play. Tick off there what you finish.

## Never

- **For one player** (the owner, 1 January 2027): no ally, no online play until the owner says so. Missions after Night Freight may be made since that night (docs/plan.md).
- Never use Blizzard's or Riot's names, art, text or maps in the game. `src` in `data/units.json` names the StarCraft II original: docs only, never show it to a player.
- Never go back from Forward+ (Metal or Vulkan): Compatibility draws 200 units at 7 fps on a MacBook M3 Pro. There is no browser version.
- Never edit what a script writes: `data/maps/` (`tools/maps_large.py`, the layouts on trial `tools/maps_push.py`, the Last Stand's `tools/maps_stand.py`, the three first maps `tools/maps.py`), `data/land/painted/` (its `plan` scripts), `art/hud/` (`tools/hud/`, docs/hud.md), `art3d/` (docs/models.md, docs/land.md, docs/effects.md say which script).

## The look

- One look, painted: docs/painted.md. It lists what is painted and what stands in. No flags and no second style: a new style would be a decision of the owner.
- One body a kind: when a unit is painted, its files in `art3d/units_hd/` go; when one is baked, its simple model in `art3d/units/` and its function in `tools/models/` go. The HD scripts stay, they are the source of the painted shapes. `tests/hd_check.gd` sees to it.
- "hd" in a name (`view/hd/`, `fx_hd.gd`, `tools/models_hd/`) means the baked kit that painted things stand on, not a style.

## Code

- Godot 4.8, GDScript. No `class_name`: `const X := preload("res://...")`. Static typing. Keep `.tscn` files minimal, build nodes in code. If Godot is missing: https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_linux.x86_64.zip
- `sim/` is all game state at a fixed 20 ticks a second (`TICK` in `sim/defs.gd`): plain `RefCounted`, no Node, input or clock, only the sim's seeded `rng`. The same commands on the same ticks must give the same game, since two machines will play in lockstep.
- The sim is one object in floors, each extending the one below: `state` (map, units, sight), `ways` (finding ways), `move`, `combat`, `casts` (abilities), `economy` (drills, building, production), `powers` (top bar), `camps` (neutral guards), `world` (tick and commands). A function a lower floor needs from a higher one is a stub there.
- `view/` only reads the sim. Everything a player or an AI does goes through `World.command(owner, {...})`, which returns why it cannot be, or "". What happened in a tick is in `world.events`. `view/clock.gd` runs the ticks, one of them beside the drawing; never call `world.step()` from the view.
- Owners: 0 and 1 are allies (team 0), 2 is the enemy (team 1), 3 is neutral.
- Units think every fourth tick, not each: in what a unit does by itself use `_each(u, n)`, never `tick % n`, and after changing `u.d` call `_facts(u)` (docs/speed.md).
- Numbers live in `data/*.json`, in StarCraft II's terms (cells, seconds at Faster). A unit's other form is a kind of its own (`howitzer_set`, with `like`). Commands, orders, events, zones and buffs: docs/sim.md; a new name goes there first. Numbers beside their originals: docs/values.md, after a change to the data run `tools/values.py`; how units behave differently: docs/units.md.
- `art/` and `art3d/` have a `.gdignore` and are read as bytes.
- Whom a unit shoots at, and shooting at one's own side: docs/sim.md, `tests/kits/targets.gd`, `tests/targeting_check.gd`. What a unit does by itself asks `may_attack`, what it is told `may_hit`.
- Sound is made by `tools/sound/`, played by `view/sound/`, docs/sound.md; never edit `art/sound/`. A new event, weapon look or skill wants a line in `view/sound/cues.gd`; `tests/sound_check.gd`.
- The HUD is `view/hud/`, docs/hud.md. Every ability, upgrade and power needs a painted icon (a function in `tools/hud/icons_more.py`), every kind a portrait (`tools/hud/faces.gd`, again when its model changes).
- How units walk, and bodies of three widths: docs/sim.md, How units move; `sim/ways.gd`, `sim/move.gd`. After a change there: `tests/paths_check.gd`, and `tools/paths_bench.sh` for the numbers.
- Comments: only where a dev would otherwise break something, one short plain line.

## Checks

- After every change: `bash tests/all.sh`, about a minute; a few by name while you work: `sh tests/all.sh demo land`. It fails on script errors too. One alone: `godot --headless --path . -s tests/hd_check.gd`, with `timeout`, since a script that does not parse makes Godot hang.
- A new feature brings its own check in `tests/`; the runner finds `*_check.gd` by itself. Tests of abilities are the `t_` functions in `tests/kits/`, on the empty field of `bench.gd`. After a change to `state`, `move`, `combat` or the tick also `tools/sim_bench.sh`.
- After a change to the view, take a picture and read it. In a cloud session: `apt-get install -y mesa-vulkan-drivers`, then `taskset -c 0 xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 -s tools/demo_shot.gd -- pack=0 map=moor battle,6:out.png`. On one core, since the software renderer crashes on several. Always `pack=0` there; its frame times mean nothing.

| To see | Tool |
| --- | --- |
| a scene of the showcase, any cell of a map | `tools/demo_shot.gd`, `tools/shot3d.gd` |
| the HUD, ten seconds of playing | `tools/hud_shot.gd`, `tools/hud_clip.gd` |
| one unit, pieces of the land, effects | `tools/unit_shot.gd`, `tools/piece_shot.gd`, `tools/fx_shot.gd`; every spell: `tools/spell_shot.gd` |
| houses whole, at work, hurt and nearly lost | `tools/house_shot.gd` |
| a train rolling, hurt, dying | `tools/train_shot.gd` |
| what a commander has of his own, each power, staged | `tools/stage_shot.gd` |
| what the Long Hunger does | `tools/hunger_shot.gd` |
| the skills of the three heroes, a swarm that dies of them, elites, bosses' falls | `tools/hero_shot.gd` |
| something in motion | `tools/clip3d.gd`; one unit casting, walking, dying: `tools/act_shot.gd` |
| what it costs | effects: `tools/fx_bench.gd`; `demo.tscn -- measure=1`, `-- stress=200`, `tools/cost3d.gd` (draws and triangles), `tools/split3d.gd` (which part takes the time); the sim: `tools/sim_bench.sh`, `tools/crowd_bench.gd`; a swarm before a fortress: `tools/stand_bench.gd`, its bodies `tools/swarm_view.gd` |

## Working side by side

Several agents work on this repo at once, each in its own cloud session. One coordinating session hands out the work and merges.

- Work on a branch `claude/<topic>` from the newest `main` and push that; never push to `main`. No pull request unless asked.
- Keep to your topic. Put new things in files of their own, so that merges stay easy.
- The repo is downloaded by everybody: pictures in `docs/images/` only if a doc shows them, as `.jpg` under 300 KB, and none of the rounds on the way.
- Before the last push: merge `origin/main` into your branch, run `bash tests/all.sh`.
- Report the branch, what works, what was checked and how, and what is not done.
