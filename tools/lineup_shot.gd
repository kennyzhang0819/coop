extends SceneTree
## Units side by side on a real map at the game's camera, no game running: one start, many pictures.
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 -s tools/lineup_shot.gd -- map=moor pack=0 <out.png>:<x>,<y>[,<distance>] <unit>[@<clip>,<t>] ...
## from=<folder> takes baked ones from there first. grey=1 adds the same in grey below. turned=1 adds a second row, turned by 180 degrees.
## team=<hex>: another owner's colour for the badges. one=<yaw>: nobody but these, all at that yaw. gap=<cells>

const Hd := preload("res://view/hd.gd")
const Units := preload("res://view/units3d.gd")


func _init() -> void:
	var from := ""
	var grey := false
	var rows := 1
	var gap := 2.9
	var yaw := 1000.0
	var team: Color = Units.Dyes.owner(0)
	var who: Array[String] = []
	var shots: Array[String] = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("from="):
			from = a.substr(5).trim_suffix("/") + "/"
		elif a.begins_with("team="):
			team = Color(a.substr(5))
		elif a == "grey=1":
			grey = true
		elif a == "turned=1":
			rows = 2
		elif a.begins_with("gap="):
			gap = float(a.substr(4))
		elif a.begins_with("one="):
			yaw = float(a.substr(4))
		elif ".png:" in a:
			shots.append(a)
		elif not "=" in a:
			who.append(a)
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	RenderingServer.render_loop_enabled = false
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.look_now()
	for u: int in board.units.by_id.keys():
		board.units.by_id[u].n.visible = false
	board.set_process(false)
	board.cam.set_process(false)
	var kept: String = Hd.PAINTED_DIR
	var made: Array[Node3D] = []
	for s in shots:
		var cut := s.find(".png:") + 4
		var q := s.substr(cut + 1).split(",")
		var mid := Vector2(float(q[0]), float(q[1]))
		for m in made:
			m.free()
		made.clear()
		for r in rows:
			for i in who.size():
				var name := who[i].get_slice("@", 0)
				if from != "" and FileAccess.file_exists(from + name + ".json"):
					Hd.PAINTED_DIR = from
				Hd.facts.erase(name)
				var c: Color = Units.Dyes.of(name, team)
				var m: Node3D = Hd.make(name, c) if Hd.has(name) else Units.body(name)
				Hd.PAINTED_DIR = kept
				var p := mid + Vector2((i - (who.size() - 1) / 2.0) * gap, (r - (rows - 1) / 2.0) * 3.4)
				board.add_child(m)
				m.position = Vector3(p.x, board.ground.height_at(p), p.y)
				m.rotation.y = deg_to_rad(yaw if yaw < 999.0 else [-60.0, -20.0, 215.0, -110.0, 30.0][i % 5] + r * 180.0)
				made.append(m)
				var pose := who[i].get_slice("@", 1).split(",") if "@" in who[i] else PackedStringArray(["idle", "0.2"])
				var player: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
				if player.has_animation(pose[0]):
					player.deterministic = true
					player.play(pose[0])
					player.seek(float(pose[1]) * player.get_animation(pose[0]).length, true)
					player.pause()
		board.cam.loose = false
		board.cam.dist = float(q[2]) if q.size() > 2 else board.cam.DIST
		board.cam.look_at_place(mid)
		RenderingServer.render_loop_enabled = true
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		if grey:
			var g: Image = im.duplicate()
			g.convert(Image.FORMAT_L8)
			g.convert(Image.FORMAT_RGB8)
			var both := Image.create(im.get_width(), im.get_height() * 2, false, Image.FORMAT_RGB8)
			both.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i.ZERO)
			both.blit_rect(g, Rect2i(Vector2i.ZERO, g.get_size()), Vector2i(0, im.get_height()))
			im = both
		im.save_png(s.substr(0, cut))
	quit()
