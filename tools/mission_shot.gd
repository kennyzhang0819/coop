extends SceneTree
## A mission as the player sees it, at some moments: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720 -s tools/mission_shot.gd -- pack=0 mission=freight me=marshal 2:a.png 137:b.png 176,train:c.png won:d.png
## Seconds, or won and lost for the last page; `train`: the camera on the first thing the minimap marks. Nobody plays: it is for looking at the HUD.

var board: Node
var play: Node


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	play = board.play
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	play.orders.mouse = Vector2(root.size) * 0.5
	for a: String in OS.get_cmdline_user_args():
		if not a.ends_with(".png"):
			continue
		var q := a.get_slice(":", 0).split(",")
		var w: RefCounted = board.world
		if q[0] in ["won", "lost"]:
			w.mission.finish(w, q[0])
		else:
			while w.tick < int(q[0]) * 20 and w.state == "playing":
				w.step()
				play.heard()
				play.hud.over.age(0.05)
		if "train" in q and not w.mission.marks(w).is_empty():
			play.look(w.mission.marks(w)[0].p)
		for i in 3:
			for p: Dictionary in play.pings:
				p.t = Time.get_ticks_msec() - 700
			board.look_now()
			board.units.show_all(w, 1.0, board.reveal, 0.05)
			board.fx.show_all(w, 1.0, board.reveal, 0.05)
			play.hud.stale()
			play._process(0.05)
			await process_frame
		play.hud._born -= 2000
		play.hud._splash -= 2000
		play._process(0.0)
		RenderingServer.render_loop_enabled = true
		await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png(a.get_slice(":", 1))
	quit()
