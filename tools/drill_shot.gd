extends SceneTree
## The start of a game with the build menu open and a drill in hand: xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 -s tools/drill_shot.gd -- pack=0 map=moor me=marshal out=/tmp/drills
## Writes <out>_start.png, <out>_hand.png (dragged over the two free patches), <out>_wait.png (they wait for ore), <out>_all.png (all stand).

func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var out := "/tmp/drills"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out = a.trim_prefix("out=")
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.play.hud.menu.open(false)
	var play: Node = board.play
	var w: RefCounted = board.world
	var hall: RefCounted = w._houses[0]
	var free: Array = w._ore_near(hall.pos).filter(func(t: RefCounted) -> bool: return t.tag == "")
	for scene: String in ["start", "hand", "wait", "all"]:
		if scene == "hand":
			play.orders.build_page()
			play.orders.take_aim({"t": "build", "k": w.players[0].c.drill})
			play.orders._lay(free[0].pos, free[1].pos)
		if scene == "wait":
			play.orders._laid(free[1].pos)
		if scene == "all":
			w.players[0].ore = 900.0
			for v: RefCounted in w._nodes:
				if v.d.resource == "gas" and v.pos.distance_to(hall.pos) < w.MINES:
					w.command(0, {"c": "build", "k": w.players[0].c.gas, "p": v.pos})
		for i in 20 * (30 if scene == "all" else 1):
			w.step()
		play.select.put([hall.id]) if scene in ["start", "all"] else null
		play.look(hall.pos + Vector2(-2, 1))
		var p: Vector2 = free[1].pos
		play.orders.mouse = board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))
		for i in 5:
			RenderingServer.render_loop_enabled = i > 1
			board.look_now()
			board.units.show_all(w, 1.0, true, 0.05)
			board.fx.show_all(w, 1.0, true, 0.05)
			play.hud.stale()
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s_%s.png" % [out, scene])
		RenderingServer.render_loop_enabled = false
	quit()
