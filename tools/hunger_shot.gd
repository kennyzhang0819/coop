extends SceneTree
## What the Long Hunger does, a sheet of moments or the frames of a film: xvfb-run -a -s "-screen 0 960x540x24" godot --fixed-fps 20 --resolution 960x540
## --path . -s tools/hunger_shot.gd -- pack=0 map=moor out=<folder> [what=leap,call] [at=0.3,0.5: seconds] [clip=3] [dist=20]. Pack Alpha stands in, dyed.

const Defs := preload("res://sim/defs.gd")
const Hunger := preload("res://view/spells/hunger.gd")
const AT := {"leap": "0.1,0.35,0.5,0.55,0.65,0.8,1.0,1.4,2.2", "call": "0.15,0.25,0.4,0.55,0.7,0.85,1.0,1.3,1.8"}

var MID := Vector2(68.5, 51.5) # a level place near the middle of the map, _level
var board: Node
var w: RefCounted
var said := {"out": "/tmp/hunger", "what": "leap,call", "at": "", "clip": "", "dist": "20", "pack": "0", "map": "moor"}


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
	for what: String in said.what.split(","):
		await _play(what)
	RenderingServer.render_loop_enabled = true
	quit()


func _level() -> Vector2:
	var mid: Vector2 = Vector2(w.size) / 2.0
	for i in range(4, 3000):
		var p := mid + Vector2.from_angle(i * 2.4) * sqrt(i) * 1.5
		var h: float = board.ground.face_at(p)
		var good := true
		for k in 48:
			var q := p + Vector2.from_angle(k * 2.4) * sqrt(k) * 1.6
			good = good and absf(board.ground.face_at(q) - h) < 0.15 and w.near_free(q).distance_to(q) < 0.8
		if good:
			return p
	return mid


func _put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, w.near_free(at))
	u.orders = [{"t": "hold"}]
	u.cds.fill(99.0)
	u.born = -100
	u.hp_max *= 9.0
	u.hp = u.hp_max
	return u


func _dye(u: RefCounted) -> void:
	for m: MeshInstance3D in board.units.by_id[u.id].meshes:
		var mat: Variant = m.get_surface_override_material(0)
		if mat is ShaderMaterial:
			mat = mat.duplicate()
			mat.set_shader_parameter("tone", 0.30)
			mat.set_shader_parameter("owner", Color("E01B24"))
			m.set_surface_override_material(0, mat)


func _play(what: String) -> void:
	w = board.World.new()
	w.begin({"mission": board.name_of, "commanders": ["shepherd", ""], "seed": 3})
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
	MID = _level()
	board.look_now()
	board.look_now()
	board.units.thrifty = false
	board.fx.bars.layers = 0
	board.cam.dist = float(said.dist)
	board.cam.look_at_place(MID + Vector2(0, -0.8))
	w.players[0].hero_back = 1 << 30
	var me := _put("pack_alpha", 0, MID + (Vector2(-6, 0.5) if what == "leap" else Vector2(-3.5, 0)))
	w.players[0].hero = me.id
	me.face = 0.0
	for i in (12 if what == "leap" else 0):
		_put("shambler" if i % 3 else "runner", 2, MID + Vector2(1.5, 0) + Vector2.from_angle(i * 2.4) * sqrt(i + 0.5) * 1.05).face = PI
	_run(0.3)
	_dye(me)
	var s: RefCounted = board.fx.spells
	if what == "leap":
		var b := MID + Vector2(1.5, 0)
		var a: Vector2 = me.pos
		w.add_buff(me, "leap", 0.45, {"from": a, "to": b, "a": "leap", "since": w.tick})
		me.stunned = true
		Hunger.leaps(s, me, a, b, 2.5, 0.45)
	else:
		var who: Array = []
		for i in 7:
			var u := _put("wolf" if i < 5 else "snapper", 0, MID + Vector2(1.5, 0) + Vector2.from_angle(i * 2.4) * sqrt(i) * 1.5)
			u.face = 0.0
			who.append(u)
		w._fill_buckets()
		board.units.show_all(w, 1.0, true, 0.0)
		for u: RefCounted in who:
			_dye(u)
		Hunger.calls(s, MID + Vector2(1.5, 0), who, 3.6)
	var t := 0.0
	if said.clip != "":
		DirAccess.make_dir_recursive_absolute("%s/%s" % [said.out, what])
		for k in int(float(said.clip) * 20.0):
			_run(0.05)
			(await _take()).save_jpg("%s/%s/%03d.jpg" % [said.out, what, k], 0.95)
		return
	var when: Array = Array((said.at if said.at != "" else AT[what]).split(",")).map(func(x: String) -> float: return float(x))
	var size := root.size
	var sheet := Image.create_empty(size.x * 3, size.y * ceili(when.size() / 3.0), false, Image.FORMAT_RGB8)
	for k in when.size():
		_run(when[k] - t)
		t = when[k]
		sheet.blit_rect(await _take(), Rect2i(Vector2i.ZERO, size), Vector2i(k % 3 * size.x, k / 3 * size.y))
	sheet.save_jpg("%s/%s.jpg" % [said.out, what], 0.92)


func _run(seconds: float) -> void:
	for i in roundi(seconds / 0.05):
		w.sees.fill(255)
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)


func _take() -> Image:
	await process_frame
	RenderingServer.render_loop_enabled = true
	RenderingServer.force_draw(false)
	RenderingServer.render_loop_enabled = false
	var pic := root.get_texture().get_image()
	pic.convert(Image.FORMAT_RGB8)
	return pic
