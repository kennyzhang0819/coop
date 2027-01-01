extends SceneTree
## godot --path . -s tools/pixel3d/shot.gd -- map=trains scene=fight play=4 [pitch=48] [lens=13] [hud=1] <out.png>[:<x>,<y>[,<pixels a texel>]] ...
## Pictures of the pixel style in the sandbox (`style=3d` for the other). Scenes: base, ramp, fight, walk, crowd, behind, duel, allies, deaths, lineup, none.
## clip=<folder>:<seconds>:<dx>,<dy> writes a frame every 1/20 s while the camera pans so many metres. zoom=<n> for clips. Under xvfb-run.

const OURS := ["howitzer", "howitzer_set", "archer", "archer", "archer", "archer", "sapper", "sapper", "wolf", "wolf", "wolf", "rhino", "quillback", "quillback", "thornblade", "thornblade", "ironbark", "dew_lens", "skyhawk", "moth", "sun_reed", "archer", "archer", "wolf"]
const FOES := ["brute", "hulk", "shambler", "shambler", "shambler", "slinger", "slinger", "runner", "runner", "shambler", "shambler", "brute", "shambler", "runner", "runner", "shambler", "slinger", "slinger", "brute", "shambler", "shambler"]

var board: Node
var w: RefCounted
var opt := {"scene": "none", "play": "0", "zoom": "0", "hud": "0", "style": "pixel"}


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	for a in args:
		if "=" in a and not ".png" in a:
			opt[a.get_slice("=", 0)] = a.substr(a.find("=") + 1)
	RenderingServer.render_loop_enabled = false
	var t0 := Time.get_ticks_msec()
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	board = load("res://scenes/main3d.tscn").instantiate()
	board.pixel = opt.style == "pixel"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(opt.hud == "1")
	w = board.world
	print("%s built in %d ms" % [board.name_of, Time.get_ticks_msec() - t0])
	if board.pixel:
		board.cam.pitch = float(opt.get("pitch", board.cam.pitch))
		board.cam.lens = float(opt.get("lens", board.cam.lens))
		board.cam.nearest()
	var at: Vector2 = setup(opt.scene)
	board.reveal = not opt.has("fog")
	board.look_now()
	board.look_now()
	for i in int(float(opt.play) * 20):
		tick()
	RenderingServer.render_loop_enabled = true
	for a in args:
		if ".png" in a:
			var q := a.substr(a.find(".png") + 5).split(",", false)
			var zoom := float(q[2]) if q.size() > 2 else (float(q[0]) if q.size() == 1 else 0.0)
			await shot(Vector2(float(q[0]), float(q[1])) if q.size() > 1 else at, zoom, a.substr(0, a.find(".png") + 4))
		elif a.begins_with("clip="):
			var q := a.substr(5).split(":")
			var way := Vector2(float(q[2].split(",")[0]), float(q[2].split(",")[1]))
			var many := int(float(q[1]) * 20)
			for i in many:
				tick()
				if i % 6 == 0:
					board.look_now()
				await shot(at + way * (float(i) / many - 0.5), float(opt.zoom), "%s/%04d.png" % [q[0], i], 1)
	quit()


func tick() -> void:
	_ticks += 1
	if not _doomed.is_empty() and _ticks % 5 == 0:
		var u: RefCounted = _doomed.pop_front()
		w.hurt(u, 99999.0)
	w.step()
	board._heard()
	frame(0.05)


func frame(delta: float) -> void:
	board.units.show_all(w, 1.0, board.reveal, delta)
	board.fx.bars.selected = board.play.select.has
	board.fx.show_all(w, 1.0, board.reveal, delta)


func shot(at: Vector2, zoom: float, file: String, frames := 3) -> void:
	if zoom > 0.0 and board.pixel:
		board.cam.set_zoom(zoom)
	elif zoom > 0.0:
		board.cam.dist = board.cam.DIST * 2.0 / zoom
	board.cam.look_at_place(at)
	board._fog_at = 1.0
	for m: ShaderMaterial in board.fogged:
		m.set_shader_parameter("fog_mix", 1.0)
	frame(0.0)
	for i in frames:
		await process_frame
	await RenderingServer.frame_post_draw
	if frames > 1:
		print("  %s: %d draws, %d thousand triangles" % [file.get_file(), board.draws(root.get_viewport_rid()), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
		print("    %d ms to draw, the ground %s" % [RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()), "looked up" if board.fogged.any(func(m: ShaderMaterial) -> bool: return m.get_shader_parameter("baked") != null) else "worked out"])
	root.get_texture().get_image().save_png(file)


func put(kinds: Array, owner: int, mid: Vector2, wide: int, gap: float) -> Array:
	var ids := []
	for i in kinds.size():
		ids.append(w.spawn(kinds[i], owner, w.near_free(mid + Vector2(i % wide - wide / 2.0, i / wide) * gap)).id)
	return ids


## Puts people on the board and says where to look.
func setup(scene: String) -> Vector2:
	var start := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	var mid: Vector2 = board.Stress.SPOTS[board.name_of] if board.Stress.SPOTS.has(board.name_of) else place(start)
	if opt.has("at"):
		mid = Vector2(float(opt.at.split(",")[0]), float(opt.at.split(",")[1]))
	match scene:
		"base":
			var i := 0
			for k: String in ["bloomwood", "archer_range", "motor_pool", "smelter", "drill_yard", "guard_tower", "great_den", "brood_pit"]:
				w.spawn(k, 1 if k in ["great_den", "brood_pit"] else 0, start + Vector2.from_angle(i * TAU / 8.0 + 0.3) * Vector2(9.5, 7.5))
				i += 1
			put(["howitzer", "archer", "archer", "archer", "wolf", "thornblade", "sapper", "rhino"], 0, start + Vector2(5, 3), 4, 1.7)
			return start + Vector2(1, 1)
		"ramp", "fight":
			if scene == "ramp":
				mid = ramp(start)
			var a: Array = put(OURS, 0, mid + Vector2(-7, -3), 4, 1.5)
			var b: Array = put(FOES, 2, mid + Vector2(8, -3), 4, 1.6)
			w.command(0, {"c": "order", "units": a, "o": {"t": "amove", "p": mid}})
			w.command(2, {"c": "order", "units": b, "o": {"t": "amove", "p": mid}})
			return mid
		"walk":
			var a: Array = put(["archer", "archer", "wolf", "wolf", "rhino", "howitzer", "thornblade", "thornblade", "ironbark", "quillback", "skyhawk", "sapper", "sun_reed", "moth"], 0, mid + Vector2(-7, -2), 4, 1.8)
			w.command(0, {"c": "order", "units": a, "o": {"t": "move", "p": mid + Vector2(12, 1)}})
			return mid
		"round": # everybody in a circle and back, for the views
			var a: Array = put(["archer", "archer", "archer", "archer", "archer", "archer"], 0, mid + Vector2(0, 4), 6, 1.4)
			for p: Vector2 in [Vector2(0, -5), Vector2(6, 0), Vector2(0, 5), Vector2(-6, 0)]:
				w.command(0, {"c": "order", "units": a, "q": true, "o": {"t": "move", "p": mid + p}})
			return mid
		"crowd":
			for side in 2:
				var ks := []
				for i in 100:
					ks.append((OURS if side == 0 else FOES + OURS)[(i * 5 + side * 3) % (OURS.size() + side * FOES.size())])
				var ids: Array = put(ks, side * 2, mid + Vector2(-10 if side == 0 else 11, -8), 8, 1.35)
				w.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": mid}})
			return mid
		"duel": # the demo's armies: one=humans,plants two=blight many=30 a side
			var army: Dictionary = preload("res://view/demo/roster.gd").ARMY
			for side in 2:
				var ks := []
				var from: PackedStringArray = (opt.get("one", "humans,plants") if side == 0 else opt.get("two", "blight")).split(",")
				for i in int(opt.get("many", "30")):
					var l: Array = army[from[i % from.size()]]
					ks.append(l[i / from.size() % l.size()])
				w.command(side * 2, {"c": "order", "units": put(ks, side * 2, mid + Vector2(-6.0 if side == 0 else 7.0, -4.5), 5, 1.5), "o": {"t": "amove", "p": mid}})
			return mid
		"allies": # two players' Humans beside each other, in one heap
			for side in 2:
				put(["archer", "sapper", "archer", "howitzer", "archer", "skyhawk", "sapper", "archer", "howitzer", "archer", "sapper", "archer"], side, mid + Vector2(side * 2.2 - 3.0, -3.0), 4, 1.5)
			return mid
		"behind": # small ones behind giants
			for i in 3:
				var at := mid + Vector2(i * 7 - 7, 0)
				put([["hulk", "brute", "rhino"][i]], [2, 2, 0][i], at, 1, 1.0)
				for k in 3:
					w.spawn(["archer", "runner", "wolf"][k], [0, 2, 0][k], at + Vector2(k * 0.9 - 0.9, [-1.9, -1.5, -1.5][i] - k * 0.3))
			return mid
		"deaths": # one of each falls every half second
			var ks := ["archer", "sapper", "howitzer", "skyhawk", "wolf", "quillback", "rhino", "moth", "thornblade", "ironbark", "dew_lens", "sun_reed", "shambler", "runner", "brute", "hulk", "guard_tower"]
			for i in ks.size():
				var u: RefCounted = w.spawn(ks[i], 0 if i < 12 else 2, mid + Vector2((i % 6 - 2.5) * 3.6, (i / 6 - 1) * 4.2))
				_doomed.append(u)
			return mid
		"lineup":
			put(["archer", "sapper", "howitzer", "skyhawk", "wolf", "quillback", "rhino", "moth"], 0, mid + Vector2(1, -3), 8, 2.6)
			put(["thornblade", "ironbark", "dew_lens", "sun_reed", "mechanic", "ore_beetle", "root_mole", "howitzer_set"], 1, mid + Vector2(1, 1), 8, 2.6)
			put(["shambler", "slinger", "runner", "brute", "hulk"], 2, mid + Vector2(3, 5), 5, 3.2)
			return mid + Vector2(0, 1)
	return start


var _doomed: Array = []
var _ticks := 0


## Open ground, not far from a base.
func place(start: Vector2) -> Vector2:
	var g: RefCounted = board.ground
	var best := start
	var most := -1.0
	for y in range(10, g.size.y - 10, 4):
		for x in range(12, g.size.x - 12, 4):
			var room := 0
			for dy in range(-7, 8, 2):
				for dx in range(-11, 12, 2):
					room += int(g.cell(x + dx, y + dy) != 0)
			var s := room - Vector2(x, y).distance_to(start) * 0.15
			if s > most and Vector2(x, y).distance_to(start) > 18.0:
				most = s
				best = Vector2(x, y)
	return best


## The middle of the ramp nearest to the first base.
func ramp(start: Vector2) -> Vector2:
	var g: RefCounted = board.ground
	var best := Vector2.INF
	for y in g.size.y:
		for x in g.size.x:
			if g.cell(x, y) == 3 and Vector2(x, y).distance_to(start) < best.distance_to(start):
				best = Vector2(x, y)
	var sum := Vector2.ZERO
	var n := 0
	for y in g.size.y:
		for x in g.size.x:
			if g.cell(x, y) == 3 and Vector2(x, y).distance_to(best) < 8.0:
				sum += Vector2(x + 0.5, y + 0.5)
				n += 1
	return sum / n
