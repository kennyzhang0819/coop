# Units, held against their originals

What differs in how they behave, one line per unit. **Their numbers, beside StarCraft II's, are in [values.md](values.md).** How the abilities behave is in `tests/kits/`, a test or more for each.

## Humans

| Original | Ours | Abilities | Differs |
|---|---|---|---|
| SCV | Mechanic | - | Mines by itself; repairs and builds nothing |
| Marine | Archer | Stim |  |
| Marauder | Sapper | Stim |  |
| Reaper | Raider | Blast Charge | Charge goes off after 2 s; it does not push its own side |
| Ghost | Marksman | Cloak, Steady Shot, Blackout, Nuke | Nuke has no building to arm it: 100/100 and 120 s of waiting instead |
| Hellion | Buggy | - |  |
| Hellbat | Flamer | - |  |
| Widow Mine | Snap Mine | - | No aiming time before it fires. Splash is one ring of 40, not three |
| Siege Tank | Howitzer | - | Splash spares friends |
| Cyclone | Rover | Lock On | The Cyclone of 5.0.11, to which 5.0.14 went back |
| Thor | Thunderer | Barrage | Has the old Strike Cannons (500, stuns). No switch to a high impact gun against flyers |
| Viking | Skyhawk | - |  |
| Medivac | Ambulance | Load, Unload, Boost | Lets everybody out at once, not one by one |
| Liberator | Bomber | - | Long Barrels lets it be set 2 farther off |
| Raven | Hacker | Auto-gun, Jam, Corrode | Jam lasts 8 s |
| Banshee | Gunship | Cloak |  |
| Battlecruiser | Cruiser | Great Cannon, Far Jump | Far Jump takes 3 s; it can be hurt all the while |

## Beasts

| Original | Ours | Abilities | Differs |
|---|---|---|---|
| Drone | Ore Beetle | - |  |
| Overlord | Blowfly | - | Gone from the game with supply: nobody makes one, only the body is left |
| Zergling | Dire Wolf | - |  |
| Baneling | Puffer | - | Does not go for structures unless told; idle, it waits for an order |
| Roach | Snapper | - | Digs in without research; cannot crawl under the ground |
| Ravager | Bile Toad | Bile | Bile lands after 2.5 s |
| Hydralisk | Quillback | - |  |
| Lurker | Burrower | - |  |
| Queen | Nurse Bee | Transfuse | No creep in this game (the owner, 1 January 2027): she walks twice as fast and begins with the energy for one Transfuse |
| Infestor | Sporecap | Fungus, Dominate, Sprout | Fungus holds, not just slows. Sprout is the Infested Terran of older patches; no Microbial Shroud |
| Swarm Host | Brood Nest | Hatch | Locusts cannot fly |
| Ultralisk | Rhino | - |  |
| Mutalisk | Glaive Bat | - | Sharp Glaives is ours |
| Corruptor | Blightwing | Caustic Spray |  |
| Brood Lord | Brood Moth | - | Mothlings live 5 s |
| Viper | Bloodsucker | Abduct, Murk, Plague, Drink | Yanks no units of the other player. Drinking never kills the house |
| Overseer | Gazer | Impostor, Gum, Load, Unload | Straight from a larva, once the den is a Deep Den. Carries 8, the job of the Overlord. Cannot stop to see farther |
| Dehaka | Pack Alpha | Leap, Roar, Devour | The hero, Dehaka's part: ours to define |

## Plants

| Original | Ours | Abilities | Differs |
|---|---|---|---|
| Probe | Root Mole | - |  |
| Zealot | Thornblade | - | Charge does no damage of its own |
| Stalker | Bramble Strider | Blink |  |
| Sentry | Bulb Ward | Ward, Wall, Mirage | Mirage copies one ally twice, it cannot make any kind it likes |
| Adept | Glaive Fern | Shade |  |
| High Templar | Sporecaller | Spore Storm, Backfire, Merge |  |
| Dark Templar | Nightthorn | Shadow Step, Merge |  |
| Immortal | Ironbark | - |  |
| Colossus | Sun Reed | - |  |
| Disruptor | Burstpod | Burst | The ball flies to a place, it is not steered; spares friends |
| Archon | Elder Bloom | - |  |
| Observer | Watchpod | - |  |
| Warp Prism | Seed Gate | Load, Unload | Rooted, it can load and unload too |
| Phoenix | Kite Bloom | Lift | Range is not upgraded |
| Void Ray | Dew Lens | Align |  |
| Oracle | Snapvine | Reveal, Stasis Trap | Beam costs no energy. Trap is no body one could shoot, it only runs out after 170 s |
| Tempest | Storm Lotus | - |  |
| Carrier | Pollen Mother | - | Drones cannot be shot and are always 8 |
| Mothership | Canopy Ark | Canopy, Time Warp, Recall | Canopy is cast (20 s in 50), not always on |

## Different on purpose

- **No supply or power, workers who begin a house and need not stay with it, and repair nothing**, one army cap, camps: [gameplay.md](gameplay.md). What stands above about SCV, Drone, Probe, Supply Depot and Pylon is only their bodies now.
- **No friendly fire by accident.** No splash and no area hurts one's own side or the other player: not the Howitzer, nor storms, nukes, bile or the Burstpod's ball. In a mission for two it would only spoil the fun. On purpose one can attack anybody: docs/sim.md, Shooting at one's own side. Walls still stop everybody.
- **One line of upgrades per people** for weapons and one for armor, instead of ground, air, melee and range apart. Steps are a tenth of the damage, rounded, and the bonus grows the same way.
- **Modes and tech**: the dens' tiers are upgrades of the player (`hive1`, `hive2`), so a lost den does not take them away. Fast Growth makes Bowers 30% faster. With the Gardener's kit growing takes 3.6 s.
- **Commanders' own rules**, and nodes that change units: [commanders.md](commanders.md).
- **Larvae, warping in, pods, pumps without workers, two at a time**: no faction has them, a commander does (`data/kits.json`). Warping works near any finished hall of the two players too.
- **Lairs, orbitals, reactors and tech labs** do not exist as buildings; two at a time stands for them.
- **Called units and powers** cost no supply, and nobody counts as lost when their time is up.
- **The guard, the hero and pods** are ours; see below.
- An Ambulance heals and a Rover locks on by itself unless told not to (`auto`).

## Are the rules of our own strong and clear?

| Rule | Verdict |
|---|---|
| Drop pods at the rally point | Strong and clear. They land anywhere, also in the dark: worth a limit once missions are played |
| Two at a time in Archery Halls | Clear. Only infantry, so the Marshal's machines are no faster than others' |
| The Standard, and stripes | Strong and clear. One Standard at a time; a stripe heals 30%, so a veteran pulled back in time is worth it |
| Hero, 45 s after he falls, and the pack faster near him | Strong. A level needs 12 supply of kills times his level, 540 in all for level 10: about a whole mission |
| Dens with larvae, six at most | Strong |
| Pumps without workers | Saves three workers a pump, and brings 90 a minute instead of 158. At 120 he was richer than the Shepherd at four minutes |
| Guard that saves the dying | The strongest of all: 100 shield a minute for every unit, also on 1 health. Clear as soon as it is seen |
| Shields that come back in fields | Clear: one steps back into the field. 5 a second, not when it has fallen |
| Gunships, Wolves, Stampede, Daybreak | Clear. Daybreak does some 200 a second for 60 s: the best of the twelve by far |
| Shelling, Sunstrike | Six in ten shells find somebody, so they are worth 1000 and 500 at most. Sunstrike comes every 60 s, that is fair |
| Bile Rain, First Beam | Clear. First Beam kills all but the greatest |
| Honey Pool | Clear: a place to fight round, or to fall back to. 300 health at most for who stays in it |
| Seed a Field | Clear, and the Gardener's best trick: an army anywhere we see |

## Still missing

Small enough for a later turn, most wanted first:

- Armed idle units that are hit by somebody they cannot hit or see stay where they are.
- Burrowing for all beasts, crawling Snappers; moving towers of beasts.
- Lifting off human houses, lowering cellars, salvage of the Safehouse, orders to those inside it (stim).
- The Thunderer's second gun against flyers; the Snapvine's beam that is switched on for energy.
- Passengers one by one, and picking up while flying past. The rally point on a transport.
- An overcharge for the Dew Still, recall at the Bloomwood.
