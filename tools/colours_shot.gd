extends SceneTree
## The three factions in each colour a player can choose: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720 -s tools/colours_shot.gd -- pack=0 map=moor out=/tmp/colours.png
## One row a faction, one column a colour, in the order of Dyes.CHOICE.

const Settings := preload("res://view/settings.gd")
const WHO := {"humans": ["archer", "howitzer", "sapper", "raider", "archer_range"], "beasts": ["wolf", "gazer", "quillback", "rhino", "bone_altar"], "plants": ["thornblade", "bramble", "bulb", "ironbark", "bower"]}
const SPOTS := [Vector2(-3.0, 1.6), Vector2(0.0, 1.9), Vector2(-2.0, 3.4), Vector2(2.6, 3.2), Vector2(0.2, -1.6)]


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var out := "colours.png"
	var map := "moor"
	var at := Vector2(96, 36)
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out = a.substr(4)
		elif a.begins_with("map="):
			map = a.substr(4)
		elif a.begins_with("at="):
			at = Vector2(float(a.substr(3).get_slice(",", 0)), float(a.get_slice(",", 1)))
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.open(map)
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	board.play.show_all(false)
	board.reveal = true
	var w: RefCounted = board.world
	for u: RefCounted in w.units:
		if not u.d.has("resource") and u.pos.distance_to(at) < 14.0:
			u.pos = Vector2(4, 4)
	var names: Array = Settings.CHOICES.colour
	var size := Vector2i(root.size.y * 9 / 20, root.size.y * 9 / 20)
	var sheet := Image.create_empty(names.size() * 260, WHO.size() * 260, false, Image.FORMAT_RGB8)
	var row := 0
	for race: String in WHO:
		var here: Array = []
		for i in WHO[race].size():
			var u: RefCounted = w.spawn(WHO[race][i], 0, at + SPOTS[i])
			u.pos = at + SPOTS[i]
			u.was = u.pos
			here.append(u)
		board.play.look(at + Vector2(0, 1.0))
		for i in names.size():
			Settings._take("colour", names[i])
			board.units.dye_anew()
			for n in 3:
				board.look_now()
				board.units.show_all(w, 1.0, true, 0.05)
				await process_frame
			RenderingServer.render_loop_enabled = true
			for n in 3:
				await process_frame
			await RenderingServer.frame_post_draw
			RenderingServer.render_loop_enabled = false
			var img := root.get_texture().get_image()
			img.convert(Image.FORMAT_RGB8)
			img = img.get_region(Rect2i((root.size - size) / 2, size))
			img.resize(260, 260, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(img, Rect2i(0, 0, 260, 260), Vector2i(i * 260, row * 260))
		for u: RefCounted in here:
			u.pos = Vector2(4, 4)
			u.was = u.pos
		row += 1
	sheet.save_png(out)
	quit()
