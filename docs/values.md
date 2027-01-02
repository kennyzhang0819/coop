# Values: ours beside StarCraft II's

The owner's word (1 January 2027): StarCraft II's values, economy and prices to start with; we balance from there. This page is written by `tools/values.py` from `data/`, and `tests/values_check.gd` sees that it is up to date. How units behave differently: [units.md](units.md).

- **Patch**: versus play of 5.0.17 (7 October 2026), which takes most of 5.0.16 back to 5.0.15. Cells, and seconds at Faster.
- **How sure**: Liquipedia and Blizzard's pages cannot be opened from our sessions, so values were asked of a web search that quotes them. *Read* names what it gave back for a line. **Everything else is from memory** and was only looked over; where memory and ours agreed, nothing was marked.
- **In brackets** stands StarCraft II's number where ours is another. A line without brackets has theirs, as far as we know.
- Plants' times are the Warpgate's for what Bowers grow. What grows out of another unit (Puffer, Bile Toad, Burrower, Brood Moth) shows the price of the change alone.

## The economy

| A minute, one base | StarCraft II | Ours, measured |
|---|---|---|
| Ore, 8 patches | 925 with 16 workers, 1140 with 24 | 920 with 8 drills |
| Oil, one pump | 163 with 3 workers | 158 |
| Oil, a camp's vent | 163 for one geyser | 162 |
| A patch, a vent | 1800 and 900, 2250 | the same |
| A start | 12 workers, 50 ore | 6 drills, 50 ore |

StarCraft II's income is Liquipedia's (Resources), as a search quotes it; that the patches hold 1800 and 900 and the vents 2250 stands in the notes of patch 5.0.17. What its co-op maps hold was not to be found. Ours: `tools/income.gd`, on the moor, and within 2% on the others.

A drill stands for two workers and costs as much, 100; a pump costs what it did with its three, 225.

**Not StarCraft II's, by the owner's decision**: no workers, no supply houses, an army of 200 from the start, houses without a builder, what camps pay. One research house a faction, which learns three things side by side, and no houses for defence.

## Twelve minutes, by a script

`tools/opening.gd` on the moor, seed 1: a drill on every patch first, a second base after the first house, a third when two are nearly full, camps from 8 army on. Nobody attacks it.

| A minute, ore and oil | 2:00 | 4:00 | 6:00 | 8:00 |
|---|---|---|---|---|
| Marshal | 955 (830) | 1320 (1330) | 2370 (2360) | 3710 (3090) |
| Shepherd | 980 (1040) | 2070 (1920) | 3480 (2990) | 4350 (4340) |
| Gardener | 930 (840) | 1430 (1320) | 2490 (2440) | 4080 (3220) |

In brackets what it was with workers. Means over the two minutes before, so each stands a minute back; camps are in it. Reckoned for StarCraft II, three full bases of 16 and two pumps with three each bring 925 x 3 + 163 x 6 = 3750 a minute without camps.

- **The army is full after 8:30 to 11 minutes**, and then ore piles up. That is later than with workers (7 to 9), because workers were among the 200; the army that fights is larger by those 66.
- A third base is whole in a minute, if one has the 1250 ore, where workers had to be trained one by one: so the eighth minute brings more than it did.
- First great unit: Cruiser 6:43, Brood Moth 6:29, Pollen Mother 6:13.

## Humans: units

| Theirs | Ours | Ore | Oil | Army | Time | Health | Shield | Armor | Speed | Weapon | Read | Why different |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SCV | Mechanic `mechanic` | 50 | 0 | 1 | 12 | 45 | 0 | 0 | 3.94 | - | - | On the shelf: nobody can build it for now. Mines at 0.35 of its speed near a hall: see The economy |
| Marine | Archer `archer` | 50 | 0 | 1 | 18 | 45 | 0 | 0 | 3.15 | 6, 0.61 s, range 5 | - |  |
| Marauder | Sapper `sapper` | 100 | 25 | 2 | 21 | 125 | 0 | 1 | 3.15 | 10 +10 armored, 1.07 s, range 6 | - |  |
| Reaper | Raider `raider` | 50 | 50 | 1 | 32 | 60 | 0 | 0 | 5.25 | 4 x2, 0.79 s, range 5 | - |  |
| Ghost | Marksman `marksman` | 150 | 125 | 2 | 29 | 125 | 0 | 0 | 3.94 | 10 +10 light, 1.07 s, range 6 | army, health, damage, range |  |
| Hellion | Buggy `buggy` | 100 | 0 | 2 | 21 | 90 | 0 | 0 | 5.95 | 8 +6 light, 1.79 s, range 5 | - |  |
| Hellbat | Flamer `flamer` | 100 | 0 | 2 | 21 | 135 | 0 | 0 | 3.15 | 18, 1.43 s, range 2 | - |  |
| Widow Mine | Snap Mine `snapmine` | 75 | 25 | 2 | 21 | 90 | 0 | 0 | 3.94 | - | - |  |
| Widow Mine | Snap Mine `snapmine_set` | 75 | 25 | 2 | 21 | 90 | 0 | 0 | 3.94 | 125 +35 shield, 28.6 s, range 5 | splash |  |
| Siege Tank | Howitzer `howitzer` | 150 | 125 | 3 | 32 | 175 | 0 | 1 | 3.15 | 15 +10 armored, 0.74 s, range 7 | - |  |
| Siege Tank | Howitzer `howitzer_set` | 150 | 125 | 3 | 32 | 175 | 0 | 1 | 3.15 | 40 +30 armored, 2.14 s, range 13 | - |  |
| Cyclone | Rover `rover` | 150 | 100 | 3 | 32 | 120 | 0 | 1 | 4.72 | 18, 0.71 s, range 5 | ore, oil, time, health, speed | The range is the least certain number of the page |
| Thor | Thunderer `thunderer` | 300 | 200 | 6 | 43 | 400 | 0 | 2 | 2.62 | 30 x2, 0.91 s, range 7<br>6 +6 light x4, 2.14 s, range 10 (air) | ore, oil, time, health, speed | Keeps the older stun gun (Barrage) |
| Viking | Skyhawk `skyhawk` | 125 | 75 | 2 | 30 | 135 | 0 | 0 | 3.85 | 10 +4 armored x2, 1.43 s, range 9 (air) | ore, oil |  |
| Viking | Skyhawk `skyhawk_set` | 125 | 75 | 2 | 30 | 135 | 0 | 0 | 3.15 | 12 +8 mech, 0.71 s, range 6 | - |  |
| Medivac | Ambulance `ambulance` | 100 | 100 | 2 | 30 | 150 | 0 | 1 | 3.5 | - | - |  |
| Liberator | Bomber `bomber` | 150 | 125 | 3 | 43 | 180 | 0 | 0 | 4.72 | 5 x2, 1.29 s, range 5 (air) | ore, oil, time, health, speed, sight |  |
| Liberator | Bomber `bomber_set` | 150 | 125 | 3 | 43 | 180 | 0 | 0 | 4.72 | 75, 1.14 s, range 13 | - |  |
| Raven | Hacker `hacker` | 100 | 150 | 2 | 34 | 140 | 0 | 1 | 4.13 | - | ore, oil, time, health, speed |  |
| Banshee | Gunship `chopper` | 150 | 100 | 3 | 43 | 140 | 0 | 0 | 3.85 | 12 x2, 0.89 s, range 6 | - |  |
| Battlecruiser | Cruiser `cruiser` | 400 | 300 | 6 | 64 | 550 | 0 | 3 | 2.62 | 8, 0.16 s, range 6<br>5, 0.16 s, range 6 (air) | ore, oil, time, health, speed |  |
| Auto-Turret | Auto-gun `autogun` | 0 | 0 | 0 | 1 | 100 | 0 | 0 | 0 | 18, 0.57 s, range 6 | - |  |
| Hyperion | Daybreak `daybreak` | 0 | 0 | 0 | 120 | 2000 | 0 | 4 | 2.6 | 20, 0.12 s, range 10<br>60, 1.2 s, range 10 | - |  |

## Humans: houses

| Theirs | Ours | Ore | Oil | Time | Health | Shield | Armor | Weapon | Read | Why different |
|---|---|---|---|---|---|---|---|---|---|---|
| Command Center | Citadel `citadel` | 400 | 0 | 71 | 1500 | 0 | 1 | - | ore, time, health |  |
| Supply Depot | Cellar `cellar` | 0 (100) | 0 | 21 | 400 | 0 | 1 | - | - | No supply: nobody builds one |
| Refinery | Oil Pump `oil_pump` | 225 | 0 | 21 | 500 | 0 | 1 | - | - |  |
| none: two SCVs | Ore Drill `ore_drill` | 100 | 0 | 15 | 250 | 0 | 1 | - | - |  |
| Barracks | Archery Hall `archer_range` | 150 | 0 | 46 | 1000 | 0 | 1 | - | - |  |
| Engineering Bay | War College `counting_house` | 125 | 0 | 25 | 850 | 0 | 1 | - | - |  |
| Bunker | Safehouse `safehouse` | 100 | 0 | 29 | 400 | 0 | 1 | - | - | On the shelf: nobody can build it for now. |
| Ghost Academy | Gun Locker `gun_locker` | 150 | 50 | 29 | 1250 | 0 | 1 | - | ore, oil, time, health | On the shelf: nobody can build it for now. |
| Missile Turret | Guard Tower `guard_tower` | 100 | 0 | 18 | 250 | 0 | 0 | 12 x2, 0.61 s, range 7 (air) | - | On the shelf: nobody can build it for now. |
| Factory | Motor Pool `motor_pool` | 150 | 100 | 43 | 1250 | 0 | 1 | - | ore, oil, time, health, armor |  |
| Armory | Smelter `smelter` | 150 | 50 | 46 | 750 | 0 | 1 | - | - | On the shelf: nobody can build it for now. |
| Starport | Sky Yard `drill_yard` | 150 | 100 | 36 | 1300 | 0 | 1 | - | - |  |
| Fusion Core | Vault `vault` | 150 | 150 | 46 | 750 | 0 | 1 | - | ore, oil, time | On the shelf: nobody can build it for now. |

## Beasts: units

| Theirs | Ours | Ore | Oil | Army | Time | Health | Shield | Armor | Speed | Weapon | Read | Why different |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Drone | Ore Beetle `ore_beetle` | 50 | 0 | 1 | 12 | 40 | 0 | 0 | 3.94 | - | - | On the shelf: nobody can build it for now. Mines at 0.35 of its speed near a hall: see The economy |
| Overlord | Blowfly `blowfly` | 100 | 0 | 0 | 18 | 200 | 0 | 0 | 0.9 | - | - | Out of the game; nobody can make one |
| Zergling | Dire Wolf `wolf` | 25 | 0 | 0.5 | 17 | 35 | 0 | 0 | 4.13 | 5, 0.497 s, range 0.1 | speed, cooldown |  |
| Baneling | Puffer `puffer` | 25 | 25 | 0.5 | 14 | 30 | 0 | 0 | 3.5 | 16 +19 light +64 structure, 0.6 s, range 0.25 | ore, oil, time, army, health, speed |  |
| Roach | Snapper `snapper` | 75 | 25 | 2 | 19 | 145 | 0 | 1 | 3.15 | 16, 1.43 s, range 4 | - |  |
| Roach | Snapper `snapper_set` | 75 | 25 | 2 | 19 | 145 | 0 | 1 | 3.15 | - | - |  |
| Ravager | Bile Toad `toad` | 100 | 100 | 3 | 12 | 120 | 0 | 1 | 3.85 | 16, 1.14 s, range 6 | - |  |
| Hydralisk | Quillback `quillback` | 100 | 50 | 2 | 24 | 90 | 0 | 0 | 3.15 | 12, 0.59 s, range 5 | - |  |
| Lurker | Burrower `croc` | 150 | 150 | 3 | 18 | 190 | 0 | 1 | 4.13 | - | health, armor |  |
| Lurker | Burrower `croc_set` | 150 | 150 | 3 | 18 | 190 | 0 | 1 | 4.13 | 20 +10 armored, 1.43 s, range 8 | damage |  |
| Queen | Nurse Bee `nurse` | 175 | 0 | 2 | 36 | 175 | 0 | 1 | 2.62 (1.31) | 4 x2, 0.71 s, range 5<br>9, 0.71 s, range 7 (air) | ore, health | We have no creep: she walks twice as fast, and begins with 50 energy instead of 25 |
| Infestor | Sporecap `sporecap` | 100 | 150 | 2 | 36 | 90 | 0 | 0 | 3.15 | - | - |  |
| Swarm Host | Brood Nest `nest` | 100 | 75 | 3 | 29 | 160 | 0 | 1 | 3.15 | - | - |  |
| Locust | Locust `locust` | 0 | 0 | 0 | 1 | 50 | 0 | 0 | 3.15 (2.62) | 10, 0.43 s, range 3 | - | We have no creep, on which theirs is 40% faster |
| Ultralisk | Rhino `rhino` | 275 | 200 | 6 | 39 | 500 | 0 | 2 | 4.13 | 35, 0.61 s, range 1 | ore, oil, army |  |
| Mutalisk | Glaive Bat `bat` | 100 | 100 | 2 | 24 | 120 | 0 | 0 | 5.6 | 9, 1.09 s, range 3 | - |  |
| Corruptor | Blightwing `blightwing` | 150 | 100 | 2 | 29 | 200 | 0 | 2 | 4.72 | 14 +6 massive, 1.36 s, range 6 (air) | - |  |
| Brood Lord | Brood Moth `moth` | 150 | 150 | 4 | 24 | 225 | 0 | 1 | 2.24 | 20, 1.79 s, range 10 | speed |  |
| Broodling | Mothling `mothling` | 0 | 0 | 0 | 1 | 30 | 0 | 0 | 5.37 | 4, 0.46 s, range 0.1 | - |  |
| Viper | Bloodsucker `mosquito` | 100 | 200 | 3 | 29 | 150 | 0 | 1 | 4.13 | - | - |  |
| Overseer | Gazer `gazer` | 100 (150) | 50 | 0 | 21 (30) | 200 | 0 | 1 | 2.62 | - | - | Theirs is an Overlord (100 ore, 18 s) and its change (50/50, 12 s). Ours hatches directly: half of the Overlord's ore was for supply, which we do not have |
| Changeling | Impostor `changeling` | 0 | 0 | 0 | 1 | 5 | 0 | 0 | 3.15 | - | - |  |
| Infested Terran | Sporeling `sporeling` | 0 | 0 | 0 | 1 | 75 | 0 | 0 | 1.31 | 12, 1.14 s, range 5 | - |  |
| Dehaka | Pack Alpha `pack_alpha` | 0 | 0 | 0 | 45 | 650 | 0 | 2 | 3.94 | 45 +15 armored, 0.9 s, range 1.2 | - | The hero, our own numbers |

## Beasts: houses

| Theirs | Ours | Ore | Oil | Time | Health | Shield | Armor | Weapon | Read | Why different |
|---|---|---|---|---|---|---|---|---|---|---|
| Hatchery | Great Den `great_den` | 275 | 0 | 71 | 1500 | 0 | 1 | - | ore, health | Houses of the Beasts are without the Drone they cost in StarCraft II (50 ore): ours spend no worker |
| Extractor | Bile Pump `bile_pump` | 175 | 0 | 21 | 500 | 0 | 1 | - | - |  |
| none: two Drones | Gnawer `gnawer` | 100 | 0 | 15 | 250 | 0 | 1 | - | - |  |
| Spawning Pool | Brood Pit `brood_pit` | 200 | 0 | 46 | 1000 | 0 | 1 | - | - | On the shelf: nobody can build it for now. |
| Evolution Chamber | Bone Altar `bone_altar` | 75 | 0 | 25 | 750 | 0 | 1 | - | - |  |
| Baneling Nest | Puffer Pit `puffer_pit` | 100 | 50 | 43 | 850 | 0 | 1 | - | - | On the shelf: nobody can build it for now. |
| Roach Warren | Warren `warren` | 150 | 0 | 39 | 850 | 0 | 1 | - | - | On the shelf: nobody can build it for now. |
| Hydralisk Den | Kennel `kennel` | 100 | 100 | 29 | 850 | 0 | 1 | - | - | On the shelf: nobody can build it for now. |
| Infestation Pit | Milk Den `milk_den` | 100 | 100 | 36 | 850 | 0 | 1 | - | - | On the shelf: nobody can build it for now. |
| Spire | Flue `flue` | 150 | 150 | 66 | 850 | 0 | 1 | - | ore, oil, time, health | On the shelf: nobody can build it for now. |
| Ultralisk Cavern | Rhino Cavern `tunnel_worm` | 150 | 200 | 46 | 850 | 0 | 1 | - | - | On the shelf: nobody can build it for now. |
| Spine Crawler | Whip Worm `whip_worm` | 100 | 0 | 36 | 300 | 0 | 2 | 25 +5 armored, 1.32 s, range 7 | - | On the shelf: nobody can build it for now. |
| Spore Crawler | Dart Nest `drill_nest` | 75 | 0 | 21 | 400 | 0 | 1 | 20 +10 bio, 0.61 s, range 7 (air) | damage | On the shelf: nobody can build it for now. |

## Plants: units

| Theirs | Ours | Ore | Oil | Army | Time | Health | Shield | Armor | Speed | Weapon | Read | Why different |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Probe | Root Mole `root_mole` | 50 | 0 | 1 | 12 | 20 | 20 | 0 | 3.94 | - | - | On the shelf: nobody can build it for now. Mines at 0.35 of its speed near a hall: see The economy |
| Zealot | Thornblade `thornblade` | 100 | 0 | 2 | 20 | 100 | 50 | 1 | 3.15 | 8 x2, 0.86 s, range 0.1 | speed, range, cooldown |  |
| Stalker | Bramble Strider `bramble` | 125 | 50 | 2 | 23 | 80 | 80 | 1 | 4.13 | 13 +5 armored, 1.34 s, range 6 | - |  |
| Sentry | Bulb Ward `bulb` | 50 | 100 | 2 | 23 | 40 | 40 | 1 | 3.15 | 6, 0.71 s, range 5 | - |  |
| Adept | Glaive Fern `glaive_fern` | 100 | 25 | 2 | 20 | 70 | 70 | 1 | 3.5 | 10 +12 light, 1.61 s, range 4 | - |  |
| Adept Shade | Shade `fern_shade` | 0 | 0 | 0 | 1 | 70 | 0 | 0 | 4.7 | - | - |  |
| High Templar | Sporecaller `sporecaller` | 50 | 150 | 2 | 32 | 40 | 40 | 0 | 2.82 | 4, 1.25 s, range 6 | - |  |
| Dark Templar | Nightthorn `nightthorn` | 125 | 125 | 2 | 32 | 40 | 80 | 1 | 3.94 | 45, 1.21 s, range 0.1 | - |  |
| Immortal | Ironbark `ironbark` | 250 | 100 | 4 | 39 | 200 | 100 | 1 | 3.15 | 20 +30 armored, 1.14 s, range 6 | ore, oil, range, cooldown |  |
| Colossus | Sun Reed `sun_reed` | 300 | 200 | 6 | 54 | 200 | 150 | 1 | 3.15 | 10 +5 light x2, 1.07 s, range 7 | damage |  |
| Disruptor | Burstpod `burstpod` | 150 | 150 | 3 | 36 | 100 | 100 | 1 | 3.15 | - | ore, oil, army, health, shield, armor |  |
| Archon | Elder Bloom `elder_bloom` | 100 | 300 | 4 | 9 | 10 | 350 | 0 | 3.94 | 25 +10 bio, 1.25 s, range 3 | - | Price is that of two Sporecallers |
| Observer | Watchpod `watchpod` | 25 | 75 | 1 | 21 | 40 | 30 | 0 | 2.63 | - | - |  |
| Observer | Watchpod `watchpod_set` | 25 | 75 | 1 | 21 | 40 | 30 | 0 | 2.63 | - | - |  |
| Warp Prism | Seed Gate `seed_gate` | 250 | 0 | 2 | 36 | 80 | 100 | 0 | 4.13 | - | - |  |
| Warp Prism | Seed Gate `seed_gate_set` | 250 | 0 | 2 | 36 | 80 | 100 | 0 | 4.13 | - | - |  |
| Phoenix | Kite Bloom `kite_bloom` | 150 | 100 | 2 | 25 | 120 | 60 | 0 | 5.95 | 5 +5 light x2, 0.79 s, range 5 (air) | - |  |
| Void Ray | Dew Lens `dew_lens` | 250 | 150 | 4 | 43 | 150 | 100 | 0 | 3.85 | 6 +4 armored, 0.36 s, range 6 | ore, oil, army, time, health, shield, speed, range, cooldown |  |
| Oracle | Snapvine `snapvine` | 150 | 150 | 3 | 37 | 100 | 60 | 0 | 5.6 | 15 +7 light, 0.61 s, range 4 | ore, oil, army, time, health, shield, armor, speed |  |
| Tempest | Storm Lotus `storm_lotus` | 250 | 175 | 4 | 43 | 200 | 100 | 2 | 3.15 | 40, 2.36 s, range 10<br>30 +22 massive, 2.36 s, range 13 (air) | ore, oil, army, time, health, shield, armor, speed, range, cooldown |  |
| Carrier | Pollen Mother `pollen_mother` | 350 | 250 | 6 | 64 | 300 | 150 | 2 | 2.62 | 5 x2 x8, 2.14 s, range 8 | ore, oil, army, time, health, shield, armor, speed | Always 8 drones, which cannot be shot |
| Mothership | Canopy Ark `canopy_ark` | 400 | 400 | 8 | 79 | 350 | 350 | 2 | 2.25 | 6 x6, 1.58 s, range 7 | ore, oil, army, health, shield, speed | Canopy is cast, not always on |

## Plants: houses

| Theirs | Ours | Ore | Oil | Time | Health | Shield | Armor | Weapon | Read | Why different |
|---|---|---|---|---|---|---|---|---|---|---|
| Nexus | Bloomwood `bloomwood` | 400 | 0 | 71 | 1000 | 1000 | 1 | - | - |  |
| Pylon | Glass Bud `glass_bud` | 0 (100) | 0 | 18 | 200 | 200 | 1 | - | - | No supply; comes only from Seed a Field |
| Assimilator | Sap Tap `sap_tap` | 225 | 0 | 21 | 300 | 300 | 1 | - | - |  |
| none: two Probes | Ore Root `ore_root` | 100 | 0 | 15 | 150 | 100 | 1 | - | - |  |
| Gateway | Bower `bower` | 150 | 0 | 46 | 500 | 500 | 1 | - | - |  |
| Forge | Spore House `spore_house` | 150 | 0 | 32 | 400 | 400 | 1 | - | - |  |
| Cybernetics Core | Lattice `lattice` | 150 | 0 | 36 | 550 | 550 | 1 | - | - | On the shelf: nobody can build it for now. |
| Photon Cannon | Pitcher `pitcher_pit` | 150 | 0 | 29 | 150 | 150 | 1 | 20, 0.89 s, range 7 | - | On the shelf: nobody can build it for now. |
| Shield Battery | Dew Still `dew_still` | 100 | 0 | 29 | 200 | 200 | 1 | - | health, shield | On the shelf: nobody can build it for now. |
| Robotics Facility | Loom `loom` | 150 | 100 | 46 | 450 | 450 | 1 | - | ore, oil, time, health, shield |  |
| Stargate | Ring Dock `ring_dock` | 150 | 150 | 43 | 600 | 600 | 1 | - | - |  |
| Twilight Council | Mirror Court `mirror_court` | 150 | 100 | 36 | 500 | 500 | 1 | - | - | On the shelf: nobody can build it for now. |
| Templar Archives | Recall Lotus `recall_lotus` | 150 | 200 | 36 | 500 | 500 | 1 | - | - | On the shelf: nobody can build it for now. |
| Dark Shrine | Halo Shrine `halo_shrine` | 150 | 150 | 71 | 500 | 500 | 1 | - | - | On the shelf: nobody can build it for now. |
| Robotics Bay | Sundial `sundial` | 150 | 150 | 46 | 500 | 500 | 1 | - | - | On the shelf: nobody can build it for now. |
| Fleet Beacon | First Light `first_light` | 300 | 200 | 43 | 500 | 500 | 1 | - | - | On the shelf: nobody can build it for now. |

## Upgrades

| Ours | Ore/oil | Seconds | Read | Why different |
|---|---|---|---|---|
| Human Weapons `h_attack` | 100/100, 150/150, 200/200 | 114, 135.5, 157 | cost | One line for all weapons. Infantry's price; their vehicles and ships pay more |
| Human Plating `h_armor` | 100/100, 150/150, 200/200 | 114, 135.5, 157 | cost | One line for all. Infantry's price |
| Heavy Works `h_heavy` | 150/150 | 60 | - | Ours: in place of Armory and Fusion Core |
| Watch Drills `h_range` | 100/100 | 57 | cost, time | On the shelf |
| Stim `stim` | 100/100 | 100 | - |  |
| Long Coats `long_coats` | 100/100 | 79 | - |  |
| Tar Shells `concussive` | 50/50 | 43 | - |  |
| Veil `veil` | 150/150 | 86 | - |  |
| Blue Flame `blue_flame` | 100/100 | 79 | - |  |
| Quick Claws `quick_mines` | 75/75 | 79 | - |  |
| Servos `servos` | 100/100 | 79 | - |  |
| Fast Rotors `fast_rotors` | 125/125 | 79 | cost, time |  |
| Long Barrels `big_guns` | 150/150 | 79 | cost, time | Ours lets it be set 2 farther off; theirs 3, if the source is right |
| Beast Claws `b_attack` | 100/100, 150/150, 200/200 | 114, 135.5, 157 | - | One line for all weapons, theirs has three |
| Beast Hide `b_armor` | 150/150, 200/200, 250/250 | 114, 135.5, 157 | cost | One line for all, theirs has ground and air apart |
| Deep Den `hive1` | 200/150 | 80 | - | Theirs 150/100, 57 s. With it the Hydralisk Den, Infestation Pit and Spire, which we do not build any more |
| Ancient Den `hive2` | 300/300 | 115 | - | Theirs 200/150, 71 s. With it the Ultralisk Cavern |
| Bigger Wings `fly_speed` | 75/75 | 43 | - |  |
| Long Legs `wolf_speed` | 100/100 | 79 | - |  |
| Rage `wolf_rage` | 200/200 | 93 | - |  |
| Rolling `puffer_roll` | 100/100 | 71 | cost, time |  |
| Wet Shells `snapper_speed` | 100/100 | 79 | - |  |
| Long Quills `quill_range` | 100/100 | 71 | - |  |
| Strong Legs `quill_speed` | 100/100 | 64 | - |  |
| Long Spines `croc_range` | 150/150 | 57 | - |  |
| Sharp Glaives `bat_speed` | 100/100 | 71 | - | Ours: they have none like it |
| Horn Plating `plating` | 150/150 | 79 | cost, time |  |
| Plant Thorns `p_attack` | 100/100, 150/150, 200/200 | 121.6, 144.6, 167.6 | time | One line for all weapons, theirs has ground and air apart |
| Plant Bark `p_armor` | 100/100, 150/150, 200/200 | 121.6, 144.6, 167.6 | cost, time | One line for all |
| Dew Skin `p_shield` | 150/150, 225/225, 300/300 | 121.6, 144.6, 167.6 | cost of the first, time |  |
| Old Growth `p_old` | 150/150 | 60 | - | Ours: in place of Robotics Bay and Fleet Beacon |
| Fast Growth `fast_growth` | 50/50 | 100 | - |  |
| Charge `charge` | 100/100 | 100 | - |  |
| Blink `blink` | 150/150 | 121 | - |  |
| Double Glaives `fern_glaives` | 100/100 | 100 | - |  |
| Spore Storm `storm` | 200/200 | 79 | all |  |
| Shadow Step `dark_blink` | 100/100 | 100 | - |  |
| Long Reeds `long_reeds` | 150/150 | 100 | - |  |
| Sharper Teeth `hunger_attack` | 100/100, 150/150, 200/200 | 114, 135.5, 157 | - |  |
| Black Hide `hunger_armor` | 150/150, 200/200, 250/250 | 114, 135.5, 157 | - |  |
| Long Legs `hunger_legs` | 100/100 | 79 | - |  |
| Old Shells `hunger_shells` | 100/100 | 64 | - |  |
| Long Quills `hunger_reach` | 100/100 | 64 | - |  |
| Long Spines `hunger_spines` | 150/150 | 57 | - |  |
| Horn Plating `hunger_plates` | 150/150 | 79 | - |  |

## Abilities

| Ours | Energy | Wait | Range | Lasts or takes | Damage | Ore/oil | Read | Why different |
|---|---|---|---|---|---|---|---|---|
| Stim `stim` | - | 1 | - | 11 | - | - | - |  |
| Stim `stim_heavy` | - | 1 | - | 11 | - | - | - |  |
| Blast Charge `blast_charge` | - | 14 | 5 | - | 5 | - | - |  |
| Cloak `cloak` | 25 | - | - | - | - | - | - |  |
| Cloak `cloak_ship` | 25 | - | - | - | - | - | - |  |
| Steady Shot `snipe` | 50 | - | 10 | - | 130 | - | damage, energy, range |  |
| Blackout `blackout` | 75 | - | 10 | - | - | - | - |  |
| Nuke `nuke` | - | 120 | 12 | - | 300 | 100/100 | - | Needs no building to arm it; 120 s of waiting instead |
| Flamer Mode `to_flamer` | - | - | - | 2.9 | - | - | - |  |
| Buggy Mode `to_buggy` | - | - | - | 2.9 | - | - | - |  |
| Burrow `burrow_mine` | - | - | - | 2.1 | - | - | - |  |
| Unburrow `unburrow_mine` | - | - | - | 0.7 | - | - | - |  |
| Siege Mode `siege` | - | - | - | 2.7 | - | - | - |  |
| Drive `unsiege` | - | - | - | 2.7 | - | - | - |  |
| Lock On `lock_on` | - | 4.3 | 7 | 14 | 400 | - | range, wait, time |  |
| Barrage `barrage` | - | 50 | 7 | - | 500 | - | - | The Strike Cannons of an older patch |
| Land `land` | - | - | - | 1.6 | - | - | - |  |
| Lift Off `lift_off` | - | - | - | 1.6 | - | - | - |  |
| Load `load` | - | - | 1 | - | - | - | - |  |
| Unload `unload` | - | - | 1 | - | - | - | - |  |
| Boost `boost` | - | 14 | - | 3 | - | - | - |  |
| Defender Mode `defend` | - | - | 10 | 2.9 | - | - | - |  |
| Fighter Mode `undefend` | - | - | - | 1.1 | - | - | - |  |
| Auto-gun `autogun` | 50 | - | 2 | 10 | - | - | - |  |
| Jam `jam` | 75 | - | 9 | 8 | - | - | - |  |
| Corrode `corrode` | 75 | - | 10 | 21 | - | - | - |  |
| Great Cannon `yamato` | - | 71 | 10 | - | 240 | - | - |  |
| Far Jump `jump` | - | 71 | anywhere | - | - | - | - | 3 s of charging, in which it can be hurt |
| Become a Puffer `to_puffer` | - | - | - | - | - | 25/25 | - |  |
| Burrow `burrow_snapper` | - | - | - | 0.8 | - | - | - |  |
| Unburrow `unburrow_snapper` | - | - | - | 0.4 | - | - | - |  |
| Become a Bile Toad `to_toad` | - | - | - | - | - | 25/75 | - |  |
| Bile `bile` | - | 7 | 9 | - | 60 | - | - |  |
| Become a Burrower `to_croc` | - | - | - | - | - | 50/100 | - |  |
| Burrow `burrow_croc` | - | - | - | 2 | - | - | - |  |
| Unburrow `unburrow_croc` | - | - | - | 0.8 | - | - | - |  |
| Transfuse `transfuse` | 50 | - | 7 | - | - | - | - |  |
| Fungus `fungus` | 75 | - | 10 | 2.9 | 30 | - | - | Holds, theirs only slows |
| Dominate `dominate` | 100 | - | 9 | - | - | - | - |  |
| Sprout `sprout` | 25 | - | 7 | 21 | - | - | - | The Infested Terran of older patches |
| Hatch `hatch` | - | 43 | anywhere | 18 | - | - | - | Locusts walk, theirs fly for a while |
| Caustic Spray `caustic` | - | 32 | 6 | - | - | - | - |  |
| Become a Brood Moth `to_moth` | - | - | - | - | - | 150/150 | - |  |
| Abduct `abduct` | 75 | - | 9 | - | - | - | - |  |
| Murk `murk` | 100 | - | 10 | 6 | - | - | - |  |
| Plague `plague` | 125 | - | 8 | 7 | 120 | - | - |  |
| Drink `drink` | - | 1 | 7 | - | - | - | - |  |
| Impostor `impostor` | 50 | - | 2 | 107 | - | - | - |  |
| Gum `gum` | 125 | - | 9 | 21 | - | - | - |  |
| Leap `leap` | - | 10 | 9 | - | 60 | - | - | Our hero's |
| Roar `roar` | 25 | 20 | - | 3 | - | - | - | Our hero's |
| Devour `devour` | 50 | 30 | 1.5 | - | 400 | - | - | Our hero's |
| Blink `blink` | - | 7 | 8 | - | - | - | - |  |
| Shadow Step `blink_dark` | - | 14 | 5 | - | - | - | - |  |
| Ward `ward` | 75 | - | - | 11 | - | - | - | 12.9 s since 5.0.12 by one report; not taken |
| Wall `wall_in` | 50 | - | 9 | 11 | - | - | - |  |
| Mirage `mirage` | 75 | - | 7 | 43 | - | - | - | Two copies of an ally; theirs makes any kind |
| Shade `shade` | - | 11 | 35 | 7 | - | - | - |  |
| Spore Storm `storm` | 75 | 1.4 | 8 | 6 | 110 | - | all | 5.0.17: 110 over 6 s. Before, ours was the old 80 over 3 s |
| Backfire `backfire` | 50 | - | 10 | - | - | - | - |  |
| Merge `merge` | - | - | - | - | - | - | - |  |
| Burst `nova_ball` | - | 21 | 13 | 2 | 145 | - | - | Flies to a place, is not steered |
| Watch Mode `watch` | - | - | - | 0.7 | - | - | - |  |
| Move Mode `unwatch` | - | - | - | 0.7 | - | - | - |  |
| Rooted Mode `phase` | - | - | - | 1.4 | - | - | - |  |
| Flight Mode `unphase` | - | - | - | 1.4 | - | - | - |  |
| Lift `lift` | 50 | - | 4 | - | - | - | - |  |
| Align `align` | - | 43 | - | 14 | - | - | - |  |
| Reveal `reveal` | 25 | 10 | 12 | 15 | - | - | - |  |
| Stasis Trap `stasis` | 50 | - | 5 | 21 | - | - | life |  |
| Canopy `canopy` | - | 50 | - | 20 | - | - | - | Cast; theirs is always on |
| Time Warp `timewarp` | 100 | - | 9 | 7 | - | - | - |  |
| Recall `recall` | 50 | 89 | anywhere | - | - | - | - |  |
| Scan `scan` | 50 | - | anywhere | 9 | - | - | - |  |
| Toll of Stone `toll_stone` | - | 20 | - | 5 | - | - | - |  |
| Toll of Mending `toll_mend` | - | 20 | - | 8 | - | - | - |  |
| Toll of Calling `toll_call` | - | 20 | - | - | - | - | - |  |
| Burrow `burrow_lurk` | - | - | - | 2 | - | - | - |  |
| Unburrow `unburrow_lurk` | - | - | - | 0.8 | - | - | - |  |
| Pounce `hunt_pounce` | - | 6 | 11 | - | 60 | - | - |  |
| Pack Leap `pack_leap` | - | 7 | 7 | - | 15 | - | - |  |
