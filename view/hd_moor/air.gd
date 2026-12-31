extends Node3D
## What hangs and moves over the moor: lamps, mist, will-o'-the-wisps, crows; and the moon.

const Kit := preload("res://view/hd/kit.gd")
const Light := preload("res://view/light3d.gd")
const LAMPS := {"low": 0, "medium": 18, "high": 40} # lights without shadows; the ground has them painted
const REACH := 5.0

var materials: Array[ShaderMaterial] = []
var light: Light
var lights := 0


func _init(b: RefCounted, look: Dictionary, land: RefCounted) -> void:
	var lamps: Array[Vector3] = b.lamps
	var wisps: Array = look.get("wisps", [])
	light = Light.new(look)
	light.env.adjustment_enabled = true
	light.env.adjustment_contrast = 1.08
	light.env.adjustment_saturation = 1.06
	add_child(light)
	for d: Node in light.get_children(): # the moon behind them draws an edge round units and nothing else
		if d is DirectionalLight3D and d != light.sun:
			d.light_cull_mask = 1
			d.light_specular = 0.8
	for p in lamps.slice(0, LAMPS[Light.Quality.level]):
		_lamp(p, Color("ffa04a"), 2.0, REACH)
	_mist(land)
	_wisps(lamps, wisps, land)
	_crows(look, land)
	if Light.Quality.level != "low":
		_drift(b, land)
		_smoke(b.fires, land)


func _lamp(p: Vector3, c: Color, power: float, reach: float) -> void:
	var o := OmniLight3D.new()
	o.light_color = c
	o.light_energy = power
	o.omni_range = reach
	o.omni_attenuation = 1.4
	o.light_specular = 0.4
	o.light_cull_mask = 1 | 4 # not the land
	o.distance_fade_enabled = true
	o.distance_fade_begin = 55.0
	o.position = p
	add_child(o)
	lights += 1


func _material(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/%s.gdshader" % shader)
	materials.append(m)
	return m


func _mist(land: RefCounted) -> void:
	var size: Vector2 = Vector2(land.ground.size)
	for k in 1 if Light.Quality.level == "low" else 2:
		var p := PlaneMesh.new()
		p.size = size + Vector2.ONE * 32.0
		var m := MeshInstance3D.new()
		m.mesh = p
		m.name = "mist_%d" % k
		m.position = Vector3(size.x / 2.0, [-0.35, 0.55][k], size.y / 2.0)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat := _material("moor_mist")
		mat.set_shader_parameter("clouds", Kit.texture("moor/clouds"))
		mat.set_shader_parameter("shore", land.shore)
		mat.set_shader_parameter("lies_from", -Vector2.ONE * (land.Ground.PAD + land.Ground.STEP / 2.0))
		mat.set_shader_parameter("lies_size", Vector2(land.ground.w, land.ground.h) * land.Ground.STEP)
		mat.set_shader_parameter("strength", [0.34, 0.16][k])
		mat.set_shader_parameter("shift", 0.37 * k)
		mat.render_priority = k + 1
		m.material_override = mat
		add_child(m)


func _many(all: Array, mesh: Mesh, mat: ShaderMaterial, name_: String, box: AABB) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = all.size()
	for i in all.size():
		mm.set_instance_transform(i, Transform3D(Basis(), all[i][0]))
		mm.set_instance_custom_data(i, all[i][1])
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.name = name_
	m.material_override = mat
	m.custom_aabb = box
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


func _wisps(lamps: Array[Vector3], wisps: Array, land: RefCounted) -> void:
	var all: Array = []
	for p in lamps: # the glow round a flame stands still
		all.append([p, Color(fposmod(p.x * 0.37, 1.0), 2.2, 0.0, 1.0)])
	for q: Array in wisps: # x, y, how many, how far apart
		for i in int(q[2]):
			var a := i * 2.4 + float(q[0])
			var p := Vector2(q[0], q[1]) + Vector2(cos(a), sin(a) * 0.7) * float(q[3]) * sqrt((i + 0.4) / float(q[2]))
			all.append([Vector3(p.x, 0.35 + 0.5 * absf(sin(i * 1.9)), p.y), Color(fposmod(i * 0.618 + float(q[0]) * 0.1, 1.0), 1.1 + 0.8 * absf(sin(i * 3.1)), 0.9, 0.0)])
	var size: Vector2 = Vector2(land.ground.size)
	_many(all, QuadMesh.new(), _material("moor_wisp"), "wisps", AABB(Vector3(-16, -3, -16), Vector3(size.x + 32, 12, size.y + 32)))


func _crows(look: Dictionary, land: RefCounted) -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v: Vector3 in [Vector3(0, 0, 0.22), Vector3(0.52, 0, -0.06), Vector3(0, 0, -0.12), Vector3(0, 0, 0.22), Vector3(-0.52, 0, -0.06), Vector3(0, 0, -0.12),
			Vector3(-0.05, 0, 0.1), Vector3(0.05, 0, 0.1), Vector3(0, 0, 0.36), Vector3(0, 0, -0.05), Vector3(0.10, 0, -0.34), Vector3(-0.10, 0, -0.34)]:
		s.add_vertex(v * 0.7)
	var all: Array = []
	for q: Array in look.get("crows", []): # x, y, how many
		for i in int(q[2]):
			all.append([Vector3(q[0], 0, q[1]), Color(i * 0.21 + float(q[0]) * 0.13, 4.5 + 2.6 * absf(sin(i * 2.3)), (0.42 + 0.08 * sin(i * 5.0)) * (1.0 if int(q[0]) % 2 else -1.0), 8.0 + i * 0.7)])
	if all.is_empty():
		return
	var size: Vector2 = Vector2(land.ground.size)
	_many(all, s.commit(), _material("moor_bird"), "crows", AABB(Vector3(-16, 0, -16), Vector3(size.x + 32, 20, size.y + 32)))


## Leaves that fall from living trees, sparks over a fire, moths round a lantern.
func _drift(b: RefCounted, land: RefCounted) -> void:
	var all: Array = []
	for q: Vector3 in b.crowns: # x, y, its height
		for i in 3:
			var a := i * 2.1 + q.x
			all.append([Vector3(q.x + cos(a) * 1.9, q.z, q.y + sin(a) * 1.6), Color(fposmod(q.x * 0.31 + i * 0.37, 1.0), 9.0 + 3.0 * absf(sin(a * 3.0)), q.z, 0.0)])
	for p: Vector3 in b.fires:
		for i in 9:
			all.append([p, Color(fposmod(i * 0.618 + p.x * 0.1, 1.0), 1.5 + 0.9 * absf(sin(i * 2.7)), 2.4, 1.0)])
	for p: Vector3 in b.lanterns_:
		for i in 3:
			all.append([p, Color(fposmod(i * 0.618 + p.x * 0.17, 1.0), 3.0 + i, 0.5, 2.0)])
	var size: Vector2 = Vector2(land.ground.size)
	_many(all, QuadMesh.new(), _material("moor_drift"), "drift", AABB(Vector3(-16, -3, -16), Vector3(size.x + 32, 18, size.y + 32)))


func _smoke(fires: Array, land: RefCounted) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = fires.size() * 7
	for i in mm.instance_count:
		mm.set_instance_transform(i, Transform3D(Basis(), fires[i / 7] + Vector3(0, 0.15, 0)))
		mm.set_instance_custom_data(i, Color(i % 7 / 7.0 + i * 0.013, 6.0, 3.6, 1.15))
		mm.set_instance_color(i, Color(0.52, 0.54, 0.56, 0.42))
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.name = "smoke"
	m.material_override = _material("hd_puff")
	m.material_override.set_shader_parameter("puff", Kit.texture("puff"))
	m.custom_aabb = AABB(Vector3(-16, -3, -16), Vector3(land.ground.size.x + 32, 14, land.ground.size.y + 32))
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
