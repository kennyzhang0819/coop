extends SceneTree
## Frames of the board in motion, for ffmpeg: xvfb-run -a -s "-screen 0 1280x720x24" godot --fixed-fps 12 --resolution 1280x720 --path .
## -s tools/clip3d.gd -- map=moor pack=0 <folder>:<x>,<y>[,<x to>,<y to>] [frames=48] [army=<x>,<y>]
## [share=<from>-<to>: only these frames, so that several runs can work on one clip] [distance=<metres>] [flat=1]
## [fight=<x>,<y>: Archers, Thornblades and Howitzers from the left, Brutes and Shamblers from the right]
## [stroll=<x>,<y>,<x to>,<y to>: three Archers and a Thornblade walk there]
## The camera glides from the first cell to the second. Then: ffmpeg -framerate 12 -i <folder>/%03d.jpg out.mp4

func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	var frames := 48
	var share := [0, 1 << 30]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("frames="):
			frames = int(a.substr(7))
		if a.begins_with("share="):
			share = [int(a.substr(6).get_slice("-", 0)), int(a.get_slice("-", 1))]
		if a == "flat=1": # the painted ground without its bodies, to compare
			var bodies := root.find_child("stones", true, false)
			if bodies != null:
				bodies.visible = false
		if a.begins_with("distance="):
			board.cam.loose = false
			board.cam.dist = float(a.substr(9))
		if a.begins_with("stroll="):
			var q := a.substr(7).split_floats(",")
			var ids: Array = []
			for i in 4:
				ids.append(board.world.spawn("archer" if i < 3 else "thornblade", 0, board.world.near_free(Vector2(q[0] + i % 2 * 1.5, q[1] + i / 2 * 1.5))).id)
			board.world.command(0, {"c": "order", "units": ids, "o": {"t": "move", "p": Vector2(q[2], q[3])}})
		if a.begins_with("fight="):
			var m := Vector2(float(a.substr(6).split(",")[0]), float(a.split(",")[1]))
			for side in 2:
				var ids: Array = []
				for i in 10:
					var kind: String = ("howitzer" if i == 7 or i == 9 else "thornblade" if i == 0 or i == 4 else "archer") if side == 0 else ("brute" if i < 4 else "shambler")
					var at := m + Vector2((-9.0 - i / 5 * 1.8) if side == 0 else (7.0 + i / 4 * 2.2), (i % 5 - 2) * 1.9 if side == 0 else (i % 4 - 1.5) * 2.4)
					ids.append(board.world.spawn(kind, side * 2, board.world.near_free(at)).id)
				board.world.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": m}})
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
