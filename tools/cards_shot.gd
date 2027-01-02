extends SceneTree
## The cards of a faction's hall and research building: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720 -s tools/cards_shot.gd -- pack=0 me=marshal out=/tmp/cards
## Writes <out>_hall.png, _worker.png, _build.png, _advanced.png, _larvae.png (beasts), _school.png (nothing learned), _busy.png (three at once, one waits) and _late.png (some known, pointer on a dim one).

func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var out := ""
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out = a.substr(4)
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.open("moor")
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	var play: Node = board.play
	var w: RefCounted = board.world
	var p: RefCounted = w.players[0]
	p.ore = 900.0
	p.gas = 700.0
	var hall: RefCounted = play.select.halls()[0]
	var school: RefCounted = null
	for k: String in w.Defs.UNITS:
		var d: Dictionary = w.Defs.UNITS[k]
		if d.race == p.c.race and d.has("structure") and d.ups.size() > 5:
			school = w.spawn(k, 0, hall.pos + Vector2(9, 3))
	for scene: String in ["hall", "larvae", "worker", "build", "advanced", "school", "busy", "late"]:
		if scene == "larvae" and not hall.d.has("troops"):
			continue
		play.orders.mouse = Vector2(root.size) * Vector2(0.55, 0.3)
		play.select.put([hall.id if scene in ["hall", "larvae"] else school.id])
		if scene in ["worker", "build", "advanced"]:
			play.select.put([w.units.filter(func(u: RefCounted) -> bool: return u.worker and u.owner == 0)[0].id])
		play.card.page = {"larvae": "larvae", "build": "build", "advanced": "late"}.get(scene, "")
		if scene == "busy":
			for k: String in school.d.ups.filter(func(x: String) -> bool: return w.research_error(0, x) == "").slice(0, 4):
				w.command(0, {"c": "research", "b": school.id, "k": k})
			for i in school.queue.size():
				school.queue[i].t = school.queue[i].total * (0.7 - 0.2 * i) if i < 3 else 0.0
		if scene == "late":
			while not school.queue.is_empty():
				w.command(0, {"c": "cancel", "b": school.id, "i": -1})
			for k: String in school.d.ups.slice(0, 2) + school.d.ups.slice(4, 6):
				p.ups[k] = 1
		play.look(hall.pos + Vector2(4, 3))
		for i in 4:
			board.look_now()
			board.units.show_all(w, 1.0, true, 0.05)
			board.fx.show_all(w, 1.0, true, 0.05)
			play.hud.stale()
			play._process(0.05)
			await process_frame
			if scene == "late" and i == 1:
				for part: Control in play.hud._parts:
					for s: Dictionary in part.spots:
						if s.id == school.d.ups[-1]:
							play.orders.mouse = s.r.get_center()
		RenderingServer.render_loop_enabled = true
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png("%s_%s.png" % [out, scene])
	quit()
