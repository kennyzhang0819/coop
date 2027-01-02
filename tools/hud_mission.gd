extends "res://tools/play_mission.gd"
## A mission played by the script of play_mission.gd, seen under the HUD: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720
## -s tools/hud_mission.gd -- pack=0 mission=freight me=marshal seed=1 [difficulty=normal] 136:a.png 3m:b.png 8m,train:c.png 13m,army:d.png end:e.png
## Seconds, minutes, or `end`: until it is won or lost (`won`, `lost`: made so at once). dots=1: the attack waves every ten seconds. What the camera looks at: train, army, boss, base.

var board: Node
var play: Node


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var me := "marshal"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("me="):
			me = a.substr(3)
		if a.begins_with("mission="):
			o["game"] = a.substr(8)
		if a.begins_with("difficulty="):
			o["difficulty"] = a.substr(11)
	_defaults()
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	play = board.play
	w = board.world
	w.players[0].set_meta("home", Vector2(w.map.starts[0][0], w.map.starts[0][1]) + Vector2(12, 12))
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	play.orders.mouse = Vector2(root.size) * 0.5
	for a: String in OS.get_cmdline_user_args():
		if not a.ends_with(".png"):
			continue
		var q := a.get_slice(":", 0).split(",")
		if q[0] in ["won", "lost"]:
			w.mission.finish(w, q[0])
			play.heard()
		var till := 40 * 1200 if q[0] == "end" else int(float(q[0]) * (1200 if q[0].ends_with("m") else 20))
		while w.tick < till and w.state == "playing":
			if w.tick % 20 == 0:
				_second(me, w.tick / 20)
			w.step()
			play.heard()
			play.hud.over.age(0.05)
			play.hud.bosses.age(0.05)
			var dots: Array = play.mission.waves()
			if w.tick % 60 == 0: # they live by the clock on the wall, which hardly runs here
				play.pings.clear()
			if "dots=1" in OS.get_cmdline_user_args() and w.tick % 200 == 0:
				print("dots %d:%02d handfuls %d dots %d %s" % [w.tick / 1200, w.tick / 20 % 60, w.mission.foe.groups.filter(func(g: Dictionary) -> bool: return g.k == 0 and not g.ids.is_empty()).size(), dots.size(), dots.map(func(d: Dictionary) -> int: return d.n)])
			if till - w.tick < 40: # what flies and burns then
				board.units.show_all(w, 1.0, board.reveal, 0.05)
				board.fx.take(w)
				board.fx.show_all(w, 1.0, board.reveal, 0.05)
		print("%s: %d:%02d %s, army %d, %s" % [q[0], w.tick / 1200, w.tick / 20 % 60, w.state, w.players[0].supply, w.mission.goals(w)[0].map(func(g: Dictionary) -> String: return g.get("progress", ""))])
		play.select.put(play.select.army() if "army" in q else play.select.makers().slice(0, 12))
		var marks: Array = w.mission.marks(w).filter(func(m: Dictionary) -> bool: return m.what != "gate")
		var bosses: Array = play.mission.bosses()
		if "boss" in q and not bosses.is_empty():
			play.look(bosses[0].p)
		elif "train" in q and not marks.is_empty():
			play.look(marks[0].p)
		elif "army" in q and not play.select.ids.is_empty():
			play.look(play.select.middle(play.select.ids))
		elif not play.select.halls().is_empty():
			play.look(play.select.halls()[0].pos + Vector2(6, 3))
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
