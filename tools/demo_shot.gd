extends SceneTree
## Pictures of the demo: godot --path . --resolution 1600x900 -s tools/demo_shot.gd -- pack=0 map=foundry one=humans two=beasts <scene>,<style>,<seconds>[,near|bare|units|eye][,one=plants][,many=200][,place=The temple]:<out.png> ...
## Without a graphics card always pack=0. Under xvfb-run, with a screen as big as the resolution.

func _init() -> void:
	RenderingServer.render_loop_enabled = false # software drawing is slow: only what is saved is drawn
	var board: Node = load("res://scenes/demo.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.panel.mouse = Vector2(-9, -9)
	board.play.orders.mouse = Vector2(-50, -50)
	for a in OS.get_cmdline_user_args():
		if not a.ends_with(".png"):
			continue
		var q := a.get_slice(":", 0).split(",")
		board.set_process(false)
		if board.style != q[1]:
			board.show_style(q[1])
		for o in q:
			if "=" in o: # one=plants, two=blight, many=200, place=The temple
				board.stage.set(o.get_slice("=", 0), int(o.get_slice("=", 1)) if o.begins_with("many") else o.get_slice("=", 1))
		if board.stage.scene != q[0]:
			board.set_scene(q[0])
		else:
			board.restart()
			board.show_scene()
		for i in int(float(q[2]) * 20.0):
			board.stage.step({})
			board.world.step()
			board._heard()
			if i % 2 == 0 or i > float(q[2]) * 20.0 - 8:
				board.now().show_all(board.world, 1.0, false, 0.05 if i > float(q[2]) * 20.0 - 8 else 0.1)
				for o: Dictionary in board.units.by_id.values():
					if o.get("play") != null:
						o.play.advance(0.05)
		if q[0] == "march":
			board.show_scene()
		if "near" in q:
			board.view_at(board.stage.mid, 9.0)
		board.panel.units_open = "units" in q
		if "eye" in q:
			board.free_eye(true)
			board.eye.yaw = -25.0
			board.eye.pitch = 30.0
			board.eye.span = 7.0
			board.eye.target = board.stage.mid
			board.eye.height = 1.0
			board.now().eye(board.eye)
		board.set_bare("bare" in q)
		if "bare" in q:
			board.panel._said_t = 0.0
		board.look_now()
		board.look_now()
		board.now().show_all(board.world, 1.0, false, 0.01)
		board.play.hud.update(0.0)
		board.play.marks.draw(0.0)
		board.panel.note(0.01)
		await process_frame
		RenderingServer.render_loop_enabled = true
		await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png(a.get_slice(":", 1))
		print(a, "  ", board.now().missing)
		if "eye" in q:
			board.free_eye(false)
	quit()
