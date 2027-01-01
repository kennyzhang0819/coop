extends SceneTree
## Pictures of one unit: xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/unit_shot.gd -- <out.png> <art> <what> ...
## what: close (four sides, big), both (blue and red, from before and behind), turn=<yaw>,<pitch>[,<clip>,<t>[,<zoom>]] one big picture, strip=<clip>[,<from>,<to>[,<count>[,<yaw>[,<cells>]]]],
## game (real size at the game's camera, and three times as big), maps=1 (the three pictures of a baked one). size=<pixels> of one picture.
## from=<folder> takes a baked one from elsewhere, paint=1 says that it is painted. Several whats stand below each other.

const Hd := preload("res://view/hd.gd")
const Units := preload("res://view/units3d.gd")
const RED := Color("d8343a")
const BLUE := Color("2f7ff0")
var stage: SubViewport
var camera: Camera3D
var S := 600

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var name := args[1]
	for a in args:
		if a.begins_with("from="):
			Hd.DIR = a.substr(5).trim_suffix("/") + "/"
			Hd.PAINTED_DIR = Hd.DIR if "paint=1" in args else ""
	if Units.facts_of(name).is_empty():
		printerr("FAIL no unit ", name)
		quit(1)
		return
	_stage()
	await _picture(Vector2i(64, 64))
	var rows: Array[Image] = []
	for a in args.slice(2):
		var v := a.get_slice("=", 1).split(",")
		match a.get_slice("=", 0):
			"size": S = int(v[0])
			"close": rows.append(await _close(name))
			"both": rows.append(await _both(name))
			"turn": rows.append(await _turn(name, v))
			"strip": rows.append(await _strip(name, v))
			"game": rows.append(await _game(name))
			"maps": rows.append(_maps(name))
	var wide := 0
	var tall := 0
	for r in rows:
		wide = maxi(wide, r.get_width())
		tall += r.get_height()
	var out := Image.create(wide, tall, false, Image.FORMAT_RGB8)
	tall = 0
	for r in rows:
		out.blit_rect(r, Rect2i(Vector2i.ZERO, r.get_size()), Vector2i(0, tall))
		tall += r.get_height()
	if args[0].ends_with(".jpg"):
		out.save_jpg(args[0], 0.88)
	else:
		out.save_png(args[0])
	quit()

func _stage() -> void:
	stage = SubViewport.new()
	stage.own_world_3d = true
	stage.msaa_3d = Viewport.MSAA_4X
	stage.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(stage)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("34302d")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("a9b6d6")
	e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 1.6
	var w := WorldEnvironment.new()
	w.environment = e
	stage.add_child(w)
	_sun(Vector3(-50, 38, 0), Color("fff1d8"), 1.25, true)
	RenderingServer.global_shader_parameter_set("paint_sun", Basis.from_euler(Vector3(deg_to_rad(-50), deg_to_rad(38), 0)).z)
	_sun(Vector3(-35, 200, 0), Color("8fb0ff"), 0.4, false)
	var floor := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(200, 200)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("4a423a")
	mat.roughness = 1.0
	plane.material = mat
	floor.mesh = plane
	stage.add_child(floor)
	camera = Camera3D.new()
	stage.add_child(camera)

func _sun(turn: Vector3, color: Color, power: float, shade: bool) -> void:
	var s := DirectionalLight3D.new()
	s.rotation_degrees = turn
	s.light_color = color
	s.light_energy = power
	s.shadow_enabled = shade
	s.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	s.directional_shadow_max_distance = 45.0
	s.shadow_bias = 0.03
	s.shadow_normal_bias = 0.6
	stage.add_child(s)

func _look(at: Vector3, yaw: float, pitch: float, tall: float) -> void:
	camera.fov = 27.8
	var far := tall / 2.0 / tan(deg_to_rad(13.9))
	camera.position = at + Vector3(0, 0, far).rotated(Vector3.RIGHT, deg_to_rad(-pitch)).rotated(Vector3.UP, deg_to_rad(yaw))
	camera.look_at(at)

func _picture(size: Vector2i) -> Image:
	stage.size = size
	stage.render_target_update_mode = SubViewport.UPDATE_ONCE
	await process_frame
	await RenderingServer.frame_post_draw
	var im := stage.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	return im

func _pose(m: Node3D, clip: String, t: float) -> void:
	var p: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
	if not p.has_animation(clip):
		return
	p.play(clip)
	p.seek(minf(t, 0.999) * p.get_animation(clip).length, true)
	p.pause()

func _row(pics: Array[Image]) -> Image:
	var out := Image.create(pics.size() * pics[0].get_width(), pics[0].get_height(), false, Image.FORMAT_RGB8)
	for i in pics.size():
		out.blit_rect(pics[i], Rect2i(Vector2i.ZERO, pics[i].get_size()), Vector2i(i * pics[0].get_width(), 0))
	return out

func _put(name: String, color := RED) -> Node3D:
	var m := Hd.make(name, color) if Hd.has(name) else Units.body(name)
	stage.add_child(m)
	if not Hd.has(name): # a simple one: its material "team" takes the colour
		for i: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
			for k in i.mesh.get_surface_count():
				var mat := i.mesh.surface_get_material(k) as BaseMaterial3D
				if mat.resource_name.begins_with("team"):
					mat = mat.duplicate()
					mat.albedo_color = color
					i.set_surface_override_material(k, mat)
	return m

func _drop(m: Node3D) -> void:
	stage.remove_child(m)
	m.free()

func _close(name: String) -> Image:
	var m := _put(name)
	var f: Dictionary = Units.facts_of(name)
	_pose(m, "idle", 0.0)
	var pics: Array[Image] = []
	for v: Vector2 in [Vector2(40, 25), Vector2(75, 12), Vector2(-20, 30), Vector2(-120, 30)]:
		_look(Vector3(0, f.height * 0.48, 0), v.x, v.y, maxf(f.height, f.wide * 0.85) * 1.18)
		pics.append(await _picture(Vector2i(S, S)))
	_drop(m)
	return _row(pics)

## Blue and red side by side, from before and from behind, as the game's camera tilts.
func _both(name: String) -> Image:
	var f: Dictionary = Units.facts_of(name)
	var pics: Array[Image] = []
	for yaw: float in [40.0, -130.0]:
		for color: Color in [BLUE, RED]:
			var m := _put(name, color)
			_pose(m, "idle", 0.0)
			_look(Vector3(0, f.height * 0.48, 0), yaw, 38, maxf(f.height, f.wide * 0.85) * 1.18)
			pics.append(await _picture(Vector2i(S, S)))
			_drop(m)
	return _row(pics)

func _turn(name: String, v: PackedStringArray) -> Image:
	var m := _put(name)
	var f: Dictionary = Units.facts_of(name)
	_pose(m, v[2] if v.size() > 2 else "idle", float(v[3]) if v.size() > 3 else 0.0)
	var up := float(v[5]) if v.size() > 5 else 0.48
	_look(Vector3(0, f.height * up, 0), float(v[0]), float(v[1]), maxf(f.height, f.wide * 0.85) * 1.18 / (float(v[4]) if v.size() > 4 else 1.0))
	var pic := await _picture(Vector2i(S, S))
	_drop(m)
	return pic

func _strip(name: String, v: PackedStringArray) -> Image:
	var m := _put(name)
	var f: Dictionary = Units.facts_of(name)
	var a := float(v[1]) if v.size() > 1 else 0.0
	var b := float(v[2]) if v.size() > 2 else 1.0
	var n := int(v[3]) if v.size() > 3 else 8
	var pics: Array[Image] = []
	for i in n:
		_pose(m, v[0], a + (b - a) * i / maxf(n - 1, 1))
		_look(Vector3(0, f.height * 0.45, 0), float(v[4]) if v.size() > 4 else 25.0, 25, maxf(f.height, f.wide * 0.9) * (float(v[5]) if v.size() > 5 else 1.35))
		pics.append(await _picture(Vector2i(S * 2 / 5, S * 2 / 5)))
	_drop(m)
	return _row(pics)

## 1080 lines hold the 34 metres of the game's camera. Five ways round.
func _game(name: String) -> Image:
	var all: Array[Node3D] = []
	var step: float = Units.facts_of(name).wide * 1.05
	for i in 5:
		var m := _put(name, [RED, BLUE][i % 2])
		m.position = Vector3((i - 2) * step, 0, 0)
		m.rotation.y = deg_to_rad([-70, -35, 0, 40, 150][i])
		_pose(m, ["idle", "walk", "attack", "walk", "idle"][i], [0.0, 0.1, 0.3, 0.6, 0.5][i])
		all.append(m)
	var tall := step * 2.0
	var at := Vector3(0, 0.4, 0)
	camera.fov = rad_to_deg(2.0 * atan(tall / 2.0 / 34.0))
	camera.position = at + Vector3(0, sin(deg_to_rad(56)), cos(deg_to_rad(56))) * 34.0
	camera.look_at(at)
	var per := 1080.0 / (2.0 * 34.0 * tan(deg_to_rad(13.9))) # pixels a cell
	var one := await _picture(Vector2i(int(step * 5.4 * per), int(tall * per)))
	var big := await _picture(Vector2i(int(step * 5.4 * per), int(tall * per)) * 3)
	var out := Image.create(big.get_width() + one.get_width(), big.get_height(), false, Image.FORMAT_RGB8)
	out.blit_rect(big, Rect2i(Vector2i.ZERO, big.get_size()), Vector2i.ZERO)
	for i in 3:
		out.blit_rect(one, Rect2i(Vector2i.ZERO, one.get_size()), Vector2i(big.get_width(), i * one.get_height()))
	for m in all:
		_drop(m)
	return out

func _maps(name: String) -> Image:
	var pics: Array[Image] = []
	for t: String in ["a", "n", "m"]:
		var i := Image.new()
		i.load_dds_from_buffer(FileAccess.get_file_as_bytes(Hd._dir(name) + name + "_" + t + ".dds"))
		i.decompress()
		i.convert(Image.FORMAT_RGB8)
		i.resize(S, S, Image.INTERPOLATE_LANCZOS)
		pics.append(i)
	return _row(pics)
