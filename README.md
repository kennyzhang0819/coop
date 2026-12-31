# coop

A co-op real-time strategy game for two, in Godot 4.8: how close can agents get to StarCraft II's co-op mode, with units of other names and another style? The 49 units come from Pixel Bonk (`screep`), where each was made to do the job of one StarCraft II unit.

**Status:** the sim, its data and three 3D maps are in and run, with a 3D model for every unit and building. You can build, train and fight in a sandbox ([docs/controls.md](docs/controls.md)). There is no enemy or mission yet: see [docs/plan.md](docs/plan.md).

    godot --path .                                             # look at it (-- map=nights, map=bell)
    godot --path . res://scenes/main3d.tscn -- stress=200      # 200 units in an endless battle, with frame times
    godot --headless --path . -s tests/foundation_check.gd     # check it
