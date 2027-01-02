# The roster: who could lead

A paper for the owner to decide on, second version (2 January 2027); nothing of it is built. The first one leaned on tricks with time, weather and day and night. He said: "i dont like the gimmicks. especially the going back in time." So now, as StarCraft II's commanders have it:

- **One simple rule, always on**, that anybody gets at once. It changes **what one builds**, and never asks for a trick at the right second. What flashes lies in the four powers of the top bar.
- **One material and one verb**, seen in every unit.
- **Two colours and one light**, nine tenths of everything that is his: units, houses, portrait, effects. No browns between them.
- Beings, no people: no human face, no body with a hat. Each has an army nobody else has, five to seven units.

![Eight schemes, on units we have](images/roster.jpg)

*Our painted units, coloured by a script, on the three grounds. A sketch of colours only: shapes, cloth and faces are still those of today.*

| | What it is | Its rule, always on | So one builds | Material, verb | Cost |
| --- | --- | --- | --- | --- | --- |
| 1. **The Regard** | attention, with nobody behind it | Its units shoot half again as far, and cost twice as much | few, dear, far apart | ivory, *watch* | **cheap** |
| 2. **Underneath** | one body, under everything | Every house sends out small troops by itself, for nothing | houses, and then more houses | fungus, *spread* | **middling** |
| 3. **The Standing Order** | an order to hold, still obeyed | Builds guns anywhere, and they are its army | a line of guns, moved forward | enamel, *hold* | **cheap** |
| 4. **The Long Hunger** | appetite, and what it has eaten | One monster that grows with every kill | whatever feeds the monster | horn, *eat* | **cheap** |
| 5. **Vesper** | a song that lost its singer | Everything it has flies | an army that ignores the ground | wings, *swarm* | **cheap** |
| 6. **Nobody** | what is left in armour | Five suits, each a hero, and no army | gear for five | armour, *endure* | **middling** |
| 7. **Evermay** | a spring that did not end | Every unit has a spell, and spells come back three times as fast | casters, nothing but casters | petals, *bloom* | **middling** |
| 8. **The Tithe** | a tax nobody remembers agreeing to | Every kill pays ore, and its units are quick and cheap | raiders, early and always | glass, *collect* | **dear** |

Beasts are one of eight. **Cheap**: bodies we have, to be repainted. **Middling**: one or two new bodies, or faces and limbs to take away. **Dear**: three or more. The being itself, large, for the prepare screen, comes on top for each. Names are working names, from memory; nobody has searched them against other games yet.

## The three to build first

**The Regard, Underneath, the Standing Order.** Few and far; many and everywhere; guns that stay where one puts them: three ways to play that share nothing, and white, acid green and yellow cannot be taken for one another. Two have all their bodies, the second needs one new walker. None is a beast.

If the owner wants something nearly finished to start with: **the Long Hunger** is today's Shepherd and Pack Alpha in other colours, with the least new rule of all.

## The colours

| | Most of it | The second | The light | Where it is |
| --- | --- | --- | --- | --- |
| The Regard | ivory white `#F4F6F2` | teal `#0FA89A` | `#7FFFF0` | lids and plates white, hide and frames teal, pupils the light |
| Underneath | black green `#1B2B22` | acid green `#A8E815` | `#E6FF9A` | earth and stems dark, caps acid, gills the light |
| The Standing Order | signal yellow `#FFD21A` | graphite `#2E3138` | white `#FFFFFF` | plates yellow, barrels and joints graphite, lamps white |
| The Long Hunger | black `#17131A` | red `#E01B24` | `#FF8A5C` | hide black, horn, spines and throat red, embers the light |
| Vesper | midnight `#1F2F86` | gold `#F7B92E` | `#FFF0B0` | fur and wings midnight, edges and dust gold |
| Nobody | bone `#F2E6CC` | fire orange `#FF6A13` | `#FFC46B` | plates bone, straps, seams and the flame orange |
| Evermay | pink `#FF4F9A` | deep leaf `#0B5C46` | `#FFD9EC` | petals pink, stems and wood leaf |
| The Tithe | ice `#8FDCFF` | wine `#7A1230` | white `#FFFFFF` | glass ice, cloth and hide wine |

Measured by the same script, as distances between colours: the two that are nearest one another are the Regard and Nobody, and the Regard and the Tithe; the first three we propose lie half again as far apart. Hardest to see on its ground: the Regard on the foundry. Nearest to the Blight's violet: Vesper's midnight, which therefore must stay blue and keep its gold. The owner once wanted no blue on units; Vesper and the Tithe would be the exceptions, or get other colours.

### The player's gold

Today every unit wears the player's colour on its cloth, gold for all three commanders, and that is what makes them look alike. In the new order:

- **The commander's two colours and his light are the unit.** They stand in `data/commanders.json`: `"scheme": {"first": "#...", "second": "#...", "light": "#..."}`. The HUD, the minimap, effects and the prepare screen read them from there.
- **The player's colour is an accent**: a ribbon, a mark, the ring under who is selected, the bar; no more than a twentieth. The setting stays and changes only that; its usual value is the commander's own light. It matters once two play together.
- **The pictures of a unit**: today one colour picture, whose alpha says where the cloth is. It would become light and shade without colour, and a second small picture that says where first, second, light and accent lie. Then the shader colours it, and **the same body can serve any commander without being painted again**. The picture above is made that way, roughly. This is an idea to be tried on one unit first, by who paints: fine brushwork in many hues would be lost, which is the point, but perhaps too much of it.
- The Blight and the camps keep their painted colours.

---

Units are told by what they do; the body they come from stands beside it. Numbers begin at the original's.

## 1. The Regard

*Something is paying attention, and there is nobody there doing it.*

- **Silhouette**: a great lid of ivory plates, half closed, hanging upright in the air, a slow collar of smaller eyes round it. **Moves**: not at all; then it is turned towards you.
- **Its rule**: every unit's range is half as much again, and it costs twice as much and counts twice. Thirty bodies are a great army. One loses few, and each loss hurts.

| Unit | Body | Job |
| --- | --- | --- |
| Blink | Mothling | early, quick, shoots from where others only look |
| Pupil | Rover | holds: fires while it rolls back |
| Stare | Gazer | slows whom it looks at |
| Lens | Dew Lens | breaks armor with a beam |
| Orrery | Hacker | helps: sees who hides, puts shields on others |
| Noon | Sun Reed | great: sweeps a whole row from very far |

- **Kit**: none. **Powers**: *Open* (an eye over any place, to see and to shoot by, 20 s), *Stare Down* (one foe cannot move or fight for 6 s), *White* (all foes in an area are blind), *The Whole Attention* (a beam from above, led by hand).
- **Suits** who likes to keep every unit alive. **Weak** when something gets close.
- **To paint**: all white and teal; the Rover loses its flag and its two small drivers, the Sun Reed its yellow.

## 2. Underneath

*There is only one of it, and you have been walking on it all day.*

- **Silhouette**: never seen whole: a low hill that opens in gills, pale threads that go off the picture on all sides. **Moves**: it does not go anywhere, it has come up somewhere else.
- **Its rule**: every one of its houses sends out a Puff every few seconds, which goes to the rally point by itself and costs nothing. One pays for houses and for the few great ones that walk among the many.

| Unit | Body | Job |
| --- | --- | --- |
| Puff | Sporeling | free, endless, soon dead |
| Creeper | Sporecap | holds: roots a crowd to the spot |
| Clove | Bulb Ward | helps: shelters those near it |
| Elder | Sporecaller | breaks crowds: a storm of spores |
| Spitter | Bile Toad | breaks lines and houses from afar |
| The Inn | **new**, after the Spore House | great: gets up and walks, and sends out Puffs as it goes |

- **Kit**: `larvae` for what one pays for. **Powers**: *Sprout* (a house anywhere one sees, for a minute), *Rot* (foes in an area waste away), *Soft Ground* (foes sink in and are slow), *The Great Fruiting* (thirty Puffs at once).
- **Suits** who likes to drown somebody. **Weak** to what hurts many at once.
- **To paint**: dark stems, acid caps, **no faces and no little men under the hats**: blind caps on threads. So it keeps well away from the mushroom folk of other games.

## 3. The Standing Order

*Somebody said: hold. Everybody who could have taken it back is long gone.*

- **Silhouette**: a tall enamelled plate, bolted upright into the ground, with slits; behind the slits lamps go on, one after the other. **Moves**: it does not. Another one stands nearer.
- **Its rule**: its guns are built like houses, in a few seconds, wherever its people stand, and can be taken down again for the full price. They are most of its army; the units are there to go ahead and to keep them whole.

| Unit | Body | Job |
| --- | --- | --- |
| Post | Auto-gun | the gun one builds: against all |
| Tower | Guard Tower | the second one: far, against flyers and who hides |
| Peg | Snap Mine | early: runs ahead, bites, digs in |
| Carrier | Ambulance | helps: builds guns, mends them |
| Long Gun | Howitzer | breaks: sets itself up and shoots farthest |
| Alarm | Bomber | watches a circle from the air |
| The Gatehouse | Thunderer | great: a wall that walks |

- **Kit**: `double_shift`. **Powers**: *Drop a Post* (three guns fall on any place one sees), *Shelling*, *Make Safe* (guns in an area cannot be hurt for 8 s), *At All Costs* (for 20 s every gun fires twice as fast).
- **Suits** who likes to choose the ground. **Weak** when it has to hurry.
- **To paint**: yellow plates, graphite joints; no cross, no basket, no flag.

## 4. The Long Hunger

*It ate its name first.*

- **Silhouette**: a mouth that has grown legs to get on. **Moves**: low and heavy, then far too fast.
- **Its rule**: the monster is on the field from the first minute, and every kill of the whole army makes it larger and stronger. If it dies it comes back.
- **Units**: Pack (Dire Wolf), Shellback (Snapper), Quill (Quillback), Lurk (Burrower), Old Horn (Rhino), itself (Pack Alpha). **Kit**: `larvae`, six at once.
- **Powers**: *Call the Pack*, *Drool* (slows and softens), *Gorge* (it is whole again), *Famine* (every bite of all of them heals, 20 s).
- **Suits** who likes one strong body to steer. **Weak** while it is dead. **To paint**: black hide, red horn; no saddle cloth and no flag.

## 5. Vesper

*A song was sung for so long that it went on when the singer stopped. Moths carry it.*

- **Silhouette**: a hanging mantle of thousands of wings in the shape of somebody who is not there. **Moves**: it settles and lifts, like one breath.
- **Its rule**: everything flies, the first cheap one too. Walls, cliffs and rails mean nothing. What shoots at flyers means everything.
- **Units**: Hum (Locust, in the air), Descant (Glaive Bat), Alto (Blightwing), Nectary (Nurse Bee, heals), Needle (Bloodsucker), Vespertine (Brood Moth). **Kit**: `drop_pods`, as Roosts.
- **Powers**: *Flock* (twelve Hums), *Hush* (foes in an area cannot shoot up for 6 s), *Lullaby* (foes sleep until they are hit), *Evensong* (all fly and strike twice as fast, 15 s).
- **Suits** who likes speed and the long way round. **To paint**: midnight fur, gold edges; no yellow belly, no red one.

## 6. Nobody

*The war was over, everybody had gone home, and the armour stood up.*

- **Silhouette**: a coat of plates that holds the shape of a wearer; one sees through the neck to the other side. **Moves**: a step late, as if it had to remember how.
- **Its rule**: five suits, each a hero with two abilities; a fallen one stands up again at the hall. Ore and oil buy no troops, they buy plates and blades for the five.
- **The five**: Hauberk (Archer: shoots), Bulwark (Sapper: stands in front), Furnace (Flamer: crowds), Long Look (Marksman: one shot, one foe), Siege Plate (Thunderer: late, and worth two).
- **Kit**: none. **Powers**: *Fall In* (all five to one place), *Wax* (they cannot die for 5 s), *Empty Regiment* (twenty suits without abilities for 30 s), *Kindle* (abilities ready at once).
- **Suits** who likes few things and many keys. **Weak** in two places at once. **To paint and carve**: all faces, beards and hoods out, a flame instead: work on five bodies.

## 7. Evermay

*It began one morning in April, and has not been told to stop.*

- **Silhouette**: a wreath as high as a house that goes on opening from within. **Moves**: it unfolds.
- **Its rule**: every unit of it has a spell, and energy comes back three times as fast. Their plain blows are weak. An army that is all casters, and never out of breath.
- **Units**: Thorn (Glaive Fern: throws its shade ahead), Mayfly (Kite Bloom: lifts one), Snare (Snapvine: traps), Fume (Sporecaller's storm in a flower, **new** body), Corolla (Elder Bloom: shields all), Lotus (Storm Lotus: great, calls thunder). **Kit**: `warp_in`.
- **Powers**: *First Warm Day* (energy for all), *Thicket* (a wall of thorns), *Pollen* (foes in it hit one another), *Everything at Once* (spells cost nothing, 10 s).
- **Suits** who likes to cast. **Weak** when caught without energy. **To paint**: pink and deep leaf; faces out of the blossoms.

## 8. The Tithe

*It comes round every year. Nobody has ever seen it arrive, only what is missing.*

- **Silhouette**: a cabinet of glass drawers on thin legs, each drawer with something in it that belonged to somebody. **Moves**: in quick small steps, and is behind you.
- **Its rule**: every kill pays, more for greater foes, and its own drills bring only half. Its units are quick and cheap. It is rich while it fights and poor while it waits.
- **Units**: Runner (Buggy without driver), Magpie (Gunship without rider, **new** cabin), Mask (Impostor), Toll (Burstpod), Skimmer (Skyhawk), Collector (**new**, great). **Kit**: `double_shift`.
- **Powers**: *Payday* (kills pay double, 20 s), *Distraint* (takes one foe over), *Bailiffs*, *Paid in Full* (the more one has, the harder it strikes).
- **Suits** who attacks early. **Weak** when nobody comes. **To paint and carve**: two drivers out, two bodies new.

---

## What happens to the three we have

On the shelf: their data and portraits stay, nobody can pick them, the saves of who played them are kept. They stay playable until three new ones are. Most of their rules go on: Pack Alpha is the Long Hunger, the Standard's healing is the Standing Order's Carrier, the First Beam is *The Whole Attention*.

The trees ([commanders.md](commanders.md)) are built so that only their content changes.

## What it means for the game

- **No races.** A commander has `units`, `houses` and `upgrades` of his own, by name.
- **Fewer houses, six or seven**: hall, drill, pump, two or three that make units, one that teaches. We have painted enough of them.
- **Fewer upgrades**: weapons, armor, and one or two a unit: some eight instead of fifteen.
- A unit keeps its kind in the data where its rule stays; where the rule is new it becomes a kind of its own with `like`.

### What leans on `race` today

| Where | For what | Becomes |
| --- | --- | --- |
| `data/units.json`, every unit | whose it is, and how it looks when it is hit | `flesh` for the look (exists already); whose it is by the commander's lists |
| `data/commanders.json` `race` | picks houses and units | the lists themselves |
| `sim/defs.gd` `FACTIONS`, `side_of` | a faction without a commander, for tests | a commander with no kit |
| `sim/defs.gd` | machine or flesh, for houses | `attrs` in the data |
| `sim/economy.gd` 288, 515 | what a pod house and a builder may make | the commander's `units`, `houses` |
| `sim/combat.gd` 320, 428 `RACE_LETTER` | `h_attack`, `b_armor` ... | one pair of upgrades, `attack` and `armor`, for everybody |
| `sim/casts.gd` 287 | Servos for all machines of the Humans | the upgrade's own `for` |
| `view/card3d.gd` | the plans of houses | the commander's `houses` |
| `view/board3d.gd` | which bodies to load beforehand | his lists |
| `view/fx3d.gd`, `fx_hd.gd`, `hearths3d.gd`, `states3d.gd`, `view/spells/` | blood, dust, muzzle, how a house falls and smokes | `flesh`; a new one a commander where he needs it (enamel, spores) |
| `tests/kits/pieces.gd`, `keys_check`, `economy`, `every`, some tools | one of each race | one of each commander |

The sim asks for a race in about ten places, the view in some thirty, nearly all of them for looks.

## Open, for the owner

1. Which three first? We say the Regard, Underneath, the Standing Order.
2. Are the colours right, blue for Vesper and the Tithe too?
3. May Nobody have no army at all, only five heroes?
