# A commander's two colours on a unit: an experiment

For docs/roster.md, "The player's gold": every unit wears two strict colours and a light. Tried on the Dire Wolf as the Long Hunger's and the
Mothling as the Regard's. Nothing of it is in the game.

![Now, A bare, A with variation and marks, B](images/schemes.jpg)

- **A, by shader.** `tools/scheme_masks.py` makes one picture out of a unit as it is, without a bake: light and shade; how much is the second colour;
  the light; the player's accent. `view/shaders3d/unit_scheme.gdshader` colours it, `view/schemes.gd` holds the schemes. Each colour has its own dark
  and its own light side, worked out from the three colours.
- **B, by hand.** `wolf_hunger.py` and `mothling_regard.py` in `tools/models_painted/`: the same body with new skins, baked. To see both: `tools/scheme_shot.gd`.

One picture serves every commander. The same two, with the schemes swapped and nothing painted again:

![The wolf as the Regard's, the Mothling as the Long Hunger's](images/schemes-swapped.jpg)

## What A loses, and what brings it back

| | Bare A | Brought back? |
| --- | --- | --- |
| Design: a red mask, clean bands | old borders in new colours: rough bands, a black face without a drawing | **yes**, by marks: the tool knows the bone and the place of each texel, so a stripe or a band is one line of rule |
| Dark feet, bright head, warm and cool | flat, like cut paper | **mostly**, in the shader, for all units at once |
| Three steps in one lock (black, red, ember) | two colours and a hard border | **no**: the fire in B's mane is softer and richer, seen only from near |
| The look of an eye | pupil and iris become one patch of light | **no**, unless the eye gets a rule of its own |
| A part that should not be there (the bow) | stays, in the second colour | **no**: shapes are changed only by a bake |

At the game's distance A with marks and B can hardly be told apart; bare A is weaker. From near B is better, above all in the face.
White burns out in the sun in both: the scales and folds of the Mothling are lost. The Regard's white should be a step darker on the unit than in the HUD.

## What it would cost

| | A | B |
| --- | --- | --- |
| A unit | 10 to 20 lines of rule, two looks at it; the picture is made in about 3 s | 60 to 100 lines of skins, two or three bakes of one to three minutes |
| 45 units, one agent | an estimate: two to three hours | an estimate: eight hours or more |
| A second commander on the same body | nothing | all of it again |
| Download | nothing more: its picture takes the place of today's | about 1.4 MB for every unit and commander, 3 MB if it is a body of its own |

The estimates go out from these two units; houses with many materials may take longer. What the shader costs to draw has not been measured.

**Advice: A with marks for everything, and B for what is seen large**: the being itself, its great unit, and faces. Bodies lose their bows, flags and drivers by a
bake in any case; that bake can write the mask itself, from the names of the parts, which is cleaner than reading it out of colours.

## In the game: the Long Hunger

`scheme: {first, second, light}` in `data/commanders.json` colours every kind of that commander (`d.scheme`, set in `sim/defs.gd`); the player's own colour stays as a small accent. Who has no scheme is painted as ever.

- `view/schemes.gd` reads the colours, `view/shaders3d/unit_scheme.gdshader` lays them on by the mask `art3d/units_painted/<art>_s.dds`. A new body: a function in `tools/scheme_masks.py`, then `python3.13 tools/scheme_masks.py <art>`. Cloth and flags can be cut away there.
- A dark scheme gets an ember rim and a red ink line, so that black reads on the foundry and at night.
- Portraits: a kind with a scheme has one of its own, `d.face`. `tools/hud/faces.gd -- only=<kind>`.
- Blows and shots: `fights_as` in `view/fx3d.gd` says whose a borrowed kind has; `view/shots_hd.gd` gives them the scheme's colours.
- To see all: `tools/scheme_shot.gd -- pack=0 map=moor of=hunger out=<folder>`. Check: `tests/scheme_check.gd`.

![The Long Hunger on the moor and in the foundry](images/scheme-hunger.jpg)
