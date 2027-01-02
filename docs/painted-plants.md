# The painted Plants

How each was made and what is weak about it. In motion: [Ironbark and Dew Lens](images/units/ironbark-dew_lens.mp4), [Sun Reed and Root Mole](images/units/sun_reed-root_mole.mp4), [Glaive Fern and Nightthorn](images/units/glaive_fern-nightthorn.mp4). The look and its rules: [painted.md](painted.md). Scripts: `tools/models_painted/<name>.py`, `<name>_motion.py` for clips, and `plants_brush.py`, which they share: `wood`, `husk`, `blade` (leaves), `spike`, `amber` are the skins, `fronds` lays few broad leaves.

- Everything is a step greyer and darker in the scripts than it should look: saturation is raised twice on the way.
- Against the green of the moor: bark darker than the grass, leaves blue as pines are, pale dead wood and the owner's leaves on top.
- **`grow`** (3.6 s) is a clip of the Plants: it plays while a unit unfolds in a field (`_growing` in `view/units3d.gd`). Who has none is only made bigger.
- Look at them: `tools/lineup_shot.gd` (side by side on the moor, one start for many pictures), `tools/act_clip.gd` (what the sim lets them do, as frames).

## Colours

Each has colours of its own, taken from a real plant, and beside them wears its owner's (the player's choice, gold at first): a quarter of what the camera sees at most (`tools/team_share.gd`), where one sees it from above whatever the unit does. No own colour is crimson or gold; yellow is the Sun Reed's.

| Unit | Its own colour | The owner's |
| --- | --- | --- |
| Thornblade | honey wood, pale horns, leaf green | mantle and stole |
| Ironbark | oak brown, dark pine | the leaves over him |
| Dew Lens | jade in ivory petals | the leaves that row it |
| Sun Reed | sunflower gold | the leaves under the flower |
| Glaive Fern | fern green, amber | three fronds of the cloak |
| Nightthorn | moonflower white, night grey | the leaves at his neck |
| Sporecaller | mushroom cream, mint gills | the flames on his cap |
| Storm Lotus | lotus rose, thunder grey | the inner petals |
| Burstpod | chestnut, ice-blue cracks | the leaves round the husk, the cap |
| Elder Bloom | magnolia white, rose light, dark wood | the mantle |
| Kite Bloom | teal, cream and coral | the ends of its wings, the mantle |
| Bramble Strider | briar brown, bone white | ruff and saddle leaves |
| Snapvine | pale lime, wine at every rim | the saddle cloth |
| Pollen Mother | silver-white down, hop green | the ribbon round her hair |
| Bulb Ward | garlic pearl with rosy streaks | the tuft on his crown |
| Seed Gate | birch white with black marks, parchment keys | a band over each blade |
| Watchpod | smoke-grey paper, white berries on coral stalks | the crown of leaves |
| Canopy Ark | silvered driftwood, a wood of jade green with cream leaves | the two big side fins |

## Ironbark

![Near by, in the game, and its shot](images/units/ironbark.jpg)

An old stag of a tree: bare boughs for antlers, a carved face with a beard of roots, the owner's leaves like a saddle, a pine on his rump. The log he carries ends in a bud: it closes round the light and bursts open with the shot, 0.17 s after the sim fires. He shakes his antlers and sets a root anew when idle. Deaths: kneels and withers; log, crown and antlers blown off; rears burning and falls on his side. He is two trees in one: a stump on four roots, and the trunk on the bone `turret` with all he carries, so that he twists to his foe while his feet stand. The pine hangs low behind for the same reason: from the back one sees antlers and brow.

## Dew Lens

![Near by, in the game, and how it aligns](images/units/dew_lens.jpg)

An eye that flies: a drop of dew with an amber seed in it that looks about, in a lily of pale petals which are its lids. Four leaves of the owner's row it along, old wood holds it from below, the tail is a fern's curl. When it casts Align the lily swings up before the drop and becomes the barrel of a lens, the wings lie back; while the buff lasts it has clips of its own (`a_idle`, `a_walk`, `a_attack`; `MOODS` in `view/units3d.gd`). Deaths: the drop runs out and the empty cradle turns down; bursts; boils away. The drop is jade with threads of amber, so that no owner's blue claims it. Weak: the lids do not quite meet when it blinks.

## Sun Reed

![Near by, in the game, and its sweep](images/units/sun_reed.jpg)

A sunflower that wades like a heron: four dark knotted reeds, a seed boat under broad leaves of the owner's, and on a bent neck a golden flower as wide as the unit, whose heart is a small sun. The sepals behind it are the owner's, for one sees it from the back as often. It closes its petals round the sun, throws them open, and follows its own light from left to right over the ground. At rest it turns its face to the sky and drinks, or lifts a foot. Deaths: the flower closes and the reeds fold; felled, the flower rolls off; burns like a torch. The neck turns on the bone `turret`, at its own foot. Weak: from the front the flower hides its body, and the shins are rather straight.

Long shins on short thighs need `reach` of `plants_moves.py`: that of the kit turns the thigh half round its own axis for one frame.

## Root Mole

![Near by, in the game, and how it sprouts](images/units/root_mole.jpg)

A seed that sprouted and dug itself out: the halves of its coat lie on its back like a beetle's cases, between them stands the sprout, two leaves of the owner's. A striped drill for a nose, lit eyes, hands like spades. It bounds rather than runs (3.0 steps a second), digs with its whole body, airs its coat and rubs its nose when idle. It grows as a seed that rocks, splits and lets out first the sprout, then hands and nose. Weak: small as it is, the eyes are lost from behind; while it digs its claws go through the ground.

## Glaive Fern

![Near by, in the game, and her throw](images/units/glaive_fern.jpg)

A dancer of the undergrowth, the first without an HD self: a pale mask with two slits of light under a fern's curl, a cloak of five toothed fronds, three of them the owner's, and a crescent of lit amber held flat. She throws out of a whirl and goes round with it while the glaive is away. `shade` has a clip of its own (over her steps too, `upper`): she gathers it before her breast and pushes it out. Her own side sees the Shade as green glass; a foe's looks like herself (`_body` in `view/states3d.gd`). Deaths: sinks to her knees over the glaive; blown apart; spins to throw off the fire. Weak: after the swap she has no move of arrival; in a run one hardly sees her legs.

A leaf with teeth is longer than its path, and what lay beyond the end was painted as midrib: `where_on` in `plants_brush.py` measures it.

## Nightthorn

![Near by, in the game, and his stroke](images/units/nightthorn.jpg)

A flower that opens only in the dark: a pale moonflower with one light in it for a face, a hood like a folded leaf, a bell of night petals instead of legs, an arm grown into a scythe, two leaves of the owner's streaming from his neck. His owner nearly always sees him cloaked, so he was made by his outline first. The cloak took all paint away; now a baked body keeps some of its own skin under it (`_ghost` in `view/states3d.gd`, `skinned` in `fx_ghost.gdshader`), his face, scarves and blade most. Shadow Step has a clip (`blink_dark`): he comes out of the dark as a closed bud and bursts open. Merging has none, as the sim takes both away at once: that is for the Elder Bloom's `grow`, which plays slower the longer it takes. Deaths: sinks into his petals; torn; goes up like a moth in a candle. Weak: in a crowd of cloaked ones blades and scarves tangle.

![In grey: Thornblade, Glaive Fern, Nightthorn, Ironbark](images/units/plants-grey.jpg)

## Sporecaller

![Near by, in the game, and how he calls the storm](images/units/sporecaller.jpg)

An old priest of a mushroom, the pale one among the Plants: a cap like a mitre with a fallen tip and a torn fringe, five flames of the owner's on it, a stole, a beard of threads, a crook with a censer of spores that swings by itself. He shuffles on his staff, dozes off and starts up. `storm`: he throws up his arms, and the cap opens over him with its gills ablaze. `backfire`: an open hand goes out, closes, is torn back. Both also play over his steps (`upper`). Deaths: the cap comes down over him like a lid; it sails off; it shrivels. Weak: seen from behind his face and hands are under the cap, so Backfire is told by its bolt alone.

## Storm Lotus

![Near by, in the game, and its shot](images/units/storm_lotus.jpg)

A rose lotus as wide as a house that carries a thunderhead in its bowl. Nine petals beat like the bell of a jellyfish, seven of the owner's stand round the cloud, two bare stamens lean over it as lightning rods, and long roots with the owner's leaves stream behind. To shoot it claps shut, bolts climb the rods, and it bursts open and is thrown back; then it gathers itself again while it reloads, for the view waits at most 0.3 s for a blow. It grows as a bud with thunder in it. Deaths: the cloud rains itself out and the petals fall open; the cloud goes off in the bowl; it closes over the fire. Weak: the cloud hides the front petals from behind.

## Burstpod

![Near by, in the game, and how it throws](images/units/burstpod.jpg)

A weary old acorn on two root legs that carries its own egg about: a burr as big as itself, all spines, with cold light in its cracks, in an open husk with the owner's leaves round it; the cap is the owner's too. It trots as one does with a full basket, the head quiet in front. `nova_ball`: it ducks, bucks, and the burr goes over its head and becomes the ball that flies (the light is the same cyan); then it folds husk and leaves over itself and waits two seconds for the bang, starts and looks out. The new burr grows all through the cooldown and swells up once as it is ready (`ripe`, `view/ripe3d.gd`), so one sees who can throw. The clip plays over its steps too (`upper`). Deaths: it sits down leg by leg and the burr rolls out; its burr goes off on its back; it runs round alight, lies down and pops like a chestnut. Weak: at the game's distance from behind one sees burr and leaves, hardly the head.

## Elder Bloom

![Near by, in the game, and how it strikes](images/units/elder_bloom.jpg)

Two old ones who became one, nearly all light: a column of rose light in a cage of wood, roots that trail instead of feet, a carved mask with a beard in a mane of magnolia petals, hands held on by light alone, the owner's leaves as a mantle, loose petals that circle. It does not walk, it sails. It lifts a light over its head and casts it down; at rest it lets one stand in its palm and looks at it. The merge is its `grow`: a ball of light on the ground, the roots, the cage closes round it, arms, mantle, and last it lifts its head and the mane opens; made for six seconds and played over the nine the game takes. Deaths: the light leaves it upward and the wood falls, hands first; the light bursts the cage; it lifts its arms into the fire and falls in as coal. Weak: seen from behind the mane is a grey wall, and in the sphere of those who unfold one sees little of the merge.

## Kite Bloom

![Near by, in the game, and how it lifts](images/units/kite_bloom.jpg)

A hummingbird that a flower has become: wings of petals, coral at the root, pale, and their ends the owner's; a body of green leaves, a beak like a thorn, the owner's mantle on its back and two long streamers. It stands in the air and darts aside in one jerk, travels with three quick strokes and a glide that leans, and shoots from two trumpets under its wings. `lift` is a loop that goes as long as it holds somebody: it stands upright on its tail, the blossom at its throat wide open, and fans. It grows as a bud that hangs in the air beak down. Deaths: it turns about one wing like a maple seed; its wings are torn off; it climbs burning and drops. Weak: head on it is small, and the strokes are as quick as thirty pictures a second can show.

![In colour and in grey: Sporecaller, Burstpod, Elder Bloom, Storm Lotus, Kite Bloom](images/units/plants-grey-2.jpg)

## Bramble Strider

![Near by, in the game, and how it strikes](images/units/bramble.jpg)

A hunting cat that the briars wove: canes wind round a dark inside, pale thorns stand along its back, a skull of dead wood with lit eyes looks out of a ruff of the owner's leaves, two more lie over each flank. Its tail is a cane that arches over it and strikes over the head; the bud at its end opens and throws the thorn. It trots low with the head held level, and at rest it stretches, breast down. `blink`: it drops out of the air rolled up like a tumbleweed, turns over once and lands on its paws; the clip plays over its steps too (`upper`). Deaths: its forelegs fail and it falls on its side, the tail uncoils; blown apart; it rolls itself up against the fire and burns as a tumbleweed. Weak: the strike is small beside the long tail, and nothing of its own is left behind where it blinked from.

A `limb` whose path passes the upright turns its rings half round there and pinches: such ones are `grown`.

## Snapvine

![Near by, in the game, and how it reveals](images/units/snapvine.jpg)

A flytrap that has let go of the ground: two lime lobes with wine freckles and long lashes are all its head, wine-red within, two beads on stalks look about, and green light stands in the throat. Lime leaves row it like a ray, vines trail behind, two with little traps of their own; on its back lies the owner's saddle cloth. At rest it follows something small with its whole head and has it. Its beam leaves the open throat and shakes it. `reveal`: it rears, gapes at the sky and its light comes up; `stasis`: its cheeks fill, it whips its head down and spits the trap below; both play over its flight too (`upper`), and their wind-up is short, as the sim casts at once. Deaths: it goes over on its side, and the jaws snap once more on the ground; its lobes fly apart; it bites at its own flames. Weak: from behind the eyes are two dark knobs.

## Pollen Mother

![Near by, in the game, and how she fights](images/units/pollen_mother.jpg)

A dandelion clock grown old and kind: her white hair is the whole ball of seeds on their parachutes, a round face of nut wood dozes before it, a gown of green bracts hangs under it; the owner's ribbon with its bow goes round the hair. At rest she nods off, wakes, and catches a seed that got away. To fight she leans out and blows, and eight seeds after one another come loose, sail off and grow again (`attack` is a loop, as her drones never rest). She grows as a bud whose bracts turn back one by one. Deaths: the wind takes her hair lock by lock; one gust, and the whole clock is in the air; down burns in one breath, and she is bald. What flies to the foe is still a golden spine of the effects. Weak: from behind she is a ball with a bow, and the face is seen only from in front.

## Bulb Ward

![Near by, in the game, and how he shelters](images/units/bulb.jpg)

A shy little monk of garlic: a robe of papery skins with rosy streaks from the neck to the ground, two lit eyes in a clove of a head, a clove of light between his hands; the tuft of leaves on his crown is the owner's. At a noise he draws his head in and looks out with one eye. `ward`: the robe flies up and stands over him like a parasol, the light in the middle of it; `wall_in`: hands into the ground to the wrists, and up with it; `mirage`: twice round on his heel with the skins flat out. All three play over his steps too (`upper`). Deaths: he kneels and the skins fall open one after the other; they fly, and a naked clove is left; dry paper burns in a breath. Weak: from behind he is a bulb with a tuft.

## Seed Gate

![Near by, in the game, and how it roots](images/units/seed_gate.jpg)

A pod of white birch bark that flies under three maple keys, as they have always flown. The scars in birch bark look like eyes; one of them is awake, and it is its face. The owner's is a band over each blade. `load`: it opens below, draws in and shuts with a gulp; `unload`: the husks fly open; both play over its flight (`upper`). To root (`set`, 1.4 s, backwards to fly again) the keys brake, four roots strike down to the ground three cells below, and the husks spread flat while the light slides down the roots like a bead on strings, where one sees it from above (`s_idle`); rooted it takes in and sets down with that light (`s_load`, `s_unload`). The roots are one bone each, curled up under the pod and drawn out nine times as long. Deaths, with a set of their own for the rooted form, whose roots let go first: it spins down as a key does and its husks fall open; it is blown apart; the keys burn like paper and it drops. It has no weapon, so its `attack` is never played.

## Watchpod

![Near by, in the game, and how it watches](images/units/watchpod.jpg)

A paper lantern of a husk, smoke-grey with dark veins and moonlight in it, and under it seven berries of a real plant that people call doll's eyes: white, with a black pupil, each on a coral stalk. Each looks somewhere else, in jumps, as eyes move, and now and then all of them follow the same thing. The crown of leaves is the owner's. To watch (`set`, 0.7 s) the husk flies open round the light and the stalks reach out to all sides; then it turns slowly (`s_idle`). Deaths, with a set of their own for the open form: the lantern goes out and the eyes look down one after the other; eyes everywhere; it goes up like a burning paper lantern and only its wire comes down. Its owner sees it cloaked nearly always, and the pale husk and the eyes carry it then. Weak: cloaked, the coral of the stalks is nearly gone.

## Canopy Ark

![Near by, in the game, and how it calls](images/units/canopy_ark.jpg)

An old whale of silvered driftwood that carries a wood on its back: five crowns in different greens, every fifth leaf cream, as on the handkerchief tree. Its flukes are leaves, and the two big side fins are the owner's. Six jade knots along its flanks light one after the other when it shoots. Each ability has its own act: for the canopy the whole wood spreads wide, for the slowing of time it makes one long stroke of the tail, and to call its own it sings, with its mouth opening three times. Deaths: it goes out and sinks to the ground with its wood; the wood flies off in crowns and the bare hull comes down flat; it burns to a black trunk. Weak: from above the wood hides the knots on the far side, and the slow stroke of the tail is a quiet sign beside the clock on the ground.

## The houses

They look along -y, toward the camera, and somebody lives in each. Warm wood is the ground of all, sap of amber their light, and what one has to know stands where the camera sees it: nothing before the sign, blossom behind and beside it. The owner's colour is flowers, a ribbon, a leaf beside the door.

### Bloomwood

![Near by, in the game, and while an Ark grows](images/units/bloomwood.jpg)

An old tree whose two boughs have grown into a heart, and between them hangs its own, of amber, and beats twice, as hearts do. Apple blossom stands behind and beside it, never before. In the foot is a round door with light in it, where a Root Mole lives (the painted one of `root_mole.py`): it looks left and right, sniffs, and goes in for a while. The flowers and the two long leaves beside the door are the owner's. `work`, while an Ark is in the queue: the top crown swells and a whale's tail of leaves comes up out of it and slaps twice; the mole looks up at it. Death: one last beat, the heart falls and rolls out on the steps, then the boughs that held it break apart. Thick boughs use `Old` instead of `Limb`: with that one the grain of a bough so thick runs zigzag. Weak: from behind (never seen in the game, all houses look one way) the heart is half hidden; the mole's face is dark at the game's distance, its nose and hands say who it is.

### Sap Tap

![Near by, in the game, and how it ends](images/units/sap_tap.jpg)

A cask that grew: nine staves of bark round a well of sap, held by hoops of vine and a ribbon of the owner's; through a spout it drips into a cup of leaves. Who taps it is a woodpecker on the last dead bough, with a crest of the owner's: a burst of blows, a look round, another burst, a shake of its wings. Death: the sap swells, the bird flies off, and the staves fall open like a flower. Weak: its feet are plain pegs.

### Ore Root

![Eight on the ore beside the Bloomwood](images/units/ore_root.jpg)

The drill that stands on an ore patch: a maple key, the seed that spins as it falls, has come down on the ore and never stopped. Its two wings, whose outer half is the owner's, turn a root twisted like an auger down between the crystals. Nothing else moves, and nothing else is there: three stilt roots under it were tried and went, since patches stand 1.4 cells apart, often one behind the other, and the stilts made a thicket that hid the ore. Clips: `work` (one turn in 4 s, two bites; each starts elsewhere in it, by the house's number), `idle` (stands and waits for the wind), `still` (no Bloomwood near: the wings hang), `rise` (played as far as it is built: it comes down spinning and bites its way in), `death` (it whirls up once more and falls flat). Weak: where a wing points at us one sees only its edge.

### Bower

![Near by, in the game, and while it rocks a pod](images/units/bower.jpg)

A nursery. Two boughs bend to each other and make an arbour, grown over with jade vine, whose flowers are pale green in truth. From it hang three pods with light in them, and one sees who grows in each: curled up, asleep, two leaves on the head. Their caps are the owner's. A dormouse on the beam minds them; she sleeps, flicks an ear, and now and then looks whether all is well. `work`: she is awake and rocks the large pod, which swells and opens by a hand's breadth. Below is a bed of moss for whoever is ready. Death: the lights go out, the pods fall and lie open and empty, the boughs fall back, she runs. Weak: the sleepers are seen near by only, far off it is light in a pod; the bed is a plain spot of green.

### Spore House

![Near by, in the game, and four blows of the smith](images/units/spore_house.jpg)

A smithy under a parasol. The foot of the great mushroom is the furnace, its cap the bellows: it breathes, and lets spores go. Before it a stag beetle works at an anvil of ironwood on a blade of leaf, red hot; his hammer is a walnut, finished thorns stand in a tub of leaves. His wing cases are the owner's, and the skirt round the mushroom's neck. `work`: four blows a round, the cap is pressed out with each, sparks at the anvil (bone `spark`). In `idle` he leans on the hammer, turns the blade over, looks up at the cap. Death: one breath too many, the spores burst out, the cap folds down over the foot, and the beetle opens his wing cases and flies. Weak: from above the cap is most of the house; the smith's face is hidden behind his antlers.

### Glass Bud

![Near by, in the game, and how it ends](images/units/glass_bud.jpg)

A bud of five glass petals closed round a light, on a root, held by green leaves of which two are the owner's. Glass is painted here, not seen through: the light shows warm in the middle of each petal, the rims are bright, one long gleam lies on it. It breathes and opens by a hair's breadth; five fireflies go round it, each its own way, and flash one after the other. Death: the light goes out, the petals fall outward one by one, the fireflies scatter. Weak: at the game's distance a firefly is two dots.

### Lattice

![Near by, in the game, and how it ends](images/units/lattice.jpg)

What winter leaves of a lantern fruit: a cage of lace with the berry still in it, and the berry shines. Leaves of the husk are left at its foot, the owner's. On a twig before it sits a chameleon and studies how things change: it rocks before each step, as they do, and its eyes look about, each for itself. `work`: the berry turns and swells, the cage with it, both eyes are on the light, and the tongue shoots out. Death: the light goes out, the lace sinks together, it drops and runs. Weak: it is nearly the green of the grass; the cream line on its flank and its bars carry it.

### Seen in a fight of 60

At the game's distance, against the Blight and Beasts in its colour: one sees whose side everybody is on, and each kind by its outline. All deaths of all units, by all three causes, side by side: withered, in pieces and burnt are three different ends everywhere. What was mended after it: who died cloaked (Nightthorn, Watchpod) kept the blue veil and neither withered nor burnt (`tests/veil_check.gd`); the Canopy Ark still looked alive two seconds after its death. What stays: the great flyers (Canopy Ark, Pollen Mother, Storm Lotus) cover who fights under them.

Two traps: a profile for `loft` that runs to radius 0 crashes the baker where the curve overshoots (0.02 is enough), and blue-greens come out bluer than written.

### First Light and Sundial

Two that are one plant each. They stand on roots on bare ground (`rootwork` in `plants_houses_wild.py`, which also has `moth`). What is small is made of one piece: loose petals are lost in the coarser meshes of the game.

![First Light near by, in the game beside others, and how it ends](images/units/first_light.jpg)

First Light is an arum as high as a tower that once opened at dawn and has not let the morning go; its spike glows and three moths go round it. The owner's are three leaves at its foot. Death: one last bright breath, then it wilts from the lip down, and the moths do not know where to go. The moths fly in a wide ring that is low in front, so that none stands before the spike. Weak: in the game they are only flecks.

![Sundial near by, in the game, and its clips](images/units/sundial.jpg)

Sundial is the stump of a tree so old that one counts its years as hours, with twelve flowers round the rim; the hour is a snail. The owner's is the leaf of the new shoot, which is the hand, and two at the foot. `idle`, 24 seconds: the snail goes once round, the flowers open before it and close behind. `work`: a day in four seconds. Death: all hours strike at once, then they shut for good. Weak: the snail is small in the game; one reads the open flowers first.

### Halo Shrine

![Near by, in the game, and how it ends](images/units/halo_shrine.jpg)

A hollow snag in which an owl sleeps; behind its head stands a night flower, pale and dark petals by turns round a ring of light, like a halo. The owner's are two long leaves that hang like the ends of a stole. `idle`, 14 seconds: it opens one eye, then both, turns its head nearly all the way round, shakes its wings and sleeps again. `work`, as the Shadow Step is learnt: the flower shuts, the owl is gone, and then it is there again. Death: the ring goes out first, the owl wakes, looks round and flies off, the petals fall and the snag breaks down. Weak: from far away the dark petals are lost against the grass and only the pale ones tell.

### Recall Lotus

![Near by, in the game, and at work](images/units/recall_lotus.jpg)

Its flower is long over; what it has kept of it is the pod, so that nobody takes it for the Storm Lotus. Seven large seeds lie on it like beads in low pale cups, a dull side up; when it remembers one, that one lifts and rolls over to the side that shines. First there were sixteen in dark holes: many people cannot bear such a picture, so no clusters of small holes, here or anywhere; where a seed is gone there is a smooth pale dimple. A frog on its leaf keeps count: it turns its head to each, puffs up its throat and once hops. The owner's are the last petals, under the pod. `work`, as the storm is learnt: light runs round the pod. Death: one seed after another goes out, the pod nods to the ground, the frog leaves in two leaps. Weak: near by one sees the corners of the beads.

### Mirror Court

![Near by, in the game, and at work](images/units/mirror_court.jpg)

A narcissus that has bent over its pool for so long that the one in the water no longer does all that it does: late when they nod, first when they look aside. Two young ones stand beside it and copy it. The owner's are three of the long leaves. `work`, as one learns to be quicker than oneself: the reflection comes up out of the water, turns once and goes back. Death: the one in the water goes out first, then the flower bends down to look for it and lies with its face in the pool. The reflection is a flat flower on the water, no mirror. Weak: the owner's leaves stand partly behind the flowers.

### Ring Dock

![Near by, in the game, and while something grows in it](images/units/ring_dock.jpg)

Two boughs hold up a hoop of twisted bindweed, out of which flies what flies in this land. On top sits a dragonfly: it looks round, takes off, goes once through the ring to see that the way is clear and lands again. The owner's are the five trumpets, which turn in the wind. `work`: a bud full of light swells in the ring, the trumpets sound one after another, the dragonfly stands in the air above. Death: the trumpets shut, the dragonfly is off, the hoop cracks and falls forward. What is made flies out of the ring, small at first, and bends down to where the sim has put it (`come_out` in `view/fx_spells.gd`). Weak: what is large, as the Storm Lotus, is wider than the ring as soon as it is through.

### Loom

![Near by, in the game, and how it ends](images/units/loom.jpg)

Two saplings bent toward each other, a bough tied across them, and a cloth of leaf that comes down over a roll and runs out over the ground like a path; its broad borders are the owner's. Who weaves it is a fat caterpillar on the upper bough, humping there and back under elder blossom. `work`: the shuttle flies, the threads change, and something behind the cloth presses a knee and a fist against it. Death: the saplings spring apart, the cloth sinks, and out of the caterpillar comes a moth and flies away. Each sapling is a `grown` of its own: melted into one they would stretch like rubber as they part. Weak: there is no opening for who comes out; he simply stands before it.

### Dew Still

![Near by, in the game, and how the dew is handed down](images/units/dew_still.jpg)

A winding stalk with three bells of lily of the valley, and four cupped leaves that hand the dew on, one to the next, down into a bowl of light: each bends under the drop and lets it slide. Dew is the point here, so its light is pale mint instead of amber. At the bowl drinks a fat ladybird, its wing cases in the owner's colour, as are the two ribbons at the top; it starts back when a drop falls and shakes its wings. Death: all drops come down at once, the stalk sinks winding, and the ladybird opens its wings and is gone. How full it is shows (`fills`): the dew on the leaves comes one leaf after the other from below, the light spreads over a dull bowl, and it flares while it fills somebody's shield.

### Pitcher

![Near by, in the game, and as it spits](images/units/pitcher_pit.jpg)

A pitcher plant with a fat lip of the owner's colour and sap inside. In its mouth sits a tree frog and holds on to the lip: its eyes are why nobody hides here. `idle`: it breathes, he looks left and right, and once the lid claps at a fly. `attack`: it is already full as the clip begins (the shot leaves at once), spits with its whole body, and the frog ducks. It turns to whom it shoots (`TURNS` in `view/units3d.gd`). Death: it sags like a sack, and the frog leaps out. Weak: from behind one sees only the lid and the belly.

## Underneath, and its Puffs

![Among its Puffs, in the game](images/units/underneath.jpg)

One of the three heroes of the Last Stand ([sketch](sketches.md)). Black green, acid green and the light, no fourth colour, no owner's gold, and nowhere a face, so no dot in the middle of the cap either. `tools/models_painted/underneath.py`, `underneath_motion.py`; the Puffs `puff.py`, `puff_motion.py`, with three looks.

- **Seen from above the cap is the silhouette**: a lip of light round a black field, a bite gone from the edge, rays no two of which begin at the same place. The hem of the veil lies round it as a second, torn ring.
- **Eight sectors with two joints each** (`rim`, `lip`): it beats like a jellyfish as it walks, gathers and shoots on, and for the Great Fruiting it turns itself inside out, with the same again, small, standing in the midst (`inner`, asleep at a hundredth of its size).
- **Clips**: `idle`, `walk` (3.4 cells a second), `attack` (the cap as a whip), `cast_cap`, `take_root` and `rooted` (as long as it stands so), `cap_ring`, `fruiting`, `hit`, `rise` (the ground bulges, then the cap), `death` (as an ink cap goes).
- **Dark things** need `brush.TONES` lowered: by rule no colour may be black, and here one has to be.
- **The Puffs** run in two hops, throw themselves cap first, swell and burst. 1700 to 2000 triangles, seven or eight bones, pictures of 256.

## The Gardener, who leads them

![As she stands on the prepare screen, without the owner's cloth](../art/hud/people/gardener.webp)

A tall, calm woman of seventy who looks at one as at a seed ([commanders.md](commanders.md)). A bust to the hips for the screens, never in the field: `tools/models_painted/gardener.py` and `gardener_motion.py`, built into `art3d/people/`. In one palm a seedling whose bead shines, in the other hand her shears, soil under her nails, ivy in the braids, and the Bower's dormouse asleep on her hat. The owner's are the tips of the leaves, the sash, and the band and ribbons of the hat.

- **Measure**, the same for all three commanders, so that they make one set: hips cut at z 0, eyes at 1.72, nothing above 2.3.
- **Stance** is in the clips (`base`), not in the model: hips, chest and head turned apart, one shoulder lower, one brow higher, the eyes a little past us.
- **Clips**: `idle` (8 s: to the seedling, to you), `look`, `chosen` (1.6 s: she breathes on the bead, it opens, the dormouse wakes and looks).
- **The face** is smoothed where it should be a plane (`planes`): the light on people has three hard tones, and a dent of a millimetre is a dark blot in it.
- A bake takes nine minutes. To look: `tools/hud/people.gd -- gardener look=out.png near=1`; to write the pictures, the same without `look`.
- Weak: the thumb of the hand with the shears is hard to read.
