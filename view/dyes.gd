extends RefCounted
## The colour of what is dyed on a body: the alpha of its picture, the material "team" of a simple one. It is the owner's: the
## player's as he has chosen it (gold unless he does), the ally crimson, or gold beside a crimson player. No blue. The Blight is known by its violet growth; its cloth is what it was buried in, by OF.

const OF := {
	"basic": "4f4a4c", "basic_2": "8f7d5a", "basic_3": "3f6f68", "basic_b": "a08050", "brute": "6b5132", "hulk": "5c6650", "runner": "8a4a30",
	"bloater": "54402f", "orc_warlord": "b9ad8c", "battle_bus": "4d5b66", "freighter": "3f3d40", "night_mail": "c4b798", "wound": "9a8f78"}


## What a player can choose from: no blue, which the owner of the game does not like, and no violet, which is the Blight's.
const CHOICE := {"gold": Color("e0a82e"), "teal": Color("1fb5a6"), "green": Color("3fae49"), "orange": Color("e8742a"), "white": Color("e6e2d6"), "pink": Color("e85fa0"), "crimson": Color("c8323c")}

static var _owners: Array[Color] = [CHOICE.gold, CHOICE.crimson, Color("7d48c8"), Color("9a9a9a")]


static var together := false # the ally wears the player's colour: in Last Stand the garrison is one's own side, and red is the enemy


static func owner(i: int) -> Color:
	return _owners[0 if i == 1 and together else mini(i, 3)]


static func choose(name: String) -> void:
	_owners[0] = CHOICE[name]
	_owners[1] = CHOICE.gold if name == "crimson" else CHOICE.crimson


## With one hero, who has colours of his own, the whole fortress and who holds it are allies: they wear gold, and nothing of them is red.
static func hold(gold: bool) -> void:
	_owners[1] = CHOICE.gold if gold or _owners[0] == CHOICE.crimson else CHOICE.crimson


## As bright as a dot on the minimap has to be.
static func dot(i: int) -> Color:
	if i > 1:
		return Color("a877ff") if i == 2 else Color("a39a8c")
	var c := owner(i)
	return (c * (1.0 / maxf(c.r, maxf(c.g, c.b)))).lerp(Color.WHITE, 0.16)


static func of(art: String, owner: Color) -> Color:
	return Color(OF[art]) if OF.has(art) else owner
