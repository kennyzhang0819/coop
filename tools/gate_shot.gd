extends SceneTree
## godot --path . -s tools/gate_shot.gd -- pack=0 [minute=<0 to 20>] [won=1] [burn=<village|mill|town|all>] [after=<seconds>] [fire=<x>,<y>,<size>] [army=<x>,<y>] [fort=0] [break=<0 to 1>: how much the fortress has lost in the north] <out.png>:<x>,<y>,<distance> ...
## The land of the Last Stand at any hour and in any state, without a run: view/hd_painted/gate.gd.

func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	RenderingServer.render_loop_enabled = false
	var args := OS.get_cmdline_user_args()
	if board.world.fort == null and not "fort=0" in args:
		load("res://sim/fort.gd").lay(board.world)
	var land: RefCounted = board.dresser
	var said := {"minute": "0", "won": "0", "burn": "", "after": "6", "break": "0"}
	for a in args:
		if a.get_slice("=", 0) in said:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	for a in args:
		if a.begins_with("fire="):
			var q := a.substr(5).split(",")
			land.burn(Vector2(float(q[0]), float(q[1])), float(q[2]))
		if a.begins_with("army="):
			var at := Vector2(float(a.substr(5).split(",")[0]), float(a.split(",")[1]))
			for i in 48:
				board.world.spawn(["shambler", "shambler", "runner", "slinger", "brute", "shambler"][i % 6], 2, board.world.near_free(at + Vector2(i % 8 * 1.5 - 5.0, i / 8 * 1.6 - 5.0)))
			for i in 10:
				board.world.spawn(["archer", "marksman", "howitzer"][i % 3], 0, board.world.near_free(at + Vector2(i * 1.8 - 8.0, 11.0)))
	var lost := float(said.break)
	for u: RefCounted in board.world._houses.duplicate():
		if lost > 0.0 and (u.kind.begins_with("fort_") or u.kind.begins_with("old_")) and u.pos.y < 62.0:
			var k := lost * (0.5 + fmod(u.id * 0.618, 1.0))
			u.hp = u.hp_max * (1.0 - k)
			if k >= 1.0:
				land._at_fort(board.world)
				board.world.kill(u, null)
	for h: Dictionary in land.houses:
		if said.burn == "all" or h.name == said.burn:
			h.fire = land.burn(h.at, 4.6, h.tall, 40.0, 240.0)
	board.world.tick = int(float(said.minute) * 1200.0)
	land._tick = board.world.tick
	for i in int(float(said.after) * 10.0):
		land.live(board.world, 0.1)
	if said.won == "1":
		land._won = 20.0
	RenderingServer.render_loop_enabled = true
	board.play.show_all(false)
	board.play.set_process(false)
	var s: Array = land.sky(board.world)
	load("res://view/daylight.gd").show(self, s[0], s[1], s[2])
	for a in args:
		var cut := a.find(".png:") + 4
		if cut < 4:
			continue
		var q := a.substr(cut + 1).split(",")
		board.reveal = true
		board.look_now()
		board.look_now()
		board.cam.set_process(false)
		board.cam.loose = true
		board.cam.dist = float(q[2])
		board.cam.look_at_place(Vector2(float(q[0]), float(q[1])))
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		print("  %s: %d draws, %d triangles" % [a.get_file(), board.draws(root.get_viewport_rid()), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		root.get_texture().get_image().save_png(a.substr(0, cut))
	quit()
