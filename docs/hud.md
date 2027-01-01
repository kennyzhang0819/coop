# The HUD: One Stroke

Nothing but the map's corner and a few numbers until something is selected. Then one stroke of ink is pulled along the lower edge, as long as what there is to say. Chosen from three: docs/hud-ideas.md.

![An army](images/hud/stroke-army-1600x900.jpg)

## What shows when

| | |
| --- | --- |
| always | map, clock, ore, oil, supply, the powers, the menu |
| only while there are any | idle workers, the army, ready bowers, control groups (over the map); news above them |
| a unit or a house | portrait, life, weapon, armour, speed; the queue (ten, then +n), passengers; its commands |
| up to 12 units | each by himself, with his life |
| more | their kinds. While the pointer rests on one its single units stand above it, up to 40 |

- On a single one: a press takes only him, Shift leaves him out, twice or Ctrl takes his kind. On a kind: a press makes it the one commanded (as Tab), Shift leaves it out, Ctrl keeps only it.
- Commands begin in the middle of the screen whenever there is room to the left for the rest, so Stop is where it was whoever is selected. They move to the right with more than about six single units or a queue longer than five.
- What cannot be had is dull, what cannot be paid is reddish; the tooltip says why.

## Ornament

In four places, and nothing moves without a cause:

- the **edge of the stroke**: painted from left to right in 0.2 s when something is selected, dries in 0.28 s when nothing is;
- the **splash** of the owner's colour behind the portrait, which lands when another kind leads;
- the **torn edge of the map**;
- the **rings of the powers**, painted round while they wait, and one splash when they are ready.

Input never waits for it. `motion=0` on the command line turns it off; there is no page of settings yet.

## How it is made

- `view/hud/stroke.gd` says where things lie and how they look; `base.gd` asks the game what there is, in lists; `over.gd` tooltips, news, errors; `menu.gd` pause and the end; `map.gd`, `goals.gd`. Commands come from `view/card3d.gd`.
- Laid out in units of a 1280x720 window (`px`); text is at least 11 pixels high.
- Art is made by scripts, never by hand, and lies in `art/hud/`:
  - `python3 tools/hud/icons.py [dir] [names]`: 85 icons, `icons_more.py` has the second half. All that a command, upgrade or power uses is painted; a new one needs a function of its name there.
  - `python3 tools/hud/frames.py`: the washes of ink.
  - `xvfb-run -a godot --path . -s tools/hud/faces.gd -- pack=0 map=moor hd=1 paint=1 only=archer`: portraits from the units' own models. Run it again when a model changes.
- Checks: `tests/hud_check.gd` and `tests/controls_check.gd`. Pictures: `tools/hud_stroke_shot.gd`, `tools/hud_clip.gd`.
