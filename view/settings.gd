extends RefCounted
## What the player has set, kept in user://settings.cfg. Read the values straight: Settings.motion. set_to() keeps one.
## In checks, which have no screen, nothing is read or written. `motion=0` on the command line counts for that start only.

const FILE := "user://settings.cfg"
const CHOICES := {"hud": [0.7, 0.8, 0.9, 1.0, 1.1], "camera": [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]}

static var hud := 1.0 # how large the HUD is
static var motion := true
static var letters := true # under the commands
static var camera := 1.0 # how fast arrows and edges move it
static var quick := false # an ability is cast when its key is let go
static var edges := true # the screen's edge moves it

static var _keeps := DisplayServer.get_name() != "headless"


static func load_all() -> void:
	var c := ConfigFile.new()
	if _keeps and c.load(FILE) == OK:
		_take("quick", bool(c.get_value("play", "quick", false)))
		for k: String in ["motion", "letters", "edges"]:
			_take(k, bool(c.get_value("play", k, true)))
		for k: String in CHOICES:
			var v := float(c.get_value("play", k, 1.0))
			_take(k, v if v in CHOICES[k] else 1.0)
	if "motion=0" in OS.get_cmdline_user_args():
		motion = false


static func set_to(k: String, v: Variant) -> void:
	_take(k, v)
	if not _keeps:
		return
	var c := ConfigFile.new()
	c.load(FILE)
	c.set_value("play", k, v)
	c.save(FILE)


static func value(k: String) -> Variant:
	return {"hud": hud, "motion": motion, "letters": letters, "camera": camera, "edges": edges, "quick": quick}[k]


## The next of its choices, and round again from the last.
static func step(k: String, by: int) -> void:
	var all: Array = CHOICES[k]
	set_to(k, all[clampi(all.find(value(k)) + by, 0, all.size() - 1)])


static func _take(k: String, v: Variant) -> void:
	match k:
		"hud": hud = v
		"motion": motion = v
		"letters": letters = v
		"camera": camera = v
		"edges": edges = v
		"quick": quick = v
