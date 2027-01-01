extends SceneTree
## What a map is made of, in draw calls and triangles, part by part: godot --headless is no use, it needs a renderer.
## xvfb-run -a godot --path . -s tools/cost3d.gd -- map=moor [army=40] [at=x,y]     Looks from each of the map's sights at the game's distance.
## Each part is taken away once; "shadow" is what the sun's shadow map takes of it. time=1 adds the renderer's
## time and what light and smoothing take of it: on a software renderer only good to hold parts against each other.

var view: RID


func _read() -> Array:
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	var out: Array = []
	for t: int in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]:
		out.append(RenderingServer.viewport_get_render_info(view, t, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))
		out.append(RenderingServer.viewport_get_render_info(view, t, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000)
	return out


func _time() -> float:
	var all: Array[float] = []
	for i in 5:
		await process_frame
		await RenderingServer.frame_post_draw
		if i > 1:
			all.append(RenderingServer.viewport_get_measured_render_time_gpu(view))
	all.sort()
	return all[all.size() / 2]


func _init() -> void:
	var o := {"army": "0", "at": "", "time": ""}
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	load("res://view/hd/kit.gd").at_once = true
	var t := Time.get_ticks_msec()
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	print("%s opened in %d ms %s" % [board.name_of, Time.get_ticks_msec() - t, board.dresser.took if board.dresser != null else ""])
	print("textures %d MB, buffers %d MB" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576])
	view = root.get_viewport_rid()
	board.set_process(false)
	board.reveal = true
	board.look_now()
	board.look_now()
	var sun: DirectionalLight3D = board.find_children("*", "DirectionalLight3D", true, false).filter(func(l: DirectionalLight3D) -> bool: return l.shadow_enabled)[0]
	var groups := {} # name -> nodes
	for n: GeometryInstance3D in board.land.find_children("*", "GeometryInstance3D", true, false):
		var name := String(n.name).trim_prefix("mirror_")
		var what: String = "the rest"
		if board.units.is_ancestor_of(n) or board.fx.is_ancestor_of(n):
			what = "units, bars, effects"
		elif String(n.name).begins_with("mirror_"):
			what = "mirrored"
		elif name.begins_with("land_"):
			what = "ground"
		elif "@" in name or name.is_empty():
			what = "unnamed"
		else:
			for s: String in ["leaves", "trees", "rocks", "walls", "yard", "abbey", "works", "ore", "decals", "mist", "wisps"]:
				if s in name:
					what = s
					break
		if not groups.has(what):
			groups[what] = []
		groups[what].append(n)
	var places: Array = board.world.map.get("sights", []).map(func(s: Dictionary) -> Array: return [s.name, Vector2(s.cell[0], s.cell[1])])
	if o.at != "":
		places = [["here", Vector2(float(o.at.get_slice(",", 0)), float(o.at.get_slice(",", 1)))]]
	board.cam.set_process(false)
	var sum := {}
	var worst: Array = ["", 0]
	for p: Array in places:
		board.cam.look_at_place(p[1])
		for i in int(o.army):
			var spot: Vector2 = p[1] + Vector2((i % 8 - 3.5) * 1.6, (i / 8 - 2.0) * 1.6)
			board.world.spawn(board.Stress.KINDS[i % 16], i % 2 * 2, board.world.near_free(spot))
		board.units.show_all(board.world, 1.0, true, 0.1)
		var all: Array = await _read()
		print("%-28s %4d draws %4d thousand; shadow %4d draws %4d thousand" % ([p[0]] + all))
		if all[0] + all[2] > worst[1]:
			worst = [p[0], all[0] + all[2], p[1]]
	board.cam.look_at_place(worst[2])
	board.units.show_all(board.world, 1.0, true, 0.1)
	var full: Array = await _read()
	var ms := 0.0
	if o.time != "":
		RenderingServer.viewport_set_measure_render_time(view, true)
		ms = await _time()
		print("time %.2f ms (%s)" % [ms, RenderingServer.get_video_adapter_name()])
		var env: Environment = root.get_camera_3d().get_world_3d().environment
		for q: Array in [["SSAO", func(on: bool) -> void: env.ssao_enabled = on], ["glow", func(on: bool) -> void: env.glow_enabled = on], ["sun's shadow", func(on: bool) -> void: sun.shadow_enabled = on],
				["MSAA", func(on: bool) -> void: root.msaa_3d = Viewport.MSAA_2X if on else Viewport.MSAA_DISABLED], ["FXAA", func(on: bool) -> void: root.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if on else Viewport.SCREEN_SPACE_AA_DISABLED]]:
			q[1].call(false)
			print("  %-22s %6.2f ms" % [q[0], ms - await _time()])
			q[1].call(true)
	print("\nthe dearest, %s:%s draws, thousand triangles, shadow draws, thousand" % [worst[0], full])
	for name: String in groups:
		var them: Array = groups[name].filter(func(n: Variant) -> bool: return is_instance_valid(n) and n.visible)
		for n: GeometryInstance3D in them:
			n.visible = false
		var less: Array = await _read()
		var took := "  %6.2f ms" % (ms - await _time()) if ms > 0.0 else ""
		for n: GeometryInstance3D in them:
			n.visible = true
		print("  %-22s %4d %4d | %4d %4d   (%d nodes)%s" % [name, full[0] - less[0], full[1] - less[1], full[2] - less[2], full[3] - less[3], them.size(), took])
	quit()
