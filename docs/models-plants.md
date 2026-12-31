# The Plants in 3D

The kit, the contract and how to build are in [models.md](models.md). Units are in `tools/models/plants_units.py`, buildings in `plants_town.py`, the first four in `plants.py`. Pictures: `images/3d-units/plants-*.jpg`.

The five features of each stand in the docstring of its function. What keeps them apart in a crowd is one main colour and one outline each:

| Unit | Main colour | Outline from above | The team's colour |
| --- | --- | --- | --- |
| Root Mole | brown | small, striped nose, two leaves | flower on the rump |
| Thornblade | brown and green | horns, long bright blade | mantle |
| Bramble Strider | dark red briar | four wide legs, a gun | leaves on the back |
| Bulb Ward | pale husk | a star | the crown of petals |
| Glaive Fern | lime | long fronds behind, amber crescent in front | shoulders |
| Sporecaller | plum, pale spots | a round cap | its rim |
| Nightthorn | night grey | a teal blade wider than the body | scarf |
| Burstpod | wood | spines behind, a shining ball in front | two leaves |
| Ironbark | green and bark | a bush with a gun | flowers |
| Elder Bloom | wine red | a flower as wide as the unit | the middle ring of petals |
| Sun Reed | reed green, orange | four stilts, a sunflower | leaves on the back |
| Watchpod | amber | three turning leaves; set, a flower | heart of the rotor |
| Seed Gate | cream with red tips | a cocoon under four leaves; set, a star round an egg | collar, leaves |
| Kite Bloom | orange | a bird with a long beak | shoulders, tufts of the tail |
| Dew Lens | blue | a ball in a claw | fins |
| Snapvine | green and red | a bat with teeth | shoulders |
| Storm Lotus | lilac | a lotus between two horns | inner petals |
| Pollen Mother | gold | an enormous sunflower | petals round the seeds, leaves |
| Canopy Ark | green on brown | a ship under a tree | shields, blossoms, deck |

Buildings the drawings show in brass share one foot, `lotus`, with a ring of the team's petals. What stands on it tells them apart.

- `watchpod` and `seed_gate` have `set` (backwards to close again) and `s_idle`; `root_mole` has `work`, a loop of one second; `pitcher_pit` has `attack` and a `tip`.
- `pollen_drone` is no kind in `data/units.json`; the Pollen Mother carries three of the same shape as part of herself.
- `Bulb Ward` and `Snapvine` attack with a beam, so their `attack` loops.
- `fit(model, k)` makes a finished model bigger or smaller, `plot(model, b)` fits a building to its plot, `tipped` is a leaf in two colours, `jewel` and `facet` are cut stones.
