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

## Art direction (decided: painted)

Four styles were tried on the same maps and battles (plain, smooth, pixel, HD), then a painted one. The owner chose painted on 1 January 2027; the rest is on the branch `claude/archive-all-styles`.

- [x] The owner picks a style: painted ([painted.md](painted.md))
- [x] Five units (Archer, Howitzer, Thornblade, Shambler, Brute) and the ford road on the moor in it
- [ ] The 17 kinds that stand in as HD painted, the demo's armies first
- [x] The rest of the moor
- [ ] Mesa and foundry
- [x] Effects of every ability and power, shots, hits and deaths ([spells.md](spells.md))
- [ ] The 93 simple kinds baked and painted; ore, vents and the HUD's portraits to match
- [ ] trains, nights and bell redone in it, or dropped

## Stage 1: Playable sandbox

Milestone: one person builds a base and an army and gives orders, with mouse and keys as in StarCraft II.

- [x] Selecting: click, box, double click, control groups, Shift to queue ([controls.md](controls.md))
- [x] HUD: minimap, selection, command card, resources, errors, top bar
- [x] Placing buildings and aiming abilities
- [x] Drawing: fog, shots, hits, deaths, health bars, fields, areas on the ground ([effects.md](effects.md))

## Stage 2: Every unit right

Milestone: a test per ability. Side by side, one agent per faction.

- [x] Humans (16), Beasts (15), Plants (18): abilities, forms, upgrades, and numbers held against the originals ([units.md](units.md), `tests/kits/`)
- [x] Every other unit, building, enemy and worker as a 3D model, simple ones to begin with
- [x] The three commanders' rules, powers and the hero
- [ ] Speed: 300 units and two bases at 4 ms a tick ([speed.md](speed.md)): 4.7 from 35, and beside the drawing; to be measured on the MacBook

## Gate: the owner verifies (opened for the first mission)

The owner on 1 January 2027: "yes, start the first mission." **That opened stage 3 and Night Freight; since the night of that day further missions may start as well. Still no ally AI and no online play** until they say so. What they have still to play and judge:

- [ ] The new economy, camps and quick start, a first version to play: [gameplay.md](gameplay.md)
- [ ] Mechanics: controls, economy, every unit and ability, played by hand
- [ ] Art: every unit and building that can be made is painted, and three maps (1 January 2027); the owner has yet to play them and say yes
- [ ] Foundation: speed in a big battle (about 90 fps in the painted demo on the owner's M3 Pro, by eye), full screen, stability

## Stage 3: The first mission, alone (now)

Milestone: Night Freight won and lost, start to finish.

- [x] The enemy: attack waves on a clock, camps, bases, casters that cast ([missions.md](missions.md))
- [x] Mission frame: objectives, bonus, timers, win and lose, score
- [x] Night Freight: stop the trains; to be played and balanced by hand
- [x] Menu: commander, mission, difficulty
- [x] Larger maps, 240x240: plans, and to be walked in the simple art ([layouts.md](layouts.md))
- [x] Night Freight on the large foundry, balanced by script for the new start
- [x] The larger maps painted

### The night of 1 January 2027, the owner's list

"1. commander design. and also the page's design. after i click start it should be a screen for me to pick mission, commander with portraits, abilities previews and per commander upgrade nodes. Reference the sc2 prepare screen 2. extra missions can start. 3. tweak the beast a bit. no more creep.larva system is ok. 4. minimap fog of war / darkness, and minimap icons for enemy attack waves moving, and minimap boss icon 5. for hud, do glass for now."

- [x] The three commanders anew, with nodes to lay and experience ([commanders.md](commanders.md)); the page for them is the HUD's
- [x] Their portraits; pictures of the missions and the sandbox
- [x] The prepare screen
- [x] The Long Night on the large moor, The Old Bell on the large mesa ([missions.md](missions.md)); to be played by hand
- [x] Beasts without creep
- [x] Minimap: fog, waves on their way, bosses and goals
- [x] Glass as the HUD's ground
- [x] The five bosses with bodies, blows and deaths of their own, and their bar of health
- [x] The small maps out, the large ones take their names
- [ ] To be measured on the owner's Mac: the large maps and the living commander

### New leaders and a tree (the owner, 2 January 2027)

- [x] A paper of eight beings who could lead, second version: [roster.md](roster.md)
- [ ] The owner picks three
- [x] One tree a commander, from a centre outwards: powers, alterations, units and mastery points ([commanders.md](commanders.md)); the page for it is drawn plainly and waits for the HUD
- [ ] No races any more: each commander his own units, houses and upgrades

### The night to 3 January 2027

- [ ] **Last Stand**, one hero and a fortress that falls: [stand.md](stand.md). It goes before everything else; the owner may make it the whole game

### Open, for the owner (2 January 2027)

Nothing here is decided, and nothing of it is built until it is.

- [ ] Which commanders come first in place of the three we have: [roster.md](roster.md), [sketches.md](sketches.md). Proposed: the Regard, Underneath, the Long Hunger
- [ ] How strong the colours are: `colour=now|1|2` ([colour.md](colour.md)). Proposed: 2; then the portraits are taken anew
- [ ] Units in a commander's two colours by shader ([schemes.md](schemes.md)): tried on two units, not used by the game yet
- [ ] The three new layouts to push into, to be tried with `push=1` ([layouts.md](layouts.md)): yes or no before anything is painted
- [ ] Ore patches of 900 or 1800
- [ ] Whether Normal is too easy without workers: `waves=1.33`
- [ ] To be measured on the owner's Mac: the large maps, the colours, the living commander

### Before any further mission (the owner, 1 January 2027)

"the maps still feel too small ... make the map scale/art changes before coding more missions."

- [x] Moor, foundry and mesa square, at 240x240 cells, with new places, not stretched; plan first, walkable in simple art
- [x] Ground of real stones and grass, sharp at the nearest zoom; props in groups
- [x] Night Freight fitted to the larger foundry
- [x] Single player for now: the second commander is a switch, off by default; no map keeps a place for him
- [x] Two proper expansions a map
- [x] The early game as StarCraft II's: one hall and little ore, built up by hand
- [x] No workers any more: drills on ore, pumps by themselves, the build menu on B (the owner, 2 January 2027, after a night with workers who build)
- [x] The drills' own bodies, one a faction: Ore Drill, Gnawer, Ore Root
- [ ] The button of the build menu over the minimap
- [x] One base kit for all factions; larvae, warping in and pods are pieces of commanders (the owner, 2 January 2027)
- [x] The player's colour: gold, others in Settings

## Stage 4: An ally

Not now: the owner wants one player alone for the time being (1 January 2027). The rules for two stay in the sim and are tested; `ally=gardener` puts up his base (`tests/alone_check.gd`).

Milestone: a scripted ally who builds, fights and helps with the objective. He also takes over when a person leaves.

## Stage 5: Two people

Milestone: a full mission between two machines.

- [ ] Lockstep: commands sent for a later tick, `print_of` compared
- [ ] Lobby, leaving and coming back

## Stage 6: More of it

- [x] The Long Night (day and night, blighted houses) and The Old Bell (hold the line), first versions
- [ ] Four difficulties balanced, mutators
- [ ] Sound and music
- [ ] Levels, masteries, prestige; more commanders and missions
