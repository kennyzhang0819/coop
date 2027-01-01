extends RefCounted
## The colour of what is dyed on a body: the alpha of its picture, the material "team" of a simple one. A unit has colours of its own and wears
## its owner's as a badge (docs/painted.md). Who still has more than a badge in the alpha stands in OF, with a colour of his own for it;
## whoever repaints him by the rule takes his line out, and the badge is the owner's.

const RACES := {"humans": "a8503a", "beasts": "9a4a2c", "plants": "4c9a4a", "blight": "6a5f58", "wild": "77805a", "neutral": "9a9a9a"}
const OF := {
	"archer": "2f7f86", "sapper": "b8562f", "howitzer": "77804c", "marksman": "3d5f4c", "raider": "8e2f3c", "mechanic": "c2902f", "skyhawk": "b5762e",
	"rover": "a8452f", "thunderer": "3f9a86", "buggy": "c4681f", "flamer": "c4681f", "ambulance": "4fa58c", "chopper": "8fa3b0", "snapmine": "b58a35",
	"bomber": "c9b07a", "hacker": "3f8f9a", "autogun": "b58a35",
	"quillback": "9a6236", "rhino": "a5482c", "moth": "d9c08a", "ore_beetle": "8c6a2f", "snapper": "3f9a78", "puffer": "5f6a34",
	"toad": "d07a26", "gazer": "b5622f", "nurse": "a8642c", "croc": "2f7a74", "mosquito": "7c2436", "bat": "7d4530", "blightwing": "8f9a5a",
	"locust": "b3a640", "nest": "a8623c", 
	"thornblade": "3f9a4a", "ironbark": "b5532a", "dew_lens": "7fbf9a", "sun_reed": "4c9a3f", "root_mole": "7fb13c", 
	"nightthorn": "a9bdd0", "sporecaller": "c4553a", "storm_lotus": "c23d78", "burstpod": "6d9a3a", "elder_bloom": "d98aa6", 
	"bramble": "7f2f4a",
	"basic": "4f4a4c", "basic_2": "8f7d5a", "basic_3": "3f6f68", "basic_b": "a08050", "brute": "7a4a30", "hulk": "5c6650", "runner": "8a4a30",
	"bloater": "6e2a2a", "orc_warlord": "b9ad8c", "battle_bus": "4d5b66", "freighter": "3f3d40", "wound": "9a8f78", }


static func of(art: String, race: String, owner: Color, painted: bool) -> Color:
	if OF.has(art):
		return Color(OF[art])
	return owner if painted else Color(RACES.get(race, RACES.neutral))
