extends RefCounted
## The colour of what is dyed on a body: the alpha of its picture, the material "team" of a simple one. It is the owner's: crimson the player,
## gold the ally (OWNERS in units3d.gd), no blue. The Blight is known by its violet growth; its cloth is what it was buried in, by OF.

const OF := {
	"basic": "4f4a4c", "basic_2": "8f7d5a", "basic_3": "3f6f68", "basic_b": "a08050", "brute": "6b5132", "hulk": "5c6650", "runner": "8a4a30",
	"bloater": "54402f", "orc_warlord": "b9ad8c", "battle_bus": "4d5b66", "freighter": "3f3d40", "night_mail": "c4b798", "wound": "9a8f78"}


static func of(art: String, owner: Color) -> Color:
	return Color(OF[art]) if OF.has(art) else owner
