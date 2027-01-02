extends SceneTree
## The screen before a game: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720 -s tools/prepare_shot.gd -- pack=0 map=moor marshal,freight:a.png shepherd,bell,power_p_wolves:b.png marshal,freight,+game,game_freight:c.png
## Who, which mission, and what is pointed at or, with a + before it, clicked.

func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	var play: Node = board.play
	var menu: Control = play.hud.menu
	board.look_now()
	board.units.show_all(board.world, 1.0, board.reveal, 0.05)
	menu.leave()
	if "some=1" in OS.get_cmdline_user_args(): # a tree that stands in for the real one
		var some: RefCounted = load("res://tools/hud/some_tree.gd").new("marshal")
		menu.start.tree = load("res://view/hud/tree.gd").new(menu.start, some.nodes, some)
	for a: String in OS.get_cmdline_user_args():
		if not a.ends_with(".png"):
			continue
		play.orders.mouse = Vector2(-9, -9)
		var q := a.get_slice(":", 0).split(",")
		menu.Settings.start = {"game": q[1] if q[1] != "sandbox" else "", "me": q[0], "level": "normal", "land": "moor"}
		menu.start.open = ""
		if menu.start.tree != null:
			menu.start.tree.open(false)
		menu.start.pinned = ""
		await _frames(play, 4)
		for id: String in q.slice(2):
			var s: Array = menu.spots.filter(func(o: Dictionary) -> bool: return o.id == id.trim_prefix("+"))
			if s.is_empty():
				print("no ", id)
				continue
			if id.begins_with("+"):
				s[0].act.call()
			else:
				play.orders.mouse = s[0].r.get_center()
			await _frames(play, 2)
		RenderingServer.render_loop_enabled = true
		if FileAccess.file_exists("res://art3d/people/%s.glb" % q[0]): # until he stands there alive
			await create_timer(1.5).timeout
		await _frames(play, 14)
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png(a.get_slice(":", 1))
	quit()


func _frames(play: Node, n: int) -> void:
	for i in n:
		play._process(0.05)
		await process_frame
