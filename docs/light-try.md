# The light on the ground: three to choose from

The owner, 2 January 2027: "i dont like the big patches. they are too focused. either smeer them out or remove them. actually show me both".

- **Now**: a round pool of warm light on every floor, square and ramp.
- **A, smeared**: no pools; wide weak drifts of 35 to 60 cells, a little lighter along the ways.
- **B, removed**: one even light everywhere.

The moor: ![from above](images/light/moor_all.jpg) ![a base, and a ramp at the game's distance](images/light/moor_near.jpg)

The foundry: ![from above](images/light/foundry_all.jpg) ![a base and a ramp](images/light/foundry_near.jpg)

The mesa: ![from above](images/light/mesa_all.jpg) ![a base and a ramp](images/light/mesa_near.jpg)

## Between now and A

The owner on those: "can u try a version where u smear less but more than tbe version before". Two steps of it, beside now and A:

- **C1**: light still gathers at bases, expansions and goals, and weaker at floors and ramps, but each is two to three times as wide, bent its own way and without a rim. None within 20 cells of another.
- **C2**: wider and weaker, neighbours flow into one another.

The moor: ![from above](images/light/moor_c_all.jpg) ![a base and a ramp](images/light/moor_c_near.jpg)

The foundry: ![from above](images/light/foundry_c_all.jpg) ![a base and a ramp](images/light/foundry_c_near.jpg)

The mesa: ![from above](images/light/mesa_c_all.jpg) ![a base and a ramp](images/light/mesa_c_near.jpg)

Made by `tools/hd_map/painted/relight.py <map> <c1|c2|smeared|removed>`, which takes the old light out of the baked ground and lays the new one on. In all but now lamps are also weaker from afar.
