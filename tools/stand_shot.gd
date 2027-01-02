extends SceneTree
## Last Stand's screen, as tools/hero_bot.gd plays it: taskset -c 0 xvfb-run -a -s "-screen 0 1280x720x24" godot
## --fixed-fps 20 --resolution 1280x720 --path . -s tools/stand_shot.gd -- pack=0 mode=stand me=hunger out=<dir> at=20,30:q,40:low,45:tip,50:arrow

## film=30-42: instead, ten pictures a second of those seconds, with a pointer that goes to the tree and buys what is lit.

class Bot extends "res://tools/hero_bot.gd":
	var hands_off := false

	func _buy() -> void:
		if not hands_off:
			super()


var said := {"out": "/tmp/stand", "at": "20"}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		said[a.get_slice("=", 0)] = a.trim_prefix(a.get_slice("=", 0) + "=")
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	DirAccess.make_dir_recursive_absolute(said.out)
	var w: RefCounted = board.world
	var play: Node = board.play
	var bot := Bot.new()
	if said.has("film"):
		await _film(board, bot)
		quit()
		return
	for q: String in said.at.split(","):
		var till := int(float(q.get_slice(":", 0)) * 20.0)
		while w.tick < till and w.state == "playing":
			if w.tick % 10 == 0:
				bot.think(w)
			w.step()
			if till - w.tick < 100: # the rest is quicker without anything to see
				board.fx.take(w)
			play.heard()
			if w.tick % 40 == 0:
				board.units.show_all(w, 1.0, true, 2.0)
			if till - w.tick < 24:
				board.look_now()
				board.show_all(1.0, 0.05)
				play.hunt._process(0.05)
				play._process(0.05)
				await process_frame
		var what := q.get_slice(":", 1) if ":" in q else ""
		var h: RefCounted = play.hunt.m.it(w)
		play.orders.mouse = Vector2(-9, -9)
		play.hunt.arm = {}
		if what in ["q", "w", "e", "r"] and h != null:
			play.hunt.arm = {"skill": what}
			play.orders.mouse = board.cam.unproject_position(Vector3(h.pos.x + 5.0, board.cam.height, h.pos.y - 2.0))
		elif what == "low" and h != null:
			h.hp = h.hp_max * 0.16
		elif what == "tip":
			var s: Array = play.hunt.tree.spots.filter(func(o: Dictionary) -> bool: return o.id.begins_with("node_"))
			play.orders.mouse = s[mini(6, s.size() - 1)].r.get_center()
		elif what == "arrow":
			play.hunt.top.struck(1, false, Vector2(w.size) * Vector2(0.1, 0.9))
			print("arrow ", play.words.on_screen(Vector2(w.size) * Vector2(0.1, 0.9)), play.words.edge(play.words.toward(Vector2(w.size) * Vector2(0.1, 0.9)), 40.0))
		elif what in ["won", "lost"]:
			w.mission.finish(w, what)
			play.heard()
		play.marks.draw(0.05)
		play.hud.stale()
		for i in 3:
			play.hunt._process(0.0)
			play.hud.update(0.05)
			await process_frame
			RenderingServer.force_draw()
		root.get_texture().get_image().save_png("%s/%s.png" % [said.out, q.replace(":", "_")])
		print(q, " ", w.state)
	RenderingServer.render_loop_enabled = true
	quit()


func _film(board: Node, bot: Bot) -> void:
	var w: RefCounted = board.world
	var play: Node = board.play
	var from := int(float(said.film.get_slice("-", 0)) * 20.0)
	var to := int(float(said.film.get_slice("-", 1)) * 20.0)
	var mouse := Vector2(root.size) * 0.5
	var rest := 0
	while w.tick < to and w.state == "playing":
		bot.hands_off = w.tick > from - 400
		if w.tick % 10 == 0:
			bot.think(w)
		w.step()
		play.heard()
		if w.tick < from - 60:
			if w.tick % 40 == 0:
				board.units.show_all(w, 1.0, true, 2.0)
			continue
		board.fx.take(w)
		board.look_now()
		board.show_all(1.0, 0.05)
		play._process(0.05)
		if w.tick < from or w.tick % 2 == 1:
			continue
		var lit: Array = play.hunt.tree.spots.filter(func(o: Dictionary) -> bool: return o.id.begins_with("node_") and w.mission.tree(w).any(func(n: Dictionary) -> bool: return "node_" + n.id == o.id and n.state == "can"))
		rest -= 1
		var goal: Vector2 = lit[0].r.get_center() if not lit.is_empty() and rest < 0 else Vector2(root.size) * Vector2(0.55, 0.4)
		mouse = mouse.lerp(goal, 0.45)
		play.orders.mouse = mouse
		if not lit.is_empty() and rest < 0 and mouse.distance_to(goal) < 5.0:
			lit[0].act.call()
			rest = 12
		play.marks.draw(0.05)
		play.hud.stale()
		play.hunt._process(0.1)
		play.hud.update(0.1)
		await process_frame
		RenderingServer.force_draw()
		var i := root.get_texture().get_image()
		i.save_jpg("%s/f_%04d.jpg" % [said.out, w.tick - from], 0.9)
		print("f ", w.tick - from, " ", int(mouse.x), " ", int(mouse.y))
