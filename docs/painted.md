# The painted look

**This is the look of the game** (the owner, 1 January 2027: "looks great and runs like 90fps on my mac. we can roll with this"). Everything that is not painted yet is a stand-in. It is made the way League of Legends is made, never after its designs: no champion, monster, building, map shape, icon or texture of Riot's is copied, traced or built to resemble one. Our units keep their own designs ([models.md](models.md)).

![A crossroads on the moor](images/painted/moor_34.jpg)

## Who is painted

One body a kind; the view takes the best there is. How many: `ls art3d/units_painted/*.json`.

**Humans, units.** Painted: Archer, Howitzer, Sapper, Skyhawk, Mechanic, Marksman, Raider, Buggy, Flamer, Ambulance, Rover, Gunship, Thunderer, Snap Mine, Bomber, Hacker, Auto-gun, Cruiser, Daybreak, [drop pod](images/units/pod.jpg).

**Humans, buildings.** Painted: Archery Hall, Motor Pool, Guard Tower, Gun Locker, Oil Pump, Ore Drill, Citadel, Safehouse, War College, Sky Yard, Smelter, Vault, and [the fortress of the last stand](images/units/fortress.jpg): its walls, gates, towers and keep. Simple, to be made: Cellar.

**Beasts, units.** Painted: Dire Wolf, Quillback, Rhino, Brood Moth, Ore Beetle, Snapper, Puffer, Bile Toad, Gazer, Nurse Bee, Burrower, Bloodsucker, Glaive Bat, Blightwing, Impostor, Locust, Brood Nest, Mothling, Sporecap, Sporeling, Pack Alpha. Simple, to be made: Blowfly.

**Beasts, buildings.** Painted: [Great Den](images/units/great_den.jpg), [Brood Pit](images/units/brood_pit.jpg), [Bile Pump](images/units/bile_pump.jpg), [Bone Altar](images/units/bone_altar.jpg), [Kennel](images/units/kennel.jpg), [Milk Den](images/units/milk_den.jpg), [Puffer Pit](images/units/puffer_pit.jpg), [Flue](images/units/flue.jpg), [Rhino Cavern](images/units/tunnel_worm.jpg), [Whip Worm](images/units/whip_worm.jpg), [Dart Nest](images/units/drill_nest.jpg), [Warren](images/units/warren.jpg), [Moss Bulb and the egg of a change](images/units/hive_egg.jpg), [larva](images/units/maggot.jpg), [Gnawer](images/units/gnawer.jpg), which stands on ore.

**Plants, units.** Painted: Thornblade, Ironbark, Dew Lens, Sun Reed, Root Mole, Glaive Fern, Nightthorn, Sporecaller, Storm Lotus, Burstpod, Elder Bloom, Kite Bloom, Bramble Strider, Snapvine, Pollen Mother, Bulb Ward, Seed Gate, Watchpod, Canopy Ark.

**Plants, buildings.** Painted: [Bloomwood](images/units/bloomwood.jpg), [Sap Tap](images/units/sap_tap.jpg), [Ore Root](images/units/ore_root.jpg), [Sundial](images/units/sundial.jpg), [First Light](images/units/first_light.jpg), [Bower](images/units/bower.jpg), [Spore House](images/units/spore_house.jpg), [Recall Lotus](images/units/recall_lotus.jpg), [Halo Shrine](images/units/halo_shrine.jpg), [Loom](images/units/loom.jpg), [Dew Still](images/units/dew_still.jpg), [Pitcher](images/units/pitcher_pit.jpg), [Mirror Court](images/units/mirror_court.jpg), [Ring Dock](images/units/ring_dock.jpg), [Glass Bud](images/units/glass_bud.jpg), [Lattice](images/units/lattice.jpg).

**Blight and the missions', units.** Painted: Shambler, Brute, Dread Hulk, Runner, Ghoul, Bloater, Slinger, Hex Warlord, Freight Car, Night Freight, [Night Mail](images/units/night_mail.jpg). Foes with a name: [Bellbreaker](images/units/bellbreaker.jpg), [Tall One](images/units/tall_one.jpg), [Gravekite](images/units/gravekite.jpg), [Swollen One](images/units/swollen_one.jpg), [Howler](images/units/howler.jpg).

**Blight and the missions', buildings.** Painted: Wound, Blight Den, Blighted Tavern, Blighted Shop, Grub Hole, Old Bell, its two towers ([the angler](images/units/blight_spine.jpg), [the scarecrow](images/units/blight_spore.jpg)), and what stands in its [strongholds](images/units/stronghold.jpg): Bone Hedge, Tooth Row, Moth Lamp, Grave Mortar.

**Guards of the camps, units.** Painted: Moor Bull (from the Rhino), Moor Wolf (from the Dire Wolf); no owner's colour, moss instead: [a camp](images/units/camp_bull.jpg). [Bog Hexer](images/units/bog_hexer.jpg), [Bog Imp](images/units/bog_imp.jpg), [Stone Brothers](images/units/stone_brother.jpg).

Other forms (sieged, rooted) share the body of their kind. Eggs, larvae and pods are simple. The Shambler has three looks, `basic`, `basic_2` and `basic_3` (`tools/models_painted/blight_shambler.py`): the n-th gets its look from `Hd.pick`.

| Land | |
| --- | --- |
| moor | painted, the whole map |
| mesa | painted, all of it |
| foundry | painted, all of it |
| trains, nights, bell | built by rule with older textures |

Effects are painted ([effects.md](effects.md), Spells). Ore and vents are shared by all and not painted yet.

## What Riot says of it

Read through search excerpts only, as the pages themselves cannot be opened from our machines; not checked against the originals.

- The map is "hand-painted, yet graphic". Clarity "for art, means creating art that minimizes visual clutter": shapes and values are simplified. The environment is the background, so that champions and effects stand out ([Defining the Rift's Visual Style](https://wiki.polycount.com/wiki/Defining_the_Rift%E2%80%99s_Visual_Style), [Surrender at 20](https://www.surrenderat20.net/2014/06/update-to-summoners-rift-headed-to-pbe.html)).
- What does not move has its shadows baked into its textures. What moves has a real shadow and, by default, an ink line from a Sobel filter over depth ([A Trip Down the LoL Graphics Pipeline](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline), 2017).
- Champions have about 6,000 to 10,000 triangles ([Little Demon Tristana](https://nexus.leagueoflegends.com/en-us/2019/04/little-demon-trist-model-sfx/)). Detail and contrast sit at the head and the weapon ([PC Gamer](https://pcgamer.com/league-of-legends-mass-texture-update-brings-new-hotness-to-old-champions)).
- A champion is told by silhouette first ([Clarity in League](https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/)).
- Effects have a wider range of value and saturation than map and units, less than the HUD; never pure black or white. What matters in an effect has high value, a clear edge and strong movement, the rest is faint and soft. A plain shot never looks louder than a great spell ([VFX style guide](https://nexus.leagueoflegends.com/en-us/2017/10/dev-leagues-vfx-style-guide/)).

## Our rules

These are ours, drawn from that and from looking at where our HD look differs: it is dark, busy with fine noise, and shines like real metal.

| | HD | Painted |
| --- | --- | --- |
| Light | real materials, dark shade | light painted into the colour: top lit warm, underside cool, soft shade in every fold |
| Surface | grain, scratches, rust | broad clean strokes, two or three tones a surface, one highlight along an edge; no photo-like noise |
| Metal | mirrors the sky | painted highlights; nothing mirrors, roughness near 1 |
| Shape | many small parts | fewer, larger, rounder, a little exaggerated: big hands, heads, weapons, bevels one can see from the game's camera |
| Shadow | deep | never black, tinted blue to violet |
| Outline | none | a thin dark ink line round what moves, none on the land |

**Who may be loud**, value from 0 to 1, saturation from 0 to 1, as seen on the screen in daylight:

| | value | saturation | contrast |
| --- | --- | --- | --- |
| ground one walks on | 0.35 to 0.55 | up to 0.40 | lowest, soft edges only |
| cliffs, trees, ruins | 0.20 to 0.65 | up to 0.50 | middle, calm tops |
| units | 0.15 to 0.85 | up to 0.75 | highest at head and weapon, darker and calmer to the feet |
| effects | up to 0.95 | up to 0.90 | the heart of a hit, short |

- **The owner's colour** covers about a quarter of a unit at most, as the game's camera sees it, in few large pieces; beside it a unit has colours of its own (`tools/team_share.gd` measures). Owners' colours (`view/dyes.gd`): the player's as he chooses it in the settings, [gold or one of six others](images/hud/colours.jpg) (`tools/colours_shot.gd`), the ally crimson, the Blight violet, and no blue: the owner of the game does not like it. For some hours on 1 January 2027 it was to be a badge of a tenth only; they took that back. The Blight's cloth has colours of its own (`view/dyes.gd`).
- The land is zoned by colour: one family for open ways, another for the wild, a cool one for water. One knows where one is without a minimap.
- Judge at the game's camera first, in grey as well as in colour: squint, and units must still come off the ground.
- As light as HD or lighter: no more triangles, 1024 pictures at most for a unit, one material.

## How the units are made

`python3.13 tools/models_hd/build.py <name> paint [draft] [to=<folder>]` takes the unit's HD script, unbuilt, and hands it to `tools/models_painted/<name>.py`; the outcome goes to `art3d/units_painted/`. The HD scripts are the source of the shapes and clips, so they stay when a unit is painted; its HD art is deleted then. Look at it with `tools/unit_shot.gd`.

![The five, at the game's distance](images/painted/units-game.jpg)

- **Shapes** (`brush.py`): `without` leaves small parts out, `swell` makes what hangs on a bone bigger, soft over the joint (heads 1.1 to 1.2, hands 1.2 to 1.3, weapons 1.1 to 1.2), `grow` does so for single parts. Clips are the HD ones.
- **Skins** are the HD ones with `paint.PAINTED` on: every noise finer than 0.17 cells becomes one soft broad spot, rivets, stitches, scratches and engraved lines go, gilt rims are half as wide again.
- **In the pictures** (`brush.finish`) is only what does not turn with the unit: soft hollows, a stroke along edges, a darker line in seams, calmer feet. Base colours keep between 0.22 and 0.82, nothing is black. Colour with the owner's mask at 1024; hollows, metal and glow, and the larger forms as normals, at 512.
- **One light** (`view/shaders3d/painted_light.gdshaderinc`) for units, ground, stone, leaves and water, from `paint` in the map's theme, set by `view/light3d.gd`: `lit` and `shade` are what a colour is multiplied with in the sun and out of it (linear), `soft` the border between the three tones, `floor` the darkest thing, `hollow` how much a fold dims, `blur` the edge of cast shadows. A cast shadow falls back to the same `shade`. The lamps' strength and the sky do not count, so a unit looks as the map's maker wants it, not as the lamp happens to be.
- **Ink line** (`unit_ink.gdshader`): a hull, seen from behind, 1.45 pixels wide at 1080 lines whatever the distance, less than half of that toward the sun; a dark tone of the surface it goes round, never black. A filter over the screen's depth would draw the land too, or need a mask, and flickers where a unit is a few pixels wide. Price: a unit is drawn twice; not measured on a real card. Which way is out is told in each point's own frame (`hd.gd`, `_outward`), which bones turn.

`tests/hd_check.gd` holds them to the contract, and every kind to one body.

## How the land is made

`view/hd_painted/`, from the plan `data/land/painted/moor.json`. `python3.13 tools/hd_map/painted/build.py` makes its art and the plan. A clip: `tools/clip3d.gd -- map=moor fight=66,51 stroll=62,58,53.2,51.4 <folder>:62,52`.

![The whole moor](images/painted/moor_whole.jpg)

- **Ground**: the whole map is painted stroke by stroke by `tools/hd_map/painted/ground.py`, in 4 x 4 pictures of 64 cells, 31 dots a cell, half an hour in all. Every stroke hangs on the world, not on its picture, and comes at the same turn in each, so neighbours agree on the dots they share (they differ by 1 of 255, which is the file format). Shade of cliffs and trees, flecks of light under leaves, tufts and small stones are in the paint; what stands still casts no shadow. On the card they are one array and one read a pixel (`painted_tiles.gdshaderinc`): 90 MB packed. Until they are packed, at the first start, they go in at half size, which is also what a low setting could use: only tufts and small stones get softer. Half size with a finer brush sheet laid over was tried: one even grain everywhere, against our rules.
- **Forest**: `wood_a` and `wood_b` are crowns without trunks for where nobody walks (600 triangles for three); `moor_plan.py` strews them and firs over the rock all round, never so that one hides who walks north of it. Towards the north their leaves turn.
- **Leaves** (`leaves.py`): crowns, firs, bushes and ferns are tiers of cut-out cards, each a shingle of pointed leaves painted with its own light: three colours in four tones from deep shade to sun, and where a card hangs on its clump picks the tone. No normal map, no baking; 570 to 1400 triangles a tree.
- **Stone, wood, turf** (`stones.py`, `flora.py`, coloured by `brush.py`): two or three tones by how far a side looks up, a light edge, shade that leans to violet. Turf takes the ground's own colour and hangs in single tufts, bare rock between them.
- **The cliffs** (`cliffs.py`): pillars of few clean planes side by side, none as wide, as high or as far out as the next, some broken through, ledges and fallen stones before them, moss on what looks up. Every piece keeps the room it has in `SIZE`, for `builder.gd` sets them by it. Every second one stands 7 cm lower (`_lower`), or the tops of two that overlap cut through each other.
- **Light**: `painted_mist.gdshaderinc` (`lay`) puts ground, stone, leaves and water under the one light of `painted_light.gdshaderinc`. Flat ground in the sun comes out as before it (`LEVEL`), and a unit's shadow on the grass has the hue of the painted shade: `paint.shade` in the theme is measured from it. What stands still throws no real shadow; instead `ground.py` also writes how much sun its shade leaves (`open.webp`), and `paint_open` tells units by the vertex: who walks under a tree darkens to the same tint. On the ground a unit's shadow adds only what the painted shade lacks.
- **Places**: `moor_plan.py` writes the plan. Order: `leaves.py` (keeps the clumps in `crowns.json`), `moor_plan.py` (with the ways of `ways.json`), `ground.py`; `build.py` keeps to it. Trees and groups (shrine, cart, roots, fallen pillar) stand where nobody walks; `tests/painted_check.gd` holds them to it.
- **Cliffs** are 2 m in play and drawn as more: light rim, dark painted foot, shade thrown as from 2.6 m. Shown best where they face the camera.
- **One mesh a region**: what stands still and has one paint is melted together in squares of 32 m, with coarser forms (`merge` in `view/hd_painted/builder.gd`), once, and kept. Leaves and turf stay single, since their shaders ask where each stands.
- **Small things in groups** (`strew.py`) lie off the ways and nearer to walls than to the middle: flowers and sunken stones on the moor, drums of columns, tiles and jars on the mesa, moulds, slag, coils, chains, hooks, gears and carts in the foundry. None is higher than one steps over.
- **What drifts** (`smokes` and `sparks` in a plan: x, y, height or null for the rock there, how many, seconds, how high, size or reach, colour, how dense): `painted_smoke.gdshader`, puffs in two tones that are eaten away from their rim, and `painted_spark.gdshader`.
- **Dust** flies in the colour of the ground: `open` also writes `dust.webp`, a dot a cell, whose alpha says where iron or cut stone lies.
- **Measured** on the screen: grass in the sun value 0.44 to 0.56, saturation 0.52; in between 0.42 to 0.52, 0.43; in the shade 0.34 to 0.51, 0.28; path 0.52 to 0.64, 0.35 to 0.49. `save` in `ground.py` presses the whole picture into these.
- **Tried and dropped**: shafts of light through the crowns (scratches, from so steep a camera), crowns sculpted and baked (melted plastic), turf in thick tongues (cushions).
- The minimap has a row of its own, `painted` in `view/hud/map.gd`; `Dresser.plan_of` says whether a map is shown painted.
- **Moods**: the meadow has other greens in each part of the map, blended without a straight border (`MOODS` in `ground.py`): the west fresh, the north gold, the lakes blue-green, the south deep moss.
- **Water** is painted by the same brush into the part of the ground's pictures that lies under it: paler shoals, a deep middle, lanes of wind; `dark` in the plan makes peat water. The shader only lets it sway and draws the bright line at the edge.
- **Places** (`moor_old.py`, [near by](images/painted/old_places.jpg); `lilies.py`): the fallen bridge at the causeway, the temple in the great lake, the barrow's door, the abbey, the black pool under its willows, the bog, the hollow tree over its graves, the stone ring, the mill, the woodcutter's hut, the orchard, the landing, the paved crossroads. In the plan, `gates` keep the cliff away from what stands in it, `courts` are paved ground, `slabs` single stones, `level` is blocked ground that is meadow all the same; a height of null means on the rock.
- A living giant tree for the graves was given up: its crown would have hidden who walks north of it.
- **What one comes for** (`riches.py`): ore in few large turquoise crystals, so that miners in any colour stand out before it; oil wells up in a ring of stones. Camps are read from `data/camps.json`: trodden earth and bones for the Bull, dark peat with puddles and cattails for the Hexer, broken plates for the Brothers. Moved a camp? Run `moor_plan.py` and `ground.py`.
- **Nobody is hidden**: `painted_check` looks along the camera at the breast height of a soldier and says of each piece how much walkable ground lies behind it; more than half a cell fails. Strips two cells deep, as by the ramps, bear only what is low. Moss grows out of the joints, in one tone.

## The mesa

The same brush, another land: `mesa_plan.py`, `mesa_ground.py` and `mesa_stones.py` stand on `ground.py`, `brush.py` and `sculpt.py` and write to `art3d/hd/painted_mesa/` ([the whole map](images/painted/mesa_whole.jpg)). In its theme: `art` is the folder of its own rock and ground, `steep` the colour where the land drops behind the pieces, `tiers` lets rock rise a second time where it is wide, `growth` is left out, since no turf hangs here.

- **Walked ground is pale and calm, rock is red and dark**: in grey one still sees where one can walk. Long quiet sand with a few painted ripples, small stones only under the cliffs. Two fifths of every stroke are smoothed away, cut stone keeps its edges (`c.crisp`).
- **Sandstone** (`mesa_cliffs.py`) lies in few thick calm beds, each a step back from the one below, with two thin pale ones between them that stand out; rust and wine at the sides, a narrow light edge. All pieces part at the same heights (`BREAKS`), so that beds run on from one to the next.
- **In the plan**: `river` (lanes of silt along its bed), `steps` (a stair), `casts` (the shadow of what stands alone), `glow` (firelight), `fires` (flat tongues in three tones, `painted_fire.gdshader`), `built_on` (paved up to what stands there), `gates` (no cliff there), `pools` (where water lies; else it lies everywhere).
- **The abyss** (`abyss` in the plan, `painted_abyss.gdshader`): the cliff goes down 5 m into violet haze, and needles of rock stand in it with their heads in the sun.
- **Against the red**: turquoise in water, cloth and glazed bricks, gold on the old ones' works, one green oasis, a few cacti and thorn trees on the rock, shade that leans to teal.
- **Places**: the gate of the great ramp and the spring, the temple with its bell, the hanging tombs with a sleeper's face, the dry river, a giant's head on the island before it. Camps come from `data/camps.json`: bleached ribs and hoof marks, a wet place with cattails, an altar sunk in the sand.

- **What people and giants left there** ([near by, and all ten groups from the game's height](images/painted/mesa_props.jpg); `mesa_props.py`, eight minutes): twenty pieces in `painted_props_mesa/things` and `/lit`, made as the foundry's (`crisp.py`, shapes from `parts.py`). Cooler than the rock and darker than the sand, but bone and cream, which are paler than both; patterns are laid on as thin parts of their own. Ten groups in `mesa_groups.py`, sizes in `mesa_props.json`.

- **The old works** ([near by](images/painted/old_places.jpg)): `mesa_built.py` bakes temple, tombs, gates, gold, cloth, plants and loose stones sharp, from the shapes in `mesa_stones.py`; glazed bands, inlaid suns and niches are added there.

Order: `mesa_props.py`, `mesa_built.py`, `mesa_cliffs.py`, `mesa_stones.py`, `leaves.py`, `mesa_plan.py`, `mesa_ground.py`.

## Drawn ground

`drawn.py` draws things one by one into the pictures of the ground, after the brush and before the light, so they cost no draw and no memory of their own.

- **Stones** have a dark gap with moss, a light rim to the sun, a tone of their own; some have a crack, a lost corner, moss, or a carving of the old road's builders: our own, a wheel of eight leaves and a leaf.
- **Floors** by the plan (`moor_plan.py`): `floors` are rings round a wheel with a border, `squares` have a border of long stones and a band in two colours, `steps` go down a ramp, `plates` lie apart, `paving` says where roads are still whole. Great slabs lie beside small ones, gaps differ. Stones are missing in places, never evenly.
- **Grass** is a mass, darker where it meets stone; single blades, six forms in four sizes, only at edges and thick in corners. No patches with a hard border: they look like camouflage.
- **Light** is no part of the ground's pictures: they hold only shade. `light.py` writes the light of the day as one picture of 256 x 256 a map, a dot a cell, in a second; `painted_day.gdshaderinc` lays it on ground, stones, tufts, cliffs, trees and small things alike. So strength and shape change without a bake. The owner wants no patches (2 January 2027: "they are too focused") and chose `c2`: light gathers at bases, expansions and goals, wide and weak, without a rim. Beside it lie `c1`, narrower and stronger, and `a`, wide drifts that know no places: start with `-- light=c1` or `-- light=a`. Water has a light of its own (`WATER`). The melt of the foundry takes none: it lies in the picture with red and blue changed, by which the shader knows it. `tools/land_read.py` measures how a picture reads, `tests/light_check.gd` that no light has a rim.
- **The rim** tells something: the last of the old road's builders sleeps against the cliff, his lamp lit (`giant` in `moor_large.py`, its flame `flames.py`).

### From near

The picture of the ground has 31 dots a metre, a screen shows up to 300. So what has an edge is a body over the same thing in the picture, and from beyond 58 m the picture is enough.

- **Stones**: `bodies.py` writes every outline of `drawn.py` to `stones.bin`, `view/hd_painted/stones.gd` makes regions of 16 m of them, 3 cm high. Their rim is worked out in `painted_stone.gdshader` from how far a dot is from the edge. Cracks, carvings, moss and the brush come from `near/stones.webp`.
- **Tufts and flowers** are written by `ground.py` (`tufts_*.bin`), drawn in `near/blades.webp`, and sway.
- **Meadow and earth** get blades and strokes from `near/soil.webp` as one comes near.
- `shade.webp` is the shade painted on the ground; all of these take it from there, and the light from `light/`. Marks lie at 0.07, nothing here is higher than 0.06.
- A large map is laid out by `rules.py` from its JSON (`lanes`, `places`, ramps, blocked islands): roads, floors, steps, where paving is whole. The plan script of a map takes that and mends the finest places by hand.
- After a change: `near.py` (the three pictures, for all maps), `ground.py`, `bodies.py <map>`.

### Props

- **Sharp as units** ([near by, and large things](images/painted/moor_props.jpg)): `moor_props.py` and `moor_large.py` make them by `crisp.py` from the shapes in `parts.py`, as the other two maps' (below, What people left there). Here moss grows on stone and old wood (`crisp.MOSSY`). All small things are one set, `painted/props` (4096); what islands are made for is `painted/large`: a burnt mill whose wheel is a piece of its own, a shepherd's hut, a wreck with a torn sail, a cairn under roots. In sets of their own, as before: `abbey`, `sleeper`, `timber`, the old places of `moor_old.py`, and for all three maps `stones`, `bones` and `nest`. `moor_props.py props` bakes one of them, nine minutes; without a name all. `SHAPES=1` before it writes only the meshes, in seconds, when neither shapes nor paints have changed since their pictures. Five large groups in view at 34 m add 65,000 triangles and 36 draws.
- **Large groups** for islands are in `moor_groups.py`: mill, ruin, well, shepherd, wreck, graves; `placed`, `FIRES`, `TURNS`, `SMOKE` as in `foundry_groups.py`.
- A piece looks to -y (the camera), stands on z = 0, in metres. `low_*` are under 0.35 and may lie where one walks, all else stands where nobody walks. `cloth_*` blows. A flame is `painted/lit/wick`, its light on the ground `lamps`.
- **Scenes** (`scenes.py`): groups of one large, some middle and small things. `scene` puts one, `rim` fills the edge of the map, `feet` breaks the line of cliffs with rock and ferns, `strips` sets lamps and banners on narrow rock, `fill` puts scenes on blocked islands, `shores` boats, nets and jetties where water lies south of land, `low` what one steps over. Each piece is asked by its size in `props.json`, which `moor_props.py` writes, whether it blocks a cell or hides anybody; if so it is left out and named.
- **Nooks** are flat ground cut into the rock for a scene (`flats`, `nooks`). No cell of the sim changes.
- After a change: `moor_props.py`, `moor_plan.py`, `ground.py`, then `tests/painted_check.gd`.

### How a map is laid out

All three are 240x240. The moor at [15](images/painted/moor_15.jpg), [24](images/painted/moor_24.jpg) and [34 m](images/painted/moor_34.jpg), the foundry at [15](images/painted/foundry_15.jpg), [24](images/painted/foundry_24.jpg) and [34 m](images/painted/foundry_34.jpg), the mesa at [15](images/painted/mesa_15.jpg), [24](images/painted/mesa_24.jpg) and [34 m](images/painted/mesa_34.jpg). Cells and named places are the gameplay's (`data/maps/`); `rules.py` lays roads and floors on them, and a land's own plan script puts by hand what stands at each name of its `scenery`:

| Map | Plan | Ground | Stones and tufts |
| --- | --- | --- | --- |
| moor | `moor_plan.py` | `LAND=moor ground.py` | `LAND=moor bodies.py moor` |
| foundry | `foundry_plan.py` | `LAND=foundry foundry_ground.py` | `LAND=foundry bodies.py foundry` |
| mesa | `mesa_plan.py` | `LAND=mesa mesa_ground.py` | `LAND=mesa bodies.py mesa` |

A whole ground takes half an hour, three pictures at a time. Changed cells want the plan again, then the ground; changed props only the plan. The plan's `ground` names the folder of its pictures. The middles of floors (`MIDDLES`, `middle` in `drawn.py`) are the land's own sign (`EMBLEM`: leaves, gear, sun), a star, a spiral, worn blank or broken; some floors are square. `trails` are footpaths with stepping stones, `swards` meadows of other grass, and `strew.spread` and `Places.low` keep the same small group far from itself. Iron plates and boards have no cell in `near/stones.webp`: `painted_stone.gdshader` draws their rivets, tread and grain. By night all of it follows `paint_night` in `painted_mist.gdshaderinc`. Where the Blight has a hall its ground lies over ours and withers when the hall falls (`show_dens`), below).

### The ground of the Blight

[All sizes, skins and how it withers](images/painted/blight_ground.jpg). A layer over the finished land, so a stronghold moves without a bake: `view/hd_painted/blight.gd`, `painted_patch.gdshader`, pictures by `blight_patch.py` (16 seconds).

- **Where**: `blight` in a land's plan, `[x, y, size, skin]` each. Size 0, 1, 2 is 12, 18, 24 m across (24 if none is said); a hall five cells wide wants 1 or 2, since 0 leaves no room for pools. Skin 0 blisters, 1 crust, 2 folds; if none is said they take turns. Each is turned another way.
- **What**: rot at the rim, then flesh with roots, pools round the hall. Pools are only a picture, one walks through them. Nothing here is a rule of the sim.
- **When the hall falls**, in 12 seconds: the pools dry, the flesh turns to ash and draws back to where the hall stood, the rot goes last.
- **The ground need not be level**: the sheet follows ramps and thins out where nobody walks (on a ramp it has six times the triangles). Raised roots stand only where it is level. Small things and tufts of the land stand through it.
- **Cost**: 18 on a map are made in half a second in a cloud session; one in view is 6 to 12 draws and 5,000 to 12,000 triangles, and at the game's distance one or two are in view. On a real card it is not measured.
- To see it anywhere: `tools/blight_shot.gd`.

## The foundry

[The whole](images/painted/foundry_whole.jpg); by `foundry_plan.py`, `foundry_ground.py` and `foundry_stones.py`. Late evening: cool shade that leans to teal, and only windows and molten iron are warm.

- **Walls are built, not grown**: the straight walls, posts and chasm walls of the baked kit (`edges.upper.style` is `walls` in the theme), with painted pieces. `foundry_built.py` bakes walls and works as one set, `brick`, in which each part has its paint; what glows is `lit`, by the same names. `foundry_stones.py` has their shapes, told in layers. `put` in `view/hd_painted/builder.gd` sets them together, and sees to it that there is one lamp a bend.
- **Slag** (`foundry_cliffs.py`) stands at the rim: the moor's pillars, broken otherwise, bare and blue.
- **Three grounds in large areas**: weathered iron with a breath of brown and verdigris, cinders from umber to plum, and copper-brown treads on ramps and bridges. Plates lie in few large fields, each cut its own way; seams fade under dust, cinders drift over the rim of a field, and loose plates lie there askew and half buried. Large areas keep clear of crimson, gold and violet, which are the owners' colours.
- **In the plan**: `ramps` (found from the cells, with the way they go), `decks` (bridges), `molten` (gutters of iron that runs, with plates across), `rings`, `drags`, `blocks` (what stands there and how high, for its shade), `course` and `mouths` (the river of iron in the chasm and what feeds it).
- **The chasm** (`painted_molten.gdshader`): a dark bed, a river with a clear edge and a bright middle that drifts, crusts that float on it. It is drawn whole in the shader; a stream needs its mouth in the wall too (`brick/mouth`).
- **Light on the ground** before windows is `painted_glow.gdshader`.
- **Places**: casting floor, steelworks, crane yard, the great chimney, the wreck, the north works.

- **The tracks** are real: pieces `rails` of four metres, heads 0.29 up as trains stand on them, boards (`crossing`) where a way goes over, a tunnel (`portal`) at each end, flat land in it (`flats`). Trains come out of the east and go into the west.
- **Signals** `north_in`, `north_out`, `south_in`, `south_out` (in: east): `dresser.signal_on(name, true)` drops the arm, lights the lens and the ground, seen in the fog too. In a mission `view/mission.gd` lights those near a train or a gate where one is due.
- **The Blight's bases** (`halls` of the map): violet ground with veins, and roots from under the hall (set `growth`), none higher than one steps over.

- **What people left there** ([near by beside a Citadel, all eight groups from the game's height](images/painted/foundry_props.jpg); `foundry_props.py`, eight minutes): nineteen pieces in two sets, `painted_props/things` and `painted_props/lit` (what glows, by the same name), so that a region costs two draws however much stands there. Each part has a paint of its own (`PAINTS`, four tones each). Never crimson, shining gold or violet; `low_*` stay under 0.35, for one walks over them; `cloth_*` blows.
- **Sharp as units** (`crisp.py`, for whatever is built of parts): parts are not melted into one, each keeps its hard edges; faces nobody sees from above are left out; grain runs along each board, paint is knocked off beside edges, no two boards have one tone. The ink line is a hull in the same mesh, seen from behind, so it costs triangles and no draw. Dots matter less than edges: a Citadel has about 55 a metre, these 160 on average. Colour at 4096, edges as normals at 2048: 27 MB on the card, packed.
- **Groups** for islands of 3x3 and 5x5 cells are in `foundry_groups.py`, which needs no Blender: `placed(name, x, y, turn)` gives the pieces as the map has them, `LAMPS` and `STEAM` where light and steam belong. Sizes: `foundry_props.json`. To see some on a map before a plan places them: `tools/props_shot.gd`.

Order: `foundry_props.py`, `foundry_built.py`, `foundry_cliffs.py`, `foundry_stones.py`, `foundry_plan.py`, `foundry_ground.py` (ten minutes).

## The last gate

[By day, and what a run makes of it](images/painted/last_gate.jpg). The land of the Last Stand ([stand.md](stand.md), cells [fortress.md](fortress.md)), 128 x 128 in the moor's look. Its pictures cover less land than a large map's, so they have 50 dots a metre, not 31.

- **Order**: `gate_props.py` (houses, twenty minutes), `last_gate_plan.py` (seconds), `last_gate_ground.py` (ten minutes), `bodies.py last_gate`, `light.py last_gate`. All that stands hangs on names and blocked cells of the map, so after a change of cells these four run again and nothing is mended by hand.
- **Ground**: grass outside, earth trodden bare between the walls, streets of setts with kerbs from gate to gate, an older street half under the earth, flags from wall to wall in the inner court with a border round the keep, mud with ruts and puddles before the gates, furrows. It is painted under the fortress too, since that breaks.
- **Houses** (`painted_gate/things`): three of the town, two cottages, barn, chapel, windmill, each with what is left of it (`<name>_ruin`). `painted_gate/lit` has their windows, which shine more as it gets dark.
- **What a run changes**, all in `view/hd_painted/gate.gd`, which only reads the sim: an enemy beside a house sets it alight, and it falls in after nine seconds; a piece of the fortress (kinds `fort_*`, `old_*`) burns below a third of its health, and leaves fire, smoke and burnt ground when it is gone; from minute 10 the sky goes dark and red (`sky`, `DUSK`, `RED`), and it is dawn when the run is won. `burn(at, size)` makes a fire anywhere.
- To see it in any state without a run: `tools/gate_shot.gd`.

## How to paint a unit, step by step

Written by the maker of the first five and of the two Beasts.

1. Look at the HD unit near by, at the game's camera and in grey. Note what tells it apart from afar (one or two things), and where head and weapon are.
2. Write `tools/models_painted/<name>.py`, ten to thirty lines; `archer.py` is the one to copy, it also makes a new face. `m = take("<name>")` gives the HD unit unbuilt, with its clips (the HD script stays as it is). `without(m, "strap", ...)` leaves parts out: straps, rivets, second plates, small bones go first. `swell(m, {"head": 1.13, "hand.L": 1.25})` makes all that hangs on a bone bigger, soft over the joint; other bones of the same limb or head need the root: `"jaw": (1.16, "head")`. Heads 1.1 to 1.2, hands 1.2 to 1.3, feet 1.1 to 1.2, weapons 1.1 to 1.2. `grow(m, {"blade": (1.25, 1.5, 1.0)})` does it for single parts about their own middle. `m.add(...)` for a part of your own, before `swell`, on its bone. Then `m.build(textures)` and return m.
3. Draft, outside the repo: `python3.13 tools/models_hd/build.py <name> paint draft to=<folder>`, 10 to 25 seconds.
4. Look: `tools/unit_shot.gd -- <out.png> <name> paint=1 from=<folder> size=640 close`; then on the painted moor at the game's camera, in the sun and in a tree's shade, turned by 180 degrees, and in grey.
5. Write down the three worst things, mend them, draft again. Three rounds are usual.
6. Look at walk, attack and every death (`strip=walk,0,0.9,9,35`).
7. Only now the real bake: the same command without `draft` and `to=`, about a minute. Then delete its files in `art3d/units_hd/` (the script stays), move it in the table above, and run `bash tests/all.sh`.
8. Its portrait in the HUD comes from the model: `xvfb-run -a godot --path . -s tools/hud/faces.gd -- pack=0 map=moor only=<art>`, half a minute, and commit `art/hud/faces/<art>.webp`.

A kind without an HD script needs one first ([models.md](models.md)); its simple model goes when it is baked.

**A good one** is told by its outline at the game's distance, without colour. It has a face or head of its own in few large planes, with lit eyes; head and weapon have the strongest contrast, feet the least. The owner's colour lies on about a quarter of what the camera sees, in few large pieces that look up. Three or four main colours, nothing black, nothing white but what shines. No light is painted in: the sun comes from `painted_light.gdshaderinc`; the picture holds only hollows, edge strokes and calmer feet (`brush.finish`). No more triangles than HD, the same clips. Small units need more: lighter cloth, brighter eyes (`louder` in `basic.py`).

**Commonest mistakes.** Judged near by: what looks rich there is mush at the game's distance, and in grey it shows at once. Made by adding: folds, marks and extra plates look stuck on; take away first, then make what is left bigger. Pale warm places turn golden, as saturation is raised twice: keep bone and pale hide nearly grey in the skin (`bony` in `brute.py`). Also: a longer weapon reaches under the ground (make it broader); a bigger head hides in what hangs before it; a part made bigger alone leaves its neighbour.

**Fur, manes, quills.** Fur is a smooth body with about a dozen big locks where it would stand off (cheek, chest, elbow, ham, tail); baked clumps look like crumpled paper. Mane, ruff and quills are broad flat blades laid like tiles, `brush.blades(rows, skin, name)`; melted into one shape they look like bubble gum. `brush.hair`: dark root, one clean step, light point. Coats darker and less saturated than in HD, in three clean zones. Pale blades need a dark body under them.

**What the Beasts add** (`tools/models_painted/beasts_brush.py`). `Locks` and `locked` paint a coat of big locks that lie over each other on a smooth body, along the clay's flow, without a triangle; `furrows` draws a dark line where two muscles meet; `flames` are locks that end in points (a mane, a ruff, a brush), coloured by `strands`; `glare` is a slanted eye with black lids. An animal of its own is better than a swollen HD one: the Wolf has his own clay (`form`) on the old bones. Pictures of any unit on the moor, in sun, shade and grey, or in a real fight: `tools/moor_shot.gd`.

![The Dire Wolf](images/units/wolf.jpg)

Painted Beasts: [Quillback](images/units/quillback.jpg), [Rhino](images/units/rhino.jpg), [Brood Moth](images/units/moth.jpg), [Ore Beetle](images/units/ore_beetle.jpg), [Snapper](images/units/snapper.jpg), [Puffer](images/units/puffer.jpg), [Bile Toad](images/units/toad.jpg), [Gazer](images/units/gazer.jpg), [Nurse Bee](images/units/nurse.jpg), [Burrower](images/units/croc.jpg), [Bloodsucker](images/units/mosquito.jpg), [Glaive Bat](images/units/bat.jpg), [Blightwing](images/units/blightwing.jpg), [Impostor](images/units/changeling.jpg), [Locust](images/units/locust.jpg), [Brood Nest](images/units/nest.jpg), [Mothling](images/units/mothling.jpg), [Sporecap](images/units/sporecap.jpg), [Sporeling](images/units/sporeling.jpg), [Pack Alpha](images/units/pack_alpha.jpg),

**History.** One full bake costs 1.6 to 2.0 MB in git, so there is room for one a unit. All rounds are drafts outside the repo. Only clips changed: add `fast` (0.4 MB), if no part changed its size or number. Only colours changed: bake outside, compare with `cmp`, copy the files that differ. Pictures for docs as jpg below 300 KB, one a unit.

**Several artists at once.** `brush.py`, `paint.py` and the painted shaders are shared: a change there alters every unit, some only when next baked. Add to them, do not change what is there without asking the coordinator.


## Painting a piece of land

Names in the plan, pieces in `stones.py` or `flora.py`, then `build.py`. `tests/painted_check.gd` says what stands in the way.

## The commanders

![The Marshal and the Shepherd](images/commanders.jpg)

People from the hips up, large, in `art3d/people/`: `python3.13 tools/models_hd/build.py shepherd paint to=art3d/people` (`draft` with `FINE=1` before it is as good and far quicker). They stand on `people_kit.py`: a head of clay with eyes, lids, brows and mouth on bones, hands with five fingers, hair in large locks. Three things hold them together as a set:

- **One measure**: cut off at z 0, eyes at 1.72, nothing above 2.3 or wider than 0.95 to a side.
- **One light and one camera**, in `view/people3d.gd`, which the prepare screen can show alive and `tools/hud/people.gd` takes the pictures from. The light is its own and not the map's.
- **The stance is in the clip**, not in the model: hips turned, one shoulder up, head turned back to us (`TURN`, `LEAN` in `<name>_moves.py`).

Skin has two clear tones laid by plain planes, lines of age are drawn, paint on it is opaque. Clips: `idle`, and `chosen`, the gesture. Check: `tests/people_check.gd`.

### Who is no person

![The Long Hunger on the prepare page](images/commander-hunger.jpg)

The Long Hunger (`hunger.py`, `hunger_moves.py`, art `hunger`, after [its sketch](sketches.md)) has no eyes and no cloth: black, red and one ember light, never the player's colour. It is seen whole, so the measure above does not hold for it; what differs stands as `page` in its `.json`, written by its script:

- `whole`, `window`, `head`, `tile`: how it is cut for the picture, the prepare page, the round pictures and the tile; `eye`: from which side, from how high (degrees) and how wide the lens is; `pool`: the light behind it on the page.
- `lit`, `shade`, `sun`, `floor`: its own sun, with real darks; `rim` and `gloss`: the red edge, and the strokes of white on what is wet (`people_rim.gdshader`).
- `lamps`, in the colour `light`: they hang in the throat and light teeth, horns and legs from within. They burn, and the painted embers glow, as strongly as the bone `ember` is large, so the clips lead the light.

One horn is baked and every other horn, tooth and claw wears its picture, bent along another path (`Horns`). Each of the seventeen over the mouth is a chain of four bones, told folded and open (`fold`): one number lays them. Clips: `idle` (it breathes and drips, and once the horns lift and lie down one after another), `look`, `chosen` (it opens, stones and embers go in, it swallows).

## The colours of the Beasts

The older Beasts wear their owner's colour on mane, quills, shell or wings, as they always did. The newer ones have it on a thing that somebody tied on, about a tenth of what one sees, and colours of their own beside it; none of these is a colour a player can choose, or violet. Measured with `tools/team_share.gd`.

| | Its own | The owner's |
| --- | --- | --- |
| Mothling | chalk and silver | a ribbon, tied in a bow |
| Sporecap, Sporeling | sea-teal hats with cream warts | the hatband |
| Pack Alpha | bone white, a stag's crown, one side broken | a torn collar with the teeth of others |
| Great Den | boulders and dry lichen, a roof of everybody's hides | two dyed hides, the paw, the hair over the gate, pennants |
| Brood Pit | a nest of branches, dark amber | the headscarf and shawl of the old vulture on it |
| Bile Pump | heart's flesh, bile green | sashes round the ribs, the apron, the pennant |
| Bone Altar | old bone over embers | the runner over the skull, the mole's apron, two strips |
| Kennel | chestnut and cream quills | the striped awning |
| Milk Den | six-sided wax cells, bone and milk | the cloth over the comb, five bibs |
| Puffer Pit | swamp olive, mud | the bellows, the toad's mat, the Puffer's belt, a pennant |
| Flue | baked earth in rings, many chimneys, warm within | the band, the wind-sock, a scarf |
| Rhino Cavern | slates and dry lichen | every other patch of two quilts, a ribbon on the horn |
| Whip Worm | brick brown, a pale belly | the checked napkin and its bow |
| Dart Nest | snail's sand, a chestnut shell | saddle-cloth, scarf, rags on the pipes |
| Warren | old tortoise shells, olive to chestnut | six painted plates, the washing |
| Gnawer | dark horn, a banded nose | the blaze down its back |
| Larva | cream rings, a brown head | its bib, on back to front |
| Moss Bulb, egg | amber in moss leaves | the ribbon and its bow |

## The Humans, painted

What makes them: heavy steel with gold edges, draped cloth, a little gothic and a little steam, light that is blue and fire that is orange. Everyone has something a craftsman is proud of and something that is mended.

![Sapper](images/units/sapper.jpg)
![Skyhawk](images/units/skyhawk.jpg)
![Mechanic](images/units/mechanic.jpg)
![Marksman](images/units/marksman.jpg)
![Raider](images/units/raider.jpg)
![Buggy](images/units/buggy.jpg)
![Flamer](images/units/flamer.jpg)
![Ambulance](images/units/ambulance.jpg)
![Rover](images/units/rover.jpg)
![Chopper](images/units/chopper.jpg)
![Thunderer](images/units/thunderer.jpg)
![Snapmine](images/units/snapmine.jpg)
![Bomber](images/units/bomber.jpg)
![Hacker](images/units/hacker.jpg)
![Autogun](images/units/autogun.jpg)
![Cruiser](images/units/cruiser.jpg)
![Daybreak](images/units/daybreak.jpg)

| | Proud of | Mended | Clips of his own |
| --- | --- | --- | --- |
| Archer | the bow | - | `stim`: an arrow of light into his breast |
| Sapper | a cannon that ends in battlements | a shoulder, a chimney | `stim_heavy`: he beats his breast and the furnace on his back gives him a dose |
| Skyhawk | a gilt beak | one feather, of copper | an iron hawk: feathers are bones of their own, spread and beat as it lands, lie folded while it walks; `death3`, `s_death2` |
| Mechanic | his wrench | the sack on his back | `carry`: the claws of his cutter hold the load; blown apart he loses his cap |
| Marksman | the brass glass on his arbalest | its stock, in strips of hide | `snipe` (on a knee, fires as the wait ends), `nuke` (a loop, with a red thread from his glass), `blackout`, `cloak` (a turn on his heel) |
| Raider | the springs under his boots | one of them, with a cuff of copper | `blast_charge` (underhand, the bomb flies from his hand), `leap` (played by `_leap` in `view/units3d.gd` when the ground steps up or down under who walks over cliffs) |
| Buggy, Flamer | the brass salamander that spits the fire | the tank | one machine and one man, two bodies from one script: `to_flamer`, `to_buggy` fold wheels, prow and tank onto him and back, so that nothing is swapped. `RESET` holds how each stands |
| Ambulance | the lantern of healing light at the bow | the balloon, darned twice | `load` and `unload` let a basket down on ropes; bones `jet`, `jet2` are where the fire of its `boost` comes out; the healing beam leaves from the lantern (`tip`) |
| Rover | the falcon's eye under its hood | the right mudguard | `lock_on` throws the hood open, `l_idle`, `l_walk`, `l_attack` keep it so while `locking` lasts (`MOODS` in `view/units3d.gd`); the red line leaves from the bone `eye` |
| Gunship | the screws, each cut from one cloth | the right screw, a plate on the flank | a fish has no hips: `tail1`, `tail2` sway behind the hull, a quarter of a beat late each. `cloak_ship` runs as a shiver from snout to tail |
| Thunderer | the rose window, its face | the right bell, cracked and clamped | the bells are the guns and swing on after each shot; rockets at flyers leave from the organ (bones `pipe`, `pipe2`); `barrage` is a loop, one bell each 0.4 s |
| Snap Mine | the key that winds it up | the right shell | `set` screws it into the ground and draws the spring, three clicks; the jaws are the form: shut it walks, open it lies in wait. Its lining wears the owner's colour too. Three deaths, two more dug in (`s_death`, `s_death2`) |
| Bomber | the golden ram's head | the left sail, and its arm in splints | its wings are the arms of a great crossbow: three ribs turn about one pin. On guard a string of light runs from end to end (bones `ray.L`, `ray.R`, turned to the nock and drawn out to it) and the bolt leaves from the bone `bolt` (`from` in `view/shots_hd.gd`) |
| Hacker | the rings of its sphere | the hood | its look is its job, so the eye leads every clip. `jam` strikes the fork on the ring, `corrode` throws the flask (bone `flask`), `autogun` lets the crate go |
| Auto-gun | that it turns its own crank | one side of the crate | `born`: falls as a crate, its sides clap down as feet, up comes the gun |
| Cruiser, Daybreak | the king | the hull, one oar | rows on oars of light, each pair a little after the one before. His eyes burn (`tip`), `yamato` comes out of his mouth (bones `jaw`, `cannon`, `mouth`), `jump` draws the oars in. The Daybreak (`daybreak.py`) is the same ship in ivory and pale gold with white oars and a sun behind the king's head, 1.35 times as large (`larger` in her facts), and fires the mortars in the keep (`pipe`) |

- `humans_kit.py` in `tools/models_painted/` holds what they share: `dye` (a part lighter or darker, gold and the owner's colour left alone), `bolted` (the patch, beaten onto what it lies on), `trailing` (more cloth that hangs by itself in all clips).
- `humans_men.py`: men painted from the start, without an HD self: `figure` (the clay), `boots`, `glove`, `scarf`, `streamers`, `cape`, and `thrown` for who is blown apart.
- New clips of a unit whose HD script stays as it is stand in `<name>_moves.py` beside its painted script and are added to the HD ones before `swell`.
- See it cast in the game: `tools/act_shot.gd`.

## The Humans' houses

`tools/models_painted/humans_houses.py` holds what they share: courses of stone and brick, boards, shingles, lit windows, a gable roof, banners, a pennant. Each is one big thing that says what it is from far away. The owner's colour is cloth: a flag and banners, never the roof. How the town looks:

- Every house stands on `footing()`, grey flags with cut corners, as wide as its plot, and its gate looks at -y. Grey stone to the height of a knee; above it oak and plaster for men, soot-brown brick (`#6a4034`) and iron (`#5c5964`) for machines. Roofs are brown shingles or dark iron.
- One huge tool or thing is the silhouette and the part that moves: a quiver for a tower, a cogwheel for a roof. Gold only as an edge, a ridge or teeth; warm light in pointed windows; blue light only where the craft is magic.
- A pennant on a pole at the back left, streaming to +x as in every house (the wind is one), two banners at most, and one thing that is visibly mended.

Bones named `smoke`, `steam`, `spark` and `glow` say where the effects let something out, and their size in a clip says how much.

A house with a `work` clip plays it while something is in its queue (`tests/houses_check.gd`).

![Archery Hall](images/units/archer_range.jpg)
![Motor Pool](images/units/motor_pool.jpg)
![Guard Tower](images/units/guard_tower.jpg)
![Gun Locker](images/units/gun_locker.jpg)
![Oil Pump](images/units/oil_pump.jpg)
![Ore Drills](images/units/ore_drill.jpg)
![Citadel](images/units/citadel.jpg)
![Safehouse](images/units/safehouse.jpg)
![War College](images/units/counting_house.jpg)
![Sky Yard](images/units/drill_yard.jpg)
![Smelter](images/units/smelter.jpg)
![Vault](images/units/vault.jpg)
<!--houses-->
| House | What it is | Proud of, mended | Clips |
| --- | --- | --- | --- |
| Archery Hall | a low oak hall whose tower is a quiver, with arrows as long as masts | the quiver; a hole in the roof, with a shield | `work`: arrows strike the target and the two doors open in turn. `death`: the quiver topples and spills |
| Motor Pool | a brick shop under one great cogwheel that carries the crane | the wheel; one of its teeth | `idle`: the wheel goes on by a tooth a second. `work`: it turns steadily, the crane fetches, the portcullis is drawn up. `death`: the wheel tears loose and leans against the front |
| Guard Tower | a telescope as long as its tower is high, for it sees who hides, with a rack of parade rockets on either side | the lens; the tube, with a splint of oak and rope | `idle`: it stops at three places in the sky and focuses. `attack`: both racks, and the alarm bell swings. All above the gallery is the bone `head` (`HEADS` in `view/units3d.gd`). `death`: the telescope topples over the railing |
| Gun Locker | a gun case for giants whose lid is the roof and whose padlock is the gate; the musket behind it is the chimney | the lock, a light in its keyhole; a hoop of the lid, lashed with rope | `idle`: somebody looks out under the lid. `work`: the lid stands open over the racks. `death`: the powder goes off |
| Oil Pump | an iron horse on a beam that nods and drinks from the well | the horse; one leg of the trestle, splinted with rope | `idle`: wheel, rod, beam and horse hang together in every picture; each gulp runs through the glass pipe into the barrel. `death`: the horse throws up its head and falls with its nose in the well |
| Ore Drill | an iron woodpecker on a post behind the crystals, its beak is the drill | the gold key in its back that winds it; the post, splinted with rope | `work`: three quick knocks, it leans in and drills while blue chips fly, draws back and looks. `idle`: it sits up, the key still, for when the patch is empty or the hall is gone. `death`: the post breaks, its beak sticks in the ground, the key flies off. All of it stands at the back of its 2 by 1 cells, or the crystals would be hidden |
| The fortress (`fort_kit.py`; `fort_wall`, `fort_gate`, `fort_tower`, `old_wall`, `old_gate`, `old_tower`, `fort_keep`) | a wall of loose stones from the start, that only look like one | the beacon on the keep: as long as it burns somebody holds | `crack`, `breach`, `death`, one after the other as health falls under two thirds, one third, nothing (`view/breaks3d.gd`); its rubble stays. `open`, `open1`, `open2` of a gate and `attack`, `attack_1`, `attack_2` of a tower are the same clips in each stage. The outer ring is pale squared stone, the inner one older, rounder, with moss. Made once, front to the camera, and turned to `u.face` |
| Citadel | a castle that wears a knight's helm, its plume the owner's | the helm; a tower still in its scaffold | `idle`: the helm looks about. `work`: the visor goes up, the fire shines out, the gate opens. `scan`: it looks up with the visor open. `death`: the helm tips forward over the gate |
| Safehouse | the army's soup kettle, upside down, feet in the air; four sit under it | that nothing has ever gone through it; a dent, with a boiler plate | `idle`: four guns go to and fro in the slits, and with the ladle for a lever they lift the rim and look out. Who shoots from inside shoots out of the gun nearest to his foe, or over the wall on that side (`_slit` in `view/units3d.gd`). `death`: it jumps like a struck gong and comes down askew |
| War College (`counting_house`) | a hall with an open book for a roof, and a quill as high as a tower | the book; a corner of its cover, with oak | `work`: the quill dips, writes three lines and the winch turns the leaf: two sheets back to back (`leaf`, `over`), which lie like the pages on either side and go back unseen inside the book. `death`: the hall sinks under the book, the quill falls like a mast |
| Sky Yard | a tower that grew wings, before a round yard with a hatch | the wings; one feather, which is a board | `idle`: it ruffles its feathers. `work`: the hatch opens and the wings beat until the new ship hangs over the light. `death`: two beats, then a wing breaks off |
| Smelter | an anvil for giants on a brick furnace, and a hammer that a cogwheel lifts | the anvil; the hammer's shaft, with rope | `work`: a blow every 1.3 s on a red shield plate (bone `spark`), the bellows breathe between. `death`: the furnace bursts and the anvil goes through it nose first |
| Vault | the field marshal's pocket watch, open on its back; its works turn round the light that is kept there | that it has never been late; a crack in the enamel, with staples | `idle`: it ticks, a tooth a second. `work`: the wheels run, the hands fly round, the light swells. `death`: the mainspring leaps out and the lid falls shut |
<!--rows-->

## The Blight: who they were, and what they wear

The badge is small, 5 to 10 percent: they are the foe wherever one meets them, known by violet light and their dead. All else is what they were buried in. [Ghoul and Blight Den before and after](images/units/badge_trial.jpg). Painted so from the start: Ghoul (6), Blight Den (6 from the gate's side), Tavern (4), Shop (5), Grub Hole (4). The older ones are not painted anew: their cloth has its colour from `OF` in `view/dyes.gd`.

| | In life | Colour of their own | The badge |
| --- | --- | --- | --- |
| Shambler, hair and shawl | a widow | black wool gone rusty, ash grey hair | the ribbon round her hips |
| Shambler, sack | hanged for a thief | undyed hemp and a pale sack | a rag tied round the arm |
| Shambler, split skull | a drowned fisherman | sea green oilcloth, salt at the edges | the neckerchief |
| Brute | a smith | scorched leather apron, soot | the belt sash |
| Dread Hulk | a giant who carries the churchyard | slate skin, turf, pale stones | a strip of altar cloth at the loins |
| Runner | a hunting hound | rust brown hide, ribs showing | the collar |
| Ghoul | somebody who was never given a coffin | winding sheet: yellowed linen, brown at the hem, mould | the rag at the hip |
| Bloater | an innkeeper | wine red gone brown, oak and hoop iron | the towel over the shoulder |
| Slinger | an old soldier | buff coat, tin hat | the band round the hat and one cuff |
| The Bellbreaker | somebody whom bells will not let sleep | dried umber skin, old bronze run with green, winding sheets | none: his cloth is painted |
| The Tall One | the grave digger, who sends back whoever got out | a good black coat gone moth grey, white cuffs, his own coffin | none: his cloth is painted |
| The Gravekite | a dead giant made into a kite, and whoever flew it | old bone over patched winding sheets, dun, cream and plum | none: the cloth is painted |
| The Swollen One | the guest of every funeral, for the meal after it | pale mauve fat, a pinstriped brown waistcoat, a stained napkin, table silver | none: his cloth is painted |
| The Howler | the chapel's dog, which still waits for the organist | umber fur, pale ribs, tin pipes, a cream altar cloth | none: its cloth is painted |
| Hex Warlord | a bishop | moth-eaten ivory and tarnished brass on iron | the lining of the cape's collar and the tabard |
| Night Freight | a giant's skull on an engine | rust, soot, chapel roof of wet slate | the cloth on the boiler |
| Night Mail | a horse after its carrot | bone, pale linen, sacks of letters, one yellow lamp | the blanket, the hood |
| Freight Car | those nobody fetched | tar black tarpaulin, pale coffins | one pennant on the tail board |
| Wound | the churchyard itself | turf, torn earth, grave cloths in old linen | two of the cloths |
| Blight Den | a giant who was mourned | charcoal shroud, candle wax, moss | the tongue and two pennants |
| Blighted Tavern | a house with a guest still in it | limewash, black timber, mossy thatch | the inn sign |
| Blighted Shop | a grocer's | peeled bottle green boards | the awning's edge |
| Bone Hedge | box hedge round a churchyard, clipped by somebody who has left his shears in it | thigh bones for stakes, ribs woven through, skulls for leaves | the band of a hat, in one of three looks |
| Tooth Row | the false teeth a giant took out for the night | old pink gums, yellowed enamel, one of gold, brass springs | the doily on his night table |
| Moth Lamp | the lamplighter's arm, which still holds the lantern up | slate coat, old iron, pale moths | the cuff |
| Grave Mortar | somebody buried with his feet to the enemy | a coffin of brown wood between two headstones, a pit, skulls | the pall over the lid |

The last four are built for many on a screen: 2000 to 3300 triangles and half a megabyte of pictures each. One knows them by their outlines: a pale block, a wide mouth, a light on a tall arm, a box that looks up. The hedge is alike on all four sides, so rows join either way.
| Grub Hole | a well | wet stone and pale grub | the rag on the well rope |
| Tower against who walks | a fisherman | sea green oilskin, grey planks, pond water | the sou'wester |
| Tower against who flies | a scarecrow | brown checks, straw, a gourd, old felt | the scarf |
