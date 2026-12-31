extends SceneTree
## xvfb-run -a godot --path . -s tools/models_shot.gd -- <mode> <out.png> [names with commas]
## sheet: one unit from all sides, at the game's camera, and in its clips. line: all of them at the game's real size.
## beside: the 2D drawing over the model. play: a clip in 8 frames for each unit (clip=walk). Loads the bytes as the game does.

const DIR := "res://art3d/units/"
const HALLS := ["citadel", "great_den", "bloomwood", "wound", "dragon_nest", "tavern", "chop_shop", "grub_hole", "last_bell", "mirror_court", "sundial", "first_light", "glass_bud",
	"bile_pump", "brood_pit", "bone_altar", "puffer_pit", "warren", "kennel", "milk_den", "flue", "tunnel_worm", "whip_worm", "drill_nest"]
const DARK := Color("3a3632")
const PLAYER := [Color("d8343a"), Color("2f7de0"), Color("e08a1e"), Color("9a48d8")]
const HOME := {"humans": Color("c8323a"), "beasts": Color("d8641e"), "plants": Color("d8488c")}
var stage: SubViewport
var camera: Camera3D
var index: Dictionary

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	index = JSON.parse_string(FileAccess.get_file_as_string(DIR + "index.json"))
	var names: PackedStringArray = PackedStringArray(index.keys())
	var clip := "walk"
	for a in args.slice(2):
		if a.begins_with("clip="):
			clip = a.substr(5)
		else:
			names = a.split(",")
	_stage()
	_look(Vector3.ZERO, 0, 56, 5)
	await _picture(Vector2i(64, 64))  # the first one comes out empty
	var out: Image
	match args[0]:
		"sheet": out = await _sheet(names[0])
		"line": out = await _line(names)
		"beside": out = await _beside(names)
		"play": out = await _play(names, clip)
	out.save_png(args[1])
	quit()

static func load_model(name: String) -> Node3D:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_buffer(FileAccess.get_file_as_bytes(DIR + name + ".glb"), "", state) != OK:
		return null
	var model: Node3D = doc.generate_scene(state)
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			(m.mesh.surface_get_material(i) as BaseMaterial3D).vertex_color_is_srgb = true
	return model

static func paint(model: Node, color: Color) -> void:
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i) as BaseMaterial3D
			if mat.resource_name == "team":
				mat = mat.duplicate()
				mat.albedo_color = color
				m.set_surface_override_material(i, mat)

func _stage() -> void:
	stage = SubViewport.new()
	stage.own_world_3d = true
	stage.msaa_3d = Viewport.MSAA_4X
	stage.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(stage)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = DARK
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color("a9b6d6")
	env.environment.ambient_light_energy = 0.5
	stage.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, 38, 0)
	sun.light_color = Color("fff1d8")
	sun.light_energy = 1.0
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 60
	stage.add_child(sun)
	var floor := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(200, 200)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("39342f")
	mat.roughness = 1.0
	plane.material = mat
	floor.mesh = plane
	stage.add_child(floor)
	camera = Camera3D.new()
	stage.add_child(camera)

## Looks at a point from yaw (0 = from the south, 90 = from the front) and pitch; tall is how many cells the picture holds.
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

func _put(name: String, at := Vector3.ZERO, color := -1) -> Node3D:
	var m := load_model(name)
	stage.add_child(m)
	m.position = at
	if index[name].get("air", false):
		m.set_meta("air", true)
	if index[name].has("s_stride"):
		m.set_meta("lands", true)
	if at != Vector3.ZERO:
		m.set_meta("row", true)
	paint(m, PLAYER[color] if color >= 0 else HOME.get(index[name].faction, PLAYER[0]))
	return m

## Flyers hang a cell over the ground, but for one that stands on its legs.
func _pose(m: Node3D, clip: String, t: float) -> void:
	if m.has_meta("air") and m.get_parent() == stage and not m.has_meta("row"):
		m.position.y = 0.0 if m.has_meta("lands") and (clip.begins_with("s_") or clip == "set") else 1.0
	for k: Skeleton3D in m.find_children("*", "Skeleton3D", true, false):
		k.reset_bone_poses()  # a clip leaves bones it does not move as the last one had them
	var p: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
	p.play(clip)
	p.seek(minf(t, 0.999) * p.get_animation(clip).length, true)
	p.pause()

func _join(rows: Array, size: int) -> Image:
	var wide := 0
	for r: Array in rows:
		wide = maxi(wide, r.size())
	var out := Image.create(wide * size, rows.size() * size, false, Image.FORMAT_RGB8)
	out.fill(DARK)
	for y in rows.size():
		for x in rows[y].size():
			out.blit_rect(rows[y][x], Rect2i(0, 0, size, size), Vector2i(x, y) * size)
	return out

func _sheet(name: String) -> Image:
	var info: Dictionary = index[name]
	var m := _put(name)
	var tall: float = maxf(info.height, info.wide) * 1.3
	var mid := Vector3(0, info.height * 0.46 + (1.0 if info.get("air", false) else 0.0), 0)
	var rows: Array = [[], []]
	const S := 400
	_pose(m, "idle", 0.0)
	for v: Vector2 in [Vector2(35, 25), Vector2(90, 8), Vector2(0, 8), Vector2(-90, 20), Vector2(0, 56)]:
		_look(mid, v.x, v.y, tall)
		rows[0].append(await _picture(Vector2i(S, S)))
	for p: Array in [["walk", 0.0], ["walk", 0.5], ["attack", 0.1], ["attack", 0.35], ["attack", 0.6], ["work", 0.3], ["work", 0.6], ["death", 0.4], ["death", 1.0], ["set", 0.4], ["s_idle", 0.0], ["s_attack", 0.08]]:
		if info.clips.has(p[0]):
			_pose(m, p[0], p[1])
			_look(Vector3(mid.x, mid.y - (1.0 if m.position.y == 0.0 and m.has_meta("air") else 0.0), 0), 20, 35, tall * 1.15)
			if rows[-1].size() == 5:
				rows.append([])
			rows[-1].append(await _picture(Vector2i(S, S)))
	return _join(rows, S)

## 1080 lines of StarCraft II's camera hold about 17 cells.
func _line(names: PackedStringArray) -> Image:
	var x := 0.4
	var z := 0.0
	var wide := 0.0
	var i := 0
	for n in names:
		var w: float = index[n].wide
		if x + w > 26.0:
			wide = maxf(wide, x)
			x = 0.4
			z += 4.6
		_pose(_put(n, Vector3(x + w / 2, 1.6 if index[n].get("air", false) else 0.0, z), i % 2), "idle", 0.2)
		x += w + 0.7
		i += 1
	wide = maxf(wide, x) + 1.8
	var tall := z * sin(deg_to_rad(56)) + 5.6
	_look(Vector3(wide / 2 - 0.85, 0.7, z / 2), 0, 56, tall)
	camera.fov = rad_to_deg(2.0 * atan(tall / 2.0 / 34.0))  # the game's distance, cut to what is looked at
	camera.position = Vector3(wide / 2 - 0.85, 0.7, z / 2) + Vector3(0, sin(deg_to_rad(56)), cos(deg_to_rad(56))) * 34.0
	return await _picture(Vector2i(int(wide * 64), int(tall * 64)))

func _beside(names: PackedStringArray) -> Image:
	const S := 300
	var rows: Array = []
	for i in names.size():
		if i % 6 == 0:
			rows += [[], []]
		var n := names[i]
		var art := Image.new()
		art.load_png_from_buffer(FileAccess.get_file_as_bytes("res://art/kinds/%s.png" % n))
		art.convert(Image.FORMAT_RGBA8)
		var k := int(270.0 / maxi(art.get_width(), art.get_height()))
		art.resize(art.get_width() * k, art.get_height() * k, Image.INTERPOLATE_NEAREST)
		var cell := Image.create(S, S, false, Image.FORMAT_RGBA8)
		cell.fill(DARK)
		cell.blend_rect(art, Rect2i(Vector2i.ZERO, art.get_size()), (Vector2i(S, S) - art.get_size()) / 2)
		cell.convert(Image.FORMAT_RGB8)
		rows[-2].append(cell)
		var m := _put(n)
		_pose(m, "idle", 0.0)
		_look(Vector3(0, index[n].height * 0.45 + m.position.y, 0), 12, 40, maxf(index[n].height, index[n].wide) * (1.45 if n in HALLS else 1.2))
		rows[-1].append(await _picture(Vector2i(S, S)))
		stage.remove_child(m)
		m.free()
	return _join(rows, S)

func _play(names: PackedStringArray, clip: String) -> Image:
	var rows: Array = []
	for n in names:
		if not index[n].clips.has(clip):
			continue
		var m := _put(n)
		var row: Array = []
		var tall: float = maxf(index[n].height, index[n].wide) * 1.35
		for i in 8:
			_pose(m, clip, i / 8.0)
			_look(Vector3(0, index[n].height * 0.42 + m.position.y, 0), 0, 30, tall)
			row.append(await _picture(Vector2i(240, 240)))
		rows.append(row)
		stage.remove_child(m)
		m.free()
	return _join(rows, 240)
