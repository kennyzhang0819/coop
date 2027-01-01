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
const ARMY := { # one after the other, again and again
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


## With those of the bases.
static func everybody() -> Array:
	return all() + BASE.values().reduce(func(a: Array, b: Array) -> Array: return a + b, [])


static func name_of(kind: String, defs: GDScript) -> String:
	return FORMS.get(kind, defs.UNITS[kind].name)
