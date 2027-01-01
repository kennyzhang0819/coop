#!/usr/bin/env python3
"""Copies the drawn portraits, icons and fonts of the HUD out of a checkout of the screep repo: python3 tools/import_art.py ../screep"""
import glob, os, shutil, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "../screep"
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")
KINDS = """ambulance archer archer_range autogun basic basic_b bat battle_bus bile_pump blightwing bloater bloomwood blowfly bomber bone_altar bower bramble
brood_pit brute buggy bulb burstpod canopy_ark cellar changeling chop_shop chopper citadel counting_house croc cruiser dew_lens dew_still dragon_nest
drill_nest drill_yard elder_bloom first_light flamer flue freighter gazer ghoul glaive_fern glass_bud great_den grub_hole guard_tower gun_locker
hacker halo_shrine hive_egg howitzer hulk ironbark kennel kite_bloom last_bell lattice locust loom maggot marksman mechanic milk_den mirror_court
mosquito moth mothling motor_pool nest nightthorn nurse oil_pump orc_warlord ore_beetle pack_alpha pitcher_pit pod pollen_mother puffer puffer_pit
quillback raider recall_lotus rhino ring_dock root_mole rover runner safehouse sap_tap sapper seed_gate skyhawk smelter snapmine snapper snapvine
spore_house sporecaller sporecap sporeling storm_lotus sun_reed sundial tavern thornblade thunderer toad tunnel_worm vault warren watchpod whip_worm
wolf wound face_gardener face_marshal face_shepherd face_zombies""".split()

for d in ("kinds", "icons", "fonts"):
    os.makedirs(f"{HERE}/{d}", exist_ok=True)
for k in KINDS:
    shutil.copy(f"{SRC}/art/rich/{k}.png", f"{HERE}/kinds/{k}.png")
for p in glob.glob(f"{SRC}/art/rich/icon_*.png"):
    if "_sheet" not in p:
        shutil.copy(p, f"{HERE}/icons/{os.path.basename(p)[5:]}")
for p in glob.glob(f"{SRC}/art/fonts/barlow-condensed*"):
    shutil.copy(p, f"{HERE}/fonts/")
open(f"{HERE}/.gdignore", "w").close()
