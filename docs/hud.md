# The HUD: One Stroke

Three places along the lower edge, as the owner wants it ("the sc2 way ... laid out in a grid format on the right side", 1 January 2027): a square map at the left, a grid of commands at the right, and between them one stroke of ink that tells of who is selected and is never pressed. With nobody selected only the map is there. All of ink and brush, no console: where nothing is said, one sees the land.

[Nobody selected](images/hud/stroke-idle-1600x900.jpg), [one](images/hud/stroke-one-1600x900.jpg), [eleven](images/hud/stroke-small-1600x900.jpg), [a house with its queue](images/hud/stroke-house-1600x900.jpg); at 1280x720 [an army](images/hud/stroke-army-1280x720.jpg) and [what one can build](images/hud/stroke-build-1280x720.jpg); as on a 16:10 MacBook [an army](images/hud/stroke-army-1728x1117.jpg).

![An army](images/hud/stroke-army-1600x900.jpg)

## What shows when

| | |
| --- | --- |
| always | map, clock, ore, oil, the army and its cap, the powers, the menu (upper right, outermost) |
| in a mission | its goals and clocks at the upper left: floating letters with a dark rim, nothing behind them. The main ones first, the bonus smaller below, each with its progress or its time; done ones ticked and dim. `view/hud/goals.gd` |
| over the land | over a house what it makes; over a camp its name, what it pays or when it is back (`view/signs.gd`) |
| over the map, only while there are any | the army, ready bowers, the hero; news above them |
| over the stroke, in the middle | the control groups: number, picture, how many |
| one unit or house | portrait, life, kills, weapon, armour, speed; the queue, passengers |
| several | [no portrait and no name, only everybody](images/hud/stroke-several.jpg): his picture and his life, units and houses alike, by kinds, all of one size. Two rows are a page; for more there are numbered tabs at the side, a red bar under one on whose page somebody has less than half his life. Tab, to the next kind, turns to its page. No numbers of how many |

## The grid

Four by three, `draw_card` in `stroke.gd`; what lies in it is `squares()` of `view/card3d.gd`, whose numbers are the cells. Little of it (the owner: "do less"): a cell with nothing in it is not there, and the land behind it is the land's.

- **What only one kind learns is on that kind's own card**, in the bottom row (`for` in data/upgrades.json); the house of research does the work wherever it stands, and teaches itself only what all have. Texts speak of the kind in the plural, so that nobody takes it for this one alone.
- **A command has one cell.** Units: Attack, Stop, Hold in the first row, abilities from the second on. Houses: units from the upper left, then what they teach; levels of one upgrade share a cell, what is known leaves its cell empty, and a twelfth stands in the last cell until Cancel needs it, then where something is known or on its way. Nothing is ever left out ([halls and research buildings](images/hud/cards.jpg)). Last cell: back, cancel, the last one out of the queue.
- **The build menu** is one page for all houses, opened with B whoever is selected (`houses()` and `page == "build"` in `view/card3d.gd`), what cannot be had yet dim with its reason. A hall's card has only what it makes and can do (scan; the nurse, larvae and the next hive; the Canopy Ark). Over a hall: its drills of its patches, its pumps of its vents.
- **Without a cell**: Move and Patrol (right click; keys M and P), Load (right click), the Ambulance's healing (it always heals), Hold where nobody selected has a weapon (Attack is there then too, but only a walk, and green), Stop for houses that shoot.
- In a cell: picture, key, price (ore pale blue, oil green), what is left of a wait, a golden ring for what is done by itself (right click). What cannot be had is dull, what cannot be paid dim with a red letter.
- The tooltip stands over the grid, never on it.

## The stroke tells

Only the tabs of its pages can be pressed, and a press anywhere on it does not reach the land. A gold line lies over the kind the grid speaks for: Tab goes to the next. To pick one kind: double or Ctrl click on the land. Single passengers cannot be let out any more, only all of them.

## The build menu

Workers are gone; what one builds is a round button over the grid at the right, key B, always there and always in the same place ([open](images/hud/stroke-build-1280x720.jpg)). It puts all houses of the faction into the grid in the place of the commands, the drill and the pump first (`houses()` in `view/card3d.gd`, `view/hud/build.gd`); who is selected stays selected. They stay with a house in hand, after placing it and while one presses the minimap; B, the button, Escape (first what is in hand) and a press elsewhere bring the commands back. Drills that wait for ore are a number on the drill's square, and the right button on it calls them off. Army, hero and bowers stand to the left of the button. **Nothing opens over the minimap** (the owner, 2 January 2027). `tests/controls_check.gd`.

## The hunt

A mission with `mode` has no houses and no grid. [Its bar](images/hud/hunt.jpg) is `view/hunt/bar.gd`, its keys and marks on the ground `view/hunt/hunt.gd`. In the middle the monster: its life as a thick ring, also round it on the ground, how near the next size is as a thin one. At its sides the four skills Q W E R, large, beside them the five calls 1 to 5 with price and charges, on the other side the way home and the boons. What is ready is lit and flashes as it becomes so; what is not is dark, with its time as a sweep and a number. A golden sign with a number says that cards wait; C or a press lays them out high up, so that one sees the monster, for the fight goes on. One aim at the upper left, the next. A key takes a skill or a call in hand, a left click casts it, the right button, Escape or the key again puts it away; its aim is ember lines, never a field. W A S D never move the view there (`Keys.hunts`). A mission with `who` is for that commander alone: choosing it brings him, choosing another leaves it. `tests/hunt_check.gd`, `tools/hunt_shot.gd`.

## Last Stand

The mode one plays (docs/stand.md, rules in docs/heroes.md). Code: `view/stand/`; `tests/stand_hud_check.gd`, pictures with `tools/stand_shot.gd` and `tools/stand_pages.gd`. [In a fight](images/hud/stand.jpg), [the page before](images/hud/stand-before.jpg), [the page after](images/hud/stand-after.jpg).

- **Below in the middle** (`bar.gd`): the hero with his health as a ring, his four skills at his sides, and on his picture what he does by himself with how much of it there is (size, eyes, Puffs). His health is round him on the ground too, and under 35% the edge of the screen is red.
- **Lower right, always there** (`tree.gd`): his tree, a column for each skill and one for himself. The next step of each stands large, always in the same place, with its price; what is bought lies small and gold below it, what is to come small above. The last is two on one plate: one or the other. What can be bought is lit, and swells once when it comes within reach. A click buys it, or Ctrl with the letter of the column (F for himself), at a fork with Shift the right one. A double press buys one.
- **Above** (`top.gd`): twenty minutes with a mark for each boss, what comes next, and three gates and the keep as bars that crack. When an outer gate is broken its bar is the inner one's, in a double edge. An arrow at the edge of the screen leads to what cracks or breaks where one does not look; a press goes there.
- **The view goes with the hero** (F or Space lets it go and takes it back; a setting). Meanwhile the edge of the screen does not move it.
- **The page before** (`page.gd`): Play leads here. Three heroes and Random, how hard, Start; a skill tells what it does when one points at it. Left and right choose, 1 to 4 how hard, R Random, Enter begins. The missions are behind the small button at the upper right.
- **The page after**: how long it held, what stands, what was killed, the steps one bought. Again begins at once; who had taken Random gets another roll.

**Announcements** are small there, close under the gates, and gone after two seconds. **The garrison wears the player's colour** (`together` in `view/dyes.gd`), since red is the enemy. The land is known from the start; only what is seen now is bright.

The icons of skills, steps, gates and keep are `tools/hud/icons_heroes.py`, each hero in his own colours. A step shows what it does (more damage, sooner, farther, larger, longer ...), one picture for one thing: `STEPS` there says which node has which.

## The screen before a game

Since Last Stand this is the page of the missions. `view/hud/prepare.gd`: [the page](images/hud/prepare.jpg), [its choices and tooltips](images/hud/prepare-open.jpg). The owner's arrangement (2 January 2027): hardly any text. **At rest no sentence stands on it**; what something does is told when one points at it, or goes to it with the keys. It fills the window and has a measure of its own, whatever size the HUD is set to. The tree on it: `view/hud/tree.gd`, plain for now.

- **The right half is the commander**: his figure alive (`art3d/people/`, `view/people3d.gd`: breathing, answering when picked) from the hips up (`CUT`; who is no person brings his own cut, tile and light, [painted.md](painted.md)), until it is read or without it or with motion off his portrait (`art/hud/people/<id>.webp`) in the same place. Behind him the mission's picture, dark and out of focus. No box and no text on him but a tooltip.
- **At the left**, from above: all of them as tiles with their level; the name, beside it what his kit changes (`kit` in `data/commanders.json`, words and icons in `data/kits.json`), and under it a line for the way to the next level; then his tree, small.
- **The tree** (`view/hud/tree.gd`): [whole](images/hud/tree.jpg). It spans out from the commander: his powers, changes, late units and mastery are all nodes of `data/nodes.json`, where they have their places, kept by `view/profile.gd`. In the panel it is only looked at; a press opens it over the whole page. Gold is taken, bright can be taken, dim not yet. A click lays one point, Shift ten, the right button takes back; drag moves, the wheel or two fingers zoom. Mastery is a ring that fills, with its number. The tooltip of a power has its clip (`art/hud/clips/`, 3.5 s in real time, filmed by `python3 tools/hud/clips.py <power>`, staged in `SCENES` of `tools/stage_shot.gd`; `<commander>_own`, at the centre, is what only he has; film again when a power changes).
- **Below**: Start; the mission, which opens all of them as large pictures, with a tick and the hardest level each was won at, the goals on the one pointed at; how hard, which opens the four levels, the experience in the tooltip. In the sandbox the third button is its land. What was chosen is kept.
- A mission is a file in `data/missions/` with a `name` and a `map`, by `order`; its picture is `art/hud/missions/<id>.webp`, its goals `goals_text` (or `aims`); one with `"open": false` is grey.
- **Keys**: left and right who leads, up and down the missions, Tab their pictures, 1 to 4 how hard, W A S D to his kit, his tree and what a choice has, Space takes, Enter starts, Escape closes what is open, then goes back. In the open tree W A S D or the arrows go from node to node, Space takes, Backspace gives back.

While it is open the land behind is not drawn. The title shows the picture of the mission chosen last; loading shows it with its aims (`view/loading3d.gd`); the last page offers the nodes when a level was gained. [The whole way](images/hud/way.jpg): `tools/way_shot.gd`.

`tests/prepare_check.gd` opens every page and choice at five sizes, and sees that no sentence stands there at rest; `tools/prepare_shot.gd` takes pictures.

## What it lies on

Glass, for now (the owner, 1 January 2027), in place of the brush stroke. The setting HUD ground, or `-- skin=a`, `b`, `c` or nothing after the `=` for one start, changes what lies behind things and nothing else: [the same moment in all four](images/hud/grounds.jpg), [and the same things](images/hud/grounds-things.jpg).

- **a, oak and brass**: dark wood with a thin worn edge, icons in round wells.
- **b, glass**: dark, clear and soft, a hair line of warm light along the top. The quietest.
- **c, leather**: stitched round the edge, icons on round patches, the portrait on a square one.

What one buys (an upgrade) lies on a plate with corners, what one does in a round one. `tools/hud/skins.py` makes `art/hud/frames_a` to `_c`, each with the names of `frames.py`; `Brush.skin` says which is used. When one is chosen for good, the other folders, the setting and `SKINS` go. `tests/ground_check.gd`.

## The player's colour

Chosen under Display in the settings, kept, and taken up at once: `Settings.colour`, `Dyes.CHOICE`. Gold unless he chooses; then teal, green, orange, white, pink or crimson, never blue or violet. Bodies and houses are made anew (`dye_anew` in `view/units3d.gd`); dots on the map, what lies behind a portrait and the page before the game ask `Dyes.owner`.

Portraits and icons have their cloth in a picture of its own, in white, `art/hud/faces/dye/` and `art/hud/icons/dye/`, and `Brush.picture` lays it over the rest in his colour. `faces.gd` and `icons.py` make both out of two pictures, one with black cloth and one with grey. In `icons.py` the cloth is `OURS`. To try one: `-- colour=teal`. `tests/colour_check.gd`.

## The map

Always a square with straight edges, whatever the map: [moor, mesa and foundry](images/hud/minimaps.jpg). The land keeps its shape in the middle, around it is black; a press there goes to the nearest edge. Each map has a row of colours in `LANDS` of `view/hud/map.gd`; a new one needs its own.

**Fog**: bright where one sees now, dimmer where somebody has been, dark and without colour where nobody has, soft from one to the next. Foes show only where they are seen, their houses where they were seen last.

**What a mission marks** ([all of it](images/hud/marks.jpg)), brought into one form by `waves()` and `places()` of `view/mission.gd`, from the groups of `foe`, `strongholds` and `marks` of the mission:

- an attack wave on its way is **one red dot** ([in the three missions](images/hud/waves.jpg); the owner, 2 January 2027), in the middle of its bodies, also in the fog, however many handfuls it comes in; waves that come close to one another become one, from two sides they are two. A soft ring once as it sets out. Who fights leaves it and has a dot of his own again; guards, escorts and what is only announced have none (`view/waves.gd`);
- a boss is a horned skull on a red star, a place a cut stone in gold, a bonus one a small green one. Small and dull before their time, strong with a ring of life while they count, then also over the place itself; grey when done. At the edge of the screen only a boss that fights and a bell that is being struck;
- a boss who is seen coming or fights has his name and a slim wide bar of his health on glass at the top under the powers, two under one another, until he falls or was out of sight for 8 s; who sleeps has none: `view/hud/bosses.gd`, scene `bosses` of `tools/hud_shot.gd`;
- what is told in large letters is not told again in a note: none from within 18 cells while they stand (`view/hud/over.gd`);
- what is new draws rings for six seconds. Trains keep their engine.

`tests/marks_check.gd`, with `tools/hud/some_marks.gd` in place of a mission.

## Ornament

In four places, and nothing moves without a cause:

- the **edge of the stroke**: painted from left to right in 0.2 s when something is selected, dries in 0.28 s when nothing is;
- the **splash** of the owner's colour behind the portrait, which lands when another kind leads;
- a few **drops of gold** where the brush left the paper;
- the **rings of the powers**, painted round while they wait, and one splash when they are ready.

Input never waits for it. It can be switched off in the settings.

## Settings

The one place for how the game behaves; the pause menu only has Resume, Settings, Restart and Quit, and the title leads there too. [Display](images/hud/settings-display.jpg): full screen, quality, render scale, HUD size, motion, letters. [Controls](images/hud/settings-controls.jpg): arrows or WASD, speed, screen edge, keys by letter or by grid, quick cast. [Keys](images/hud/settings-keys.jpg), and [with the grid](images/hud/settings-grid.jpg): docs/controls.md. Mouse: what it does.

`view/settings.gd` keeps them in `user://settings.cfg`; a new one is a variable there and a row in `ROWS` of `view/hud/menu.gd`. Quality and scale change at once (`again` of `view/light3d.gd`), but lamps on the land only with the next game; `quality=` and `scale=` on the command line go before them. The game has no sound yet, so there is nothing to set for it. Checks neither read nor write them; `motion=0` on the command line counts for one start.

## Marks on the ground

`view/marks3d.gd`. Quiet on purpose: they say who and where, and never outshine the fight. Green ours, sand the ally's, red the foe's.

- **Selected**: a thin ring on the ground under the bodies, a little over half clear, softer on its far side. Where rings meet only the outline of them all is drawn: `select_in.gdshader` marks the inside in the stencil buffer, `select.gdshader` draws where it has not. The kind that is commanded is a little clearer.
- **Under the pointer**: the same ring, fainter. **Just pointed at**: bright, and gone in 0.4 s, as the answer to an order is.
- **Rally point and ways**: a thread that fades toward its middle and a small flag or dot at its end; red where they attack. On ore, a pump or a house it ends at a thin ring round them.

[Before and now](images/hud/rings.jpg)

## A spell in hand

`view/aim3d.gd` says what a click would do, from the sim's own numbers; `_spell` in `view/marks3d.gd` draws it. [How it looks](images/hud/aim.jpg)

- **Who and how far**: a thin circle round the one who would cast it (the one `World._tell_cast` takes), soft at its edge and empty in the middle.
- **What**: at the pointer a disc as large as the area; a lane to where it ends for what flies or walks there (nova ball, hatch, shade); for a spell on a unit no disc, he himself gets the ring. Nothing in the sim hits along a line or in a cone; a spell that did would need its shape here.
- **Too far**: dimmed, with a thread from the edge of the circle: a click sends him there and he casts. **Cannot be**: red.
- **Whom**: a faint ring under everybody it would touch. The table `TOUCHES` holds who that is; `tests/aim_check.gd` fails for an area that is not in it, and holds shape and marks against what the sim does.
- **Quick cast** (settings, off at first): the key shows it while it is held and casts at the pointer when it is let go. Escape or a right click puts it away. With Shift it is queued and stays in hand.

Once cast, what takes time to land lies on the ground as its zone does, in the colour of its owner (`view/zones3d.gd`). **Danger**: whatever of the foe or a guard is about to strike a place (slam, charge, bile) has one mark, `DANGER`: a red turn of the brush, and red that runs out to it; when it is there, it strikes. A new one of that sort goes into the same line of `show_all`.

## A building in hand

`view/place3d.gd` says while one points what the command would say after the click (`World.build_error`, then the price), and each case looks its own way: [bad ground, too far, one more with Shift, not enough ore](images/hud/placing.jpg).

- **Fits**: green. **Bad ground**: only the cells that are bad are red. **Too far**: a red ghost on pale cells, the allowed land round halls and held pumps brighter, a thread to its nearest edge; fields for Plants. **Not enough**: amber on good ground, with what is missing.
- What was just placed keeps a pale plot until it stands, so that the next with Shift fits beside it.
- The reason is written under it by `view/signs.gd`. `tests/place_check.gd` holds all of it against the command, for all three commanders.

## The other player

[Pings on the land and the minimap](images/hud/pings.jpg). `view/pings.gd`, without any text to type: look here, danger, on my way. They go through `World.command` (`ping`), so that the other machine hears them; one's own green, the ally's gold, danger always red. Off the screen they wait at its edge with a tip toward the place, and Space goes to the ally's. His stock lies under one's own in his colour (`ally()` in `base.gd`): rest on it. Camps on the minimap have a picture each (`camp_<kind>`, painted by `icons_more.py`); while its guards are away a ring fills instead. `tests/together_check.gd`.

## Around a game

[Start page, announcement, a train, the last page](images/hud/mission.jpg); pictures of any moment: `tools/hud_mission.gd`; the cards of hall and research building: `tools/cards_shot.gd`.

- **Title** (`greet` in `view/hud/menu.gd`): only when the game is started without words after `--`, so that tools and checks go straight in. Play leads to the
- **before a game**: The screen before a game, above. It fills `board.setup` and opens the game.
- **In a mission** (`view/mission.gd`): its goals ([upper left](images/hud/goals.jpg)); what it says, large in the middle (`over.announce`) or as news, by the table `SAYS`; a mark on the minimap and at the edge of the screen; the trains on the minimap wherever they are, in a ring of their life, and a beating ring where the next comes in (`marks`).
- **Last page**: how it went, each goal with its number, Again, Back to the start page, Look Around. Leave in the pause menu goes to the start page too.

`tests/pages_check.gd` plays through all of it.

## Queues

[Six houses, three of them idle, and a press refused for want of ore](images/hud/queues.jpg). `work_of(house)` in `base.gd` says how busy a house is, for all that shows it:

- **One house**: its five places in the stroke. Those at work are bright with a bar, those that wait are dim, free ones a faint dab. Cancel, the last cell of the grid, takes the last one out, each press one more; all it cost comes back.
- **In the stroke**: over the life of each house its five places as a thin bar of five, gold at work, pale waiting. Who is idle is lit in amber.
- **Over a hall and a pump** (`view/signs.gd`): who works there and how many it has work for, 14/16, 3/3; red when there are too many (`World.hands`, asked every eight ticks).
- **Over the house** (`view/signs.gd`): what is at work in a ring that closes, `+n` waiting; a small hourglass when idle, none once the army is full.
- **Refused**: the ore, oil or army at the top turns red and says how much is missing (`short_of`), as long as the words below stand.

`tests/queue_check.gd`.

## The pointer

Painted too: a golden arrow, green over what is ours, teal over the ally's, red over a foe; a red ring of blades when an attack is aimed, closed (`aim_hit`) when a click would hit somebody; a green ring for what is peaceful; a violet star for an ability or a power; a grey ring with a stroke through it where it cannot be. `view/pointer.gd` says which, `tools/hud/pointers.py` paints them.

The box that selects is four strokes that cross at the corners (`_lasso` in `over.gd`).

## How it is made

- `view/hud/stroke.gd` says where things lie and how they look; `base.gd` asks the game what there is, in lists; `over.gd` tooltips, news, errors; `menu.gd` pause and the end; `map.gd`, `goals.gd`. Commands come from `view/card3d.gd`.
- Laid out in units of a 1280x720 window (`px`); text is at least 11 pixels high.
- Art is made by scripts, never by hand, and lies in `art/hud/`:
  - `python3 tools/hud/icons.py [dir] [names]`: 90 icons, `icons_more.py` has the second half. All that a command, upgrade or power uses is painted; a new one needs a function of its name there.
  - `python3 tools/hud/frames.py`: the washes of ink.
  - `xvfb-run -a godot --path . -s tools/hud/faces.gd -- pack=0 map=moor only=archer`: portraits from the units' own models. **After a unit is painted, run this once with its `art`** and commit the picture; without `only` it draws all 115.
- Checks: `tests/hud_check.gd` and `tests/controls_check.gd`. Pictures: `tools/hud_shot.gd`, `tools/hud_clip.gd`.
