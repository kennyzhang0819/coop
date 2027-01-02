extends RefCounted
## Which sound for what the sim says. Names are files of art/sound (`bow` is bow_0, bow_1 ...), made by tools/sound/cues.py.
## A sound nobody has made is silence, so new kinds and skills may come before their sounds.

## cue -> [most at once, seconds between two, how much it matters (who is louder in a crowd keeps his voice), dB more or less]
const LIMITS := {
	"bow": [4, 0.055, 1, 0.0], "arrow_hit": [3, 0.07, 1, 0.0], "gun": [4, 0.07, 2, 0.0], "mortar": [3, 0.12, 4, 0.0], "boom_s": [4, 0.09, 3, 0.0], "boom_m": [3, 0.14, 5, 0.0], "boom_l": [2, 0.3, 7, 0.0],
	"claw": [3, 0.07, 1, 0.0], "blade": [3, 0.07, 1, 0.0], "heavy": [3, 0.13, 4, 0.0], "spit": [3, 0.08, 1, 0.0], "splat": [3, 0.09, 1, 0.0], "spine": [3, 0.07, 1, 0.0], "slug": [3, 0.1, 2, 0.0], "ray": [2, 0.16, 1, -2.0],
	"flame": [2, 0.2, 2, 0.0], "puff": [2, 0.1, 1, 0.0], "magic": [2, 0.15, 2, 0.0],
	"h_step": [3, 0.1, 5, 0.0], "h_blow": [3, 0.1, 8, -2.0], "h_land": [1, 0.3, 9, -3.0], "h_fed": [2, 0.45, 4, 0.0], "h_swallow": [2, 0.6, 9, 0.0], "u_throw": [2, 0.1, 6, 0.0], "u_burst": [4, 0.07, 4, 0.0], "r_shot": [3, 0.1, 7, 0.0], "u_step": [2, 0.12, 5, 0.0], "u_pop": [4, 0.06, 4, 0.0],
	"die_small": [5, 0.05, 2, 0.0], "die_big": [2, 0.25, 6, 0.0], "die_ally": [3, 0.12, 4, 0.0], "wall_hit": [3, 0.12, 3, 0.0], "gate_hit": [2, 0.2, 4, 0.0], "crack": [2, 0.4, 7, 0.0], "house_fall": [2, 0.4, 8, 0.0], "mend": [2, 0.22, 1, 0.0],
	"warn": [2, 0.3, 8, 0.0], "roar": [1, 6.0, 8, -3.0], "elite": [1, 9.0, 7, -3.0], "wave": [1, 20.0, 4, -7.0], "horn": [1, 8.0, 9, 0.0], "ring": [2, 0.3, 4, 0.0], "heal": [2, 0.5, 2, 0.0], "blink": [2, 0.15, 3, 0.0], "grow": [2, 0.3, 2, 0.0],
	"grew": [1, 2.5, 3, -6.0], "cheer": [1, 4.0, 4, -2.0], "h_wind": [1, 0.2, 6, 0.0], "r_wind": [1, 0.2, 6, 0.0], "u_wind": [1, 0.2, 6, 0.0], "gate_burst": [1, 1.2, 9, 0.0], "ui_no": [1, 0.15, 9, 0.0], "ui_tick": [2, 0.03, 9, 0.0], "ui_ready": [1, 0.25, 6, 0.0],
}
const OTHERS := [1, 0.2, 8, 0.0] # skills, bells, ends

## Heroes: a unit's kind, or what an event calls them (docs/heroes.md) -> the letter of their sounds.
const HEROES := {"hunger_it": "h", "hunger": "h", "regard": "r", "underneath": "u"}
## A skill is a wind-up at the command and a blow that one feels when it falls (`blow`); Underneath's Cap falls by `lob`.
const WINDS := {"h": {"q": "h_pounce"}}
const WIND := {"h": "h_wind", "r": "r_wind", "u": "u_wind"}
const SKILLS := {"h": {"q": "h_land", "w": "h_spew", "e": "h_swallow", "r": "h_famine"}, "r": {"q": "r_beam", "w": "r_blink", "e": "r_stare", "r": "r_attention"}, "u": {"q": "", "w": "u_roots", "e": "u_ring", "r": "u_fruit"}}
## Areas that hum as long as they are there.
const AREAS := {"famine": "bed_maw", "great_light": "bed_light"}
const BLOWS := {"h": "h_blow", "r": "r_shot", "u": "u_pop"}
const BOSSES := ["swollen_one", "howler", "gravekite", "tall_one", "bellbreaker"]
const STEPS := {"h": "h_step", "u": "u_step"}

## The look of a weapon (`w.fx`), by what it has in its name: the first that fits.
const ARMS := [["jaws_big", "h_blow"], ["gore", "heavy"], ["slash_l", "heavy"], ["slash", "blade"], ["cut", "claw"], ["arrow", "bow"], ["bigshell", "mortar"], ["i/boom", "mortar"], ["shell", "gun"], ["bullet", "gun"], ["missile", "gun"], ["rocket", "gun"],
	["squib", "gun"], ["bolt", "gun"], ["fire", "flame"], ["spit", "spit"], ["bile", "spit"], ["blight", "spit"], ["larva", "spit"], ["tongue", "spit"], ["spine", "spine"], ["barb", "spine"], ["needle", "spine"], ["thorn", "spine"], ["seed", "spine"],
	["spin", "spine"], ["drone", "spine"], ["slug", "slug"], ["puff", "puff"], ["storm", "magic"], ["plasma", "magic"], ["bloom", "magic"], ["twin", "ray"], ["b/", "ray"], ["w/", "ray"]]
## And what is heard where its shot comes down.
const LANDS := [["boom_l", "boom_l"], ["boom_m", "boom_m"], ["bigshell", "boom_s"], ["rocket", "boom_s"], ["missile", "boom_s"], ["boom_s", "boom_s"], ["storm", "boom_s"], ["bigbile", "splat"], ["spit", "splat"], ["bile", "splat"], ["blight", "splat"], ["slug", "splat"], ["arrow", "arrow_hit"], ["spine", "arrow_hit"], ["thorn", "arrow_hit"]]

## What a mission says, by the kind of its words.
const SAYS := {"start": "horn", "wave": "wave", "assault": "horn", "night": "horn", "rolling": "horn", "train": "wave", "lair": "elite", "day": "bell_one", "nest": "bell_one", "toll": "bell_lost", "stopped": "bell_one",
	"hall": "bell_lost", "escaped": "bell_lost", "mail": "bell_one"}
## Events that always sound the same.
const PLAIN := {"nuke": "boom_l", "cheer": "cheer", "fungus": "u_roots", "tongue": "spit", "spray": "splat", "grow": "grow", "saved": "heal", "grew": "grew", "ring": "ring", "gulp": "h_swallow", "fed": "h_fed", "sprout": "u_pop", "puffed": "u_burst", "broke": "crack",
	"risen": "h_rise", "cleared": "bell_one", "roused": "roar", "lost_node": "bell_lost", "boon": "ui_buy", "bought": "ui_buy", "node": "ui_buy"}
const OWN := {"known": "ui_buy", "built": "built"} # only the player's own

static var _found := {} # the look of a weapon -> its cue


static func of_look(list: Array, fx: String) -> String:
	var key := "%d%s" % [list.size(), fx]
	if not _found.has(key):
		_found[key] = ""
		for q: Array in list:
			if q[0] in fx:
				_found[key] = q[1]
				break
	return _found[key]


static func hero(kind: String) -> String:
	if not _found.has("hero " + kind):
		_found["hero " + kind] = HEROES.get(kind, "")
	return _found["hero " + kind]


static func limits(cue: String) -> Array:
	return LIMITS.get(cue, OTHERS)
