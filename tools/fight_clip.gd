extends SceneTree
## Films a battle of the demo as numbered pictures, at the game's camera: godot --path . --resolution 960x540 --fixed-fps 60
## -s tools/fight_clip.gd -- pack=0 map=foundry one=humans two=blight out=<folder> place=<name of a sight> from=3 frames=40 step=0.1 span=17
## In software a picture takes a second; `part=1/4` draws every fourth, so that four can work side by side.

func _init() -> void:
	RenderingServer.render_loop_enabled = false # only what is saved is drawn; needs --fixed-fps
	var opt := {"out": ".", "place": "", "from": "3", "frames": "40", "step": "0.1", "span": "17", "part": "0/1", "dx": "0", "dy": "0"}
	for a in OS.get_cmdline_user_args():
		if opt.has(a.get_slice("=", 0)):
			opt[a.get_slice("=", 0)] = a.get_slice("=", 1).replace("_", " ") if a.begins_with("place") else a.get_slice("=", 1)
	var board: Node = load("res://scenes/demo.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.panel.mouse = Vector2(-9, -9)
	board.set_process(false)
	if opt.place != "":
		board.stage.place = opt.place
	if board.style != "hd":
		board.show_style("hd")
	board.set_scene("battle")
	board.set_bare(true)
	board.panel._said_t = 0.0
	var at: Vector2 = board.stage.mid + Vector2(float(opt.dx), float(opt.dy))
	print("battle at ", at, " with ", board.stage.many)
	var sub := maxi(1, roundi(float(opt.step) / 0.025)) # frames of 1/40 s, two a tick
	var mine := int(opt.part.get_slice("/", 0))
	var of := int(opt.part.get_slice("/", 1))
	var before := int(float(opt.from) * 40.0)
	for i in before + int(opt.frames) * sub:
		if i % 2 == 0:
			board.stage.step({})
			board.world.step()
			board._heard()
		board.now().show_all(board.world, 0.5 if i % 2 == 0 else 1.0, false, 0.025)
		for o: Dictionary in board.units.by_id.values():
			if o.get("play") != null and o.play.active:
				o.play.advance(0.025)
		if i % 40 == 0:
			await process_frame
		var n := (i - before) / sub
		if i < before or (i - before) % sub != 0 or n % of != mine:
			continue
		board.view_at(at, float(opt.span))
		board.look_now()
		board.look_now() # it fades from the one before, which may be as old as the map
		board.panel.note(0.01)
		RenderingServer.render_loop_enabled = true
		await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png("%s/%03d.png" % [opt.out, n])
	quit()
