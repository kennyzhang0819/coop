#!/usr/bin/env python3
"""Copies the art this game uses out of a checkout of the screep repo: python3 tools/import_art.py ../screep"""
import json, glob, os, shutil, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "../screep"
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")

KINDS = """archer sapper raider marksman buggy flamer snapmine howitzer rover thunderer skyhawk ambulance bomber hacker chopper cruiser
wolf puffer snapper toad quillback croc nurse sporecap nest rhino bat blightwing moth mosquito gazer
thornblade bramble bulb glaive_fern sporecaller nightthorn ironbark sun_reed burstpod elder_bloom watchpod seed_gate kite_bloom dew_lens snapvine storm_lotus pollen_mother canopy_ark
mechanic ore_beetle root_mole blowfly locust mothling sporeling maggot changeling autogun pack_alpha hive_egg pod
citadel cellar oil_pump archer_range counting_house safehouse motor_pool drill_yard smelter gun_locker vault guard_tower armory
great_den brood_hive bile_pump brood_pit bone_altar puffer_pit warren kennel milk_den flue tunnel_worm whip_worm drill_nest creeper_nest great_mould
bloomwood glass_bud sap_tap bower spore_house lattice pitcher_pit dew_still loom ring_dock mirror_court recall_lotus halo_shrine sundial first_light orrery
basic basic_b basic_c runner brute hulk ghoul seer bloater caller crawler wound grub_hole tavern chop_shop
orc_warlord titan battle_bus freighter lantern last_bell last_bell_ring last_bell_spent deeproot dragon_nest shrine
face_marshal face_shepherd face_gardener face_zombies""".split()

info = {}
for f in sorted(glob.glob(f"{SRC}/art/rich/*.json")):
    info.update(json.load(open(f)))
os.makedirs(f"{HERE}/kinds", exist_ok=True)
os.makedirs(f"{HERE}/fx", exist_ok=True)
os.makedirs(f"{HERE}/icons", exist_ok=True)
out = {}
for k in KINDS:
    for tail in ("", "_sheet"):
        p = f"{SRC}/art/rich/{k}{tail}.png"
        if os.path.exists(p):
            shutil.copy(p, f"{HERE}/kinds/{k}{tail}.png")
        else:
            print("missing", k + tail)
    if k in info:
        out[k] = {a: b for a, b in info[k].items() if a not in ("eyes", "lights")}
    else:
        print("no entry", k)
json.dump(out, open(f"{HERE}/kinds.json", "w"), separators=(",", ":"), sort_keys=True)

fx = {}
for name in "common beasts beasts_air beasts_more plants plants_air plants_new humans_new humans_air icons_new zombies_big structures".split():
    fx.update(json.load(open(f"{SRC}/art/rich/fx/{name}.json")))
fx = {k: v for k, v in fx.items() if not k.startswith("deck") and os.path.exists(f"{SRC}/art/rich/fx/{k}.png")}
for k in fx:
    shutil.copy(f"{SRC}/art/rich/fx/{k}.png", f"{HERE}/fx/{k}.png")
json.dump(fx, open(f"{HERE}/fx.json", "w"), separators=(",", ":"), sort_keys=True)
for p in glob.glob(f"{SRC}/art/rich/icon_*.png"):
    if "_sheet" not in p:
        shutil.copy(p, f"{HERE}/icons/{os.path.basename(p)[5:]}")
os.makedirs(f"{HERE}/fonts", exist_ok=True)
for p in glob.glob(f"{SRC}/art/fonts/barlow-condensed*"):
    shutil.copy(p, f"{HERE}/fonts/")
open(f"{HERE}/.gdignore", "w").close()
print(len(out), "kinds", len(fx), "effects")
