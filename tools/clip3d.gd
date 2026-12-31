extends SceneTree
## Frames of the board in motion, for ffmpeg: xvfb-run -a -s "-screen 0 1280x720x24" godot --fixed-fps 12 --resolution 1280x720 --path .
## -s tools/clip3d.gd -- map=moor hd=1 pack=0 <folder>:<x>,<y>[,<x to>,<y to>] [frames=48] [army=<x>,<y>] [held=<seconds>]
## [share=<from>-<to>: only these frames, so that several runs can work on one clip] [distance=<metres>]
## The camera glides from the first cell to the second. Then: ffmpeg -framerate 12 -i <folder>/%03d.jpg out.mp4

func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	var air: GDScript = load("res://view/hd/air.gd")
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	var frames := 48
	var share := [0, 1 << 30]
	var held := 0.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("frames="):
			frames = int(a.substr(7))
		if a.begins_with("share="):
			share = [int(a.substr(6).get_slice("-", 0)), int(a.get_slice("-", 1))]
		if a.begins_with("held="):
			held = float(a.substr(5))
		if a.begins_with("distance="):
			board.cam.loose = false
			board.cam.dist = float(a.substr(9))
		if a.begins_with("army="):
			var q := a.substr(5).split(",")
			for i in 12:
				board.world.spawn(["howitzer", "archer", "archer", "wolf"][i % 4], 0, board.world.near_free(Vector2(float(q[0]) + i % 4 * 1.8, float(q[1]) + i / 4 * 1.8)))
	for a in OS.get_cmdline_user_args():
		if not ":" in a or "=" in a:
			continue
		var q := a.get_slice(":", 1).split(",")
		var from := Vector2(float(q[0]), float(q[1]))
		var to := Vector2(float(q[2]), float(q[3])) if q.size() > 3 else from
		DirAccess.make_dir_recursive_absolute(a.get_slice(":", 0))
		board.cam.look_at_place(from)
		for i in 6: # the fog lifts
			await process_frame
		for i in frames:
			air.held = held + i / 12.0 # cranes and ladles go by the frame, not by the clock
			RenderingServer.render_loop_enabled = i >= share[0] and i < share[1] # an undrawn frame still moves smoke and mist on
			if i >= share[1]:
				break
			if i < share[0]:
				await process_frame
				continue
			board.cam.look_at_place(from.lerp(to, smoothstep(0.0, 1.0, i / float(frames - 1))))
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("%s/%03d.jpg" % [a.get_slice(":", 0), i], 0.92)
	RenderingServer.render_loop_enabled = true
	quit()
