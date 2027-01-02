# Effects

Everything a fight shows, in two floors: `fx3d.gd` draws everything there is, `fx_hd.gd` extends it and is what the board makes; it draws shots, hits and deaths anew, and what it does not override falls through.

![States](images/fx/states.jpg)
![Areas](images/fx/zones.jpg)
![Buggy, Howitzer, Gunship: how each bursts, before above, now below](images/fx/wrecks.jpg)
![Storm Lotus, Burrower, Flamer; Nurse Bee, Rover, Bloater](images/fx/arms.jpg)

A fight as a film: [fight.mp4](images/fx/fight.mp4).

| File | What |
| --- | --- |
| `view/fx3d.gd` | reads events, follows shots; bursts, deaths, powers, lights, shake. `_on_<event>` draws an event |
| `view/fx_looks.gd` | the tables: what each weapon, ability, state and area looks like. Look here first |
| `view/fx_pool.gd` | many of one small thing in one draw call |
| `view/zones3d.gd` | `world.zones`, and the fields of plants |
| `view/states3d.gd` | buffs, long casts, loads, eggs, ghosts, buildings that rise |
| `view/brood3d.gd` | models that are no units: eggs, larvae round a den, pods (16 at once) |
| `view/bars3d.gd` | bars, the whole width for health, with nothing of whose it is |
| `view/shaders3d/fx_*.gdshader` | how they move and look |
| `view/shots_hd.gd` | the table: what flies, by who shoots it (`<kind>/<fx>` for who has two guns), else by the weapon's `fx`. Look here first |
| `view/fx_hd.gd` | `loose_<name>` lets go, `hit_<name>` hits, `_blow` strikes, `_die_<stuff>` dies, `hurt` is what comes off whom |
| `view/fx_arms.gd` | weapons that hang on a bone or break out of the land: the Flamer's fire, the Burrower's bones, the Storm Lotus's lightning, the Pollen Mother's seeds. `fx_hd.during(wait, seconds, what)` draws anew in every frame, for what must follow a bone |
| `view/fx_wrecks.gd` | how machines burst: a small one pops at one side, a tank spits fire from its seams before it goes up, a ship burns along its hull as it falls and goes up where it lands. Always behind or beside the body as the camera sees it, so that its clip is seen; `past_the_dead` does the same for the shell that killed |
| `view/fx_bodies.gd` | the meshes that fly, and splinters, shards, leaves |
| `view/shaders3d/fxhd_*.gdshader` | trail (light, smoke, beam), body, shell (shields) |

The board calls `fx.take(world)` once after each step (`clock.heard`, [speed.md](speed.md)) and `fx.show_all(...)` once a frame, after `units.show_all`.

## Houses

![Motor Pool, Great Den, Spore House, Blighted Tavern: whole, at work, hurt, nearly lost; the Bone Altar](images/fx/houses.jpg)

`view/hearths3d.gd` makes them live. Twice a second it looks which houses are in the picture and not in the fog, and only these cost anything.

- **Bones** with these names, on any model, no mesh needed: `smoke` (rises and drifts), `steam` (white, quicker), `spark` (flies up and away from the middle), `glow` (embers and a small light; amber of the Plants, violet of the Blight). Several: `smoke2`, `smoke3`. **The scale of the bone is how much**: 0 is off, so a clip can strike sparks in time. While the house makes or learns something (`queue`) it is twice as much. Models from before these names stand in `STAND_IN`.
- **Hurt**: under 66% of its health a house shows it, under 33% badly, in the way of who built it, larger on a larger house. Humans: dark smoke, then fire on the roof. Beasts: bile runs down the walls into pools. Plants: leaves fall, yellow, then brown, and the ground about them dries. Blight: violet smoke, then violet fire. Soot creeps over painted walls. Mended, all of it stops.
- Cost: a town of 24 badly hurt houses takes 0.4 ms a frame on the processor (`tests/hearths_check.gd`). Pictures: `tools/house_shot.gd`.

## Commanders

![The Standard, stripes, Pack Alpha, Honey Pool, a field, The Oath, the First Beam](images/fx/commanders.jpg)

What only one of them has ([commanders.md](commanders.md)). `view/spells/leaders.gd` has what is called for and what a node changes about it, `view/fx_leaders.gd` what lasts: it looks at everybody every five ticks and draws only who is in the picture.

- **The Standard** falls, bites into the ground and drops its cloth in the owner's colour (`fx_banner.gdshader`; the pole trembles, not the screen). A seam of stitches says how far, and every 3.2 s a wave of warmth goes out; who stands in it lights up as it passes. The cloth is see-through while somebody stands behind it.
- **Stripes** hang over the head (`STRIPES` in `fx_puff.gdshader`, no longer in the HUD); a new one falls there from above.
- **Pack Alpha**: prints of three packs run round him at 8 cells, those of the Mate the other way. 3% larger a level, and he grows while one looks.
- **Honey Pool**: one pool with a lip, a comb in its depth, bubbles, bees. Strong for its first second, then the land shows through, since it lies under the fight.
- **Fields** are quiet until they give shields back: then grass stands at the edge and drops rise into who drinks.
- **What slows a foe** has a look by what it is: honey, briars, tar, else pale (`holds`).
- **Nodes** one can see: Hot Landing, Tar Rain, Nobody Left Behind (a light goes up); Spring in His Legs, Feast, Old Blood, Nectar, Something Inside, Endless Tide; Briar Beds, Sudden Summer, Under the Branches, Morning Step, The Oath. The others change numbers, units or how long something lasts, and have no sign.
- Cost: 200 with stripes round a Standard take 0.85 ms a frame (`tests/leaders_check.gd`). Pictures: `tools/stage_shot.gd`, scenes `x_...` for nodes.

## The Long Hunger

![Pounce, Spew, Swallow, Famine; troops called out of the ground](images/fx/hunger.jpg)

`view/spells/hunger.gd`, called by `view/hunt/show.gd` on the events of the hunt ([hunt.md](hunt.md)), the bite by `_blow`, a level by `fx_leaders.gd`. Paint `HUNGER`: black, red, ember, nobody else's. One idea: a mouth opens in the land (`MAW`), horns stand up round it, embers lie far down.

**Red on the land.** A flat red field with a thin rim is danger to us and lies over everything else (`zones.perils`). The Hunger's own are black mouths, red only in horns and teeth, never a filled field.

| What | How |
| --- | --- |
| Pounce `leaps`, `lands` | torn smoke, a shade before it; a mouth, eleven horns, plates of the land |
| Spew `spews` | tar with embers, from one side to the other; pools for 4 s |
| Swallow `swallows` | horns shut over the prey at 0.24 s, gobs fly into its mouth, it swells. Smaller when a bite swallows soft prey |
| Famine `famine` | a mouth goes with it, horns at the edge of its reach, everything runs inwards |
| Called `opens`, `risen` | three heaves over the 2 s, claws feel for the edge; then out with one pull |
| Falls near it, ore `fed`, `pays` | red gobs, and nuggets that jump out, hang and fly to it; five of each a tick |
| Soft prey `state_soft` | black spittle; a small mouth under who can be swallowed now |
| The way home `digs`, `home` | a mouth that widens as the time runs; it lands at the other end |

Weight without moving the camera, for any heavy blow:

- `plates`: pieces of the land are thrown up, turn over and fall back. `skirt`: dust that runs out low and fast, then hangs.
- `toss`: who stands near leaves the ground for a third of a second, in the picture only. `press`: the body itself gives way and springs back.

Cost: a landing 0.2 ms a frame, Famine in a full hunt 1.9 with all other effects (`tests/hunger_check.gd`). Pictures: `tools/hunger_shot.gd`; Pack Alpha stands in until its own body is there.

## Trains

![Trains rolling, hurt and dying](images/fx/trains.jpg)

The death of a freight of five cars as a film: [train.mp4](images/fx/train.mp4).

`view/fx_trains.gd`. The sim lets an engine and all that is coupled to it fall in one tick; what one sees takes longer.

- **Rolling**: a freight trails a violet pall, so many puffs to the cell however fast it is, and its lamp lights the track before it. The night mail (`night_mail`) has white steam, more sparks, a golden light, and letters fly out behind. Hurt under 66 and 33% both show what the houses of the Blight show.
- **Death**: `fell` takes the bodies over from `units3d.gd`. 0 s the brakes lock, 0.45 the engine rears, 1.10 its boiler goes up in violet fire behind it, 1.50 it lies. The first car runs into it at 0.55, each of the others 0.4 s later, sooner in a long train. Who was in it goes free as pale lights. The wreck burns for ten seconds and sinks. Letters fly from the night mail. No screen shake.
- **Bodies**: the clip `wreck` of the engine and `wreck`, `wreck2`, `wreck3` of the cars, by their place. They do not travel, `fx_trains.gd` slides them along the track. Bones by their scale: `bud` the lamp, `smoke`, `glow`, `gash` (the hole in the boiler), `box0` to `box3`.
- A car shot off alone falls beside the track, for the rest rolls on, and is gone after six seconds.
- Cost for five cars: 0.10 ms a frame rolling, 0.17 dying (at most 0.4), 0.26 badly hurt (`tests/trains_check.gd`). Pictures: `tools/train_shot.gd`, always with `--fixed-fps 20`, or the clips lag behind the effects.

## Spells

What an ability or a power shows beside the body of who casts is painted, and so are all bursts, smoke, blood and marks of a fight: shapes one can name (a flower, a crescent, a cog, a crack), four flat tones each from dark edge to light core, quick in, one beat, gone. Each one of them: [spells.md](spells.md).

| File | What |
| --- | --- |
| `view/fx_spells.gd` | the kit: `film`, `lay` (flat on the land), `stroke`, `bolt`, `lob` (a throw), `body`, `stand` (grows out of the land and sinks back), `spikes`, `petals`, `burst`, `stain`, `fly` (a body the sim moved at once is seen to go); `lay_now`, `stroke_now`, `body` for one frame. And who hears what |
| `view/spells/humans.gd`, `beasts.gd`, `plants.gd`, `blight.gd` | `cast_<ability or power>`, `done_<ability>` when a long cast is through, `broke_`, `held_` each frame while it lasts; `zone_<area>`, `area_` each frame, `over_`; `change_<race>` and `changed_<race>` for changes of form; `strike_<tone>` |
| `view/spells/states.gd` | `state_<buff>`: the sign on whom a spell still holds, small, at the feet |
| `view/spells/bodies.gd` | thorn, crystal, bud, bomb, toadstool, rock ... |
| `view/shaders3d/spell_tones.gdshaderinc` | the 17 paints, and which of them shine, in the order of `Spells.PAINTS` |
| `view/shaders3d/spell_air`, `spell_ground`, `spell_stroke`, `spell_body`, `fx_zone` | films, flat shapes, strokes, bodies, areas |
| `art3d/fx/painted/`, by `tools/fx_painted/films.py` | 14 films of 32 frames. They hold no colours but how light, how deep inside and how hot; the shader cuts that into tones, so an edge stays sharp at any size and one film serves every paint. Change the script, never the files; ten seconds |

- **Whose it is**: Humans blue light, orange fire, steam and cogs; Beasts bone, claws, bile, dust; Plants petals, leaves, sun and dew, indigo for what is strange; the Blight violet and pointed.
- **Light**: what is light and not matter (`SHINES`) has a core over 1, which blooms; a beam has a saturated edge, a narrow core and a flicker. `flash` is the beat of a blow, a tenth of a second, the brightest thing on the screen; `lay(LIGHT, ...)` adds its light to the ground. Areas that stay do not shine.
- **One silhouette each**, that one could draw from memory: a cloud, a tear, a dial, ice, roots, an eye, the sun's face. Petals only for Plants' healing and growing. The wave that runs out has a form by its paint: torn arcs of bone and earth, blades of grass, splinters of the Blight, a lip of bile, a struck double line of the Humans, a stroke of fire.
- **On the ground** the strength is at the rim, the middle lets the land through.
- **At the feet** lies who is selected; a stimulant therefore shows in the body (`veins` in `unit_painted.gdshader`, `fire_up`).
- **Violet is the Blight's alone** (paint `ROT`, tone `purple`). The Plants' night is moonlight, navy and silver (`NIGHT`); the Kite Bloom lifts in coral (`CORAL`). `tests/arms_check.gd` looks at the paints.
- **Red on the land is what hurts us**, and nothing else: `DANGER` in `PERIL` for what is about to strike, a red rim for what lasts. Ours never wears its owner's colour, which may be crimson or orange: it has the spell's own paint, and sun where that would be fire or blood (`zones3d.paint_of`).
- **In a crowd**: when more than twenty fight, `fx_hd.plain` falls from 1 to a half at forty: ordinary hits, trails, beams, cuts and shells get smaller, shorter and fewer (`few`), what a spell draws does not. So the spells stand out.
- **How large**: what hurts within `r` ends at `r`, as a shape of its own, without a drawn line. `marks3d.gd` draws the ring for aiming. What the enemy is about to strike (slam, charge, bile) has the HUD's one mark, `DANGER`; his other areas have a red border.
- **Which events**: a spell names in `TAKES` what the sim tells in the same tick (a `boom`, a `ring`); those are then not drawn by anybody else.
- **The clip** of who casts, and what comes off his body, is the unit artist's (`cast_<ability>` in `view/fx_<faction>.gd`); both are drawn.
- A new ability makes `tests/effects_check.gd` fail until it has a function.

## Switches

The board sets the first two from Alt and the selection, `marks3d.gd` sets `fields_shown` while something is placed.

| | |
| --- | --- |
| `board.fx.bars.all` | bars over everybody: set by `bars.hold` when Alt is held alone for a quarter of a second, not with a click or a power's key |
| `board.fx.bars.selected` | id -> true: whoever is selected has a bar, energy and training included |
| `board.fx.bars.hurt` | the wounded show theirs (on) |
| `board.fx.zones.fields_shown` | the outline of plants' fields, while placing |
| `Fx.shake` | hits shake the camera (off; `shake=1`). It moves only the lens (`h_offset`, `v_offset`) |

## How it stays cheap

- A `ring` pool is written once per thing, with the time it is born; the shader moves it from there and it is overwritten in turn. No node per bullet, nothing to put away, and a delay is a birth in the future.
- A `held` pool is filled anew each frame, for what follows somebody: shots, beams, signs over heads, areas.
- The transform of an instance is not one, but numbers for the shader: each shader's header says which.
- Caps: 2560 small things and 512 held, 512 streaks and 512 held, 320 marks and 256 held, 512 lumps, 256 skins, 64 areas, 768 bars, 8 lights without shadow. Above ten shots in a tick each effect gets thinner (`rich`).
- Who has a state or a bar to show is sorted out once a tick, not once a frame.

Measured with `tools/fx_bench.gd`: 200 fighting and four spells or powers a second on top, headless in the cloud. A tick's events 1.1 ms, the first frame after it 3.5, the next 2.7, 95 % of ticks under 6.2; before the spells were painted 1.0, 3.1, 2.3 and 5.6. What effects add: 27 draws and 125,000 triangles (24 and 163,000 before). What they take of a real graphics card has not been measured apart.

The quality level (`quality3d.gd`) thins effects out: `THICK` and `LIT` in `fx3d.gd` are how much of each and how many lights (0, 6, 8). `some` thins what comes after the 260th small thing of a frame.

## Shots, hits and deaths

- **Films**: `film(...)` in `fx_hd.gd` asks for a kind of thing (BOOM, DIRT, SPLASH) and a palette; `PAINTED` and `PAINT` say which painted film and paint answer.
- **A wind-up** is the clip's `hit` time: the shot is held until the clip lets go, then flies faster, so that it arrives when the sim says. A blow waits up to 0.7 s for its clip, though the sim has long done the damage. The sim is not touched.
- **Trails** are pieces between where a thing was and is, each with the times it was passed, so they lie on the way it really took. `ribbons.trails` tells the pool that its columns are times.
- **Marks** (`scar`) are given by the radius they fill, and answered by painted shapes: a hole, cracks, burnt earth, a stain. None stays longer than `STAYS`, 6 s.
- **The trail of a blade** follows the real tip while the clip swings it, and breaks off when he turns fast, is moved, or the blade comes back; a single piece is never drawn.
- **Who did it**: a death looks at `_what_killed`, since the sim tells of a death before the blow: `blast`, `burn`, `cut` or `pierce`.
- **Splashes** (`splash`): sparks and scales off metal, blood from mail and flesh, chips and sap from wood, strings and bubbles from the Blight, stones from the rest; each in three sizes, by the `power` of the blow.
- **Dust** (`earth`) has the colour of the ground it flies from: `dust` of a painted land, a picture with a dot a cell (docs/painted.md). Elsewhere it is brown. On iron, stone and bridges (`_hard`) a shell leaves a broken, blackened plate, on earth a crater. Craters and gouges are tinted alike (`_soil`).
- **Clouds are capped** (`_dusty`): a shell that falls where dust still hangs, or while four clouds hang, gives fire and stones only. Smoke without fire never covers more than 62 %, and bars are drawn over all of it.
- **Shells** throw who dies of them (`_hurl`), the lighter the further, never over an edge.
- **Burnt** bodies of baked units go black in patches (`charred` in their shaders), with crumbs of coal that come up and go out within two seconds (`coals`); those blown up half so, and hardly glowing. One number each per mesh.
- **Two barrels**: with a bone `tip2` the second missile leaves later (`LAG`), the landed guns fire together.
- **Whose**: the light of enemy shots leans to red (`whose`), that of the Blight is purple.
- **A shield** is hardly seen until it is struck, then the blow runs over its cells from where it fell.

## Clips

`units3d.gd` plays what the facts of a model list: `set` both ways, `work`, `heal`, `cast` (its `hit` falls as the wait ends), `s_walk` by `s_stride`. Every AnimationPlayer is `deterministic`, or bones a clip leaves out keep the last clip's pose. A Skyhawk goes down while it lands, flyers fall while they die, trains stand 0.35 up. `whip_worm`, `drill_nest` and `pitcher_pit` turn whole, the Guard Tower only its head (`turn3d.gd`, after the clip). `units.ring(id)` lets the Old Bell ring; nothing calls it yet, a mission has to.

`tests/clips_check.gd` holds every kind to its clips.

## Rules

- Colours in the tables and shaders are written as seen (sRGB); the last line of a shader turns them to linear. Without that everything is pale.
- Humans fire and brass, Beasts bile and bone, Plants petals and light, the Blight purple. A shot of the Blight is purple whatever its `fx` says.
- An area has an edge in its owner's colour with a dark line inside it, and what it does in the middle.
- Shots are 1.3 times their size (`BIG`), or they are lost at the game's distance.
- Rings are thin and gone in a quarter of a second: thick ones hid the fight.
- Flat things follow the land through a picture of its heights (`fx_land.gdshaderinc`).
- Chance is the view's own (`_rng`), never the sim's.
- An effect must not hide who fights: hits sit on the skin toward the shooter (`skin_of`), smoke is over in a second.
- No flat discs and no candy colours; what glows is small, brief and hot in the middle.
- More shots in a tick thin each effect out (`rich`), as does the quality level.

## Something new

A new event, area or buff of the sim makes `tests/effects_check.gd` fail until it is in the tables, or in a `_NONE` list with the reason. A new `fx` of a weapon is a line in `SHOTS`.

`sh tests/all.sh effects shots clips`: the tables, every weapon, ability, state and power, a minute's battle that leaves nothing behind, the clips. Pictures: `xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/fx_shot.gd -- pack=0 out=<folder> zones states battle`; the scenes are listed in the file, and `strips` is motion, 0.2 s a frame (`--fixed-fps 20` before the `--`).

## What still gives it away

- Smoke does not know the ground or the units: where it meets them there is a soft but flat edge.
- The Blight, Archer, Sapper, Howitzer, Dire Wolf and Rhino are torn apart by a shell (`death2`). The others are thrown, and pieces in their colours fly, but the body stays whole.
- All guns of a row that open fire in the same tick look like one volley.
- The rush of air behind a club has fine notches where its pieces meet.

## The stand: three heroes

![Leap, beam and fruiting into fifty; Spew, Great Light, Fairy Ring](images/fx/heroes.jpg)

Each keeps to his two colours and his light, and has one idea. Events (docs/heroes.md) go through `view/stand/show.gd`.

| | Idea | File |
| --- | --- | --- |
| The Hunger | mouths: the land opens and closes; black, red, ember | `view/spells/hunger.gd` |
| The Regard | light and lids, every line drawn with a ruler; ivory and teal | `view/spells/regard.gd` |
| Underneath | threads, caps, slow clouds lit from below; black green and acid green | `view/spells/underneath.gd` |

What gives a blow weight without moving the camera (plates, dust, bodies that give way, who stands near lifted) is `view/spells/weight.gd`.

## Hordes

- `view/fx_hordes.gd`: who dies of a hero's blow. Found by the `blow` of the same tick, a zone of the hero, or `by` in `die`. Near the middle they come apart, further out they fly: the Hunger leaves pieces, the Regard pale ash, Underneath soil in which caps grow. At most 16 bodies fly (`FLY`), the rest are parts in the pools `bones`, `skulls`, `chips`. Whoever is struck hangs there for 0.06 seconds (`HOLD`): the hold is in the bodies, not in time, and the sim knows nothing of it.
- `view/fx_elites.gd`: the traits of elites, by shape: plates round him, streaks behind him, a belly that swells, threads to whom he mends, a cage of light, skulls over his head.
- `view/fx_falls.gd`: bosses (`BOSSES`: when the body meets the land, in its clip), gates and walls that break, Essence on its way to the hero.
- Fifty deaths in ten frames: under 1 ms a frame headless (`tests/heroes_fx_check.gd`). Pictures: `tools/hero_shot.gd`.
