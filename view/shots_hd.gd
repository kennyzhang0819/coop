extends RefCounted
## What flies, by who shoots it, else by the weapon's `fx`. Data for view/fx_hd.gd; docs/effects.md.
## body: a mesh of fx_bodies.gd, or "" for a drop of liquid; size, spin (turns a second), glow; trail: light, smoke or none,
## its half width, seconds and colour; arc: how high it hops for its way; twin: two of them, that far apart; from: the bone it leaves from, if not `tip`; hit: hit_<name>

const PALE := Color(0.62, 0.93, 1.0)
const AMBER := Color(1.0, 0.66, 0.20)
const FIRE := Color(1.0, 0.52, 0.16)
const BILE := Color(0.62, 0.80, 0.12)
const SMOKE := Color(0.74, 0.70, 0.66)

const WHO := {
	"archer": {"body": "arrow", "size": 1.25, "glow": PALE, "power": 1.5, "trail": "light", "wide": 0.10, "life": 0.20, "arc": 0.05, "loose": "string", "hit": "pierce"},
	"sapper": {"body": "grenade", "size": 1.3, "spin": 3.5, "tumble": true, "glow": Color(0.35, 0.62, 1.0), "power": 0.75, "trail": "smoke", "wide": 0.09, "life": 0.55, "tint": Color(0.70, 0.74, 0.80), "heat": 0.2, "arc": 0.24, "loose": "gun", "gun": 0.75, "hit": "slowing"},
	"howitzer": {"body": "shell", "size": 1.45, "spin": 4.0, "glow": FIRE, "power": 2.2, "trail": "both", "wide": 0.17, "life": 0.5, "tint": SMOKE, "heat": 1.0, "arc": 0.02, "loose": "cannon", "gun": 1.7, "hit": "shell", "r": 1.05},
	"thunderer/shot/bigshell": {"body": "shell", "size": 1.6, "spin": 3.0, "glow": FIRE, "power": 2.4, "trail": "both", "wide": 0.16, "life": 0.5, "tint": SMOKE, "heat": 1.0, "arc": 0.02, "twin": 0.5, "loose": "bells", "hit": "shell", "r": 1.2},
	"bomber_set": {"body": "arrow", "size": 2.6, "glow": PALE, "power": 2.4, "trail": "light", "wide": 0.20, "life": 0.32, "arc": 0.0, "loose": "string", "from": "bolt", "hit": "shell", "r": 1.25},
	"snapmine_set": {"body": "missile", "size": 1.5, "spin": 1.0, "glow": FIRE, "power": 2.0, "trail": "both", "wide": 0.10, "life": 0.95, "tint": Color(0.86, 0.84, 0.82), "heat": 1.0, "arc": 0.16, "loose": "gun", "gun": 0.9, "hit": "missile", "r": 1.2},
	"skyhawk": {"body": "missile", "size": 1.15, "spin": 1.0, "glow": FIRE, "power": 2.0, "trail": "both", "wide": 0.10, "life": 0.95, "tint": Color(0.86, 0.84, 0.82), "heat": 1.0, "arc": 0.0, "twin": 0.95, "sway": 0.7, "loose": "racks", "hit": "missile", "r": 0.75},
	"skyhawk_set": {"body": "", "tracer": true, "glow": Color(1.0, 0.76, 0.34), "trail": "light", "wide": 0.075, "life": 0.07, "loose": "gatling", "hit": "bullets"},
	"raider": {"body": "", "tracer": true, "glow": Color(1.0, 0.72, 0.36), "trail": "light", "wide": 0.085, "life": 0.09, "loose": "pistols", "hit": "bullets"},
	"quillback": {"body": "spine", "size": 1.25, "spin": 6.0, "glow": Color(1.0, 0.9, 0.7), "power": 0.5, "trail": "light", "wide": 0.05, "life": 0.13, "tint": Color(0.85, 0.72, 0.5), "arc": 0.05, "volley": 3, "loose": "quills", "hit": "quill"},
	"moth": {"body": "larva", "size": 1.7, "spin": 1.6, "tumble": true, "glow": Color(0.72, 0.66, 0.10), "power": 0.6, "trail": "drip", "wide": 0.10, "life": 0.5, "tint": Color(0.70, 0.62, 0.12), "arc": 0.12, "loose": "spit", "hit": "larva"},
	"bat": {"body": "moon", "size": 0.85, "whirl": true, "glow": Color(0.93, 0.86, 0.70), "power": 0.25, "trail": "light", "wide": 0.07, "life": 0.10, "tint": Color(0.90, 0.82, 0.64), "arc": 0.05, "loose": "quills", "hit": "quill"},
	"ironbark": {"body": "pod", "size": 1.75, "spin": 3.0, "glow": AMBER, "power": 1.0, "trail": "both", "wide": 0.17, "life": 0.4, "tint": Color(0.74, 0.69, 0.52), "heat": 0.35, "arc": 0.05, "loose": "bloom", "hit": "pod", "r": 0.95},
	"storm_lotus": {"body": "", "glow": PALE, "trail": "", "loose": "storm", "hit": "storm"},
	"slinger": {"body": "lamp", "size": 0.8, "spin": 2.0, "glow": Color(0.62, 0.26, 1.0), "power": 0.8, "trail": "drip", "wide": 0.17, "life": 0.45, "tint": Color(0.66, 0.34, 0.95), "arc": 0.20, "loose": "spit", "hit": "goo", "r": 0.55},
	"warlord": {"body": "lamp", "size": 1.5, "spin": 2.4, "glow": Color(0.66, 0.28, 1.0), "power": 1.3, "trail": "drip", "wide": 0.26, "life": 0.5, "tint": Color(0.68, 0.36, 1.0), "arc": 0.10, "loose": "spit", "hit": "goo", "r": 1.3},
	"bog_hexer": {"body": "wisp", "size": 1.1, "spin": 2.0, "glow": Color(0.62, 0.95, 0.42), "power": 1.1, "trail": "drip", "wide": 0.18, "life": 0.45, "tint": Color(0.62, 0.90, 0.40), "arc": 0.16, "loose": "leaf", "hit": "wisp"},
	"bog_imp": {"body": "reed", "size": 1.15, "spin": 1.5, "glow": Color(0.72, 0.88, 0.50), "power": 0.15, "trail": "light", "wide": 0.035, "life": 0.10, "tint": Color(0.74, 0.86, 0.56, 0.7), "arc": 0.06, "loose": "leaf", "hit": "mud"},
	"blight_spore": {"body": "thorn", "size": 1.25, "spin": 4.0, "glow": Color(0.62, 0.28, 1.0), "power": 0.6, "trail": "light", "wide": 0.06, "life": 0.16, "tint": Color(0.66, 0.40, 1.0), "arc": 0.03, "volley": 3, "loose": "quills", "hit": "quill"},
	"stone_brother": {"body": "boulder", "size": 1.3, "spin": 2.5, "tumble": true, "glow": AMBER, "power": 0.3, "trail": "smoke", "wide": 0.14, "life": 0.45, "tint": SMOKE, "arc": 0.14, "loose": "hand", "hit": "rock", "r": 0.8},
	"hulk": {"body": "lamp", "size": 1.9, "spin": 1.0, "glow": Color(0.62, 0.22, 0.9), "power": 1.1, "trail": "drip", "wide": 0.22, "life": 0.6, "tint": Color(0.62, 0.30, 0.78), "arc": 0.22, "loose": "spit", "hit": "goo", "r": 1.0},
}
# for whoever is not on the list above
const WHAT := {
	"shot/arrow": "archer", "shot/longarrow": "archer", "shot/shell": "sapper", "shot/bigshell": "howitzer", "shot/rocket": "skyhawk", "shot/bullet": "skyhawk_set",
	"shot_humans_new/snapmissile": "skyhawk", "shot_humans_air/missile": "skyhawk", "shot_humans_air/squib": "skyhawk", "shot_humans_air/heavybolt": "howitzer",
	"shot_beasts/spine": "quillback", "shot_beasts/barb": "quillback", "shot_beasts/needle": "quillback", "spin_beasts_air/larva": "moth", "shot_plants/slug": "ironbark",
}
const SPIT := {"body": "ball", "size": 1.0, "spin": 1.0, "glow": BILE, "power": 0.9, "trail": "drip", "wide": 0.11, "life": 0.35, "arc": 0.10, "loose": "spit", "hit": "goo", "r": 0.5}
const THORN := {"body": "thorn", "size": 1.2, "spin": 3.0, "glow": Color(0.5, 1.0, 0.8), "power": 1.4, "trail": "light", "wide": 0.08, "life": 0.18, "arc": 0.03, "loose": "leaf", "hit": "thorn"}
const LIGHT := {"body": "ball", "size": 1.2, "spin": 2.0, "glow": AMBER, "power": 2.0, "trail": "light", "wide": 0.16, "life": 0.28, "arc": 0.06, "loose": "leaf", "hit": "light", "r": 0.7}
const WHIRL := {"body": "blade", "size": 0.9, "whirl": true, "glow": Color(0.7, 1.0, 0.6), "power": 0.8, "trail": "light", "wide": 0.16, "life": 0.22, "arc": 0.0, "loose": "leaf", "hit": "thorn"}


static var _worn := {} # scheme, kind and weapon -> what flies, in the scheme's colours


static func of(kind: String, what: String, scheme := {}) -> Dictionary:
	if scheme.is_empty():
		return _of(kind, what)
	var key := "%s|%s|%s" % [scheme.id, kind, what]
	if not _worn.has(key):
		_worn[key] = _of(kind, what).merged({"glow": scheme.second.lerp(scheme.light, 0.35), "tint": scheme.second}, true)
	return _worn[key]


static func _of(kind: String, what: String) -> Dictionary:
	if WHO.has(kind + "/" + what): # who has two guns
		return WHO[kind + "/" + what]
	if WHO.has(kind):
		return WHO[kind]
	if WHAT.has(what):
		return WHO[WHAT[what]]
	if "spin" in what:
		return WHIRL
	if "thorn" in what or "twin" in what:
		return THORN
	if "plants" in what:
		return LIGHT
	return SPIT
