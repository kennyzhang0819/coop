extends RefCounted
## The ground of the Blight round its strongholds: one layer over the painted land, no bake. `look.blight` lists them: [x, y, size, skin].
## Size: 0 small (12 m), 1 middle (18 m), 2 large (24 m, also if none is said). Skin: 0 blisters, 1 crust, 2 folds; if none is said they take turns.

const Ground := preload("res://view/ground.gd")
const Kit := preload("res://view/hd/kit.gd")
const ACROSS: Array[float] = [12.0, 18.0, 24.0]
const ROOTS: Array[int] = [5, 7, 8]
const SCALE: Array[float] = [0.62, 0.84, 1.0]
const SKINS := ["near/blight_a", "near/blight_b", "near/blight_c"]
const CREEP := "painted_foundry/growth/creep_"
const LIES := 0.058 # over stones, under marks (0.07)
const WITHERS := 12.0 # seconds

var all: Array = [] # {at, node, patch, there, roots}
var materials: Array = []
var _ground: Ground


func _init(ground: Ground) -> void:
	_ground = ground


## `bark` is the roots' own material.
func add(q: Array, bark: Material) -> Node3D:
	var i := all.size()
	var at := Vector2(q[0], q[1])
	var size := clampi(int(q[2]), 0, 2) if q.size() > 2 else 2
	var skin := posmod(int(q[3]), 3) if q.size() > 3 else i % 3
	var turn := i * 2.4 + 0.6 # no two alike beside each other
	var n := Node3D.new()
	n.name = "den_%d" % i
	n.visible = false
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_patch.gdshader")
	m.render_priority = -20 # under rings, zones and marks
	m.set_shader_parameter("skin", Kit.texture(SKINS[skin]))
	m.set_shader_parameter("shape", Kit.texture(SKINS[skin] + "_n"))
	m.set_shader_parameter("heart", at)
	m.set_shader_parameter("across", ACROSS[size])
	m.set_shader_parameter("turned", Vector2.from_angle(turn))
	m.set_shader_parameter("there", 0.0)
	var patch := MeshInstance3D.new()
	patch.mesh = _sheet(at, minf(ACROSS[size] / 2.0 + 1.5, 12.0))
	patch.material_override = m
	patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(patch)
	materials.append(m)
	var roots := Node3D.new()
	_creep(roots, at, size, turn, bark)
	n.add_child(roots)
	all.append({"at": at, "node": n, "patch": m, "there": 0.0, "roots": roots})
	return n


## Lies where a hall stands, and withers where it has fallen.
func show_all(halls: Array, delta: float) -> void:
	for d: Dictionary in all:
		var on := halls.any(func(p: Vector2) -> bool: return p.distance_to(d.at) < 4.0)
		var to := 1.0 if on else 0.0
		if d.there == to:
			continue
		d.there = to if on else move_toward(d.there, 0.0, delta / WITHERS)
		d.node.visible = d.there > 0.0
		d.patch.set_shader_parameter("there", d.there)
		d.roots.position.y = (d.there - 1.0) * 0.5


## A sheet that lies on the ground: a metre a square, less where the ground is not level. It thins out (alpha) where nobody can walk.
func _sheet(at: Vector2, reach: float) -> ArrayMesh:
	var v := PackedVector3Array()
	var c := PackedColorArray()
	var tip := Vector2(floorf(at.x - reach), floorf(at.y - reach))
	var wide := int(ceilf(reach * 2.0)) + 1
	for y in wide:
		for x in wide:
			var a := tip + Vector2(x, y)
			if (a + Vector2(0.5, 0.5)).distance_to(at) < reach + 0.75:
				_square(v, c, a, 1.0)
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = v
	parts[Mesh.ARRAY_COLOR] = c
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	return mesh


func _square(v: PackedVector3Array, col: PackedColorArray, a: Vector2, side: float) -> void:
	var h: Array[float] = []
	var t: Array[float] = []
	for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
		h.append(_ground.height_at(a + c * side * 0.998 + Vector2(0.001, 0.001)))
		t.append(1.0 - smoothstep(0.05, 0.95, _ground.sample(_ground.open, a + c * side)))
	if t.max() <= 0.0:
		return
	var steep: float = h.max() - h.min()
	if (steep > 0.02 or t.min() < 1.0) and side > 0.3:
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			_square(v, col, a + c * side * 0.5, side * 0.5)
		return
	if steep > side:
		return
	var p: Array[Vector3] = [Vector3(a.x, h[0] + LIES, a.y), Vector3(a.x + side, h[1] + LIES, a.y), Vector3(a.x + side, h[2] + LIES, a.y + side), Vector3(a.x, h[3] + LIES, a.y + side)]
	for i: int in [0, 1, 2, 0, 2, 3]:
		v.append(p[i])
		col.append(Color(1, 1, 1, t[i]))


## Roots that come out from under the hall, none higher than one steps over. None where the ground is not level.
func _creep(n: Node3D, at: Vector2, size: int, turn: float, bark: Material) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = hash(at)
	var stands: Array = [[], [], []]
	var up := _ground.height_at(at)
	for i in ROOTS[size]:
		var a := turn + TAU * i / ROOTS[size] + r.randf_range(-0.3, 0.3)
		var from := r.randf_range(2.5, 3.1)
		var s := SCALE[size] * r.randf_range(0.85, 1.1)
		var way := Vector2.from_angle(a)
		if [0.0, 2.0, 4.0, 5.5].any(func(j: float) -> bool: return absf(_ground.height_at(at + way * (from + j * s)) - up) > 0.1):
			continue
		var p := at + way * from
		stands[i % 3].append(Transform3D(Basis(Vector3.UP, -a).scaled(Vector3.ONE * s), Vector3(p.x, up, p.y)))
	for k in 3:
		if stands[k].is_empty():
			continue
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = Kit.mesh(CREEP + "abc"[k])
		many.instance_count = stands[k].size()
		for i: int in stands[k].size():
			many.set_instance_transform(i, stands[k][i])
		var m := MultiMeshInstance3D.new()
		m.multimesh = many
		m.material_override = bark
		n.add_child(m)
