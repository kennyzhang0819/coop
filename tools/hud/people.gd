extends SceneTree
## The commanders' pictures, from their models in art3d/people/ (view/people3d.gd, tools/models_painted/people_kit.py):
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/hud/people.gd -- marshal shepherd gardener
## Writes art/hud/people/<name>.webp (1100 x 1400), <name>_round.webp (256) and <name>_small.webp (128), without the owner's cloth, and that
## cloth in white under the same name in art/hud/people/dye/: Brush.picture lays it over in the player's colour. gold=1: in one piece.
## look=<out.png>: only a picture to judge, with at=<clip>:<moment>,... from=<folder> dye=<colour> near=1 (the head) high=<pixels> yaw=<degrees> ground=<colour>

const People := preload("res://view/people3d.gd")
const Dyes := preload("res://view/dyes.gd")
const GREY := 0.62
const LOUDER := 1.18 # the shader lifts a strong colour, laying it over does not
const CUTS := {"": [People.WHOLE, Vector2i(1100, 1400)], "_round": [People.HEAD, Vector2i(256, 256)], "_small": [People.HEAD, Vector2i(128, 128)]}
const WIDE := {"gardener": [1.72, 1.42]} # whose hat would be cut off in the round ones

var who := People.new()


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var said := {"from": "res://art3d/people", "out": "res://art/hud/people", "look": "", "at": "idle:0", "dye": Dyes.CHOICE.gold.to_html(false), "near": "0", "high": "900", "yaw": "20", "gold": "0", "ground": "4a4440"}
	var names: PackedStringArray = []
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
		else:
			names.append(a)
	who.folder = said.from.trim_suffix("/") + "/"
	who.yaw = float(said.yaw)
	who.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(who)
	var looks: Array[Image] = []
	for name in names:
		if not who.show_one(name, Color(said.dye)):
			printerr("FAIL no model of ", name)
			quit(1)
			return
		await process_frame # before it he takes no pose
		if said.look != "":
			for at: String in said.at.split(","):
				_pose(at.get_slice(":", 0), float(at.get_slice(":", 1)))
				var high := int(said.high)
				looks.append(await _shot(who.seen.get("head", People.HEAD) if said.near == "1" else who.seen.get("whole", People.WHOLE), Vector2i(high if said.near == "1" else high * 11 / 14, high)))
			continue
		_pose("idle", 0.0)
		DirAccess.make_dir_recursive_absolute(said.out + ("/dye" if said.gold != "1" else ""))
		for c: String in CUTS:
			var see: Array = who.seen.get("head", WIDE.get(name, CUTS[c][0])) if c != "" else who.seen.get("whole", CUTS[c][0])
			if said.gold == "1":
				(await _shot(see, CUTS[c][1])).save_webp("%s/%s%s.webp" % [said.out, name, c], true, 0.90)
				continue
			var two: Array[Image] = []
			for dye: Color in [Color.BLACK, Color(GREY, GREY, GREY)]:
				who.dye(dye)
				two.append(await _shot(see, CUTS[c][1]))
			var parts := apart(two[0], two[1])
			parts[0].save_webp("%s/%s%s.webp" % [said.out, name, c], true, 0.88)
			parts[1].save_webp("%s/dye/%s%s.webp" % [said.out, name, c], true, 0.86)
		print("  ", name)
	if said.look != "":
		var out := Image.create_empty(looks[0].get_width() * looks.size(), looks[0].get_height(), false, Image.FORMAT_RGBA8)
		out.fill(Color(said.ground))
		for i in looks.size():
			out.blend_rect(looks[i], Rect2i(Vector2i.ZERO, looks[i].get_size()), Vector2i(i * looks[i].get_width(), 0))
		out.convert(Image.FORMAT_RGB8)
		out.save_png(said.look)
	quit()


func _shot(cut: Array, size: Vector2i) -> Image:
	who.size = size * 2
	who.look(cut)
	RenderingServer.render_loop_enabled = true
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var img := who.get_texture().get_image()
	img.resize(size.x, size.y, Image.INTERPOLATE_LANCZOS)
	img.convert(Image.FORMAT_RGBA8)
	return img


func _pose(clip: String, t: float) -> void:
	who.play.play(clip)
	who.play.seek(clampf(t, 0.0005, 0.999) * who.play.get_animation(clip).length, true)
	who.play.pause()


## As in faces.gd, for any size: the picture without the cloth, and the cloth in white.
static func apart(black: Image, grey: Image) -> Array[Image]:
	var base := black.duplicate() as Image
	var cloth := Image.create_empty(black.get_width(), black.get_height(), false, Image.FORMAT_RGBA8)
	for y in black.get_height():
		for x in black.get_width():
			var b := black.get_pixel(x, y)
			if b.a < 0.02:
				continue
			var g := grey.get_pixel(x, y)
			var p := Vector3(g.r - b.r, g.g - b.g, g.b - b.b) / GREY * LOUDER
			var a := clampf(maxf(p.x, maxf(p.y, p.z)), 0.0, 1.0)
			if a < 0.03:
				continue
			var k := 1.0 / maxf(0.02, 1.0 - a)
			base.set_pixel(x, y, Color(minf(1.0, b.r * k), minf(1.0, b.g * k), minf(1.0, b.b * k), b.a))
			cloth.set_pixel(x, y, Color(clampf(p.x, 0.0, 1.0) / a, clampf(p.y, 0.0, 1.0) / a, clampf(p.z, 0.0, 1.0) / a, a * b.a))
	return [base, cloth]
