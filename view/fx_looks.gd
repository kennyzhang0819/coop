extends RefCounted
## What each weapon, burst, ability, area and state looks like. Data for view/fx3d.gd, zones3d.gd and states3d.gd.

# fx_puff.gdshader
const GLOW := 0
const FIRE := 1
const SMOKE := 2
const FLASH := 3
const SPARK := 4
const PETAL := 5
const DROP := 6
const HOOP := 7
const SPLINTER := 8
const CROSS := 9
const STAR := 10
const CHEVRON := 11
const SHACKLE := 12
const EYE := 13
const UNFED := 14
const STRIPES := 15 # how many: the seed, in quarters

# fx_streak.gdshader
const BEAM := 0
const ARROW := 1
const TRACER := 2
const SHELL := 3
const GLOB := 4
const SPINE := 5
const POLLEN := 6
const BOLT := 7
const TONGUE := 8
const JET := 9
const BLADE := 10
const PILLAR := 11
const STREAM := 12
const AIM := 13

# fx_mark.gdshader
const SCORCH := 0
const PUDDLE := 1
const SHOCK := 2
const CUT := 3
const CLAWS := 4
const POOL := 5
const CLOSING := 6
const ROOTS := 7
const HASTE := 8
const PLOT := 9
const CRACKS := 10

const TONES := {
	"fire": Color(1.0, 0.5, 0.12), "gold": Color(1.0, 0.78, 0.25), "cyan": Color(0.35, 0.88, 1.0), "leaf": Color(0.62, 0.92, 0.16),
	"purple": Color(0.72, 0.32, 1.0), "pink": Color(1.0, 0.5, 0.78), "red": Color(1.0, 0.22, 0.14), "steel": Color(0.85, 0.9, 1.0),
	"bone": Color(0.94, 0.88, 0.72), "bile": Color(0.68, 0.9, 0.12), "rot": Color(0.66, 0.24, 0.86), "green": Color(0.45, 1.0, 0.45),
	"night": Color(0.45, 0.68, 0.95), "coral": Color(1.0, 0.55, 0.43), "blue": Color(0.35, 0.6, 1.0),
}

# What flies: shape, tone, half width, length; muzzle 0 to 3, hit, what it leaves behind it
const SHOTS := {
	"shot/arrow": [ARROW, "fire", 0.13, 1.5, 0, "spark", ""],
	"shot/longarrow": [ARROW, "gold", 0.17, 2.6, 1, "spark", ""],
	"shot/bullet": [TRACER, "gold", 0.11, 1.5, 1, "spark", ""],
	"shot/shell": [SHELL, "fire", 0.17, 1.0, 1, "blast", ""],
	"shot/bigshell": [SHELL, "fire", 0.27, 1.9, 3, "blast", ""],
	"shot/rocket": [SHELL, "fire", 0.16, 1.2, 1, "blast", "smoke"],
	"shot/plasma": [GLOB, "rot", 0.5, 2.2, 2, "splat", "drip"],
	"shot_humans_new/snapmissile": [SHELL, "gold", 0.22, 1.6, 2, "blast", "smoke"],
	"shot_humans_air/missile": [SHELL, "fire", 0.17, 1.4, 1, "blast", "smoke"],
	"shot_humans_air/squib": [SHELL, "gold", 0.13, 0.9, 1, "blast", "smoke"],
	"shot_humans_air/heavybolt": [TRACER, "fire", 0.2, 2.6, 2, "blast", ""],
	"shot_beasts/spit": [GLOB, "bile", 0.2, 1.0, 0, "splat", ""],
	"shot_beasts/bile": [GLOB, "bile", 0.24, 1.1, 0, "splat", ""],
	"shot_beasts/bigbile": [GLOB, "bile", 0.42, 1.8, 1, "splat", "drip"],
	"shot_beasts/spine": [SPINE, "bone", 0.13, 1.1, 0, "bone", ""],
	"shot_beasts/barb": [SPINE, "bone", 0.12, 0.9, 0, "bone", ""],
	"shot_beasts/needle": [SPINE, "bone", 0.11, 1.4, 0, "bone", ""],
	"shot_beasts_air/blight": [GLOB, "leaf", 0.26, 1.3, 0, "splat", "drip"],
	"spin_beasts/glaive": [BLADE, "bone", 0.36, 1.5, 0, "bone", ""],
	"spin_beasts_air/larva": [GLOB, "pink", 0.34, 1.2, 0, "splat", ""],
	"shot_plants/thorn": [SPINE, "cyan", 0.15, 1.3, 1, "petal", ""],
	"shot_plants/puff": [POLLEN, "gold", 0.32, 1.1, 0, "petal", ""],
	"shot_plants/slug": [POLLEN, "gold", 0.4, 1.9, 2, "bloom", "pollen"],
	"shot_plants/bloom": [POLLEN, "pink", 0.52, 2.0, 2, "bloom", "pollen"],
	"shot_plants/seed": [POLLEN, "cyan", 0.34, 1.4, 1, "bloom", ""],
	"shot_plants_air/twin": [SPINE, "cyan", 0.14, 1.4, 0, "petal", ""],
	"spin_plants_new/glaive": [BLADE, "green", 0.42, 1.8, 0, "petal", ""],
	"storm_plants/storm": [POLLEN, "night", 0.42, 2.0, 1, "bloom", "pollen"],
}
const RACE_TONE := {"humans": "fire", "beasts": "bile", "plants": "cyan", "blight": "rot", "neutral": "steel", "stone": "steel"}

# Areas: kind of fx_zone.gdshader
const DANGER := 17 # the one mark for whatever of the foe is about to strike a place
const OWN := -1 # a hero's: area_<kind> draws all of it
const ZONES := {"storm": 0, "ward": 1, "warp": 2, "murk": 3, "wall": 4, "trap": 5, "charge": 6, "slam": 18, "doom": 18, "bile": 7, "nuke": 8, "reveal": 9, "rain": 10, "burn": 11, "canopy": 12, "nova": 13, "haze": 16, "honey": 20, "drool": 20, "pool": 20, "roots": OWN, "ring": OWN, "great_light": OWN, "famine": OWN, "standard": 19}
const PAWS := 21 # round Pack Alpha
const GIVES := 22 # the edge of a field that gives back shields
const FIELD := 14
const SUNNY := 15

# Events of the sim: who draws them is `_on_<event>` in fx3d.gd
const EVENTS: Array[String] = ["fire", "land", "die", "boom", "beam", "nuke", "blink", "mend", "fungus", "spray", "tongue", "ring", "pod", "strike", "power",
	"built", "raise", "dig", "trained", "known", "grow", "grew", "saved", "cast", "morph", "gone", "act"]
const EVENTS_NONE := {"burns": "the land's painter sets the houses on fire", "blow": "view/stand/show.gd, as the next three", "lob": "", "sprout": "", "puffed": "", "node": "the tree, for the HUD", "cheer": "a clip of who cheers", "elite": "its trait shows it: the effects of Last Stand are to come", "wave": "for the HUD", "boss": "his bar, for the HUD", "cracks": "the bar of a gate, and its body", "breaks": "the bar of a gate; it falls by itself", "breach": "a piece of the fortress: its death and rubble", "side_lost": "told by the HUD", "ring_lost": "told by the HUD", "held": "a stronghold is taken: words, for the HUD", "goals": "the objectives, for the HUD", "say": "words, for the HUD", "error": "words, for the HUD", "over": "the end, for the HUD", "ping": "view/pings.gd", "roused": "the guards show it themselves", "returned": "the sign over the camp",
	"cleared": "the price floats up, signs.gd", "stirs": "words, for the HUD", "dry": "words, for the HUD", "lost_node": "words, for the HUD", "broke": "words, for the HUD", "landed": "cast_leap has drawn it by then",
	"skill": "view/hunt/show.gd, as the next six", "hops": "", "rises": "", "risen": "", "gulp": "", "fed": "", "digs_home": "", "home": "", "paid": "signs.gd, from view/hunt/hunt.gd", "offer": "the bar", "boon": "words, for the HUD"}

# What a cast sends to its target at once: shape, tone, half width, length. Others show by the zone, buff or event they make
const CASTS := {
	"jam": [BOLT, "cyan", 0.5, 0.0], "corrode": [GLOB, "leaf", 0.3, 1.4], "blackout": [POLLEN, "cyan", 0.35, 1.6], "transfuse": [STREAM, "green", 0.3, 0.0],
	"fungus": [GLOB, "bile", 0.36, 1.6], "plague": [GLOB, "leaf", 0.4, 1.8], "gum": [GLOB, "leaf", 0.5, 2.0], "murk": [GLOB, "bile", 0.4, 1.8],
	"backfire": [BOLT, "cyan", 0.5, 0.0], "drink": [STREAM, "red", 0.3, 0.0], "devour": [TONGUE, "pink", 0.35, 0.0], "mirage": [BEAM, "blue", 0.16, 0.0],
	"wall_in": [POLLEN, "green", 0.3, 1.4], "timewarp": [POLLEN, "night", 0.45, 2.0], "stasis": [POLLEN, "cyan", 0.3, 1.2],
}

# States a unit is in: what stands over its head, round its feet, round its body, and what drifts off it.
# over: puff shape and tone; feet: mark shape and tone; skin: shell kind and tone; off: puff shape, tone, times a second
const STATES := {
	"stun": {"over": [STAR, "gold"]},
	"lift": {"skin": [2, "coral"], "off": [SPARK, "coral", 6.0]},
	"stasis": {}, # the ice: state_stasis
	"jam": {"over": [SHACKLE, "cyan"], "off": [SPARK, "cyan", 7.0]},
	"fungus_hold": {"feet": [ROOTS, "bile"], "off": [DROP, "bile", 3.0]},
	"slow": {"feet": [ROOTS, "blue"]},
	"stim": {"feet": [HASTE, "red"], "off": [SPARK, "red", 7.0]},
	"rush": {"feet": [HASTE, "fire"], "off": [SPARK, "fire", 3.0]},
	"boost": {"feet": [HASTE, "gold"], "off": [FIRE, "fire", 14.0]},
	"charging": {"feet": [HASTE, "cyan"], "off": [PETAL, "cyan", 7.0]},
	"corrode": {"off": [DROP, "leaf", 7.0], "feet": [ROOTS, "leaf"]},
	"plague": {"off": [DROP, "bile", 8.0]},
	"melt": {"off": [DROP, "red", 8.0]},
	"drinking": {"off": [CROSS, "red", 4.0]},
	"heal": {"off": [CROSS, "green", 5.0]},
	"control": {"over": [EYE, "pink"], "feet": [HASTE, "pink"]},
	"fear": {"over": [CHEVRON, "bone"], "off": [DROP, "blue", 5.0]},
	"stop_work": {"over": [SHACKLE, "leaf"], "off": [DROP, "leaf", 8.0]},
	"barrier": {"skin": [0, "gold"]},
	"bond": {"skin": [0, "gold"], "off": [SPARK, "fire", 5.0]},
	"dewfall": {"skin": [0, "cyan"]},
	"bloom": {"skin": [0, "gold"], "off": [PETAL, "green", 4.0]},
	"saved": {"skin": [0, "gold"], "off": [PETAL, "gold", 8.0]},
	"aligned": {"off": [SPARK, "red", 10.0], "feet": [HASTE, "red"]},
	"shown": {"over": [EYE, "red"]},
}
const STATES_SPECIAL := {"cloak": "a ghost", "egg": "an egg or a bud", "locking": "a line of aim", "canopy": "a ghost"}
const STATES_NONE := {"stared": "view/stand/show.gd", "ward": "the dome over the area shows it", "murk": "the area hides it", "warp": "the area shows it", "warping": "the bud of `egg` shows it",
	"shaded": "his shade shows it", "leap": "one sees him fly", "soft": "who made it so shows it", "shut": "nothing yet", "famine": "the cast shows it"}


static func tone(name: String) -> Color:
	return TONES[name] if TONES.has(name) else Color(name)


## Of a weapon's fx: "p/shot/rocket/boom_s:fire" is {how: p, what: shot/rocket, boom: 0, tone: fire}
static var _read := {}

static func read(fx: String) -> Dictionary:
	if not _read.has(fx):
		var part := fx.split("/")
		var o := {"how": part[0], "what": "", "boom": -1, "tone": ""}
		var names: Array[String] = []
		for i in range(1, part.size()):
			if part[i].begins_with("boom_"):
				o.boom = ["s", "m", "l"].find(part[i].substr(5, 1))
				o.tone = part[i].get_slice(":", 1)
			else:
				names.append(part[i])
		o.what = "/".join(names)
		_read[fx] = o
	return _read[fx]
