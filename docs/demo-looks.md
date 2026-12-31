# For whoever makes a style of the demo

What the demo is for: [demo.md](demo.md). How one looks at it: [demo-guide.md](demo-guide.md).

- A look is `view/demo/look_<name>.gd` and has four pieces: land, units, effects, light. What it lacks it takes from the plain look and names in `missing`; what is there but does not work goes into `broken`, which stands on the screen in red and fails the check. `look.gd` says what is called when.
- **HD.** Land and light: `Dresser` (docs/art-maps.md) wherever there is a `data/land/<map>.json`. Units: every `art3d/units_hd/<name>.json`.
- **Smooth.** The same land with `Kit.smooth` and the units of `art3d/units/`, on maps whose theme has all its ground tiles in `art3d/hd/smooth/` too.
- **Pixel.** After new views in `art/views/` run `tools/pixel3d/atlas.py`. Land: `KINDS` in `view/pixel3d/land.gd`, `MOODS` in `view/pixel3d/mood.gd` and `art3d/pixel3d/<map>.webp`; without all three it takes those of an old map (`LIKE` in `look.gd`). Units, effects and rings: docs/art-pixel3d.md.
- **Maps.** `data/maps/<map>.json`; until it is there, `data/art_maps/<map>.json`, else an old map in its place. `sights` in a map is what the tour visits (each may also say `span`, `yaw` and `pitch`), and battles can be put on those with `shot`. `yard` is the first piece of HD land, small and the most finished.
- Who is in it and in what numbers: `view/demo/roster.gd`. The scenes: `view/demo/stage.gd`.
- Check: `sh tests/demo.sh`, all parts of `tests/demo_check.gd` side by side. Pictures: `tools/demo_shot.gd`.
- **Loading.** `board.tell(what, share)` during `build()` writes a line under the bar. `_warm(fine)` loads the models of all in the roster behind that picture; without it a kind stops the game for 20 to 40 ms when it first comes. Whoever comes later gets his body from `units3d.gd`, `FEW` a frame, who is in the picture first.
- `reset()` runs at every switch of style: textures it needs are kept in statics (`_kept` in `fx_hd.gd`), not read again.
