# Playing it

`godot --path .` opens the sandbox with everything below. For trying things out: `godot --path . -- ore=5000 oil=5000 me=shepherd map=nights` (`me`: `marshal`, `shepherd`, `gardener`, or `none` with `race=humans`, `beasts` or `plants`: the base kit alone; `kit=larvae,drop_pods` adds pieces of data/kits.json; `ally=`, one of the same, puts up the base of a second commander, whom nobody plays yet; without it one is alone; `map`: `moor`, `foundry`, `mesa`, `trains`, `nights`, `bell`).

![An army](images/hud/stroke-army-1600x900.jpg)

## Mouse

| | |
| --- | --- |
| Click, box | selects; a box takes troops, or else workers, or else buildings |
| Shift+click, Shift+box | adds, a click on one selected takes it out |
| Double click, Ctrl+click | all of that kind on the screen (with Shift: added) |
| A, then click on somebody | attacks him, also one's own, the ally's or a neutral building: the target in the pointer fills, and is dim if nobody selected can hit him; the click then says why. A foe under the pointer goes before a friend; a friend must be hit squarely, beside him it is an attack walk |
| Click on empty ground, or a box round nobody | lets go of whoever is selected; with Shift or Ctrl it keeps them |
| Right click | what makes sense: move, attack, board, load; workers on ore or a pump: work there; with houses selected the rally point: a place, ore, a pump, a house, or a unit that new ones join |
| Alt+click | a ping: look here. Held, a wheel opens: pulled left danger, right on my way; the right button puts it away. On the minimap too |
| The ally in his colour, top right, if there is one | his ore, oil and army; a click goes to his army |
| A camp on the minimap | rest on it: what it pays, and when it is back |
| Minimap | left looks there, right orders there, with something aimed left aims there |
| The stroke in the middle | tells. Of several selected a press on one picks it alone, Shift takes it out, Ctrl or Cmd keeps its kind. Cancel in the grid takes the last one out of a queue |
| A unit on a house's card | click or key: one into the queue, held down it goes on. Shift: five. A Bower's: taken in hand, a click grows it, Shift several |
| Right click in the grid | what a unit does by itself on and off: Heal, Lock On |
| Middle drag, screen's edge, arrows | the camera |
| Wheel; on a trackpad two fingers up and down, or a pinch | nearer and further |

Cmd does what Ctrl does.

## Keys

The classic way is the default, as the owner wants it: the screen's edge and the arrows move the view, keys by letter. `tests/keys_check.gd` holds it, and "All defaults" under Controls gives it back.

All of them can be changed: Settings, Keys. Press a line, then the new key; whoever had it gets the old one. Escape, the digits, Shift and the arrows stay as they are.

| Arrow keys | WASD and arrows | |
| --- | --- | --- |
| A S H P M | F X Z P M | attack, stop, hold, patrol, move |
| Letters on the card | the same, but W A S D | whatever stands there; `k` in the data. S is a den's larvae |
| G | the same | workers: back to work. So does a right click on ore, a pump or the hall |
| B, V | the same | with a worker selected: his page of houses, and the advanced ones. B with anybody else selected takes a worker near by; afterwards he goes back to work and who was selected is selected again |
| W | Y | all Bowers, unless the card has that key |
| Alt+Q W E R | Alt+Q F E R | the commander's powers |
| G | G | workers: back to work. So does a right click on ore, a pump or the hall |
| F1, F2, F3, F4 | the same | the houses that make units, the army (twice goes there), the next idle house, the workers who stand about |
| Tab, Shift+Tab | | next kind in the selection |
| Space, Backspace | | last event and the ones before, next hall |
| Alt+G | | a ping at the pointer; held, the wheel |
| F5 to F8, with Ctrl | | goes to a kept view, keeps it |
| F10, F11, Pause | | menu, full screen, pause |
| Ctrl+digit, Shift+digit, Alt+digit, digit | | make a group, add to it, take them for it from other groups, select it; twice goes there |
| Shift | | queues; what is aimed stays until Shift is let go (several buildings, several units in a field). Five units at once |
| An ability's key, with Quick cast on | | shows it while held, casts at the pointer when let go |
| Escape | | puts away what is aimed, closes a page, cancels the last in the queue; with none of these, the menu |
| Ctrl+Shift+F1 to F6 | | for us: F1 to F3 moor, foundry, mesa; F4 fog off; F5 what a frame costs; F6 trains |

**WASD**: these four then move the view and do nothing else; what would be on them gets the nearest free key, as the card shows. **Keys by grid**: a cell of the grid has its key, whatever lies in it: Q W E R, A S D F, Z X C V and Escape. With WASD: F X Z V, Q E R T, C G Y H: attack, stop and hold as by letter, and the nearest keys for the abilities. Bowers are U. Each cell can be changed in the settings. Each of the four combinations keeps changes of its own.

`view/keys.gd` holds all of it: a new action is a line in `ACTIONS` and one in `_act` of `orders3d.gd`; whoever shows a key asks `Keys.says(Keys.of(id))`. `tests/keys_check.gd` opens every card in all four sets and fails on a clash.

## How it is made

`view/board3d.gd` only calls `play.begin()` on a new map and `play.heard()` after a tick. Nothing here changes the sim: everything goes through `World.command(0, {...})`, and what that returns is shown as the error.

| | |
| --- | --- |
| `play3d.gd` | holds the rest together; alarms, pings, last events |
| `pick3d.gd` | who is under a point of the screen: whose model is hit first, else whose middle is nearest, a little beside it at most; a building also by its footprint |
| `select3d.gd` | who is selected, groups. `play.select.has`, `.hover` for whoever wants to draw something by it |
| `orders3d.gd` | mouse and keys to commands; `aim` is what is being aimed |
| `card3d.gd` | what the fifteen squares hold. A new building is on a worker's first page, with `late` in its data on the second |
| `marks3d.gd` | rings, markers, waypoints, rally lines, ranges, the ghost of a building |
| `hud/` | the HUD, docs/hud.md. A part draws itself and lists what can be pressed in `spots` |
| `hud/brush.gd` | colours, fonts, pictures |
| `pointer.gd` | the mouse pointer |

- The layout is in units of a 1280x720 window (`hud.px(n)`); wider screens leave more land free.
- The HUD is drawn 20 times a second, one part a frame, and at once after a key or a button.
- Objectives: `board.play.hud.goals.put([{"text": "Stop the trains", "progress": "2/5"}], [{"text": "Next train", "seconds": 84}])`; its header says the rest.
- News: `board.play.hud.tell(text, picture, colour, place)`, errors `hud.error(text)`, pings of the game `play.ping(place)`, of a player `play.words.say(place, "danger")`.

In the sim for this: `ore` and `oil` of `World.begin`, and the command `{"c": "let_out", "b": carrier, "u": passenger}`.

## Different from StarCraft II

- A den's units are on a page of their own, Larvae or, without them, Beasts; larvae and eggs are no units, what grows is the den's queue.
- The squad begins as group 1, the houses that make units as group 2.
- One key turns a mode on and off (E for Siege Mode and back).
- A sieged and an unsieged Howitzer are two kinds for Tab.
- Escape opens the menu when there is nothing to cancel, whoever is selected.
- A double click also counts when the unit walked on and another of its kind is under the pointer.
- What an ability cannot go to is said: `world.target_error(u, a, t)`.

## Checks

`tests/targeting_check.gd` (`-- map=moor size=1280x720`): attacks and picking on moor, foundry and mesa; `part=friends|pick|smart`.

`godot --headless --path . -s tests/controls_check.gd` plays with real mouse and key events at 1280x720 and 2560x1440 (`-- part=army size=1280x720` for a share). Pictures: `tools/hud_shot.gd`; its header lists the scenes.
