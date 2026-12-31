# coop

A co-op real-time strategy game for two, in Godot 4.8: how close can agents get to StarCraft II's co-op mode, with units of other names and another style? The 49 units come from Pixel Bonk (`screep`), where each was made to do the job of one StarCraft II unit.

**Status: the foundation (stage 0).** The sim and its data are in and run. Opening the project shows a map with two bases at work; a right click sends your units. There is no interface, mission or enemy yet: see [docs/plan.md](docs/plan.md).

    godot --path .                                             # look at it
    godot --path . res://scenes/main3d.tscn                    # the same in 3D (-- map=nights, map=bell)
    godot --path . res://scenes/main3d.tscn -- stress=200      # 200 units in an endless battle, with frame times
    godot --headless --path . -s tests/foundation_check.gd     # check it
