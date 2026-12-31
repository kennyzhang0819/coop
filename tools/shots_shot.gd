extends SceneTree
## Shots, hits and deaths of the HD look on the HD map, as strips of frames at the game's camera. Software Vulkan:
## xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 400x260 --fixed-fps 40 -s tools/shots_shot.gd -- look=detailed pack=0 out=<folder> <scene> ...
## A scene is a row of `rows()`, or `battle`, `calm`. `step=0.05` seconds between frames, `frames=12`, `dist=`; the window is cut out of a screen `high=900` lines high.
## `plain=1` shows the plain effects instead.

const Units := preload("res://view/units3d.gd")
const World := preload("res://sim/world.gd")
const TICKS := 2 # frames a tick
const SPOT := Vector2(17, 28.4)

var map: Node
var w: World
var units: Units
var fx: Node3D
var out := "."
var opt := {"step": "0.075", "frames": "9", "dist": "0", "high": "900", "plain": "0", "from": "0", "on": "", "time": "0"}
var turn := 0


## who, how many, whom, how many of them, metres between, how much health they have
func rows() -> Dictionary:
	return {
		"archer": ["archer", 3, "brute", 1, 4.6, 0], "sapper": ["sapper", 2, "brute", 1, 5.0, 0], "howitzer": ["howitzer", 1, "brute", 2, 6.0, 0], "siege": ["howitzer_set", 1, "brute", 3, 6.5, 0],
		"skyhawk": ["skyhawk", 1, "ghoul", 1, 6.5, 0], "gatling": ["skyhawk_set", 1, "brute", 1, 5.0, 0], "wolf": ["wolf", 3, "brute", 1, 0.0, 0], "quillback": ["quillback", 1, "brute", 1, 5.0, 0],
		"rhino": ["rhino", 1, "brute", 2, 0.0, 0], "moth": ["moth", 1, "brute", 1, 5.0, 0], "thornblade": ["thornblade", 1, "brute", 1, 0.0, 0], "ironbark": ["ironbark", 1, "brute", 1, 5.5, 0],
		"dew_lens": ["dew_lens", 1, "brute", 1, 4.5, 0], "sun_reed": ["sun_reed", 1, "shambler", 4, 5.5, 0], "basic": ["shambler", 2, "archer", 1, 0.0, 0], "brute": ["brute", 1, "archer", 2, 0.0, 0], "hulk": ["hulk", 1, "howitzer", 1, 0.0, 0],
		"charge": ["thornblade", 2, "howitzer", 1, 5.0, 0], "bile": ["toad", 1, "archer", 1, 5.0, 2],
		"on_metal": ["archer", 2, "howitzer", 1, 5.0, 2], "on_flesh": ["archer", 2, "rhino", 1, 5.0, 2], "on_wood": ["archer", 2, "thornblade", 1, 5.0, 2], "big_metal": ["howitzer", 1, "howitzer", 1, 5.0, 2], "big_flesh": ["howitzer", 1, "rhino", 1, 5.0, 2], "big_wood": ["howitzer", 1, "sun_reed", 1, 5.0, 2],
		"shield": ["archer", 2, "ironbark", 1, 5.0, 3], "dies_archer": ["howitzer", 1, "archer", 3, 5.0, 1], "dies_howitzer": ["ironbark", 1, "howitzer", 1, 5.0, 1], "dies_wolf": ["thornblade", 1, "wolf", 2, 0.0, 1], "dies_rhino": ["howitzer_set", 1, "rhino", 1, 7.0, 1],
		"dies_thornblade": ["archer", 2, "thornblade", 1, 4.0, 1], "dies_ironbark": ["howitzer", 1, "ironbark", 1, 5.0, 1], "dies_skyhawk": ["archer", 2, "skyhawk", 1, 4.0, 1], "dies_brute": ["archer", 2, "brute", 1, 4.5, 1], "dies_hulk": ["rhino", 1, "hulk", 1, 0.0, 1], "brute_burnt": ["sun_reed", 1, "brute", 2, 5.0, 1], "brute_blown": ["howitzer", 1, "brute", 1, 5.0, 1], "blown_archer": ["howitzer", 1, "archer", 3, 5.0, 1], "blown_basic": ["howitzer_set", 1, "shambler", 5, 6.5, 1], "blown_thorn": ["howitzer", 1, "thornblade", 1, 5.0, 1], "blown_wolf": ["howitzer", 1, "wolf", 2, 5.0, 1], "hulk_burnt": ["sun_reed", 1, "hulk", 1, 5.0, 1], "hulk_blown": ["howitzer", 1, "hulk", 1, 5.5, 1], "archer_burnt": ["sun_reed", 1, "archer", 3, 5.0, 1], "rhino_blown": ["howitzer", 1, "rhino", 1, 5.0, 1], "dies_burnt": ["sun_reed", 1, "shambler", 4, 5.0, 1],
	}


func _init() -> void:
	var todo: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out = a.substr(4)
		elif opt.has(a.get_slice("=", 0)):
			opt[a.get_slice("=", 0)] = a.get_slice("=", 1)
		elif not "=" in a:
			todo.append(a)
	if todo.is_empty():
		todo = rows().keys()
	RenderingServer.render_loop_enabled = false
	Units.hd = true
	map = load("res://scenes/art_map.tscn").instantiate()
	root.add_child(map)
	await process_frame
	for c in map.stage.get_children(): # its own crowd goes
		if c.get_script() == Units:
			c.free()
	map.cam.set_process(false)
	for scene: String in todo:
		fresh()
		if scene == "marks":
			await marks()
		elif scene in ["battle", "calm"]:
			await battle(scene)
		elif rows().has(scene):
			await strip(scene)
	quit()


func fresh() -> void:
	if fx != null:
		fx.free()
		units.free()
	var m: Dictionary = map.map.duplicate(true)
	m["bare"] = true
	m.starts = [m.starts[0], m.starts[0]]
	w = World.new()
	w.begin({"map": m, "commanders": ["marshal", "shepherd"], "seed": 1})
	w.spawn("citadel", 0, Vector2(m.starts[0][0], m.starts[0][1])) # without a hall the game is over
	units = Units.new(map.ground)
	units.tone = map.look.get("units", 0.86)
	map.add_child(units)
	fx = (load("res://view/fx3d.gd" if opt.plain == "1" else "res://view/fx_hd.gd") as GDScript).new(map.ground, units, map.cam)
	map.add_child(fx)
	var white := Image.create(4, 4, false, Image.FORMAT_RG8)
	white.fill(Color.WHITE)
	var t := ImageTexture.create_from_image(white)
	for mat: ShaderMaterial in fx.materials + units.materials:
		mat.set_shader_parameter("fog_was", t)
		mat.set_shader_parameter("fog_now", t)
		mat.set_shader_parameter("land", Vector2(map.map.size[0], map.map.size[1]))
	turn = 0


## One frame of 1/40 s.
func frame() -> void:
	if turn % TICKS == 0:
		w.step()
		fx.take(w)
	turn += 1
	var part := (turn - 1) % TICKS / float(TICKS) + 1.0 / TICKS
	units.show_all(w, part, true, 0.025)
	fx.show_all(w, part, true, 0.025)
	await process_frame


func shot() -> Image:
	RenderingServer.render_loop_enabled = true
	RenderingServer.force_draw(false)
	RenderingServer.render_loop_enabled = false
	var i := root.get_texture().get_image()
	i.convert(Image.FORMAT_RGB8)
	return i


func put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, at)
	u.orders = [{"t": "hold"}]
	u.energy = 0.0
	return u


func strip(scene: String) -> void:
	var r: Array = rows()[scene]
	var us: Array = []
	var them: Array = []
	var enemy: bool = w.Defs.UNITS[r[0]].race == "blight"
	var mid := SPOT
	var gap: float = r[4]
	for side in 2:
		for i in int(r[1 + side * 2]):
			var kind: String = r[side * 2]
			var d: Dictionary = w.Defs.UNITS[kind]
			var u := put(kind, (2 if enemy else 0) if side == 0 else (0 if enemy else 2), mid)
			(us if side == 0 else them).append(u)
			u.set_meta("i", i)
	for i in them.size():
		var t: RefCounted = them[i]
		var spread_: float = t.r * 2.3
		t.pos = mid + Vector2(gap / 2.0 + (0.45 if i % 2 else 0.0), (i - (them.size() - 1) / 2.0) * spread_)
		t.was = t.pos
		t.face = PI
		t.cds.fill(99.0)
		if r[5] != 1:
			t.hp_max = 90000.0
		t.hp = 3.0 if r[5] == 1 else t.hp_max
		t.shield = 90.0 if r[5] == 3 else 0.0
		if r[5] == 1:
			t.d = t.d.duplicate()
			t.d.erase("barrier")
	for i in us.size():
		var u: RefCounted = us[i]
		var t: RefCounted = them[i % them.size()]
		var reach: float = gap if gap > 0.0 else u.r + t.r + 0.05
		u.pos = Vector2(t.pos.x - reach, mid.y + (i - (us.size() - 1) / 2.0) * u.r * 2.5)
		if gap == 0.0:
			u.pos = t.pos - Vector2.from_angle((i - (us.size() - 1) / 2.0) * 0.9) * reach
		u.was = u.pos
		u.face = (t.pos - u.pos).angle()
		u.hp_max = 90000.0
		u.hp = 90000.0
		u.tgt = t.id
		u.cds.fill(0.35 + 0.12 * i)
		if scene == "charge":
			w.players[0].ups["charge"] = 1
			u.orders = [{"t": "attack", "u": t.id}]
	for u: RefCounted in us + them:
		w._facts(u)
	map.cam.dist = float(opt.dist) if float(opt.dist) > 0.0 else 34.0
	map.cam.look_at_place(mid + (Vector2(0, -1.6) if us[0].air or them[0].air else Vector2(0, -0.2)) + (Vector2(gap / 2.0, 0) if opt.on == "them" else (Vector2(-gap / 2.0, 0) if opt.on == "us" else Vector2.ZERO)))
	for i in 60: # until the first of them fires
		await frame()
		if us.any(func(u: RefCounted) -> bool: return u.fire_tick > 0):
			break
	for i in int(float(opt.from) * 40.0):
		await frame()
	var cell := root.size # the window is the middle of a screen `high` lines high
	map.cam.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(27.8 / 2.0)) * cell.y / float(opt.high)))
	var n := int(opt.frames)
	var cols := mini(n, 3)
	var sheet := Image.create_empty(cell.x * cols, cell.y * ceili(n / float(cols)), false, Image.FORMAT_RGB8)
	for f in n:
		for i in maxi(1, roundi(float(opt.step) * 40.0)):
			await frame()
		sheet.blit_rect(shot(), Rect2i(Vector2i.ZERO, cell), Vector2i(f % cols * cell.x, f / cols * cell.y))
	sheet.save_png("%s/%s.png" % [out, scene])
	print("  ", scene)


func battle(scene: String) -> void:
	var ours: Array = ["archer", "wolf", "thornblade", "archer", "howitzer", "sapper", "quillback", "ironbark", "archer", "rhino", "sun_reed", "dew_lens"]
	var theirs: Array = ["shambler", "runner", "brute", "shambler", "slinger", "shambler", "hulk", "runner", "archer", "brute", "howitzer", "ghoul"]
	var mid := SPOT + Vector2(3, 0)
	for side in 2:
		for i in 36:
			var u: RefCounted = w.spawn((ours if side == 0 else theirs)[i * 5 % 12], side * 2, w.near_free(mid + Vector2((side * 2 - 1) * (4.5 + i / 7 * 1.6), (i % 7 - 3) * 1.15)))
			if scene == "battle":
				u.orders = [{"t": "amove", "p": mid}]
			else:
				u.orders = [{"t": "hold"}]
				u.cds.fill(99.0)
	map.cam.fov = 27.8
	map.cam.dist = float(opt.dist) if float(opt.dist) > 0.0 else 34.0
	map.cam.look_at_place(mid)
	for i in 50:
		await frame()
	for f in int(opt.frames):
		for i in maxi(1, roundi(float(opt.step) * 40.0)):
			await frame()
		shot().save_png("%s/%s_%03d.png" % [out, scene, f])
	print("  ", scene, ": ", map.load_draws(root.get_viewport_rid()), " draws")
	if opt.time == "1": # the same picture with and without them, in turn
		var spent := [[], []]
		for i in 14:
			fx.visible = i % 2 == 0
			var t0 := Time.get_ticks_usec()
			shot()
			spent[i % 2].append(Time.get_ticks_usec() - t0)
		for a: Array in spent:
			a.sort()
		print("  draws: with %.0f ms, without %.0f ms a picture" % [spent[0][3] / 1000.0, spent[1][3] / 1000.0])


## Every mark once, on the open ground.
func marks() -> void:
	for i in 16:
		fx.scar(i, fx.land_at(SPOT + Vector2(i % 4 * 3.0 - 3.0, i / 4 * 3.0 - 3.6)), 1.35, 60.0)
	map.cam.dist = float(opt.dist) if float(opt.dist) > 0.0 else 34.0
	map.cam.fov = 27.8
	map.cam.look_at_place(SPOT + Vector2(1.5, 1.0))
	for i in 60:
		await frame()
	shot().save_png("%s/marks.png" % out)
