extends RefCounted
## All numbers of the game, read once from data/. Seconds everywhere; the sim turns them into ticks.

const TICK := 20
const DT := 1.0 / TICK
const DIFF := { # what a difficulty changes on the enemy's side
	"casual": {"name": "Easy", "budget": 0.35, "hp": 0.8, "dmg": 0.6, "tier": 0.6, "camp": 0.4},
	"normal": {"name": "Normal", "budget": 0.65, "hp": 1.0, "dmg": 0.85, "tier": 0.8, "camp": 0.65},
	"hard": {"name": "Hard", "budget": 0.97, "hp": 1.0, "dmg": 1.0, "tier": 1.0, "camp": 0.9},
	"brutal": {"name": "Cruel", "budget": 1.75, "hp": 1.0, "dmg": 1.1, "tier": 1.25, "camp": 1.3},
}
const MUTATORS := {
	"none": {"name": "None", "text": "The mission as it is."},
	"cloaked": {"name": "We Move Unseen", "text": "All enemy units are cloaked."},
	"boom": {"name": "Self Destruction", "text": "Enemies burst when they die."},
	"fast": {"name": "Speed Freaks", "text": "Enemies move twice as fast."},
	"tough": {"name": "Barrier", "text": "Enemies gain a shield when first damaged."},
	"storms": {"name": "Storm Front", "text": "Spore storms roam the map after your units."},
}

static var UNITS := {}
static var ABILITIES := {}
static var UPGRADES := {}
static var COMMANDERS := {}
static var FACTIONS := {} # race -> one who commands it with the base kit alone: no powers, no rule of his own
static var HEROES := {} # who is played in modes with one hero: data/heroes.json, docs/heroes.md
static var KITS := {} # the pieces that change the base kit: data/kits.json
static var POWERS := {}
static var CAMPS := {}
static var NODES := {} # what a commander learns from one mission to the next: data/nodes.json
static var _near := {}
static var LEVELS := {} # and the experience for it: data/levels.json
static var RULES := {} # army cap, income, distances: data/rules.json


static func load_all() -> void:
	if not UNITS.is_empty():
		return
	ABILITIES = read("res://data/abilities.json")
	UPGRADES = read("res://data/upgrades.json")
	COMMANDERS = read("res://data/commanders.json")
	for c: Dictionary in COMMANDERS.values():
		if c.has("units"): # his own troops: no faction stands behind him
			continue
		FACTIONS[c.race] = c.duplicate(true)
		FACTIONS[c.race].merge({"name": String(c.race).capitalize(), "powers": [], "kit": {}, "rules": []}, true)
	KITS = read("res://data/kits.json")
	HEROES = read("res://data/heroes.json")
	POWERS = read("res://data/powers.json")
	RULES = read("res://data/rules.json")
	CAMPS = read("res://data/camps.json")
	NODES = read("res://data/nodes.json")
	LEVELS = read("res://data/levels.json")
	_near = {}
	for id: String in NODES: # each line is written at one end
		for o: String in NODES[id].near:
			_near.get_or_add(id, []).append(o)
			_near.get_or_add(o, []).append(id)
	var raw := read("res://data/units.json")
	raw["ore"] = {"name": "Ore", "b": 2, "bh": 1, "race": "neutral", "hp": 1, "resource": "ore", "src": "Mineral Field"}
	raw["vent"] = {"name": "Vent", "b": 3, "race": "neutral", "hp": 1, "resource": "gas", "src": "Vespene Geyser"}
	for k: String in raw: # a commander's own kind, which borrows a body and the numbers it does not name
		if raw[k].has("from"):
			var own: Dictionary = raw[raw[k].from].duplicate(true)
			own.merge({"art": raw[k].from}, false)
			own.merge(raw[k], true)
			for f: String in own.keys():
				if own[f] == null:
					own.erase(f)
			raw[k] = own
	for id: String in COMMANDERS:
		for k: String in COMMANDERS[id].get("units", []) + COMMANDERS[id].get("houses", []):
			raw[k].merge({"flesh": raw[k].race, "scheme": id}, true)
			raw[k].race = COMMANDERS[id].race
	for k: String in raw:
		var d: Dictionary = raw[k]
		if d.has("like"):
			var base: Dictionary = raw[d.like].duplicate(true)
			for drop: String in ["abilities", "w", "cloaked"]:
				base.erase(drop)
			base.merge(d, true)
			base["base"] = d.like
			d = base
		var full := {"art": k, "pre": "", "scale": 1.0, "armor": 0, "shield": 0, "attrs": [], "speed": 0.0, "sight": 9, "cost": [0, 0], "supply": 0,
			"time": 1, "w": [], "abilities": [], "makes": [], "ups": [], "req": [], "air": false, "regen": 0.0, "race": "neutral", "text": "", "src": "", "k": "", "scheme": ""}
		full.merge(d, true)
		full["face"] = d.get("base", k) if full.scheme != "" else full.art # its portrait: who wears a commander's colours has one of its own
		full["flesh"] = d.get("flesh", full.race) # what comes off it when it is hit: for the view only
		if full.has("b"):
			full["structure"] = true
			full["r"] = maxf(full.b, full.b if full.get("drill", false) else full.get("bh", full.b)) / 2.0
			if not full.attrs.has("structure"):
				full.attrs = full.attrs + ["armored", "structure", "mech" if full.race in ["humans", "plants"] else "bio"]
		for w: Dictionary in full.w:
			w.merge({"b": {}, "n": 1, "t": "g", "fx": "", "min": 0.0})
		full["armed"] = not full.w.is_empty()
		full["kind"] = k
		UNITS[k] = full


## A commander, or a faction nobody in particular commands.
static func who(id: String) -> Dictionary:
	return COMMANDERS.get(id, FACTIONS.get(id, {"powers": [], "race": "blight"}))


## The nodes a node touches.
static func near_of(id: String) -> Array:
	return _near.get(id, [])


static func read(path: String) -> Dictionary:
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	assert(v is Dictionary, "cannot read " + path)
	return v


static func ticks(seconds: float) -> int:
	return roundi(seconds * TICK)
