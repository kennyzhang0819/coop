extends Control
## Every sound by name, one after the other: godot --path . res://scenes/sounds.tscn [-- from=gate_burst only=h_]
## Space waits, Left and Right go back and on, Enter plays it again, B says that it is bad, Escape ends. What was called bad is written down.

const Bank := preload("res://view/sound/bank.gd")
const Cues := preload("res://view/sound/cues.gd")
const Sound := preload("res://view/sound/sound.gd")
const Settings := preload("res://view/settings.gd")
const Brush := preload("res://view/hud/brush.gd")
const Music := preload("res://view/sound/music.gd")
const FILE := "user://sounds_bad.txt"
const PAUSE := 0.55
const BED := 5.0 # seconds of what goes round
const FAMILIES := [["h_", "The Long Hunger"], ["r_", "The Regard"], ["u_", "Underneath"], ["ui_", "The HUD"], ["bed_", "Goes round and round, quiet, under all else"], ["die_", "Deaths"], ["music", "Music"]]
const WORDS := {"h_wind": "draws breath before a skill", "h_pounce": "Q, leaps", "h_land": "Q, comes down", "h_spew": "W", "h_swallow": "E", "h_famine": "R", "h_fed": "eats the dead", "h_blow": "its bite", "r_beam": "Q", "r_blink": "W", "r_stare": "E", "r_attention": "R", "r_shot": "its shot",
	"u_throw": "Q, in the air", "u_cap": "Q, comes down", "u_roots": "W", "u_ring": "E", "u_fruit": "R", "u_burst": "a Puff explodes", "u_pop": "a Puff grows; its blow", "gate_burst": "a gate breaks", "gate_hit": "a gate is hit", "wall_hit": "a wall is hit", "crack": "a wall or gate gets its next crack", "house_fall": "a tower or house falls",
	"mend": "somebody mends", "horn": "a boss is announced", "roar": "a boss comes, or howls", "warn": "a blow to step out of", "slam": "that blow", "elite": "an elite comes", "wave": "a swarm sets out", "bell_lost": "a ring of the fortress is lost", "bell_one": "good news, or a side given up", "cheer": "allies cheer", "low_health": "the hero is nearly dead",
	"arrow_hit": "an arrow arrives", "grew": "a level", "ui_buy": "a node of the tree is bought", "ui_take": "a skill is in hand", "ui_no": "it cannot be", "ui_ready": "a skill is ready", "drop": "somebody lands by pod", "bed_swarm1": "a small swarm", "bed_swarm2": "a hundred", "bed_swarm3": "the flood", "bed_clash": "blades near", "bed_fire": "houses burn", "bed_maw": "Famine goes on", "bed_light": "the Whole Attention goes on", "bed_wind": "nothing happens",
	"music calm": "always there", "music fight": "comes over it in a fight", "music boss": "and this with a boss"}

var names: Array = []
var i := 0
var waits := false
var bad: Array = []
var _v := AudioStreamPlayer.new()
var _turn := 0 # version of the sound
var _rest := 0.0
var _gone := 0.0


func _ready() -> void:
	get_viewport().size_changed.connect(queue_redraw)
	Settings.load_all()
	Sound.buses()
	Bank.open()
	add_child(_v)
	names = Bank.all.keys()
	names.append_array(Music.LAYERS.map(func(l: String) -> String: return "music " + l))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="):
			names = names.filter(func(n: String) -> bool: return a.substr(5) in n)
		elif a.begins_with("from="):
			i = maxi(0, names.find(a.substr(5)))
	if names.is_empty():
		get_tree().quit()
		return
	_play(0)


func _play(version: int) -> void:
	var n: String = names[i]
	_turn = version
	_gone = 0.0
	_rest = PAUSE
	if n.begins_with("music "):
		_v.stream = AudioStreamOggVorbis.load_from_buffer(FileAccess.get_file_as_bytes(Music.DIR % n.substr(6)))
		_v.bus = "Music"
	else:
		_v.stream = Bank.all[n][version]
		_v.bus = "Page" if n.begins_with("ui_") else "Beds" if n.begins_with("bed_") else "Front" if Cues.limits(n)[2] >= Sound.FRONT else "Near"
	_v.volume_db = 0.0 if n.begins_with("music ") else float(Cues.limits(n)[3])
	_v.play()
	queue_redraw()


func _versions() -> int:
	return 1 if names[i].begins_with("music ") else mini(Bank.all[names[i]].size(), 3)


func go(by: int) -> void:
	i = posmod(i + by, names.size())
	_play(0)


func _process(delta: float) -> void:
	_gone += delta
	var long: bool = names[i].begins_with("bed_") or names[i].begins_with("music ")
	if long and _gone > (16.0 if names[i].begins_with("music ") else BED):
		_v.stop()
	if waits or _v.playing:
		return
	_rest -= delta
	if _rest > 0.0:
		return
	if _turn + 1 < _versions():
		_play(_turn + 1)
	elif i + 1 < names.size():
		go(1)
	else:
		waits = true
		queue_redraw()


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.is_echo():
		return
	match e.keycode:
		KEY_SPACE: waits = not waits
		KEY_RIGHT: go(1)
		KEY_LEFT: go(-1)
		KEY_ENTER: _play(0)
		KEY_B:
			if names[i] in bad:
				bad.erase(names[i])
			else:
				bad.append(names[i])
			var f := FileAccess.open(FILE, FileAccess.WRITE)
			f.store_string("\n".join(bad))
			DisplayServer.clipboard_set("bad sounds: " + ", ".join(bad))
		KEY_ESCAPE: get_tree().quit()
	queue_redraw()


static func about(n: String) -> String:
	for q: Array in FAMILIES:
		if n.begins_with(q[0]):
			return q[1] + (": " + WORDS[n] if WORDS.has(n) else "")
	return WORDS.get(n, "")


func _draw() -> void:
	var all := get_viewport_rect().size # its own is nothing as the first node of a scene
	var u := all.y / 720.0
	draw_rect(Rect2(Vector2.ZERO, all), Color("14110f"))
	var mid := all / 2.0
	Brush.text(self, mid - Vector2(0, 70) * u, names[i], int(72 * u), Color("ff7a5c") if names[i] in bad else Brush.GOLD, 0, true)
	Brush.text(self, mid + Vector2(0, 10) * u, about(names[i]), int(26 * u), Brush.CREAM, 0)
	Brush.text(self, mid + Vector2(0, 54) * u, "%d of %d%s%s" % [i + 1, names.size(), "   version %d" % (_turn + 1) if _versions() > 1 else "", "   waits" if waits else ""], int(18 * u), Color(Brush.CREAM, 0.6), 0)
	Brush.text(self, Vector2(mid.x, all.y - 70 * u), "Space: wait     Left, Right: back, on     Enter: again     B: this one is bad     Escape: end", int(18 * u), Color(Brush.CREAM, 0.7), 0)
	if not bad.is_empty():
		Brush.text(self, Vector2(mid.x, all.y - 110 * u), "Bad, also in the clipboard: " + ", ".join(bad), int(18 * u), Color("ff7a5c"), 0)
