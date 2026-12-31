extends Node3D
## Light and what hangs in the air: sun, sky, lamps, smoke, gas, mist, dust, wires, fans that turn.

const Kit := preload("res://view/hd/kit.gd")
const Builder := preload("res://view/hd/builder.gd")
const LAMPS := 26 # at most; none casts a shadow

var materials: Array[ShaderMaterial] = []
var lights := 0

var _fans: Array[Node3D] = []


func _init(b: Builder, look: Dictionary, map: Dictionary) -> void:
	_sky()
	_lamps(b.lamps, map)
	_puffs(b, look, map)
	_mist(map, look)
	_wires(look)
	_shafts(look)
	_motes(map)
	for p in b.fans:
		var m := MeshInstance3D.new()
		m.mesh = Kit.mesh("works", "rotor")
		m.material_override = b.material("works")
		m.position = p
		add_child(m)
		_fans.append(m)


func _process(delta: float) -> void:
	for f in _fans:
		f.rotation.y += delta * 2.4


func _sky() -> void:
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("ffdab4")
	sun.light_energy = 2.5
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 75.0
	sun.shadow_bias = 0.04
	sun.shadow_normal_bias = 1.0
	sun.shadow_blur = 1.0
	add_child(sun)
	sun.look_at_from_position(Vector3(-0.80, 0.80, 0.34), Vector3.ZERO)
	var fill := DirectionalLight3D.new()
	fill.light_color = Color("6f86e8")
	fill.light_energy = 0.42
	fill.light_specular = 0.6
	add_child(fill)
	fill.look_at_from_position(Vector3(0.7, 0.5, 0.45), Vector3.ZERO)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("0b0a12")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("7f80b4")
	e.ambient_light_energy = 0.7
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 2.0
	e.ssao_enabled = true
	e.ssao_radius = 0.9
	e.ssao_intensity = 1.8
	e.ssao_power = 1.4
	e.ssao_light_affect = 0.15
	e.glow_enabled = true
	e.glow_intensity = 0.55
	e.glow_bloom = 0.0
	e.glow_hdr_threshold = 1.0
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.05
	e.adjustment_saturation = 1.08
	e.adjustment_color_correction = _grade()
	var w := WorldEnvironment.new()
	w.environment = e
	add_child(w)


## Darks lean to blue, lights to amber.
func _grade() -> ImageTexture3D:
	var n := 17
	var all: Array[Image] = []
	for b in n:
		var i := Image.create(n, n, false, Image.FORMAT_RGB8)
		for g in n:
			for r in n:
				var c := Vector3(r, g, b) / (n - 1.0)
				var l := c.dot(Vector3(0.3, 0.59, 0.11))
				var dark := pow(1.0 - l, 3.0)
				c += Vector3(-0.012, 0.0, 0.030) * dark * minf(1.0, l * 8.0)
				c += Vector3(0.020, 0.006, -0.022) * smoothstep(0.35, 0.9, l)
				i.set_pixel(r, g, Color(clampf(c.x, 0, 1), clampf(c.y, 0, 1), clampf(c.z, 0, 1)))
		all.append(i)
	var t := ImageTexture3D.new()
	t.create(Image.FORMAT_RGB8, n, n, n, false, all)
	return t


func _lamp(p: Vector3, c: Color, power: float, reach: float) -> void:
	var o := OmniLight3D.new()
	o.light_color = c
	o.light_energy = power
	o.omni_range = reach
	o.omni_attenuation = 1.4
	o.light_specular = 0.5
	o.distance_fade_enabled = true
	o.distance_fade_begin = 60.0
	o.position = p
	add_child(o)
	lights += 1


func _lamps(all: Array[Vector3], map: Dictionary) -> void:
	var kept: Array[Vector3] = []
	for p in all:
		if kept.size() < LAMPS and p.x > -8 and p.x < map.size[0] + 8 and not kept.any(func(q: Vector3) -> bool: return q.distance_to(p) < 3.6):
			kept.append(p)
			_lamp(p, Color("ff9a45"), 2.2, 4.6)
	for v: Array in map.vents:
		_lamp(Vector3(v[0], 3.6, v[1]), Color("4fe8d8"), 1.6, 4.0)
	_lamp(Vector3(17, 4.2, 0.4), Color("ff7a2c"), 3.0, 7.0)
	for k in 3:
		var a: Array = map.ore[mini(k * 3 + 1, map.ore.size() - 1)]
		_lamp(Vector3(a[0], 3.0, a[1]), Color("3f9cff"), 1.1, 3.6)


func _puffs(b: Builder, look: Dictionary, map: Dictionary) -> void:
	var all: Array = [] # place, custom, tone
	for q: Array in look.smoke:
		for i in 14:
			all.append([Vector3(q[0], q[2], q[1]), Color(i / 14.0 + q[0] * 0.013, 9.0, 6.0, q[3]), Color(0.20, 0.17, 0.18, 0.42)])
	for v: Array in map.vents:
		for i in 10:
			all.append([Vector3(v[0], 2.35, v[1]), Color(i / 10.0 + v[1] * 0.037, 4.5, 2.8, 1.5), Color(0.30, 0.78, 0.68, 0.34)])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = all.size()
	for i in all.size():
		mm.set_instance_transform(i, Transform3D(Basis(), all[i][0]))
		mm.set_instance_custom_data(i, all[i][1])
		mm.set_instance_color(i, all[i][2])
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.name = "puffs"
	m.custom_aabb = AABB(Vector3(-20, -10, -20), Vector3(100, 40, 90))
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/hd_puff.gdshader")
	mat.set_shader_parameter("puff", Kit.texture("puff"))
	m.material_override = mat
	materials.append(mat)
	add_child(m)


func _mist(map: Dictionary, look: Dictionary) -> void:
	var glows := PackedVector4Array()
	for q: Array in look.get("slag", []):
		glows.append(Vector4(q[0], q[1], q[2], q[3]))
		_lamp(Vector3(q[0], -5.0, q[1]), Color("ff5a1e"), 5.0 * q[3], q[2] * 1.1)
	glows.resize(4)
	var waves := Kit.texture("ground_dirt")
	for q: Array in [[-10.5, 1.0, Color("141726"), 60.0], [-6.5, 0.55, Color("29304c"), 26.0], [-3.6, 0.30, Color("4a4a66"), 19.0]]:
		var p := PlaneMesh.new()
		p.size = Vector2(map.size[0] + 60, map.size[1] + 40)
		var m := MeshInstance3D.new()
		m.mesh = p
		m.position = Vector3(map.size[0] / 2.0, q[0], map.size[1] / 2.0 + 10.0)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat := ShaderMaterial.new()
		mat.shader = load("res://view/shaders3d/hd_mist.gdshader")
		mat.set_shader_parameter("waves", waves)
		mat.set_shader_parameter("tone", q[2])
		mat.set_shader_parameter("strength", q[1])
		mat.set_shader_parameter("span", q[3])
		mat.set_shader_parameter("glows", glows)
		m.material_override = mat
		materials.append(mat)
		add_child(m)


func _wires(look: Dictionary) -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var w: Array = look.wires
	for i in w.size() - 1:
		var a := Vector3(w[i][0], 0, w[i][1])
		var b := Vector3(w[i + 1][0], 0, w[i + 1][1])
		for o: Vector2 in [Vector2(-1.7, 8.8), Vector2(1.7, 8.8), Vector2(-1.25, 10.0), Vector2(1.25, 10.0)]:
			var last := Vector3.ZERO
			for k in 15:
				var t := k / 14.0
				var p := a.lerp(b, t) + Vector3(o.x, o.y - 4.0 * 1.3 * t * (1.0 - t), 0)
				if k > 0:
					for r: Vector3 in [Vector3(0.022, 0, 0), Vector3(0, 0.022, 0)]:
						for v: Vector3 in [last - r, last + r, p + r, last - r, p + r, p - r]:
							s.add_vertex(v)
				last = p
	s.generate_normals()
	var m := MeshInstance3D.new()
	m.mesh = s.commit()
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("16161c")
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.material_override = mat
	add_child(m)


## Light falling out of windows: from, to, half its width.
func _shafts(look: Dictionary) -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q: Array in look.get("shafts", []):
		var a := Vector3(q[0], q[1], q[2])
		var b := Vector3(q[3], q[4], q[5])
		for layer in 3:
			var w: float = q[6] * (1.0 - layer * 0.25)
			var lift := Vector3(0, 0.35 * (layer - 1), 0)
			var p := [a + lift - Vector3(w, 0, 0), a + lift + Vector3(w, 0, 0), b + lift + Vector3(w * 1.7, 0, 0), b + lift - Vector3(w * 1.7, 0, 0)]
			var uv := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
			for k: int in [0, 1, 2, 0, 2, 3]:
				s.set_uv(uv[k])
				s.set_color(Color(q[7]))
				s.add_vertex(p[k])
	var m := MeshInstance3D.new()
	m.mesh = s.commit()
	if m.mesh.get_surface_count() == 0:
		return
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/hd_shaft.gdshader")
	m.material_override = mat
	materials.append(mat)
	add_child(m)


func _motes(map: Dictionary) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = 260
	for i in mm.instance_count:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(rng.randf_range(-4, map.size[0] + 4), rng.randf_range(0.6, 7.0), rng.randf_range(-6, map.size[1] + 4))))
		mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), 0))
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-20, -2, -20), Vector3(100, 14, 90))
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/hd_mote.gdshader")
	m.material_override = mat
	materials.append(mat)
	add_child(m)
