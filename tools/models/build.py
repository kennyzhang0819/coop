"""python3.13 tools/models/build.py [name ...]: writes art3d/units/<name>.glb, all of them without names."""
import sys

import beasts
import blight_town
import blight_units
import humans
import plants

UNITS = {f.__name__: f for f in (humans.howitzer, humans.archer, humans.skyhawk, humans.citadel, beasts.wolf, beasts.quillback, beasts.rhino,
                                  beasts.great_den, plants.thornblade, plants.ironbark, plants.dew_lens, plants.bloomwood,
                                  blight_units.basic, blight_units.basic_b, blight_units.runner, blight_units.brute, blight_units.bloater, blight_units.ghoul,
                                  blight_units.hulk, blight_units.orc_warlord,
                                  blight_town.battle_bus, blight_town.freighter, blight_town.wound, blight_town.dragon_nest,
                                  blight_town.tavern, blight_town.chop_shop, blight_town.grub_hole, blight_town.last_bell)}

if __name__ == "__main__":
    for name in sys.argv[1:] or UNITS:
        UNITS[name]()
