# The art demo (branch claude/demo)

The owner wants to see two finished-looking art styles side by side on real maps, then pick one. It is about looks, motion and shooting. **No missions, enemy waves, scripted ally, online play or balance work.** Nothing of this goes to `main` until a style is picked.

| Style | Units | Land |
|---|---|---|
| **HD** | baked, textured models: `tools/models_hd/`, `art3d/units_hd/`, docs/art-units.md | modelled walls and cliffs, painted ground: `tools/models_hd_map/`, docs/art-maps.md |
| **Pixel** | our sprites, lit, in a 3D world: `view/pixel3d/`, docs/art-pixel3d.md | the same cells in pixel textures |

## The roster: only these, but really good

| Faction | Army | Base |
|---|---|---|
| Humans | archer, sapper, howitzer (and sieged), skyhawk (and landed) | mechanic, citadel |
| Beasts | wolf, quillback, rhino, moth | ore_beetle, great_den |
| Plants | thornblade, ironbark, dew_lens, sun_reed | root_mole, bloomwood |
| Blight | basic, runner, brute, hulk | |

Quality before number. The first row a faction finishes is its army.

## The maps

Three new ones, about the size of a StarCraft II co-op map: roughly 176x160 cells (an estimate: the true sizes could not be looked up). Same cell format as the others, in `data/maps/`, both styles on the same cells.

| Name | Look |
|---|---|
| `foundry` | steelworks and rail yard at dusk, chasms, rails |
| `moor` | wet moor at night, ruins, old trees, water |
| `mesa` | desert canyon in late sun, strata, an old temple |

The trains, nights and bell maps stay as they are for the tests.

## Rules

- Units and land share one style: docs/art-units.md, "The style, for whoever makes the land". Ground is a step calmer than units.
- Judge at the game's camera, in crowds, beside the other things of the style, and in motion (strips or short clips), not one by one on a grey plane.
- After each round write down the three worst things and mend them. Say honestly what still gives it away.
- Our own designs only. Nothing of Blizzard's is copied, traced or converted.
- Budget at 3456x2168, render scale 0.7, 200 units, on a MacBook M3 Pro: 10 ms GPU for land, light and units, 3 ms for effects. Textures compressed, levels of detail, culling by chunk. All in all below 1.5 GB of video memory, and the repo must not grow by more than about 40 MB an agent.
- Base your branch on `claude/demo`, push to your own branch only. Merge `origin/claude/demo` before each report and run every check in `tests/`. The coordinator merges into `claude/demo` through the night: push and report after each finished piece, not only at the end.
