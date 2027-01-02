extends SceneTree
## Pictures of the hunt, or of the stand, as the script plays it: xvfb-run -a -s "-screen 0 1600x900x24" godot --fixed-fps 20 --resolution 1600x900 --path . -s tools/hunt_shot.gd --
## pack=0 mode=hunt|stand [me=hunger] out=<dir> [seed=1] at=20,45:q,90:3,130:cards  each: a second of the game, and what is in hand (q w e r, 1 to 5), or `cards`, or the `sign` that they wait.

var said := {"out": "/tmp/hunt", "at": "20"}
var board: Node


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		said[a.get_slice("=", 0)] = a.trim_prefix(a.get_slice("=", 0) + "=")
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	DirAccess.make_dir_recursive_absolute(said.out)
	var stand: bool = board.setup.mode == "stand"
	var bot: RefCounted = load("res://tools/hero_bot.gd" if stand else "res://tools/hunt_bot.gd").new()
	var w: RefCounted = board.world
	var play: Node = board.play
	for q: String in said.at.split(","):
		var till := int(float(q.get_slice(":", 0)) * 20.0)
		while w.tick < till and w.state == "playing":
			if w.tick % 10 == 0:
				bot.think(w)
			w.step()
			board.fx.take(w) # all of it, or who fell meanwhile lies there still
			play.heard()
			if w.tick % 4 == 0:
				board.units.show_all(w, 1.0, true, 0.2)
			if till - w.tick < 24:
				board.look_now()
				board.show_all(1.0, 0.05)
				play.hunt._process(0.05)
				play._process(0.05)
				await process_frame
		var hand := q.get_slice(":", 1) if ":" in q else ""
		var h: RefCounted = w.mission.it(w)
		if hand in ["cards", "sign"]:
			if w.mission.offers.is_empty():
				w.mission.offer(w)
			play.hunt.open = hand == "cards"
		elif hand != "" and h != null:
			play.hunt.arm = {"skill": hand} if stand or hand in "qwer" else {"call": w.mission.d.troops[int(hand) - 1].kind}
			play.orders.mouse = board.cam.unproject_position(Vector3(h.pos.x + 5.0, board.cam.height, h.pos.y - 2.0))
		play.marks.draw(0.05)
		play.hunt.bar.queue_redraw()
		play.hud.stale()
		for i in 3:
			play.hud.update(0.05)
			await process_frame
			RenderingServer.force_draw()
		root.get_texture().get_image().save_png("%s/%s.png" % [said.out, q.replace(":", "_")])
		print(q, " ", w.state, " ", h.pos if h != null else Vector2.ZERO)
		play.hunt.arm = {}
		if not stand:
			play.hunt.open = false
			w.mission.offers.clear()
	RenderingServer.render_loop_enabled = true
	quit()
