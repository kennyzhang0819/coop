"""python3.13 tools/models/build.py [name ...]: writes art3d/units/<name>.glb, all of them without names."""
import sys

import beasts
import beasts_town
import beasts_units
import humans
import plants

UNITS = {f.__name__: f for f in (humans.howitzer, humans.archer, humans.skyhawk, humans.citadel, beasts.wolf, beasts.quillback, beasts.rhino,
                                  beasts.great_den, plants.thornblade, plants.ironbark, plants.dew_lens, plants.bloomwood)}
UNITS.update({f.__name__: f for f in beasts_units.UNITS + beasts_town.UNITS})

if __name__ == "__main__":
    for name in sys.argv[1:] or UNITS:
        UNITS[name]()
