extends Node3D
## What hangs in the mesa's air: light, dust, sand blown off the edges, haze and a thread of water in the abyss, fire, birds.

const Kit := preload("res://view/hd/kit.gd")
const Light := preload("res://view/light3d.gd")
const FIRES := {"low": 0, "medium": 8, "high": 16} # lights at most; none casts a shadow, the ground has them painted on

var materials: Array[ShaderMaterial] = []
var light: Light
var sun: DirectionalLight3D
var lights := 0


func _init(look: Dictionary, map: Dictionary, fires: Array, brink: Array) -> void:
	light = Light.new(look)
	add_child(light)
	sun = light.sun
	var n := 0
	for p: Vector3 in fires:
		if n >= int(FIRES[Light.Quality.level]):
			break
		var o := OmniLight3D.new()
		o.light_color = Color("ff9a48")
		o.light_energy = 1.8
		o.omni_range = 4.5
		o.omni_attenuation = 1.4
		o.distance_fade_enabled = true
		o.distance_fade_begin = 60.0
		o.light_cull_mask = 1 # not the land
		o.position = p
		add_child(o)
		n += 1
	lights = n
	_puffs(fires, brink, look)
	_abyss(map)
	_motes(map)
	_birds(look)


func _shader(name: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/%s.gdshader" % name)
	materials.append(m)
	return m


## place, {its turn, seconds it lives, how far it goes, size}, colour with strength
func _puffs(fires: Array, brink: Array, look: Dictionary) -> void:
	var by := {}
	var add := func(p: Vector3, k: Color, c: Color) -> void:
		var key := Vector2i(floori(p.x / 32.0), floori(p.z / 32.0))
		if not by.has(key):
			by[key] = []
		by[key].append([p, k, c])
	for p: Vector3 in fires:
		for i in 5:
			add.call(p + Vector3(0, 0.1, 0), Color(i / 5.0 + p.x * 0.031, 1.3, 1.1, 0.42), Color(1.0, 0.52, 0.16, 0.85))
		for i in 3:
			add.call(p + Vector3(0, 0.8, 0), Color(i / 3.0 + p.z * 0.017, 4.0, 3.0, 0.9), Color(0.22, 0.18, 0.17, 0.25))
	for i in brink.size(): # sand going over the edge
		var p: Vector2 = brink[i]
		add.call(Vector3(p.x, 0.1, p.y), Color(i * 0.377, 5.0 + i % 3, -0.9, 2.2 + i % 4 * 0.4), Color(0.72, 0.55, 0.38, 0.24))
	for q: Array in look.get("blown", []): # x, y, height, size: sand off a top
		for i in 4:
			add.call(Vector3(q[0] + i * 0.7, q[2], q[1] + i * 0.4), Color(i / 4.0 + q[0] * 0.013, 5.5, 0.35, q[3]), Color(0.74, 0.57, 0.40, 0.20))
	var mat := _shader("mesa_puff")
	mat.set_shader_parameter("puff", Kit.texture("puff"))
	for key: Vector2i in by:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = QuadMesh.new()
		mm.instance_count = by[key].size()
		for i in mm.instance_count:
			mm.set_instance_transform(i, Transform3D(Basis(), by[key][i][0]))
			mm.set_instance_custom_data(i, by[key][i][1])
			mm.set_instance_color(i, by[key][i][2])
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = mat
		m.custom_aabb = AABB(Vector3(key.x * 32.0 - 4, -4, key.y * 32.0 - 4), Vector3(44, 18, 40))
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)


func _abyss(map: Dictionary) -> void:
	for q: Array in [[-10.6, 1.0, 1.0], [-6.2, 0.42, 0.0], [-3.2, 0.20, 0.0]].slice(0, 1 if Light.Quality.level == "low" else 3): # height, strength, water
		var p := PlaneMesh.new()
		p.size = Vector2(map.size[0] + 40, 34)
		var m := MeshInstance3D.new()
		m.mesh = p
		m.position = Vector3(map.size[0] / 2.0, q[0], map.size[1] + 3.0)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat := _shader("mesa_haze")
		mat.set_shader_parameter("waves", Kit.texture("mesa_field"))
		mat.set_shader_parameter("strength", q[1])
		mat.set_shader_parameter("water", q[2])
		mat.render_priority = -1 if q[2] > 0.0 else 0
		m.material_override = mat
		add_child(m)


func _motes(map: Dictionary) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var mat := _shader("mesa_mote")
	for y in range(0, int(map.size[1]), 40):
		for x in range(0, int(map.size[0]), 44):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = QuadMesh.new()
			mm.instance_count = 60
			for i in 60:
				mm.set_instance_transform(i, Transform3D(Basis(), Vector3(x + rng.randf() * 44.0, rng.randf_range(0.5, 7.0), y + rng.randf() * 40.0)))
				mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), 0))
			var m := MultiMeshInstance3D.new()
			m.multimesh = mm
			m.material_override = mat
			m.custom_aabb = AABB(Vector3(x - 4, 0, y - 4), Vector3(52, 9, 48))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(m)


## Large dark ones, wheeling. Each knows its circle; the shader does the rest.
func _birds(look: Dictionary) -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	# x to the side, -z ahead; red is how far out on the wing
	for q: Array in [[Vector3(0, 0, -0.42), Vector3(0.10, 0, 0.0), Vector3(-0.10, 0, 0.0)], [Vector3(0.10, 0, 0), Vector3(0.06, 0, 0.32), Vector3(-0.06, 0, 0.32)], [Vector3(0.10, 0, 0), Vector3(-0.06, 0, 0.32), Vector3(-0.10, 0, 0)], [Vector3(0.05, 0, 0.3), Vector3(0.17, 0, 0.58), Vector3(-0.17, 0, 0.58)], [Vector3(0.05, 0, 0.3), Vector3(-0.17, 0, 0.58), Vector3(-0.05, 0, 0.3)]]:
		for v: Vector3 in q:
			s.set_color(Color(0, 0, 0))
			s.add_vertex(v)
	for side: float in [-1.0, 1.0]:
		var w := [Vector3(0.08, 0, -0.16), Vector3(0.62, 0, -0.24), Vector3(1.15, 0, -0.02), Vector3(1.12, 0, 0.12), Vector3(0.60, 0, 0.10), Vector3(0.08, 0, 0.20)]
		for k: Array in [[0, 1, 5], [1, 4, 5], [1, 2, 4], [2, 3, 4]]:
			for i: int in k:
				s.set_color(Color(w[i].x / 1.15, 0, 0))
				s.add_vertex(w[i] * Vector3(side, 1, 1))
	s.generate_normals()
	var bird := s.commit()
	var mat := _shader("mesa_bird")
	for q: Array in look.get("birds", []): # x, y, height, radius, how many
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = bird
		mm.instance_count = int(q[4])
		for i in mm.instance_count:
			mm.set_instance_transform(i, Transform3D(Basis(), Vector3(q[0], q[2] + i * 0.7, q[1])))
			mm.set_instance_custom_data(i, Color(i * 0.37 + q[0] * 0.01, q[3] * (0.7 + 0.13 * i), 0.0, 0.0))
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = mat
		m.custom_aabb = AABB(Vector3(q[0] - q[3] * 2, q[2] - 1, q[1] - q[3] * 2), Vector3(q[3] * 4, 8, q[3] * 4))
		add_child(m)
