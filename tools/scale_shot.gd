extends SceneTree
## godot --fixed-fps 60 --path . -s tools/scale_shot.gd -- map=bell scale=0.7 upscaler=fsr1 out=<folder>/<name> [frames=10] [before=10] [msaa=4]
## The same battle under a slowly moving camera, frame by frame, so that ways of enlarging can be held against each other
## (tools/scale_compare.py). scale=2 is the picture they should all come near.

func _init() -> void:
	var o := {"out": "scale", "frames": "10", "before": "10", "msaa": "", "sharp": ""}
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	# nothing is drawn while the battle gets under way: needs --fixed-fps, and no GPU particles
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	if o.msaa != "":
		root.msaa_3d = {"0": 0, "2": 1, "4": 2}[o.msaa]
	if o.sharp != "":
		root.fsr_sharpness = float(o.sharp)
	board.reveal = true
	var mid := Vector2(62, 40)
	for side in 2:
		var ids: Array = []
		for i in 26:
			ids.append(board.world.spawn(board.Stress.KINDS[(i * 5 + side * 3) % 16], side * 2, board.world.near_free(mid + Vector2((9 + i / 7 * 1.6) * (1 if side else -1), (i % 7 - 3) * 1.5))).id)
		board.world.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": mid}})
	var cam: Camera3D = board.cam
	cam.set_process(false)
	for i in 90:
		await process_frame
	RenderingServer.render_loop_enabled = true
	print(board.Light.Quality.says(root))
	var before := int(o.before) # frames that fill the memory of FSR 2; the same for all, or they show other moments
	for i in before + int(o.frames):
		cam.look_at_place(mid + Vector2(i - before, (i - before) * 0.5) * 0.011)
		await process_frame
		await RenderingServer.frame_post_draw
		if i >= before:
			root.get_texture().get_image().save_png("%s_%02d.png" % [o.out, i - before])
	quit()
