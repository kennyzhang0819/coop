# Plan

Goal: as close to StarCraft II co-op as agents can get, with our own names and look. Each stage ends in something to play or check. What can go on side by side is marked so.

## Stage 0: Foundation (done)

- [x] Data: 49 units and their other forms, buildings, abilities, upgrades, 3 commanders, top bar powers
- [x] Sim: walking, fighting, sight, economy, production, commands; deterministic
- [x] Three maps with a check that everything can be reached
- [x] Art import, a bare viewer, a test

## Trial: 2D or 3D (decided: 3D, Forward+)

- [x] The three maps in 3D with the sim running on them ([3d.md](3d.md))
- [x] Nine units and three halls as 3D models, by script ([models.md](models.md))
- [x] 200 models at once on a MacBook M3 Pro, 1600x900: 7 fps with Compatibility (140 ms of drawing on the CPU), 138 fps with Forward+ on Metal (1 ms), sim 8 to 11 ms a tick

## Art direction (open)

Smooth units on rough, detailed land clash, so one style has to cover both. Units decide, maps follow.

- [ ] Three trials: detailed units (`claude/art-units`), land smooth and detailed (`claude/art-maps`), pixel art in 3D (`claude/art-pixel3d`)
- [ ] The owner picks a style
- [ ] The rest of the units and all buildings in it
- [ ] All maps redone in it

## Stage 1: Playable sandbox

Milestone: one person builds a base and an army and gives orders, with mouse and keys as in StarCraft II.

<<<<<<< HEAD
- [ ] Selecting: click, box, double click, control groups, Shift to queue
- [ ] HUD: minimap, selection, command card, resources, errors, top bar
- [ ] Placing buildings and aiming abilities
- [x] Drawing: fog, shots, hits, deaths, health bars, moss, fields, areas on the ground ([effects.md](effects.md))
=======
- [x] Selecting: click, box, double click, control groups, Shift to queue ([controls.md](controls.md))
- [x] HUD: minimap, selection, command card, resources, errors, top bar
- [x] Placing buildings and aiming abilities
- [ ] Drawing: fog, shots, hits, deaths, health bars, moss, fields, areas on the ground
>>>>>>> origin/main

## Stage 2: Every unit right

Milestone: a test per ability. Side by side, one agent per faction.

- [x] Humans (16), Beasts (15), Plants (18): abilities, forms, upgrades, and numbers held against the originals ([units.md](units.md), `tests/kits/`)
- [ ] Every other unit, building, enemy and worker as a 3D model (one agent per faction): Humans, Beasts and Plants done
- [x] The three commanders' rules, powers and the hero
- [ ] Speed: 300 units within a tick's budget

## Gate: the owner verifies (now)

Nothing of stage 3 or later is built until the owner has said yes to each of these.

- [ ] Mechanics: controls, economy, every unit and ability, played by hand
- [ ] Art: one style for units and land
- [ ] Foundation: speed in a big battle, full screen, stability

## Stage 3: The first mission, alone

Milestone: Night Freight won and lost, start to finish.

- [ ] The enemy: attack waves on a clock, camps, bases, casters that cast
- [ ] Mission frame: objectives, bonus, timers, win and lose, score
- [ ] Night Freight: stop the trains
- [ ] Menu: commander, mission, difficulty

## Stage 4: An ally

Milestone: a scripted ally who builds, fights and helps with the objective. He also takes over when a person leaves.

## Stage 5: Two people

Milestone: a full mission between two machines.

- [ ] Lockstep: commands sent for a later tick, `print_of` compared
- [ ] Lobby, leaving and coming back

## Stage 6: More of it

- [ ] The Long Night (day and night, blighted houses) and The Old Bell (hold the line)
- [ ] Four difficulties balanced, mutators
- [ ] Sound and music
- [ ] Levels, masteries, prestige; more commanders and missions
