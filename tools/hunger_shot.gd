extends SceneTree
## What the Long Hunger does, staged in the hunt itself: a sheet of moments or the frames of a film. xvfb-run -a -s "-screen 0 960x540x24" godot
## --fixed-fps 20 --resolution 960x540 --path . -s tools/hunger_shot.gd -- pack=0 mode=hunt out=<folder> [what=q,w: SCENES, or none for all]
## [at=0.3,0.5: seconds] [clip=3: every tick] [dist=20] [size=1: level of the monster] [boons=b_ring,...] [marks=1: what the HUD lays on the land]

# skill or what else, where the foes stand from it, how many, when to look
const SCENES := {
	"q": {"at": [6.5, 0], "foes": 12, "when": "0.1,0.35,0.5,0.55,0.65,0.8,1.0,1.4,2.2"},
	"w": {"at": [5, 0], "foes": 12, "spread": 1.5, "when": "0.05,0.1,0.15,0.25,0.35,0.5,0.8,1.5,3.0"},
	"e": {"at": [4, 0], "foes": 5, "when": "0.05,0.1,0.15,0.25,0.35,0.5,0.6,0.8,1.2"},
	"r": {"at": [0, 0], "foes": 20, "spread": 1.7, "when": "0.1,0.3,0.6,1.2,2.5,4.5,6.8,7.1,7.6"},
	"call": {"at": [4, 0], "foes": 0, "when": "0.1,0.6,1.0,1.6,1.95,2.05,2.15,2.3,2.7"},
	"bite": {"at": [2.2, 0], "foes": 7, "when": "0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0"},
	"kills": {"at": [4, 0], "foes": 9, "when": "0.1,0.25,0.35,0.5,0.6,0.7,0.85,1.0,1.4"},
	"grow": {"at": [4, 0], "foes": 0, "when": "0.05,0.15,0.25,0.4,0.6,0.8,1.0,1.3,1.8"},
	"home": {"at": [0, 0], "foes": 0, "when": "0.3,1.5,3.0,4.5,4.8,4.9,5.3,5.6,6.5"},
	"pool": {"at": [5, 0], "foes": 8, "when": "0.6,1.5,2.5,3.5,5.0,5.6"},
	"both": {"at": [5, 0], "foes": 8, "when": "0.3,0.6,1.0,1.4,1.8,2.2"},
}

var board: Node
var w: RefCounted
var h: RefCounted
var said := {"out": "/tmp/hunger", "what": "", "at": "", "clip": "", "dist": "20", "size": "1", "boons": "", "marks": ""}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	RenderingServer.render_loop_enabled = false # it draws only what is asked for; needs --fixed-fps
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(said.marks != "")
	board.play.hud.visible = false
	board.play.hunt.visible = false
	board.reveal = true
	DirAccess.make_dir_recursive_absolute(said.out)
	for what: String in (said.what.split(",") if said.what != "" else PackedStringArray(SCENES.keys())):
		await _play(what, SCENES[what])
	RenderingServer.render_loop_enabled = true
	quit()


func _put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, w.near_free(at))
	u.orders = [{"t": "hold"}]
	u.cds.fill(99.0)
	u.born = -100
	return u


func _level() -> Vector2:
	var mid: Vector2 = w.mission.hall_of(w).pos + Vector2(20, 24)
	for i in range(0, 4000):
		var p := mid + Vector2.from_angle(i * 2.4) * sqrt(i) * 1.5
		var high: float = board.ground.face_at(p)
		var good := true
		for k in 60:
			var q := p + Vector2.from_angle(k * 2.4) * sqrt(k) * 1.6
			good = good and absf(board.ground.face_at(q) - high) < 0.15 and w.near_free(q).distance_to(q) < 0.8
		if good:
			return p
	return mid


func _play(what: String, d: Dictionary) -> void:
	board.open(board.name_of)
	w = board.world
	for u: RefCounted in w.units:
		if not u.structure and not u.d.has("resource") and not u.d.has("hero"):
			u.hp = 0.0
			u.tag = "dead"
	w.knows.fill(255)
	w.mission.next_wave = 1 << 30
	for i in 3:
		w.step()
	h = w.mission.it(w)
	var mid := _level()
	w.put_at(h, mid + Vector2(-3, 0))
	h.face = 0.0
	h.orders = [{"t": "hold"}]
	h.cds.fill(99.0)
	w.players[0].ore = 5000.0
	for k: String in said.boons.split(",", false):
		w.players[0].ups[k] = 1
	if int(said.size) > 1:
		w.players[0].hero_level = int(said.size)
		w.mission._level = int(said.size)
		w._grown(w.players[0], 1)
	board.cam.dist = float(said.dist)
	board.cam.look_at_place(mid + Vector2(0, -0.8))
	board.look_now()
	board.look_now()
	board.units.thrifty = false
	board.fx.bars.layers = 0
	var goal: Vector2 = h.pos + Vector2(d.at[0], d.at[1])
	var foes: Array = []
	for i in int(d.foes):
		var u := _put("shambler" if i % 3 else "slinger", 2, goal + Vector2.from_angle(i * 2.4) * sqrt(i + 0.3) * float(d.get("spread", 1.05)))
		u.face = PI
		if what in ["q", "w", "both"]:
			u.hp_max *= 2.0
			u.hp = u.hp_max
		foes.append(u)
	_run(0.3)
	match what:
		"q", "w", "e", "r", "both", "pool":
			var err: String = w.mission.skill(w, "q" if what in ["both", "pool"] else what, goal)
			if err != "":
				print(what, ": ", err)
			if what == "both": # a boss strikes beside it
				w._zone("doom", _put("moor_bull", 3, goal + Vector2(6, 2)), goal + Vector2(4.6, 0.5), {"r": 3.5, "time": 2.4}, {"until": w.tick + 48, "team": 1})
		"call":
			for k: String in ["hunger_pack", "hunger_shell"]:
				w.mission.summon(w, k, goal + Vector2(0, -2.0 if k == "hunger_pack" else 2.0))
		"bite":
			h.cds.fill(0.0)
			h.orders = [{"t": "amove", "p": goal}]
		"grow":
			w._hero_fed(w.players[0], w.players[0].hero_needs())
		"home":
			w.mission.go_home(w)
	var t := 0.0
	if said.clip != "":
		DirAccess.make_dir_recursive_absolute("%s/%s" % [said.out, what])
		for k in int(float(said.clip) * 20.0):
			_more(what, t, foes)
			_run(0.05)
			t += 0.05
			(await _take()).save_jpg("%s/%s/%03d.jpg" % [said.out, what, k], 0.95)
		return
	var when: Array = Array((said.at if said.at != "" else String(d.when)).split(",")).map(func(x: String) -> float: return float(x))
	var size := root.size
	var sheet := Image.create_empty(size.x * 3, size.y * ceili(when.size() / 3.0), false, Image.FORMAT_RGB8)
	for k in when.size():
		while t < when[k] - 0.01:
			_more(what, t, foes)
			_run(0.05)
			t += 0.05
		sheet.blit_rect(await _take(), Rect2i(Vector2i.ZERO, size), Vector2i(k % 3 * size.x, k / 3 * size.y))
	sheet.save_jpg("%s/%s.jpg" % [said.out, what], 0.92)


## What happens on the way.
func _more(what: String, t: float, foes: Array) -> void:
	if what == "kills" and absf(t - 0.05) < 0.01:
		for u: RefCounted in foes:
			w.kill(u, h)
	elif what == "home" and w.mission.was_at != Vector2.INF:
		board.cam.look_at_place(h.pos)
		board.look_now()


func _run(seconds: float) -> void:
	for i in roundi(seconds / 0.05):
		w.sees.fill(255)
		w.step()
		board.fx.take(w)
		board.play.hunt.heard()
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		if said.marks != "":
			board.play.marks.draw(0.05)


func _take() -> Image:
	await process_frame
	RenderingServer.render_loop_enabled = true
	RenderingServer.force_draw(false)
	RenderingServer.render_loop_enabled = false
	var pic := root.get_texture().get_image()
	pic.convert(Image.FORMAT_RGB8)
	return pic
