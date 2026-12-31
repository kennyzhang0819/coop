extends SceneTree
## godot --path . -s tools/shot3d.gd -- map=trains <out.png>:<x>,<y>[,<distance>[,fog]] ...  [play=<seconds>]
## Pictures of the 3D board, each looking at a cell from a distance in metres; "all" for x,y takes the whole map in.
## Prints what each frame costs. A distance of 0 is the game's own.

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	var t0 := Time.get_ticks_msec()
	root.add_child(board)
	await process_frame
	print("%s: built in %d ms, land %d triangles, cliffs %d m, %d props" % [board.name_of, Time.get_ticks_msec() - t0, board.terrain.tris, board.terrain.cliffs, board.scenery.count])
	for a in args:
		if a.begins_with("play="):
			for i in int(float(a.substr(5)) * 20):
				board.world.step()
	board.set_process_unhandled_input(false)
	for a in args:
		if not ".png:" in a:
			continue
		var at := a.find(".png:") + 4
		var q := a.substr(at + 1).split(",")
		board.reveal = not "fog" in q
		board.look_now()
		board.look_now()
		var cam: Camera3D = board.cam
		cam.set_process(false)
		if q[0] == "all":
			cam.loose = true
			cam.dist = maxf(board.ground.size.x * 1.13, board.ground.size.y * 1.72)
			cam.look_at_place(Vector2(board.ground.size) / 2.0 + Vector2(0, 2))
		else:
			cam.loose = false
			cam.dist = float(q[2]) if q.size() > 2 and float(q[2]) > 0.0 else cam.DIST
			cam.look_at_place(Vector2(float(q[0]), float(q[1])))
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		print("  %s: %d draws, %d triangles, shadows included" % [a.get_file(), board.draws(root.get_viewport_rid()), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		root.get_texture().get_image().save_png(a.substr(0, at))
	quit()
