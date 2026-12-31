extends RefCounted
## Sprites to be drawn at once: one buffer, drawn as bodies, as their shadows and as marks on the ground. What its twenty
## numbers are is written in sprite.gdshaderinc.

const Atlas := preload("res://view/pixel3d/atlas.gd")
const Ground := preload("res://view/ground.gd")
const FLOATS := 20

var a := PackedFloat32Array()
var n := 0

func _init(many: int) -> void:
	a.resize(many * FLOATS)

func add(f: Array, foot: Vector3, left: bool, team: Color, base: float, r: float, lean: float, pull: float, state: float, back: float, air := 0.0) -> void:
	if n * FLOATS >= a.size():
		a.resize(a.size() * 2)
	var i := n * FLOATS
	a[i] = f[2]
	a[i + 1] = f[4]
	a[i + 2] = r
	a[i + 3] = foot.x
	a[i + 4] = f[3]
	a[i + 5] = f[5] + f[3] - base
	a[i + 6] = lean
	a[i + 7] = foot.y
	a[i + 8] = -1.0 if left else 1.0
	a[i + 9] = air
	a[i + 10] = pull
	a[i + 11] = foot.z
	a[i + 12] = team.r
	a[i + 13] = team.g
	a[i + 14] = team.b
	a[i + 15] = team.a
	a[i + 16] = f[0]
	a[i + 17] = f[1]
	a[i + 18] = state
	a[i + 19] = back
	n += 1

func mesh() -> MultiMesh:
	a.resize(maxi(1, n) * FLOATS)
	var m := empty(maxi(1, n))
	m.buffer = a
	return m

static func empty(many: int) -> MultiMesh:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_colors = true
	m.use_custom_data = true
	m.mesh = grid()
	m.instance_count = many
	return m

static func grid() -> ArrayMesh: # one by one, in four rows of four
	var v := PackedVector3Array()
	var idx := PackedInt32Array()
	for y in 5:
		for x in 5:
			v.append(Vector3(x / 4.0, y / 4.0, 0))
			if x < 4 and y < 4:
				var i := x + y * 5
				idx.append_array([i, i + 5, i + 6, i, i + 6, i + 1])
	var s := []
	s.resize(Mesh.ARRAY_MAX)
	s[Mesh.ARRAY_VERTEX] = v
	s[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s)
	return m


## The ways a batch is drawn; if they `live`, with marks and with outlines of the small ones that are hidden.
static func nodes(mm: MultiMesh, owner: Object, live: bool) -> Array:
	Atlas.open()
	var out := []
	for shader: String in (["sprite", "cast", "mark", "hidden", "hidden"] if live else ["sprite", "cast"]):
		var i := MultiMeshInstance3D.new()
		i.multimesh = mm
		var m := ShaderMaterial.new()
		m.shader = load("res://view/pixel3d/%s.gdshader" % shader)
		m.set_shader_parameter("color_map", Atlas.color)
		m.set_shader_parameter("normal_map", Atlas.normal)
		if shader == "sprite" and not live:
			m.set_shader_parameter("sway", 1.0)
		if shader == "hidden" and out.size() == 4: # the first is for what the land hides; this one after the sprites, or they paint over it
			m.render_priority = 1
			m.set_shader_parameter("giants", 1.0)
		if shader == "mark":
			owner.marks = m
			m.set_shader_parameter("splat_from", -Vector2.ONE * Ground.PAD - Vector2.ONE * Ground.STEP / 2.0)
			m.set_shader_parameter("splat_size", Vector2(owner.ground.w, owner.ground.h) * Ground.STEP)
		i.material_override = m
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if shader == "cast" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if live:
			i.custom_aabb = AABB(Vector3(-50, -10, -50), Vector3(400, 40, 400))
		else:
			i.custom_aabb = _bounds(mm.buffer)
		owner.materials.append(m)
		out.append(i)
	return out


static func _bounds(a: PackedFloat32Array) -> AABB:
	var box := AABB(Vector3(a[3], a[7], a[11]), Vector3.ZERO)
	for i in range(0, a.size(), FLOATS):
		box = box.expand(Vector3(a[i + 3], a[i + 7], a[i + 11]))
	return box.grow(4.5)
