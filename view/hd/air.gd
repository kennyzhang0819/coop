extends Node3D
## Light and what hangs in the air: sun, sky, lamps, smoke, gas, mist, dust, wires, fans that turn.

const Kit := preload("res://view/hd/kit.gd")
const Builder := preload("res://view/hd/builder.gd")
const Light := preload("res://view/light3d.gd")
const LAMPS := {"low": 0, "medium": 10, "high": 22} # at most; none casts a shadow, and the ground has them baked
const REACH := 4.6

var materials: Array[ShaderMaterial] = []
var lights := 0
var light: Light
var parts := {} # what can be switched off to see what it costs

var _fans: Array[Node3D] = []


func _init(b: Builder, look: Dictionary, map: Dictionary) -> void:
	light = Light.new(look)
	add_child(light)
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


func _part(name: String, n: Node3D) -> void:
	if not parts.has(name):
		parts[name] = []
	parts[name].append(n)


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
	o.light_cull_mask = 1 # not the land
	_part("lamps", o)
	add_child(o)
	lights += 1


func _lamps(all: Array[Vector3], map: Dictionary) -> void:
	var kept: Array[Vector3] = []
	for p in all:
		if kept.size() < int(LAMPS[Light.Quality.level]) and p.x > -8 and p.x < map.size[0] + 8 and not kept.any(func(q: Vector3) -> bool: return q.distance_to(p) < 3.6):
			kept.append(p)
			_lamp(p, Color("ff9a45"), 2.2, REACH)
	if LAMPS[Light.Quality.level] == 0:
		return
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
	_part("smoke and gas", m)
	add_child(m)


func _mist(map: Dictionary, look: Dictionary) -> void:
	var glows := PackedVector4Array()
	for q: Array in look.get("slag", []):
		glows.append(Vector4(q[0], q[1], q[2], q[3]))
		if Light.Quality.level != "low":
			_lamp(Vector3(q[0], -5.0, q[1]), Color("ff5a1e"), 5.0 * q[3], q[2] * 1.1)
	glows.resize(4)
	var waves := Kit.texture("ground_dirt")
	for q: Array in [[-10.5, 1.0, Color("141726"), 60.0], [-6.5, 0.55, Color("29304c"), 26.0], [-3.6, 0.30, Color("4a4a66"), 19.0]].slice(0, 1 if Light.Quality.level == "low" else 3):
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
		_part("mist", m)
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
	_part("light shafts", m)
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
	_part("motes", m)
	materials.append(mat)
	add_child(m)
