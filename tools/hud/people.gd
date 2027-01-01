extends SceneTree
## The commanders' pictures, from their models in art3d/people/ (tools/models_painted/people_kit.py):
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/hud/people.gd -- marshal shepherd gardener
## Writes art/hud/people/<name>.webp (1100 x 1400), <name>_round.webp (256) and <name>_small.webp (128), without the
## owner's cloth, and that cloth in white under the same name in art/hud/people/dye/: Brush.picture lays it over in the player's colour. gold=1: in one piece.
## look=<out.png>: only a picture to judge, with at=<clip>:<moment>,... from=<folder> dye=<colour> near=1 (the head) high=<pixels> yaw=<degrees>

const Hd := preload("res://view/hd.gd")
const Dyes := preload("res://view/dyes.gd")
const GREY := 0.62
const LOUDER := 1.18 # the shader lifts a strong colour, laying it over does not
const TONE := 0.80 # units are painted a step louder than the land; a page has none
const CUTS := {"": [1.12, 2.36, Vector2i(1100, 1400)], "_round": [1.72, 1.20, Vector2i(256, 256)], "_small": [1.72, 1.20, Vector2i(128, 128)]}
const WIDE := {"gardener": [1.72, 1.42]} # whose hat would be cut off in the round ones
const SUN := Vector3(-0.60, 0.46, 0.66) # seen from the camera: from the viewer's upper left

var vp: SubViewport
var eye: Camera3D
var yaw := 20.0


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var said := {"from": "res://art3d/people", "out": "res://art/hud/people", "look": "", "at": "idle:0", "dye": Dyes.owner(0).to_html(false), "near": "0", "high": "900", "yaw": "20", "gold": "0"}
	var names: PackedStringArray = []
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
		else:
			names.append(a)
	Hd.PAINTED_DIR = said.from.trim_suffix("/") + "/"
	Hd.DIR = Hd.PAINTED_DIR
	yaw = float(said.yaw)
	_stage()
	var looks: Array[Image] = []
	for name in names:
		var m := Hd.make(name, Color(said.dye), TONE)
		if m == null:
			printerr("FAIL no model of ", name)
			quit(1)
			return
		_rim(m)
		vp.add_child(m)
		if said.look != "":
			for at: String in said.at.split(","):
				_pose(m, at.get_slice(":", 0), float(at.get_slice(":", 1)))
				var cut: Array = CUTS["_round" if said.near == "1" else ""]
				var high := int(said.high)
				looks.append(await _shot(cut[0], cut[1], Vector2i(high if said.near == "1" else high * 11 / 14, high)))
			vp.remove_child(m)
			continue
		_pose(m, "idle", 0.0)
		DirAccess.make_dir_recursive_absolute(said.out + ("/dye" if said.gold != "1" else ""))
		for c: String in CUTS:
			var size: Vector2i = CUTS[c][2]
			var see: Array = WIDE.get(name, CUTS[c]) if c != "" else CUTS[c]
			if said.gold == "1":
				(await _shot(see[0], see[1], size)).save_webp("%s/%s%s.webp" % [said.out, name, c], true, 0.90)
				continue
			var two: Array[Image] = []
			for dye: Color in [Color.BLACK, Color(GREY, GREY, GREY)]:
				_dye(m, dye)
				two.append(await _shot(see[0], see[1], size))
			var parts := apart(two[0], two[1])
			parts[0].save_webp("%s/%s%s.webp" % [said.out, name, c], true, 0.88)
			parts[1].save_webp("%s/dye/%s%s.webp" % [said.out, name, c], true, 0.86)
		vp.remove_child(m)
		print("  ", name)
	if said.look != "":
		var out := Image.create_empty(looks[0].get_width() * looks.size(), looks[0].get_height(), false, Image.FORMAT_RGB8)
		out.fill(Color("4a4440"))
		for i in looks.size():
			var back := Image.create_empty(looks[i].get_width(), looks[i].get_height(), false, Image.FORMAT_RGBA8)
			back.fill(Color("4a4440"))
			back.blend_rect(looks[i], Rect2i(Vector2i.ZERO, looks[i].get_size()), Vector2i.ZERO)
			back.convert(Image.FORMAT_RGB8)
			out.blit_rect(back, Rect2i(Vector2i.ZERO, back.get_size()), Vector2i(i * back.get_width(), 0))
		out.save_png(said.look)
	quit()


func _stage() -> void:
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	eye = Camera3D.new()
	eye.fov = 18.0
	vp.add_child(eye)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	eye.environment = env
	_aim(1.12, 2.36)
	var way := (eye.global_basis * SUN).normalized()
	var sun := DirectionalLight3D.new() # throws no shadow: a mane or a brim would lay a hard one across the face
	vp.add_child(sun)
	sun.look_at_from_position(way, Vector3.ZERO)
	RenderingServer.global_shader_parameter_set("paint_sun", way)
	RenderingServer.global_shader_parameter_set("paint_lit", Vector3(1.20, 1.08, 0.90))
	RenderingServer.global_shader_parameter_set("paint_shade", Vector3(0.335, 0.300, 0.345))
	RenderingServer.global_shader_parameter_set("paint_how", Vector4(0.07, 0.02, 0.60, 0))


func _aim(mid: float, tall: float) -> void:
	var far := tall / 2.0 / tan(deg_to_rad(eye.fov / 2.0))
	var at := Vector3(0, mid, 0)
	# a unit looks along +x
	var way := Vector3(1, 0, 0).rotated(Vector3.UP, deg_to_rad(-yaw)).rotated(Vector3(0, 0, 1).rotated(Vector3.UP, deg_to_rad(-yaw)), deg_to_rad(4))
	eye.look_at_from_position(at + way * far, at)


func _shot(mid: float, tall: float, size: Vector2i) -> Image:
	vp.size = size * 2
	_aim(mid, tall)
	RenderingServer.render_loop_enabled = true
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var img := vp.get_texture().get_image()
	img.resize(size.x, size.y, Image.INTERPOLATE_LANCZOS)
	img.convert(Image.FORMAT_RGBA8)
	return img


func _pose(m: Node3D, clip: String, t: float) -> void:
	var p: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
	p.play(clip)
	p.seek(minf(t, 0.999) * p.get_animation(clip).length, true)
	p.pause()


func _dye(m: Node3D, c: Color) -> void:
	for i: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		var mat: ShaderMaterial = i.get_surface_override_material(0)
		mat.set_shader_parameter("owner", c)
		mat.next_pass.set_shader_parameter("owner", c)


## Hd keeps one paint for all of a name, so the edge stays on it.
static func _rim(m: Node3D) -> void:
	for i: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		var ink: Material = i.get_surface_override_material(0).next_pass
		ink.next_pass = ShaderMaterial.new()
		ink.next_pass.shader = load("res://view/shaders3d/people_rim.gdshader")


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
			cloth.set_pixel(x, y, Color(maxf(0.0, p.x) / a, maxf(0.0, p.y) / a, maxf(0.0, p.z) / a, a * b.a))
	return [base, cloth]
