extends RefCounted
## Who is in the demo (docs/demo-guide.md), and in what numbers they fight.

const FACTIONS: Array[String] = ["humans", "beasts", "plants", "blight"]
const NAMES := {"humans": "Humans", "beasts": "Beasts", "plants": "Plants", "blight": "Blight"}
const KINDS := {
	"humans": ["archer", "sapper", "howitzer", "howitzer_set", "skyhawk", "skyhawk_set"],
	"beasts": ["wolf", "quillback", "rhino", "moth"],
	"plants": ["thornblade", "ironbark", "sun_reed", "dew_lens"],
	"blight": ["shambler", "runner", "brute", "hulk"],
}
const ARMY := { # one after the other, again and again; the first stand in front
	"humans": ["sapper", "archer", "flamer", "archer", "raider", "archer", "sapper", "howitzer", "chopper", "archer", "marksman", "archer", "thunderer", "ambulance", "raider", "sapper", "skyhawk", "flamer", "archer", "howitzer"],
	"beasts": ["wolf", "snapper", "wolf", "quillback", "puffer", "wolf", "rhino", "quillback", "bat", "toad", "wolf", "snapper", "blightwing", "puffer", "nurse", "snapper", "moth", "quillback", "wolf", "quillback"],
	"plants": ["thornblade", "ironbark", "thornblade", "glaive_fern", "bramble", "thornblade", "sun_reed", "kite_bloom", "sporecaller", "thornblade", "dew_lens", "bramble", "thornblade", "elder_bloom", "storm_lotus", "glaive_fern", "thornblade", "ironbark", "sporecaller", "kite_bloom"],
	"blight": ["shambler", "brute", "runner", "shambler", "slinger", "bloater", "shambler", "ghoul", "runner", "hulk", "shambler", "slinger", "brute", "shambler", "ghoul", "runner", "warlord", "shambler", "slinger", "bloater"],
}
const MEASURED := { # the armies `measure=1` counts with: left as they are, or its numbers cannot be compared with older ones
	"humans": ["archer", "sapper", "archer", "howitzer", "archer", "archer", "skyhawk", "sapper", "archer", "archer", "sapper", "howitzer"],
	"beasts": ["wolf", "quillback", "wolf", "wolf", "rhino", "quillback", "wolf", "wolf", "moth", "quillback", "wolf", "quillback"],
	"plants": ["thornblade", "ironbark", "thornblade", "dew_lens", "thornblade", "sun_reed", "thornblade", "ironbark", "thornblade", "dew_lens", "thornblade", "thornblade"],
	"blight": ["shambler", "runner", "shambler", "brute", "runner", "shambler", "runner", "shambler", "brute", "shambler", "hulk", "runner"],
}
const BASE := {"humans": ["citadel", "mechanic"], "plants": ["bloomwood", "root_mole"], "beasts": ["great_den", "ore_beetle"]}
const FORMS := {"howitzer_set": "Howitzer, sieged", "skyhawk_set": "Skyhawk, landed"}


static func all() -> Array:
	var out: Array = []
	for f in FACTIONS:
		out.append_array(KINDS[f])
	return out


## With those of the armies and the bases.
static func everybody() -> Array:
	var out := all()
	for f in FACTIONS:
		for k: String in ARMY[f] + MEASURED[f]:
			if not k in out:
				out.append(k)
	return out + BASE.values().reduce(func(a: Array, b: Array) -> Array: return a + b, [])


static func name_of(kind: String, defs: GDScript) -> String:
	return FORMS.get(kind, defs.UNITS[kind].name)
