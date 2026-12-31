extends SceneTree
## godot --path . -s tools/pixel3d/shot.gd -- map=trains look=a scene=ramp play=5 [pitch=45] [lens=24] <out.png>:<x>,<y>[,<pixels a texel>] ...
## scene: base, ramp, fight, walk, crowd, none; x,y may be left out, for the scene's own (<out.png>:3). clip=<folder>:<seconds>:<dx>,<dy> writes
## a frame every 1/20 s there while the camera pans so many metres. keys=<v,o,r> presses keys first. Run it under xvfb-run.


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var opt := {"scene": "none", "play": "0", "keys": ""}
	for a in args:
		if "=" in a and not ".png" in a:
			opt[a.get_slice("=", 0)] = a.substr(a.find("=") + 1)
	RenderingServer.render_loop_enabled = false
	var t0 := Time.get_ticks_msec()
	var board: Node = load("res://scenes/pixel3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	print("%s built in %d ms" % [board.name_of, Time.get_ticks_msec() - t0])
	if board.pixel_land != null:
		print("  land %d triangles, %d props" % [board.pixel_land.tris, board.pixel_land.props])
	board._help.visible = false
	board.set_process(false)
	board.clock.take(null) # ticks are ours
	board.set_process_unhandled_input(false)
	board.cam_a.set_process(false)
	board.cam_c.set_process(false)
	var at := setup(board, opt.scene)
	board.reveal = not opt.has("fog")
	board.look_now()
	board.look_now()
	for i in int(float(opt.play) * 20):
		tick(board)
	for k: String in opt.keys.split(",", false):
		var e := InputEventKey.new()
		e.pressed = true
		e.keycode = OS.find_keycode_from_string(k.to_upper())
		board._unhandled_input(e)
	RenderingServer.render_loop_enabled = true
	var n := 0
	for a in args:
		if ".png" in a and not a.begins_with("clip="):
			var q := a.substr(a.find(".png") + 5).split(",", false)
			await shot(board, Vector2(float(q[0]), float(q[1])) if q.size() > 1 else at, float(q[2]) if q.size() > 2 else (float(q[0]) if q.size() == 1 else 0.0), a.substr(0, a.find(".png") + 4))
		elif a.begins_with("clip="):
			var q := a.substr(5).split(":")
			var way := Vector2(float(q[2].split(",")[0]), float(q[2].split(",")[1]))
			var many := int(float(q[1]) * 20)
			for i in many:
				tick(board)
				board.look_now()
				await shot(board, at + way * (float(i) / many - 0.5), 0.0, "%s/%04d.png" % [q[0], n], 1)
				n += 1
	quit()


func tick(board: Node) -> void:
	board.world.step()
	if board.look == "a":
		board.sprites.hear(board.world)
	board.draw(1.0, 0.05)


func shot(board: Node, at: Vector2, zoom: float, file: String, frames := 3) -> void:
	if zoom > 0.0:
		board.cam_a.set_zoom(zoom)
		board.cam_a.dist = board.cam_a.want
		board.cam_c.dist = board.cam_c.DIST * 2.0 / zoom
	board.cam.look_at_place(at)
	board._angle()
	board._fog_at = 1.0
	for m: ShaderMaterial in board.fogged:
		m.set_shader_parameter("fog_mix", 1.0)
	board.draw(1.0, 0.0)
	for i in frames:
		await process_frame
	await RenderingServer.frame_post_draw
	if frames > 1:
		var v: RID = board.cells.port.get_viewport_rid() if board.look == "b" else root.get_viewport_rid()
		print("  %s: %d draws, %d thousand triangles, %d sprites" % [file.get_file(), board.draws(v), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, board.sprites.count if board.sprites != null else 0])
	root.get_texture().get_image().save_png(file)


## Puts people on the board and says where to look.
func setup(board: Node, scene: String) -> Vector2:
	var w: RefCounted = board.world
	var start := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	var put := func(kinds: Array, owner: int, mid: Vector2, wide: int, gap: float) -> Array:
		var ids := []
		for i in kinds.size():
			ids.append(w.spawn(kinds[i], owner, w.near_free(mid + Vector2(i % wide - wide / 2.0, i / wide) * gap)).id)
		return ids
	match scene:
		"base":
			var i := 0
			for k: String in ["bloomwood", "archer_range", "motor_pool", "smelter", "drill_yard", "guard_tower", "great_den", "brood_pit"]:
				var p := start + Vector2.from_angle(i * TAU / 8.0 + 0.3) * Vector2(9.5, 7.5)
				w.spawn(k, 1 if k in ["great_den", "brood_pit"] else 0, p)
				i += 1
			put.call(["howitzer", "archer", "archer", "archer", "wolf", "thornblade", "sapper", "rhino"], 0, start + Vector2(5, 3), 4, 1.7)
			return start + Vector2(1, 1)
		"ramp", "fight":
			var mid := ramp(board) if scene == "ramp" else Vector2(board.Stress.SPOTS[board.name_of])
			var ours := ["howitzer", "howitzer_set", "archer", "archer", "archer", "archer", "sapper", "raider", "marksman", "wolf", "wolf", "rhino", "quillback", "thornblade", "thornblade", "ironbark", "dew_lens", "skyhawk", "flamer", "buggy", "archer", "archer", "wolf", "kite_bloom"]
			var foes := ["brute", "hulk", "shambler", "shambler", "shambler", "slinger", "slinger", "runner", "runner", "shambler", "ghoul", "seer", "shambler", "runner", "bat", "bloater", "shambler", "slinger", "brute", "shambler", "shambler"]
			ours = ours.filter(func(k: String) -> bool: return board.sprites == null or preload("res://sim/defs.gd").UNITS.has(k))
			foes = foes.filter(func(k: String) -> bool: return preload("res://sim/defs.gd").UNITS.has(k))
			var a: Array = put.call(ours, 0, mid + Vector2(-6.5, -2), 4, 1.5)
			var b: Array = put.call(foes, 2, mid + Vector2(8, -2), 4, 1.7)
			w.command(0, {"c": "order", "units": a, "o": {"t": "amove", "p": mid}})
			w.command(2, {"c": "order", "units": b, "o": {"t": "amove", "p": mid}})
			return mid
		"walk":
			var mid := Vector2(board.Stress.SPOTS[board.name_of])
			var a: Array = put.call(["archer", "archer", "wolf", "wolf", "rhino", "howitzer", "thornblade", "thornblade", "ironbark", "quillback", "buggy", "skyhawk", "sapper", "raider"], 0, mid + Vector2(-7, -2), 4, 1.8)
			w.command(0, {"c": "order", "units": a, "o": {"t": "move", "p": mid + Vector2(12, 1)}})
			return mid
		"crowd":
			var mid := Vector2(board.Stress.SPOTS[board.name_of])
			for side in 2:
				var ks := []
				for i in 100:
					ks.append(board.Stress.KINDS[(i * 5 + side * 3) % 16])
				var ids: Array = put.call(ks, side * 2, mid + Vector2(-10 if side == 0 else 11, -8), 8, 1.35)
				w.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": mid}})
			return mid
	return start


## The middle of the ramp nearest to the first base.
func ramp(board: Node) -> Vector2:
	var g: RefCounted = board.ground
	var start := Vector2(board.world.map.starts[0][0], board.world.map.starts[0][1])
	var best := Vector2.INF
	for y in g.size.y:
		for x in g.size.x:
			var p := Vector2(x, y)
			if g.cell(x, y) == 3 and p.distance_to(start) < best.distance_to(start):
				best = p
	var sum := Vector2.ZERO
	var n := 0
	for y in g.size.y:
		for x in g.size.x:
			if g.cell(x, y) == 3 and Vector2(x, y).distance_to(best) < 8.0:
				sum += Vector2(x + 0.5, y + 0.5)
				n += 1
	return sum / n
