# Brief for the unit artists

Four artists, one faction each: Humans, Beasts, Plants, the Blight. Each works on a branch of its own, claude/units-<faction>, from main; commit and push after EVERY finished unit; never push to main, never force-push, open no pull request. Nobody answers questions: decide yourself and note it.

The owner, word for word: "direct agents to push slowly towards the full list of units done and playable with spells animated, good animations. and unit art." And: "yes absolutely we should do the unit arts slowly prioritize quality over speed."

So: ONE unit at a time, finished before the next begins. Five superb units are worth more than fifteen fair ones. There is no deadline.

READ FIRST: CLAUDE.md, docs/painted.md (the style, its table of who is painted, and the guide "How to paint a unit, step by step"), docs/models.md, docs/units.md (what each unit does), docs/effects.md; the scripts in tools/models_painted/ (archer, howitzer, thornblade, brute, basic, wolf, quillback) and of your faction in tools/models_hd*/; the pictures in docs/images/painted/. Look at the painted Archer and Brute in the game before you begin: that is the bar, and the bar is to be passed.

ORDER
- Humans: Sapper, Skyhawk (both forms), Mechanic; then Marksman, Raider, Flamer and Buggy (one change into the other), Ambulance, Rover, Gunship (`chopper`), Thunderer, Snap Mine, Bomber, Hacker with Auto-gun, Cruiser.
- Beasts: bake Wolf and Quillback (scripts and drafts are there); Rhino, Brood Moth, Ore Beetle; then Snapper, Puffer, Bile Toad, `gazer`, `nurse`, `croc`, `mosquito`, `bat`, Blowfly, `blightwing`, `pack_alpha`, and the small ones (locust, mothling, sporeling, maggot, changeling).
- Plants: Ironbark, Dew Lens, Sun Reed, Root Mole; then `glaive_fern`, `nightthorn`, `storm_lotus`, `glass_bud`, `burstpod`, `kite_bloom`, `elder_bloom`, `bramble`, `sporecaller`, `snapvine`, `pollen_mother`, `first_light`, `canopy_ark` and what is left.
- The Blight: Dread Hulk, Runner, the Shambler's two other looks; then `ghoul`, `bloater`, `slinger`, `warlord`, the train (`tank_train`, `train_car`). The Blight is few: make them the best, as one sees them in every fight, and give the commonest two or three looks.
Units first. Buildings of your faction only when all its units are done. A kind that has only a simple model (art3d/units) needs a body of its own in the kit first: design it for the painted look from the start, from its role, its name and the faction's ideas; do not blow up the simple model. All designs are our own: nothing of Blizzard's, Riot's or anybody's is copied, traced or made to resemble one.

WHAT A FINISHED UNIT IS
1. Body: known by its outline at the game's distance among its faction, next to those it is most easily mixed up with; a head or face of its own; colours of its own, and the owner's on a quarter at most of what the camera sees (docs/painted.md; `tools/team_share.gd`); size right beside its peers (the scale table in docs/models.md, tests/scale_check.gd).
2. Animation, as important as the body: an idle with breath and a small habit of its own; walk or flight with weight, feet that do not slide at its speed; a turn of head or turret toward the target where it has one; an attack with wind-up, a hit at the very moment the sim does the damage, and follow-through; A CLIP FOR EVERY ABILITY in docs/units.md and for every change of form (dig in, burrow, set up, lift, load, channel, merge), which tells a player what is happening without an icon; being built or hatched; three deaths (plain, blown apart, burnt). Arcs, overlap, settling; no stiff turning of whole limbs, no snapping between clips.
3. In the game: clips wired in view/units3d.gd and what it reads, so that they play when the sim does the thing; shots and effects leave from the right place (bones `tip`, `tip2`, others as docs say). Cast each ability in the running game and look at frames of it.
4. Checked: hd, clips, scale, shots, effects, foundation, view3d pass (bash tests/all.sh <names>). No more triangles than the contract allows, one full bake into the repo per unit (drafts stay outside), about 2 MB of history.
5. The table in docs/painted.md says so, its files in art3d/units_hd/ or the simple model go, its portrait is made anew if tools for that are on main.

NO CLUSTERS OF SMALL HOLES, on anything: many people cannot bear the sight (a lotus pod, a honeycomb, pores). Few, large and raised instead: beads in shallow pale cups, as on the Recall Lotus.

HOW TO JUDGE: after each draft look at it yourself near by, at the game's camera on the painted moor in sun and shade, turned by 180 degrees, and in grey, beside painted units of other factions; write down the three worst things, mend them, again; at least three rounds for the body and two for the animation (strips of frames, and a short clip at real speed). Say honestly what is still weak. If you are not proud of it, it is not finished.

SHARED THINGS: brush.py, paint.py, bake.py and the painted shaders in view/shaders3d belong to all four artists: add to them, do not change what is there. Three other artists work on claude/units-humans, -beasts, -plants, -blight at the same time; put what only your faction needs into files of its own, keep edits to shared tables to your own lines, merge main when it has moved. Rules (sim/, data/units.json) are not yours.

PRACTICAL: Godot 4.8 stable for linux x86_64 from github.com/godotengine/godot releases if missing; pictures in Forward+ need apt-get install -y mesa-vulkan-drivers and xvfb-run -a -s "-screen 0 1600x900x24"; Blender as Python module bpy as docs/models.md says. Software drawing is slow: draw only frames you save. End commit messages with the line: Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>

REPORT to the session that started you (send_message, session_id "@parent") after the first finished unit and then after every two: branch, commit, one picture per unit (docs/images/units/<name>.jpg: near by, at the game's distance, and a strip of its best clip; under 300 KB) and a short clip where motion is the point; what is still weak. I look at each and answer; go on meanwhile, do not wait.
