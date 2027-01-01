# Units, held against their originals

The numbers are those of `data/units.json` (cells, seconds at Faster), one line per unit: original, ours, what it costs, what differs. Change a number there and here. How the abilities behave is in `tests/kits/`, a test or more for each.

They were held against multiplayer of patch 5.0 (5.0.11 to 5.0.14, which disagree with one another) mostly from memory: Liquipedia and the wiki could not be opened from the session that did it. A search confirmed the Burrower's range 8, +2 and 150/150 for it, and that Dominate cannot take a hero. Of the rest these are the least certain: the Rover's body and price, the Ark's, Blackout's radius 1.5 and whether it takes all energy, the starting energies, and research times.


## Humans

| Original | Ours | Cost | Supply | Time | Health, armor | Speed | Weapon | Abilities | Differs |
|---|---|---|---|---|---|---|---|---|---|
| SCV | Mechanic | 50/0 | 1 | 12 | 45 | 3.94 | 5, 1.07 s, range 0.1 | - | Repairs by itself if told to |
| Marine | Archer | 50/0 | 1 | 18 | 45 | 3.15 | 6, 0.61 s, range 5 | Stim |  |
| Marauder | Sapper | 100/25 | 2 | 21 | 125, 1 | 3.15 | 10 +10 armored, 1.07 s, range 6 | Stim |  |
| Reaper | Raider | 50/50 | 1 | 32 | 60 | 5.25 | 4 x2, 0.79 s, range 5 | Blast Charge | Charge goes off after 2 s; it does not push its own side |
| Ghost | Marksman | 150/125 | 3 | 29 | 125 | 3.94 | 10 +10 light, 1.07 s, range 6 | Cloak, Steady Shot, Blackout, Nuke | Nuke has no building to arm it: 100/100 and 120 s of waiting instead |
| Hellion | Buggy | 100/0 | 2 | 21 | 90 | 5.95 | 8 +6 light, 1.79 s, range 5 | - |  |
| Hellbat | Flamer | 100/0 | 2 | 21 | 135 | 3.15 | 18, 1.43 s, range 2 | - |  |
| Widow Mine | Snap Mine | 75/25 | 2 | 21 | 90 | 3.94 | set: 125 +35 shield, 28.6 s, range 5 | - | No aiming time before it fires. Splash is one ring of 40, not three |
| Siege Tank | Howitzer | 150/125 | 3 | 32 | 175, 1 | 3.15 | 15 +10 armored, 0.74 s, range 7<br>set: 40 +30 armored, 2.14 s, range 13 | - | Splash spares friends |
| Cyclone | Rover | 125/50 | 3 | 23 | 130, 1 | 4.13 | 11 +3 armored, 0.71 s, range 6 | Lock On | The Cyclone of 5.0.11 for Lock On, a cheaper body |
| Thor | Thunderer | 300/200 | 6 | 43 | 400, 2 | 2.62 | 30 x2, 0.91 s, range 7<br>6 +6 light x4, 2.14 s, range 10 (air) | Barrage | Has the old Strike Cannons (500, stuns). No switch to a high impact gun against flyers |
| Viking | Skyhawk | 125/75 | 2 | 30 | 135 | 3.85 | 10 +4 armored x2, 1.43 s, range 9<br>set: 12 +8 mech, 0.71 s, range 6 | - |  |
| Medivac | Ambulance | 100/100 | 2 | 30 | 150, 1 | 3.5 | - | Load, Unload, Boost | Lets everybody out at once, not one by one |
| Liberator | Bomber | 150/125 | 3 | 43 | 180 | 4.72 | 5 x2, 1.29 s, range 5<br>set: 75, 1.14 s, range 13 | - | Long Barrels lets it be set 2 farther off |
| Raven | Hacker | 100/150 | 2 | 34 | 140, 1 | 4.13 | - | Auto-gun, Jam, Corrode | Jam lasts 8 s |
| Banshee | Gunship | 150/100 | 3 | 43 | 140 | 3.85 | 12 x2, 0.89 s, range 6 | Cloak |  |
| Battlecruiser | Cruiser | 400/300 | 6 | 64 | 550, 3 | 2.62 | 8, 0.16 s, range 6<br>5, 0.16 s, range 6 (air) | Great Cannon, Far Jump | Far Jump takes 3 s; it can be hurt all the while |

## Beasts

| Original | Ours | Cost | Supply | Time | Health, armor | Speed | Weapon | Abilities | Differs |
|---|---|---|---|---|---|---|---|---|---|
| Drone | Ore Beetle | 50/0 | 1 | 12 | 40 | 3.94 | 5, 1.07 s, range 0.1 | - |  |
| Overlord | Blowfly | 100/0 | 0 | 18 | 200 | 0.9 | - | - | Carries nobody and drops no moss |
| Zergling | Dire Wolf | 25/0 | 0.5 | 17 | 35 | 4.13 | 5, 0.497 s, range 0.1 | - |  |
| Baneling | Puffer | 25/25 | 0.5 | 14 | 30 | 3.5 | 16 +19 light +64 structure, 0.6 s, range 0.25 | - | Does not go for structures unless told; idle, it waits for an order |
| Roach | Snapper | 75/25 | 2 | 19 | 145, 1 | 3.15 | 16, 1.43 s, range 4 | - | Digs in without research; cannot crawl under the ground |
| Ravager | Bile Toad | 100/100 | 3 | 12 | 120, 1 | 3.85 | 16, 1.14 s, range 6 | Bile | Bile lands after 2.5 s |
| Hydralisk | Quillback | 100/50 | 2 | 24 | 90 | 3.15 | 12, 0.59 s, range 5 | - |  |
| Lurker | Burrower | 150/150 | 3 | 18 | 190, 1 | 4.13 | set: 20 +10 armored, 1.43 s, range 8 | - |  |
| Queen | Nurse Bee | 150/0 | 2 | 36 | 175, 1 | 1.31 | 4 x2, 0.71 s, range 5<br>9, 0.71 s, range 7 (air) | Feed the Den, Moss Bulb, Transfuse |  |
| Infestor | Sporecap | 100/150 | 2 | 36 | 90 | 3.15 | - | Fungus, Dominate, Sprout | Fungus holds, not just slows. Sprout is the Infested Terran of older patches; no Microbial Shroud |
| Swarm Host | Brood Nest | 100/75 | 3 | 29 | 160, 1 | 3.15 | - | Hatch | Locusts cannot fly |
| Ultralisk | Rhino | 275/200 | 6 | 39 | 500, 2 | 4.13 | 35, 0.61 s, range 1 | - |  |
| Mutalisk | Glaive Bat | 100/100 | 2 | 24 | 120 | 5.6 | 9, 1.09 s, range 3 | - | Sharp Glaives is ours |
| Corruptor | Blightwing | 150/100 | 2 | 29 | 200, 2 | 4.72 | 14 +6 massive, 1.36 s, range 6 | Caustic Spray |  |
| Brood Lord | Brood Moth | 150/150 | 4 | 24 | 225, 1 | 1.97 | 20, 1.79 s, range 10 | - | Mothlings live 5 s |
| Viper | Bloodsucker | 100/200 | 3 | 29 | 150, 1 | 4.13 | - | Abduct, Murk, Plague, Drink | Yanks no units of the other player. Drinking never kills the house |
| Overseer | Gazer | 50/50 | 0 | 12 | 200, 1 | 2.62 | - | Impostor, Gum, Load, Unload | Carries 8, the job of the Overlord. Cannot stop to see farther |
| Dehaka | Pack Alpha | 0/0 | 0 | 45 | 650, 2 | 3.94 | 45 +15 armored, 0.9 s, range 1.2 | Leap, Roar, Devour | The hero, Dehaka's part: ours to define |

## Plants

| Original | Ours | Cost | Supply | Time | Health, armor | Speed | Weapon | Abilities | Differs |
|---|---|---|---|---|---|---|---|---|---|
| Probe | Root Mole | 50/0 | 1 | 12 | 20/20 | 3.94 | 5, 1.07 s, range 0.1 | - |  |
| Zealot | Thornblade | 100/0 | 2 | 20 | 100/50, 1 | 3.15 | 8 x2, 0.86 s, range 0.1 | - | Charge does no damage of its own |
| Stalker | Bramble Strider | 125/50 | 2 | 23 | 80/80, 1 | 4.13 | 13 +5 armored, 1.34 s, range 6 | Blink |  |
| Sentry | Bulb Ward | 50/100 | 2 | 23 | 40/40, 1 | 3.15 | 6, 0.71 s, range 5 | Ward, Wall, Mirage | Mirage copies one ally twice, it cannot make any kind it likes |
| Adept | Glaive Fern | 100/25 | 2 | 20 | 70/70, 1 | 3.5 | 10 +12 light, 1.61 s, range 4 | Shade |  |
| High Templar | Sporecaller | 50/150 | 2 | 32 | 40/40 | 2.82 | 4, 1.25 s, range 6 | Spore Storm, Backfire, Merge |  |
| Dark Templar | Nightthorn | 125/125 | 2 | 32 | 40/80, 1 | 3.94 | 45, 1.21 s, range 0.1 | Shadow Step, Merge |  |
| Immortal | Ironbark | 275/100 | 4 | 39 | 200/100, 1 | 3.15 | 20 +30 armored, 1.04 s, range 6 | - |  |
| Colossus | Sun Reed | 300/200 | 6 | 54 | 200/150, 1 | 3.15 | 10 +5 light x2, 1.07 s, range 7 | - |  |
| Disruptor | Burstpod | 150/150 | 3 | 36 | 100/100, 1 | 3.15 | - | Burst | The ball flies to a place, it is not steered; spares friends |
| Archon | Elder Bloom | 100/300 | 4 | 9 | 10/350 | 3.94 | 25 +10 bio, 1.25 s, range 3 | - |  |
| Observer | Watchpod | 25/75 | 1 | 21 | 40/30 | 2.63 | - | - |  |
| Warp Prism | Seed Gate | 250/0 | 2 | 36 | 80/100 | 4.13 | - | Load, Unload | Rooted, it can load and unload too |
| Phoenix | Kite Bloom | 150/100 | 2 | 25 | 120/60 | 5.95 | 5 +5 light x2, 0.79 s, range 5 | Lift | Range is not upgraded |
| Void Ray | Dew Lens | 200/150 | 4 | 38 | 150/100 | 3.85 | 6 +4 armored, 0.36 s, range 6 | Align |  |
| Oracle | Snapvine | 150/150 | 3 | 37 | 100/60 | 5.6 | 15 +7 light, 0.61 s, range 4 | Reveal, Stasis Trap | Beam costs no energy. Trap is no body one could shoot, it only runs out after 170 s |
| Tempest | Storm Lotus | 250/175 | 5 | 43 | 200/100, 2 | 3.15 | 40, 2.36 s, range 10<br>30 +22 massive, 2.36 s, range 13 (air) | - |  |
| Carrier | Pollen Mother | 350/250 | 6 | 64 | 300/150, 2 | 2.62 | 5 x2, 2.14 s, range 8 | - | Drones cannot be shot and are always 8 |
| Mothership | Canopy Ark | 400/400 | 8 | 79 | 350/350, 2 | 2.62 | 6 x6, 1.58 s, range 7 | Canopy, Time Warp, Recall | Canopy is cast (20 s in 50), not always on; bigger body and price than after 5.0.12 |

## Different on purpose

- **No friendly fire by accident.** No splash and no area hurts one's own side or the other player: not the Howitzer, nor storms, nukes, bile or the Burstpod's ball. In a mission for two it would only spoil the fun. On purpose one can attack anybody: docs/sim.md, Shooting at one's own side. Walls still stop everybody.
- **One line of upgrades per people** for weapons and one for armor, instead of ground, air, melee and range apart. Steps are a tenth of the damage, rounded, and the bonus grows the same way.
- **Modes and tech**: the dens' tiers are upgrades of the player (`hive1`, `hive2`), so a lost den does not take them away. Bowers grow units from the start; Fast Growth makes them ready sooner. Growing takes 3.6 s in any field.
- **Warping near a hall**: the Gardener's rule, near any finished hall of the two players.
- **Lairs, orbitals, reactors and tech labs** do not exist as buildings; two at a time and Loaders stand for them.
- **Loaders**: two at once, about 225 ore in 64 s together, what one MULE brings.
- **Called units and powers** cost no supply, and nobody counts as lost when their time is up.
- **The guard, the hero, moss and pods** are ours; see below.
- A Mechanic that is told to repairs what is damaged near it; an Ambulance heals and a Rover locks on by itself unless told not to (`auto`).

## Are the rules of our own strong and clear?

| Rule | Verdict |
|---|---|
| Drop pods at the rally point | Strong and clear. They land anywhere, also in the dark: worth a limit once missions are played |
| Two at a time in Archery Halls | Clear. Only infantry, so the Marshal's machines are no faster than others' |
| Structures mend themselves | Clear, but weak beside Mechanics that repair by themselves; good as comfort |
| Hero, 45 s after he falls | Strong. A level needs 12 supply of kills times his level, 540 in all for level 10: about a whole mission |
| Twice the larvae | Strong. They also grow 60% faster, which is now said |
| Guard that saves the dying | The strongest of all: 100 shield a minute for every unit, also on 1 health. Clear as soon as it is seen |
| Twice the starting energy | Clear, and good for storms at once |
| Gunships, Wolves, Stampede, Daybreak | Clear. Daybreak does some 200 a second for 60 s: the best of the twelve by far |
| Shelling, Sunstrike | Six in ten shells find somebody, so they are worth 1000 and 500 at most. Sunstrike comes every 60 s, that is fair |
| Bile Rain, First Beam | Clear. First Beam kills all but the greatest |
| Moss Bloom | Weak for its text until beasts hold a front; it heals 150 and comes every 60 s, that helps |
| Seed a Field | Clear, and the Gardener's best trick: an army anywhere we see |

## Still missing

Small enough for a later turn, most wanted first:

- Idle units that are hit by somebody they cannot hit or see do not run away, and those beside one who is hit do not come to help unless the foe is in their look.
- Burrowing for all beasts, crawling Snappers; moving towers of beasts; Blowflies that carry and drop moss.
- Lifting off human houses, lowering cellars, salvage of the Safehouse, orders to those inside it (stim).
- The Thunderer's second gun against flyers; the Snapvine's beam that is switched on for energy.
- Passengers one by one, and picking up while flying past. The rally point on a transport.
- An overcharge for the Dew Still, recall at the Bloomwood.
- Moss that dries up slowly, not at once.
- Loaders that dig at a place another worker is at.
