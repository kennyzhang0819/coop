extends SceneTree
## godot --path . -s tools/blight_shot.gd -- map=moor den=<x>,<y>[,<size>[,<skin>[,<there>]]] ... [hall=0] [many=<how many>] [night=<0 to 1>] [all=<x>,<y>] <out.png>:<x>,<y>,<distance> ...
## The ground of the Blight laid anywhere, as view/hd_painted/blight.gd does: size 0 to 2, skin 0 to 2, there 1 whole to 0 withered.
## many=18 lays so many over the map and tells what they cost to make, and in draws and triangles for each picture.

func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	RenderingServer.render_loop_enabled = false
	var args := OS.get_cmdline_user_args()
	var land: RefCounted = board.dresser
	var blight: RefCounted = land._blight
	var dens: Array = []
	for a in args:
		if a.begins_with("den="):
			dens.append(Array(a.substr(4).split(",")).map(func(t: String) -> float: return float(t)))
		if a.begins_with("many="):
			var r := RandomNumberGenerator.new()
			r.seed = 5
			while dens.size() < int(a.substr(5)):
				var p := Vector2(r.randi_range(20, 220), r.randi_range(20, 220))
				if board.ground.cell(int(p.x), int(p.y)) != 0 and not dens.any(func(d: Array) -> bool: return p.distance_to(Vector2(d[0], d[1])) < 26.0):
					dens.append([p.x + 0.5, p.y + 0.5, dens.size() % 3])
	var had: int = blight.all.size()
	var t := Time.get_ticks_usec()
	for d: Array in dens:
		land.node.add_child(blight.add(d.slice(0, 4), land.builder.material("painted_foundry/growth")))
	print("%d strongholds made in %.1f ms" % [dens.size(), (Time.get_ticks_usec() - t) / 1000.0])
	var old: ShaderMaterial = blight.all[0].patch
	for i: int in dens.size():
		var d: Dictionary = blight.all[had + i]
		for u: Dictionary in old.shader.get_shader_uniform_list():
			if d.patch.get_shader_parameter(u.name) == null and old.get_shader_parameter(u.name) != null:
				d.patch.set_shader_parameter(u.name, old.get_shader_parameter(u.name))
		d.there = dens[i][4] if dens[i].size() > 4 else 1.0
		d.patch.set_shader_parameter("there", d.there)
		d.roots.position.y = (d.there - 1.0) * 0.5
		d.node.visible = d.there > 0.0
		if d.there == 1.0 and not "hall=0" in args:
			board.world.spawn("blight_hall", 2, d.at)
	for a in args:
		if a.begins_with("all="):
			var at := Vector2(float(a.substr(4).split(",")[0]), float(a.split(",")[1]))
			var i := 0
			for k: String in ["howitzer", "archer", "rhino", "wolf", "ironbark", "thornblade", "hulk", "brute", "shambler", "slinger", "runner", "ghoul"]:
				board.world.spawn(k, 0 if i < 6 else 2, board.world.near_free(at + Vector2(i % 6 * 2.4, i / 6 * 3.0)))
				i += 1
	RenderingServer.render_loop_enabled = true
	board.play.show_all(false)
	board.play.set_process(false) # it would ask the world which halls stand
	for a in args:
		if a.begins_with("night="):
			load("res://view/daylight.gd").show(self, float(a.substr(6)))
	for a in args:
		var cut := a.find(".png:") + 4
		if cut < 4:
			continue
		var q := a.substr(cut + 1).split(",")
		board.reveal = true
		board.look_now()
		board.look_now()
		board.cam.set_process(false)
		board.cam.dist = float(q[2])
		board.cam.look_at_place(Vector2(float(q[0]), float(q[1])))
		for with: bool in [false, true]: # what it costs: without, then with
			for d: Dictionary in blight.all:
				d.node.visible = with and d.there > 0.0
			for i in 3:
				await process_frame
			await RenderingServer.frame_post_draw
			var began := Time.get_ticks_usec()
			for i in 8:
				await process_frame
			print("  %s %s: %.0f ms a frame, %d draws, %d triangles" % [a.get_file(), "with" if with else "without", (Time.get_ticks_usec() - began) / 8000.0, board.draws(root.get_viewport_rid()), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		root.get_texture().get_image().save_png(a.substr(0, cut))
	quit()
