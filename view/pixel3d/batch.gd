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
	if "llvmpipe" in RenderingServer.get_video_adapter_name(): # drawing in software leaks between triangles: one over the foot and one under it
		v = PackedVector3Array([Vector3(0, 0.25, 0), Vector3(2, 0.25, 0), Vector3(0, 1.75, 0), Vector3(0, 0.25, 0), Vector3(2, 0.25, 0), Vector3(0, -0.25, 0)])
		return _mesh(v, PackedInt32Array([0, 1, 2, 3, 4, 5]))
	for y in 5:
		for x in 5:
			v.append(Vector3(x / 4.0, y / 4.0, 0))
			if x < 4 and y < 4:
				var i := x + y * 5
				idx.append_array([i, i + 5, i + 6, i, i + 6, i + 1])
	return _mesh(v, idx)


static func _mesh(v: PackedVector3Array, idx: PackedInt32Array) -> ArrayMesh:
	var s := []
	s.resize(Mesh.ARRAY_MAX)
	s[Mesh.ARRAY_VERTEX] = v
	s[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s)
	return m


## The ways a batch is drawn, one after the other. The stencil says what one sees at a place: 0 land, 1 the dark under
## somebody, 2 a prop, 3 a building, 4 a unit; so a unit's line in its owner's colour is only where no other body is.
const LIVE := [ # shader, order, stencil, defines
	["cast", 0, "", {}],
	["mark", -6, "read, write, compare_not_equal, 1", {"RINGS": 0}],
	["mark", -5, "read, compare_not_equal, 1", {"RINGS": 1}],
	["sprite", -4, "write, 3", {"PART": 1, "WHOM": 2}],
	["sprite", -4, "write, 4", {"PART": 1, "WHOM": 1}],
	["hidden", -3, "", {}], # before the lines: they are deep too, and it would show behind them
	["sprite", -2, "read, compare_greater_or_equal, 2", {"PART": 2}],
	["sprite", -2, "read, compare_less_or_equal, 3", {"PART": 3}],
]
const PLAIN := [ # without lines in the owner's colour: a unit is drawn once, with a line of ink
	["cast", 0, "", {}],
	["mark", -6, "read, write, compare_not_equal, 1", {"RINGS": 0}],
	["mark", -5, "read, compare_not_equal, 1", {"RINGS": 1}],
	["sprite", -4, "write, 3", {"INK": 1, "WHOM": 2}],
	["sprite", -4, "write, 4", {"INK": 1, "WHOM": 1}],
	["hidden", -3, "", {"QUIET": 1}],
]
const PROPS := [["sprite", -7, "write, 2", {}], ["cast", 0, "", {}]]
static var lines := "lines=1" in OS.get_cmdline_user_args() # round units, in their owner's colour; for units made from now on
static var strong := "rings=2" in OS.get_cmdline_user_args() # a try: rings twice as wide, the ground in them tinted
static var _made := {}


static func shader(name: String, stencil: String, defines: Dictionary) -> Shader:
	if stencil == "" and defines.is_empty():
		return load("res://view/pixel3d/%s.gdshader" % name)
	var key := name + stencil + str(defines)
	if not _made.has(key):
		var code := FileAccess.get_file_as_string("res://view/pixel3d/%s.gdshader" % name).replace('#include "', '#include "res://view/pixel3d/')
		var at := code.find(";", code.find("render_mode")) + 1
		if stencil != "":
			code = code.insert(at, "\nstencil_mode %s;" % stencil)
		for d: String in defines:
			assert("#define %s 0" % d in code)
			code = code.replace("#define %s 0" % d, "#define %s %d" % [d, defines[d]])
		if defines.get("PART", 0) > 1:
			code = code.replace(", alpha_to_coverage;", ", unshaded, depth_draw_always, shadows_disabled;")
		var s := Shader.new()
		s.code = code
		_made[key] = s
	return _made[key]


static func nodes(mm: MultiMesh, owner: Object, live: bool) -> Array:
	Atlas.open()
	var out := []
	for w: Array in ((LIVE if lines else PLAIN) if live else PROPS):
		var i := MultiMeshInstance3D.new()
		i.multimesh = mm
		var m := ShaderMaterial.new()
		m.shader = shader(w[0], w[2], w[3])
		m.render_priority = w[1]
		for map: String in Atlas.maps:
			m.set_shader_parameter(map, Atlas.maps[map])
		if w[0] == "sprite" and not live:
			m.set_shader_parameter("sway", 1.0)
		if w[0] == "mark":
			m.set_shader_parameter("strong", 1.0 if strong else 0.0)
			if owner.marks == null:
				owner.marks = m
			m.set_shader_parameter("splat_from", -Vector2.ONE * Ground.PAD - Vector2.ONE * Ground.STEP / 2.0)
			m.set_shader_parameter("splat_size", Vector2(owner.ground.w, owner.ground.h) * Ground.STEP)
			m.set_shader_parameter("heights", owner.heights)
		i.material_override = m
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if w[0] == "cast" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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
