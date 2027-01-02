extends RefCounted
## What the player has set, kept in user://settings.cfg. Read the values straight: Settings.motion. set_to() keeps one.
## In checks, which have no screen, nothing is read or written (`file` and `_keeps` are for tests/keys_check.gd). `motion=0` on the command line counts for that start only.

const Keys := preload("res://view/keys.gd")
const Brush := preload("res://view/hud/brush.gd")
const Dyes := preload("res://view/dyes.gd")
const FILE := "user://settings.cfg"
const STEPS := [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
const CHOICES := {"hud": [0.7, 0.8, 0.9, 1.0, 1.1], "camera": [0.5, 0.75, 1.0, 1.25, 1.5, 2.0], "quality": ["low", "medium", "high"], "scale": ["0.5", "0.7", "0.85", "1.0", "auto", "dynamic"], "colour": ["gold", "teal", "green", "orange", "white", "pink", "crimson"], "ground": ["stroke", "oak", "glass", "leather"], "master": STEPS, "effects": STEPS, "music": STEPS} # colour: as Dyes.CHOICE
const CONTROLS := {"wasd": false, "camera": 1.0, "edges": true, "by_place": false, "quick": false} # the owner of the game wants it so
const START := {"game": "freight", "me": "marshal", "level": "normal", "land": "moor", "hero": "hunger"}
const START_ONE_OF := {"me": ["marshal", "shepherd", "gardener"], "level": ["casual", "normal", "hard", "brutal"], "land": ["moor", "foundry", "mesa"], "hero": ["hunger", "regard", "underneath", "random"]}
const USUAL := {"hud": 1.0, "camera": 1.0, "quality": "medium", "scale": "auto", "colour": "gold", "ground": "glass", "master": 0.8, "effects": 0.8, "music": 0.4}
const SAVED_AS := {"ground": "hud_ground"} # who had kept the stroke gets the glass once, as the owner chose on 1 January 2027
const SKINS := {"stroke": "", "oak": "a", "glass": "b", "leather": "c"}

static var hud := 1.0 # how large the HUD is
static var motion := true
static var letters := true # under the commands
static var camera := 1.0 # how fast arrows and edges move it
static var quick := false # an ability is cast when its key is let go
static var quality := "medium" # as LEVELS of quality3d.gd
static var scale := "auto" # of the 3D view, as there
static var ground := "glass" # what the HUD lies on: SKINS
static var colour := "gold" # of one's own units
static var wasd := false # W A S D move the view too, see keys.gd
static var by_place := false # keys of the card go by place, not by letter
static var start := START.duplicate() # what was played last
static var won := {} # mission -> the hardest it was won at
static var follow := true # the camera goes with the hero, in Last Stand
static var edges := true # the screen's edge moves it
static var all_nodes := false # every commander has all his nodes, to try them: view/profile.gd

static var master := 0.8 # how loud: 0 to 1, as the three below it in Settings
static var effects := 0.8
static var music := 0.4

static var file := FILE
static var _keeps := DisplayServer.get_name() != "headless"


static func load_all() -> void:
	var c := ConfigFile.new()
	if _keeps and c.load(file) == OK:
		for k: String in ["quick", "wasd", "by_place", "all_nodes"]:
			_take(k, bool(c.get_value("play", k, false)))
		var was: Variant = c.get_value("play", "start", {})
		start = START.duplicate()
		for k: String in START:
			if was is Dictionary and (was.get(k) in START_ONE_OF.get(k, [])) or k == "game" and was is Dictionary and was.get(k) is String and (was.game == "" or FileAccess.file_exists("res://data/missions/%s.json" % was.game)):
				start[k] = was[k]
		Keys.take(c.get_value("play", "keys", {}))
		var of: Variant = c.get_value("play", "won", {})
		won = of if of is Dictionary else {}
		for k: String in ["motion", "letters", "edges", "follow"]:
			_take(k, bool(c.get_value("play", k, true)))
		for k: String in CHOICES:
			var v: Variant = c.get_value("play", SAVED_AS.get(k, k), USUAL[k])
			_take(k, v if v in CHOICES[k] else USUAL[k])
	if "motion=0" in OS.get_cmdline_user_args():
		motion = false
	if "all_nodes=1" in OS.get_cmdline_user_args():
		all_nodes = true
	Brush.dye_with(Dyes.owner(0))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("colour=") and a.substr(7) in CHOICES.colour: # for that start only
			_take("colour", a.substr(7))
		if a.begins_with("skin=") and SKINS.find_key(a.substr(5)) != null:
			_take("ground", SKINS.find_key(a.substr(5)))


static func set_to(k: String, v: Variant) -> void:
	_take(k, v)
	_keep(k, v)


## A mission was won: only the hardest is remembered.
static func win(mission: String, level: String) -> void:
	var all: Array = START_ONE_OF.level
	if all.find(level) > all.find(won.get(mission, "")):
		won = won.duplicate()
		won[mission] = level
		_keep("won", won)


## After a change in keys.gd.
static func keep_keys() -> void:
	_keep("keys", Keys.kept())


static func _keep(k: String, v: Variant) -> void:
	if not _keeps:
		return
	var c := ConfigFile.new()
	c.load(file)
	c.set_value("play", SAVED_AS.get(k, k), v)
	c.save(file)


static func value(k: String) -> Variant:
	return {"hud": hud, "motion": motion, "letters": letters, "camera": camera, "edges": edges, "follow": follow, "quick": quick, "start": start, "quality": quality, "scale": scale, "colour": colour, "ground": ground, "wasd": wasd, "by_place": by_place, "all_nodes": all_nodes, "master": master, "effects": effects, "music": music}[k]


## How the game is controlled, as for somebody who has never set anything: the classic way, arrows and the screen's edge, keys by letter.
static func usual_controls() -> void:
	for k: String in CONTROLS:
		set_to(k, CONTROLS[k])
	Keys.reset_all()
	keep_keys()


## The next of its choices, and round again from the last.
static func step(k: String, by: int) -> void:
	var all: Array = CHOICES[k]
	set_to(k, all[clampi(all.find(value(k)) + by, 0, all.size() - 1)])


static func _take(k: String, v: Variant) -> void:
	match k:
		"hud": hud = v
		"motion": motion = v
		"all_nodes": all_nodes = v
		"letters": letters = v
		"camera": camera = v
		"edges": edges = v
		"follow": follow = v
		"quick": quick = v
		"start": start = v
		"quality": quality = v
		"scale": scale = v
		"master": master = v
		"effects": effects = v
		"music": music = v
		"ground":
			ground = v
			Brush.skin = SKINS[v]
		"colour":
			colour = v
			Dyes.choose(v)
			Brush.dye_with(Dyes.owner(0))
		"wasd", "by_place":
			if k == "wasd":
				wasd = v
			else:
				by_place = v
			Keys.use(wasd, by_place)
