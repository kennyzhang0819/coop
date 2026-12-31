"""python3.13 tools/models/build.py [name ...]: writes art3d/units/<name>.glb, all of them without names."""
import sys

import beasts
import humans
import plants
import plants_town
import plants_units

UNITS = {f.__name__: f for f in (humans.howitzer, humans.archer, humans.skyhawk, humans.citadel, beasts.wolf, beasts.quillback, beasts.rhino,
                                  beasts.great_den, plants.thornblade, plants.ironbark, plants.dew_lens, plants.bloomwood)}
UNITS |= {n: getattr(plants_units, n) for n in ("root_mole", "bramble", "bulb", "glaive_fern", "sporecaller", "nightthorn", "sun_reed", "burstpod", "elder_bloom",
                                           "watchpod", "seed_gate", "kite_bloom", "snapvine", "storm_lotus", "pollen_mother", "pollen_drone", "canopy_ark")}
UNITS |= {n: getattr(plants_town, n) for n in ("glass_bud", "sap_tap", "bower", "spore_house", "lattice", "pitcher_pit", "dew_still", "loom",
                                          "ring_dock", "mirror_court", "recall_lotus", "halo_shrine", "sundial", "first_light")}


if __name__ == "__main__":
    for name in sys.argv[1:] or UNITS:
        UNITS[name]()
