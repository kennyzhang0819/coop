extends SceneTree
## Pictures of a mission: xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 -s tools/fight_shot.gd --
## pack=0 mission=freight seed=1 [see=1: no fog] [army=x,y: two dozen Humans stand there] <second>:<train | x,y>:<out.png> ...
## The player does nothing else; `train` looks at the first train that rolls. Frames are only drawn for the pictures.

func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var b: Node = load("res://scenes/main3d.tscn").instantiate()
	b.setup.ready = "1" # houses and a squad from the start
	root.add_child(b)
	await process_frame
	var p: Node = b.play
	var w: RefCounted = b.world
	b.set_process(false)
	b.cam.set_process(false)
	b.cam.usual()
	p.orders.mouse = Vector2(root.size) * Vector2(0.62, 0.3)
	for a in OS.get_cmdline_user_args():
		if a == "see=1":
			b.reveal = true
		if a.begins_with("army="):
			var at := Vector2(float(a.substr(5).get_slice(",", 0)), float(a.get_slice(",", 1)))
			for i in 24:
				w.spawn(["archer", "archer", "sapper", "howitzer", "ambulance", "thunderer"][i % 6], 0, w.near_free(at + Vector2(i % 6, i / 6) * 1.3))
	for a in OS.get_cmdline_user_args():
		if not a.ends_with(".png"):
			continue
		var q := a.split(":")
		while w.tick < int(float(q[0]) * 20) and w.state == "playing":
			w.step()
			p.heard()
			if w.tick > float(q[0]) * 20 - 40:
				b.units.show_all(w, 1.0, b.reveal, 0.05)
				b.fx.show_all(w, 1.0, b.reveal, 0.05)
		var to := Vector2.ZERO
		if q[1] == "train":
			to = w.unit(w.mission.rolling[0].id).pos + Vector2(5, 0) if not w.mission.rolling.is_empty() else Vector2(90, 78)
		else:
			to = Vector2(float(q[1].get_slice(",", 0)), float(q[1].get_slice(",", 1)))
		p.look(to)
		for i in 3:
			b.look_now()
			b.units.show_all(w, 1.0, b.reveal, 0.05)
			b.fx.show_all(w, 1.0, b.reveal, 0.05)
			p._process(0.05)
			await process_frame
		RenderingServer.render_loop_enabled = true
		for i in 4:
			await process_frame
		root.get_texture().get_image().save_png(q[2])
		RenderingServer.render_loop_enabled = false
	quit()
