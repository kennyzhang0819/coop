extends SceneTree
## A skill of a hero of the stand, staged on the moor: a sheet of moments, or the frames of a film. xvfb-run -a -s "-screen 0 960x540x24" godot
## --fixed-fps 20 --resolution 960x540 --path . -s tools/hero_shot.gd -- pack=0 map=moor out=<folder> [what=regardq,underneathw: all if none]
## [many=50: stand in its way]. what=elites, gate or a boss (bellbreaker...) shows those instead
## [at=0.3,0.5: seconds] [clip=3: every tick] [dist=20] [kills=1: the blow kills all it reaches]. It tells the events of docs/heroes.md itself.

const Defs := preload("res://sim/defs.gd")
const Show := preload("res://view/stand/show.gd")
const KIND := {"hunger": "hunger_it", "regard": "regard", "underneath": "underneath"}
# where the blow goes from the hero, how many stand there, how far apart; when to look
const SCENES := {
	"hungerq": [7, 14, 1.0, "0.1,0.3,0.45,0.55,0.7,1.0"], "hungerw": [5, 14, 1.3, "0.15,0.25,0.35,0.5,0.8,1.5"], "hungere": [4, 5, 1.1, "0.1,0.2,0.3,0.45,0.6,0.9"], "hungerr": [0, 22, 1.8, "0.2,0.5,1.0,2.0,3.5,5.5"],
	"regardq": [11, 16, 1.0, "0.1,0.15,0.2,0.3,0.45,0.9"], "regardw": [8, 10, 1.2, "0.05,0.1,0.15,0.25,0.4,0.7"], "regarde": [7, 5, 1.2, "0.1,0.15,0.25,0.6,2.0,3.6"], "regardr": [8, 22, 1.4, "0.3,0.4,0.8,1.8,3.5,6.9"],
	"underneathq": [7, 12, 1.0, "0.2,0.4,0.5,0.6,0.8,1.3"], "underneathw": [7, 16, 1.2, "0.15,0.25,0.4,0.8,1.8,2.6"], "underneathe": [0, 9, 1.6, "0.2,0.35,0.6,1.5,4.0,6.9"], "underneathr": [7, 18, 1.5, "0.25,0.35,0.5,0.9,1.5,2.4"],
}

var MID := Vector2.ZERO
var board: Node
var w: RefCounted
var said := {"out": "/tmp/heroes", "what": "", "at": "", "clip": "", "dist": "20", "kills": "", "many": "", "map": "moor", "pack": "0"}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	Defs.load_all()
	RenderingServer.render_loop_enabled = false # it draws only what is asked for; needs --fixed-fps
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	DirAccess.make_dir_recursive_absolute(said.out)
	for what: String in (said.what.split(",") if said.what != "" else PackedStringArray(SCENES.keys())):
		if SCENES.has(what):
			await _play(what, SCENES[what])
		else:
			await _other(what)
	RenderingServer.render_loop_enabled = true
	quit()


func _put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, w.near_free(at))
	u.orders = [{"t": "hold"}]
	u.cds.fill(99.0)
	u.born = -100
	return u


func _level() -> Vector2:
	var mid: Vector2 = Vector2(w.size) / 2.0
	for i in range(4, 3000):
		var p := mid + Vector2.from_angle(i * 2.4) * sqrt(i) * 1.5
		var h: float = board.ground.face_at(p)
		var good := true
		for k in 60:
			var q := p + Vector2.from_angle(k * 2.4) * sqrt(k) * 1.6
			good = good and absf(board.ground.face_at(q) - h) < 0.15 and w.near_free(q).distance_to(q) < 0.8
		if good:
			return p
	return mid


func _stage() -> void:
	w = board.World.new()
	w.begin({"mission": board.name_of, "commanders": ["marshal", ""], "seed": 3})
	board.world = w
	board.people()
	for u: RefCounted in w.units:
		if not u.structure and not u.d.has("resource"):
			u.hp = 0.0
			u.tag = "dead"
	w.camps.clear()
	board.reveal = true
	w.knows.fill(255)
	w.step()
	if MID == Vector2.ZERO:
		MID = _level()
	board.cam.dist = float(said.dist)
	board.cam.look_at_place(MID + Vector2(0, -0.8))
	board.look_now()
	board.look_now()
	board.units.thrifty = false
	board.fx.bars.layers = 0


func _play(what: String, d: Array) -> void:
	var hero := what.left(-1)
	var k := what.right(1)
	_stage()
	var h := _put(KIND[hero], 0, MID + Vector2(-float(d[0]) * 0.55, 0))
	h.face = 0.0
	w.players[0].hero = h.id
	var goal: Vector2 = h.pos + Vector2(d[0], 0)
	var skill: Dictionary = Defs.HEROES.heroes[hero].skills[k]
	var foes: Array = []
	var many := int(said.many) if said.many != "" else int(d[1])
	for i in many:
		var p := goal + Vector2.from_angle(i * 2.4) * sqrt(i + (0.3 if d[0] > 0 else 3.0)) * (float(d[2]) if said.many == "" else 0.72)
		if skill.shape == "line":
			p = h.pos + Vector2(3.0 + 0.8 * (i % 16), 1.5 * sin(i * 2.0))
		var u := _put("shambler" if i % 3 else "slinger", 2, p)
		u.face = PI
		foes.append(u)
	if skill.shape == "line":
		goal = h.pos + Vector2(skill.range, 0)
	if k == "e" and hero == "regard":
		foes.append(_put("brute", 2, goal))
	await _run(0.3)
	var wait: float = skill.wait + float(skill.get("flight", 0.0))
	var e := {"e": "skill", "pos": h.pos, "u": h.id, "hero": hero, "k": k, "to": goal, "wait": skill.wait, "r": float(skill.get("r", 0.0)), "range": float(skill.range)}
	Show.one(board.fx, w, e)
	if skill.shape == "leap":
		w.add_buff(h, "leap", skill.flight, {"from": h.pos, "to": goal, "a": "leap", "since": w.tick})
		h.stunned = true
	var when: Array = Array((said.at if said.at != "" else String(d[3])).split(",")).map(func(x: String) -> float: return float(x))
	var t := 0.0
	var size := root.size
	var sheet := Image.create_empty(size.x * 3, size.y * ceili(when.size() / 3.0), false, Image.FORMAT_RGB8)
	var film: bool = said.clip != ""
	if film:
		DirAccess.make_dir_recursive_absolute("%s/%s" % [said.out, what])
	var n := 0
	for i in roundi((float(said.clip) if film else float(when[-1])) * 20.0):
		if absf(t - snappedf(wait, 0.05)) < 0.01:
			_falls(h, hero, k, goal, skill, foes)
		if hero == "regard" and k == "r":
			for z: Dictionary in w.zones:
				z.pos = goal + Vector2(-3.0 + 1.6 * t, 1.5 * sin(t * 1.3))
		await _run(0.05)
		t += 0.05
		if film:
			_take().save_jpg("%s/%s/%03d.jpg" % [said.out, what, i], 0.95)
		elif n < when.size() and t >= float(when[n]) - 0.01:
			sheet.blit_rect(_take(), Rect2i(Vector2i.ZERO, size), Vector2i(n % 3 * size.x, n / 3 * size.y))
			n += 1
	if not film:
		sheet.save_jpg("%s/%s.jpg" % [said.out, what], 0.92)


## The elites side by side, a gate that breaks, a boss who falls.
func _other(what: String) -> void:
	_stage()
	var one: RefCounted = null
	if what == "elites":
		var elites: RefCounted = load("res://sim/missions/elites.gd").new()
		elites.d = Defs.read("res://data/missions/stand.json").traits
		for i in 6:
			var t: String = ["armored", "swift", "exploding", "healer", "shielded", "caller"][i]
			var u := _put("slinger" if i in [3, 5] else "shambler", 2, MID + Vector2((i % 3 - 1) * 6.0, (i / 3) * 5.0 - 3.0))
			elites.add(w, u, t)
			if t == "swift":
				one = u
			for k in 3:
				var o := _put("shambler", 2, u.pos + Vector2.from_angle(k * 2.1 + 0.5) * 1.5)
				o.hp *= 0.6
		w.mission = Stub.new()
	else:
		one = _put("fort_gate" if what == "gate" else what, 1 if what == "gate" else 2, MID)
		for i in 10:
			_put("archer" if what == "gate" else "shambler", 1 if what == "gate" else 2, MID + Vector2.from_angle(i * 0.63) * (one.r + 2.0))
	await _run(0.5)
	if what != "elites":
		w.kill(one, null)
	var when: Array = Array((said.at if said.at != "" else "0.1,0.3,0.6,0.9,1.3,2.2").split(",")).map(func(x: String) -> float: return float(x))
	var size := root.size
	var sheet := Image.create_empty(size.x * 3, size.y * ceili(when.size() / 3.0), false, Image.FORMAT_RGB8)
	var n := 0
	for i in roundi(float(when[-1]) * 20.0):
		if what == "elites" and i % 2 == 0:
			w.put_at(one, one.pos + Vector2(0.35, 0))
		await _run(0.05)
		if n < when.size() and (i + 1) * 0.05 >= float(when[n]) - 0.01:
			sheet.blit_rect(_take(), Rect2i(Vector2i.ZERO, size), Vector2i(n % 3 * size.x, n / 3 * size.y))
			n += 1
	w.mission = null
	sheet.save_jpg("%s/%s.jpg" % [said.out, what], 0.92)


class Stub: # elites are looked for only in a mission
	var d := {}

	func step(_w: RefCounted) -> void:
		pass

	func fell(_w: RefCounted, _u: RefCounted, _tag: String) -> void:
		pass


## What the sim would do as the blow falls.
func _falls(h: RefCounted, hero: String, k: String, goal: Vector2, d: Dictionary, foes: Array) -> void:
	var r: float = d.get("r", 1.5)
	if d.shape == "blink":
		w.put_at(h, w.near_free(goal))
	var e := {"e": "blow", "pos": h.pos, "u": h.id, "hero": hero, "k": k, "to": goal, "r": r}
	Show.one(board.fx, w, e)
	var kind: String = {"underneathw": "roots", "underneathe": "ring", "regardr": "great_light", "hungerr": "famine"}.get(hero + k, "")
	if kind != "":
		w.zones.append({"k": kind, "hero": h.id, "src": h.id, "team": 0, "owner": 0, "pos": h.pos if r > 5.0 else goal, "r": r, "from": w.tick, "until": w.tick + Defs.ticks(d.time), "ab": {}})
	for u: RefCounted in foes:
		if kind == "roots" and u.pos.distance_to(goal) < r:
			w.add_buff(u, "rooted", d.time)
		if said.kills != "" and (u.pos.distance_to(goal) < r or d.shape in ["line", "cone"]):
			w.kill(u, h)
	if d.shape == "unit" and hero == "regard":
		w.add_buff(foes[-1], "stared", d.time)
	if hero + k == "underneathr":
		for i in int(d.puffs):
			var p := _put("puff", 0, goal + Vector2.from_angle(i * 2.4) * r * sqrt(i / 24.0))
			board.units.show_all(w, 1.0, true, 0.0)
			Show.one(board.fx, w, {"e": "sprout", "pos": p.pos, "u": p.id})


func _run(seconds: float) -> void:
	for i in roundi(seconds / 0.05):
		w.sees.fill(255)
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		await process_frame # or nobody plays his clip


func _take() -> Image:
	RenderingServer.render_loop_enabled = true
	RenderingServer.force_draw(false)
	RenderingServer.render_loop_enabled = false
	var pic := root.get_texture().get_image()
	pic.convert(Image.FORMAT_RGB8)
	return pic
