extends SceneTree
## What a commander has of his own and each of his powers, staged on the moor with a dozen units: moments for the eye, or the frames of the
## previews. xvfb-run -a -s "-screen 0 960x540x24" godot --fixed-fps 20 --resolution 960x540 --path . -s tools/stage_shot.gd --
## pack=0 map=moor out=<folder> <scene> ... [nodes=all] [at=0.5,1.5: seconds] [clip=3.5: every tick of so many seconds, to <folder>/<scene>/]
## [dist=18: how near the camera is; the game's is 34] [cost=1: milliseconds a frame, no pictures]. Scenes: SCENES, or none for all.

const Defs := preload("res://sim/defs.gd")
const DT := 0.05
const MID := Vector2(68.5, 51.5)

# whose, what his side has, what the foe sends from where, when the power is called and where, when the film begins
const SCENES := {
	"marshal_own": {"of": "marshal", "call": "p_standard", "when": 0.2, "ours": ["archer", "archer", "marksman", "sapper"], "foes": [["shambler", 8], ["runner", 3]], "from": [9, -1], "train": ["archer", "sapper", "archer"], "weak": 0.3, "rank": 2.0, "dist": 17.0},
	"p_standard": {"of": "marshal", "when": 0.5, "ours": ["archer", "archer", "howitzer_set", "marksman", "archer", "raider"], "foes": [["shambler", 9]], "from": [8, 0], "hurt": 0.5, "train": ["sapper"], "dist": 17.0},
	"p_gunships": {"of": "marshal", "when": 0.3, "foes": [["shambler", 9], ["brute", 1]], "from": [4, 0], "at": [-2.5, 0.5], "look": [0.6, -2.6], "dist": 19.0},
	"p_barrage": {"of": "marshal", "when": 0.3, "foes": [["shambler", 12], ["runner", 6]], "from": [1, -0.5], "slow": true, "dist": 18.0},
	"p_daybreak": {"of": "marshal", "when": 0.3, "foes": [["shambler", 8], ["brute", 2]], "from": [4, 0], "at": [-1, 0], "look": [0.5, -4.2], "dist": 25.0},
	"shepherd_own": {"of": "shepherd", "alpha": [-2, 0], "ours": ["wolf", "wolf", "wolf", "wolf", "wolf", "wolf", "snapper"], "foes": [["shambler", 11]], "from": [5.5, 0], "weak": 0.35, "grow": 1.7, "go": [6, 0], "dist": 18.0},
	"p_wolves": {"of": "shepherd", "when": 0.3, "foes": [["shambler", 8]], "from": [4, 0], "at": [-1, 0], "weak": 0.5},
	"p_honey": {"of": "shepherd", "when": 0.3, "ours": ["wolf", "wolf", "snapper", "wolf", "rhino"], "foes": [["shambler", 7]], "from": [8, 0], "hurt": 0.5, "at": [0.5, -0.8], "dist": 18.0},
	"p_bile_rain": {"of": "shepherd", "when": 0.3, "foes": [["shambler", 8], ["blight_hut", 1]], "from": [0.5, -0.5], "dist": 18.0, "house_hp": 260.0},
	"p_stampede": {"of": "shepherd", "when": 0.3, "ours": ["wolf", "wolf", "wolf", "snapper"], "foes": [["shambler", 11]], "from": [5, 0], "at": [-2, 0], "weak": 0.5, "go": [6, 0], "dist": 18.0},
	"gardener_own": {"of": "gardener", "field": [-1, -1.5], "ours": ["thornblade", "thornblade", "bramble", "thornblade"], "foes": [["shambler", 6]], "from": [6, 0], "dry": true, "grows": ["thornblade", "ironbark"], "dist": 17.0},
	"p_field": {"of": "gardener", "when": 0.3, "ours": ["thornblade", "thornblade", "bramble"], "dry": true, "grows": ["thornblade", "thornblade"]},
	"p_sunstrike": {"of": "gardener", "when": 0.3, "foes": [["shambler", 10]], "from": [1.6, -0.2], "at": [0.6, -0.2], "slow": true, "tight": 0.7},
	"p_dewfall": {"of": "gardener", "when": 1.1, "ours": ["thornblade", "thornblade", "bramble", "ironbark", "thornblade"], "foes": [["shambler", 8]], "from": [4, 0], "go": [3, 0]},
	"p_sunbeam": {"of": "gardener", "when": 0.2, "foes": [["shambler", 12], ["brute", 2]], "from": [2, 0], "at": [-1, 0], "then": [1.5, 4, 1], "slow": true, "dist": 20.0},
	"x_ranks": {"of": "marshal", "ours": ["archer", "archer", "marksman", "sapper", "thunderer", "howitzer", "raider", "ambulance", "archer"], "rank": 0.3},
	"x_flag": {"of": "marshal", "call": "p_standard", "when": 0.1, "at": [-2.6, 1.6], "ours": ["archer", "archer", "marksman", "sapper", "archer", "raider", "archer", "archer", "sapper"]},
	"x_oath": {"of": "gardener", "field": [-1, -1.5], "ours": ["thornblade", "bramble", "thornblade"], "foes": [["shambler", 8]], "from": [2, 0], "dry": true, "hits": 0.5},
	"x_den": {"of": "shepherd", "house": ["warren", 2, 2], "alpha": [-3, 1], "ours": ["wolf", "wolf", "wolf", "rhino", "wolf", "wolf", "wolf", "wolf"], "foes": [["shambler", 9]], "from": [1, -2], "hits": 0.5, "weak": 0.3},
}

var board: Node
var w: RefCounted
var said := {"out": "/tmp/stage", "nodes": "", "at": "0.3,0.8,1.4,2.2,3.2", "clip": "", "dist": "", "cost": "0", "pack": "0", "map": "moor"}


func _init() -> void:
	var only: Array = []
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
		else:
			only.append(a)
	Defs.load_all()
	RenderingServer.render_loop_enabled = false # it draws only what is asked for; needs --fixed-fps
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.set_process_unhandled_input(false)
	board.play.show_all(false)
	DirAccess.make_dir_recursive_absolute(said.out)
	for s: String in (only if not only.is_empty() else SCENES.keys().filter(func(k: String) -> bool: return not k.begins_with("x_"))): # x_ shows nodes, and is no preview
		await _play(s, SCENES[s])
	RenderingServer.render_loop_enabled = true
	quit()


func _put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, at if Defs.UNITS[kind].get("air", false) else w.near_free(at))
	u.energy = u.energy_max
	u.born = -100 # so that the Blight does not climb out of the ground first
	return u


func _v(a: Array) -> Vector2:
	return MID + Vector2(a[0], a[1])


func _play(s: String, d: Dictionary) -> void:
	w = board.World.new()
	var nodes: Variant = said.nodes if said.nodes == "all" else Array(said.nodes.split(",", false))
	w.begin({"mission": board.name_of, "commanders": [d.of, ""], "seed": 3, "nodes": nodes})
	board.world = w
	board.people()
	for u: RefCounted in w.units: # nobody but who is asked for, and his hall out of sight
		if not u.structure and not u.d.has("resource"):
			u.hp = 0.0
			u.tag = "dead"
	w.camps.clear()
	board.reveal = true
	w.knows.fill(255)
	w.step()
	var me: RefCounted = w.players[0]
	me.hero_back = 1 << 30
	me.mate_back = 1 << 30
	for k: String in me.c.powers:
		me.power_at[k] = 0
	me.ore = 5000.0
	me.gas = 5000.0
	board.look_now()
	board.look_now()
	board.units.thrifty = false
	board.fx.bars.layers = 0 # no bars in a picture
	board.cam.dist = float(said.dist) if said.dist != "" else float(d.get("dist", 16.0))
	board.cam.look_at_place(_v(d.get("look", [0.6, -0.9])))
	var i := 0
	for k: String in d.get("ours", []):
		var u := _put(k, 0, MID + Vector2(-1.5 - 1.4 * (i % 3), -2.0 + 1.5 * (i / 3) + 0.5 * (i % 2)))
		u.face = 0.0
		u.hp *= 1.0 - float(d.get("hurt", 0.0))
		if d.get("dry", false):
			u.shield = 0.0
		u.orders = [{"t": "amove", "p": _v(d.go)}] if d.has("go") else [{"t": "hold"}]
		i += 1
	if d.has("field"):
		var bud: RefCounted = w.raise(0, "glass_bud", _v(d.field).floor())
		bud.built = 1.0
		bud.hp = bud.hp_max
		bud.shield = bud.shield_max
		w._renew_grounds()
		w._grounds()
		w.recount()
	if d.has("house"):
		var h: RefCounted = w.raise(0, d.house[0], _v(d.house.slice(1)).floor())
		h.built = 1.0
		h.hp = h.hp_max
	if d.has("alpha"):
		me.hero = _put("pack_alpha", 0, _v(d.alpha)).id
	i = 0
	for f: Array in d.get("foes", []):
		for k in int(f[1]):
			var at := _v(d.from) + Vector2.from_angle(i * 2.4 + 0.5) * sqrt(i) * 1.15 * float(d.get("tight", 1.0))
			var u := _put(f[0], 2, at)
			u.face = PI
			u.hp *= float(d.get("weak", 1.0))
			if u.structure:
				u.hp = float(d.get("house_hp", u.hp))
			else:
				u.orders = [{"t": "move" if d.get("slow", false) else "amove", "p": at - Vector2(2.0, 0) if d.get("slow", false) else _v([-2, 0])}]
			i += 1
	w._fill_buckets()
	w._look()
	_run(0.3, s, d, -0.3)
	var took := 0.0
	var most := 0.0
	var n := 0
	var t := 0.0
	if said.clip != "" or said.cost == "1":
		DirAccess.make_dir_recursive_absolute("%s/%s" % [said.out, s])
		for k in int(float(said.clip if said.clip != "" else "4") * 20.0):
			_run(DT, s, d, t)
			t += DT
			took += board.fx.leaders.took
			most = maxf(most, board.fx.leaders.took)
			n += 1
			if said.cost != "1":
				(await _take()).save_jpg("%s/%s/%03d.jpg" % [said.out, s, k], 0.95)
		print("%s: %.3f ms a frame, at most %.3f" % [s, took / n, most])
		return
	var when: Array = Array(said.at.split(",")).map(func(x: String) -> float: return float(x))
	var size := root.size
	var sheet := Image.create_empty(size.x * 3, size.y * ceili(when.size() / 3.0), false, Image.FORMAT_RGB8)
	for k in when.size():
		_run(when[k] - t, s, d, t)
		t = when[k]
		sheet.blit_rect(await _take(), Rect2i(Vector2i.ZERO, size), Vector2i(k % 3 * size.x, k / 3 * size.y))
	sheet.save_jpg("%s/%s.jpg" % [said.out, s], 0.92)


func _run(seconds: float, s: String, d: Dictionary, from: float) -> void:
	for i in roundi(seconds / DT):
		var t := from + i * DT
		w.sees.fill(255)
		if _now(t, d.get("when", -9.0)):
			var k: String = d.get("call", s)
			var err: String = w.power(0, k, _v(d.get("at", [0, 0] if k in ["p_standard", "p_field"] else d.get("from", [0, 0]))))
			if err != "":
				print(s, ": ", err)
		if d.has("then") and _now(t, d.then[0]):
			w.power(0, s, _v([d.then[1], d.then[2]]))
		for k in d.get("train", []).size():
			if _now(t, 0.9 + 0.45 * k):
				w.deliver(w.nearest_hall(MID, 0), d.train[k])
		for k in d.get("grows", []).size():
			if _now(t, 0.4 + 0.3 * k):
				var u: RefCounted = w.spawn(d.grows[k], 0, w.near_free(MID + Vector2(-2.0 + 4.0 * k, 2.2)))
				w.add_buff(u, "egg", 1.7)
				w.add_buff(u, "warping", 1.7)
				w._came(u, false)
		if d.has("rank") and _now(t, d.rank):
			for u: RefCounted in w.units.duplicate():
				if u.owner == 0 and not u.structure and u.pos.distance_to(MID) < 12.0 and u.born < 0 and u.id % 4 != 0:
					w._stripe(u, 1 + u.id % 3)
		if d.has("hits"): # one after the other they get what kills them
			for k in 8:
				if _now(t, d.hits + 0.25 * k):
					for u: RefCounted in w.units.duplicate():
						if u.owner == 0 and not u.structure and not u.d.has("hero") and u.hp > 0.0 and u.id % 8 == k:
							w.hurt(u, 9999.0, null)
		if d.has("grow") and _now(t, d.grow):
			w.players[0].hero_level = 6
			w._hero_grew(w.players[0])
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, DT)
		board.fx.show_all(w, 1.0, true, DT)


func _now(t: float, when: float) -> bool:
	return absf(t - when) < DT * 0.5


func _take() -> Image:
	await process_frame
	RenderingServer.render_loop_enabled = true
	RenderingServer.force_draw(false)
	RenderingServer.render_loop_enabled = false
	var pic := root.get_texture().get_image()
	pic.convert(Image.FORMAT_RGB8)
	return pic
