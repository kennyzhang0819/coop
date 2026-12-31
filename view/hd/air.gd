extends Node3D
## Light and what hangs in the air: sun, sky, lamps, smoke, gas, mist, dust, wires, fans that turn.

const Kit := preload("res://view/hd/kit.gd")
const Builder := preload("res://view/hd/builder.gd")
const Light := preload("res://view/light3d.gd")
const LAMPS := {"low": 0, "medium": 2, "high": 1} # every so manieth is a real light; none casts a shadow, and the ground has them all baked
const REACH := 4.6

static var held := -1.0 # seconds the clock of what moves stands at, for pictures
var materials: Array[ShaderMaterial] = []
var lights := 0
var light: Light
var parts := {} # what can be switched off to see what it costs

var _pours: Array = [] # {node, basis, every, stream, light, sparks}
var _loads: Array = [] # a crane and what it carries, see _carry
var _runs: Array = [] # what goes along a line, see _run
var _moving: Array = [] # [node, axis, speed, swing, basis]
var _theme := {}


func _init(b: Builder, look: Dictionary, map: Dictionary, theme: Dictionary) -> void:
	_theme = theme
	light = Light.new(look)
	add_child(light)
	_lamps(b.lamps, map, look)
	_puffs(b, look)
	_bursts(b.bursts)
	for q in b.pours:
		_pour(b, q)
	for q in b.carries:
		_carry(b, q)
	for q: Dictionary in look.get("runs", []):
		_run(b, q)
	_sparks(b.sparks + look.get("sparks", []).map(func(q: Array) -> Array: return [Vector3(q[0], q[2], q[1])] + q.slice(3)))
	if not look.has("water"):
		_mist(map, look)
	_wires(look)
	_shafts(look)
	if theme.get("motes", "") != "":
		_motes(Color(theme.motes))
	for q: Dictionary in b.moving:
		if not Kit.has(q.piece):
			continue
		var m := MeshInstance3D.new()
		m.mesh = Kit.mesh(q.piece)
		m.material_override = b.material(q.piece.get_base_dir())
		m.transform = q.at
		m.visibility_range_end = 90.0
		add_child(m)
		_moving.append([m, q.axis, q.speed, q.swing, q.at.basis, q.at.origin, q.has("slide"), q.get("phase", 0.0)])


func _process(_delta: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0 if held < 0.0 else held
	for q: Dictionary in _pours:
		var s: float = fmod(t + q.every * 0.45, q.every) / q.every # up to a third it hangs still, then tips, flows and comes back
		var tip := smoothstep(0.34, 0.48, s) * smoothstep(1.0, 0.86, s)
		var flow := smoothstep(0.44, 0.50, s) * smoothstep(0.88, 0.80, s)
		q.node.basis = q.basis * Basis(Vector3.BACK, deg_to_rad(-72.0 * tip))
		q.stream.set_shader_parameter("flow", flow)
		q.stream.set_shader_parameter("ends", smoothstep(0.76, 0.86, s))
		if q.sparks != null:
			q.sparks.set_shader_parameter("gain", flow)
		if q.light != null:
			q.light.light_energy = 1.2 + 5.0 * flow * (0.9 + 0.1 * sin(t * 13.0))
	for q: Dictionary in _loads:
		_lift(q, t)
	for q: Dictionary in _runs:
		_go(q, t)
	for q: Array in _moving:
		if q[6]: # stops a while at either end
			q[0].position = q[5] + q[1] * smoothstep(-0.75, 0.75, sin(t * q[2] + q[7])) * 2.0 - q[1]
		elif q[3] > 0.0: # there and back, so many degrees
			q[0].basis = q[4] * Basis(q[1], deg_to_rad(q[3]) * sin(t * q[2]))
		else:
			q[0].basis = q[4] * Basis(q[1], fmod(t * q[2], TAU))


func _part(name: String, n: Node3D) -> void:
	if not parts.has(name):
		parts[name] = []
	parts[name].append(n)


func _lamp(p: Vector3, c: Color, power: float, reach: float) -> OmniLight3D:
	var o := OmniLight3D.new()
	o.light_color = c
	o.light_energy = power
	o.omni_range = reach
	o.omni_attenuation = 1.4
	o.light_specular = 0.5
	o.distance_fade_enabled = true
	o.distance_fade_begin = 48.0
	o.distance_fade_length = 12.0
	o.position = p
	o.light_cull_mask = 1 # not the land
	_part("lamps", o)
	add_child(o)
	lights += 1
	return o


func _lamps(all: Array[Vector3], map: Dictionary, look: Dictionary) -> void:
	var each: int = LAMPS[Light.Quality.level]
	if each == 0:
		return
	var kept := {} # cell of 4 m
	var n := 0
	for p in all:
		var c := Vector3i((p / 4.0).floor())
		if kept.has(c):
			continue
		kept[c] = true
		n += 1
		if n % each == 0:
			_lamp(p, Color(_theme.lamp), 2.2, REACH)
	for v: Array in map.vents:
		_lamp(Vector3(v[0], 3.6, v[1]), Color(_theme.vent.light), 1.6, 4.0)
	for k in range(1, map.ore.size(), 3):
		_lamp(Vector3(map.ore[k][0], 3.0, map.ore[k][1]), Color(_theme.ore.light), 1.1, 3.6)
	for q: Array in look.get("lights", []): # x, y, height, colour, power, reach
		_lamp(Vector3(q[0], q[2], q[1]), Color(q[3]), q[4], q[5])


func _puffs(b: Builder, look: Dictionary) -> void:
	var all: Array = [] # place, custom, tone
	for q: Array in look.get("smoke", []): # x, y, height, size(, colour, rise)
		b.smokes.append([Vector3(q[0], q[2], q[1]), q[3]] + q.slice(4))
	for q: Array in b.smokes:
		var tone := Color(q[2]) if q.size() > 2 else Color(0.20, 0.17, 0.18, 0.42)
		var rise: float = q[3] if q.size() > 3 else 6.0
		for i in 12:
			all.append([q[0], Color(i / 12.0 + q[0].x * 0.013, 1.5 * rise, rise, q[1]), tone])
	_clouds(all, "puffs", 1.0)


## Steam let out all at once, then nothing for a while: [place, size, colour, metres it rises, seconds from burst to burst]
func _bursts(from: Array) -> void:
	var all: Array = []
	for q: Array in from:
		for i in 9:
			all.append([q[0], Color(q[0].x * 0.137 + q[0].z * 0.071 + i * 0.011, float(q[4]), q[3], q[1]), Color(q[2])])
	_clouds(all, "bursts", 4.0)


func _clouds(all: Array, name_: String, hurry: float) -> void:
	if all.is_empty():
		return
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
	m.name = name_
	m.custom_aabb = AABB(Vector3(-40, -10, -40), Vector3(300, 60, 300))
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/hd_puff.gdshader")
	mat.set_shader_parameter("puff", Kit.texture("puff"))
	mat.set_shader_parameter("hurry", hurry)
	m.material_override = mat
	materials.append(mat)
	_part("smoke and gas", m)
	add_child(m)


## A ladle that tips on a slow clock, what runs out of it, sparks and light where it lands.
func _pour(b: Builder, q: Dictionary) -> void:
	if not Kit.has(q.piece):
		return
	var m := MeshInstance3D.new()
	m.mesh = Kit.mesh(q.piece)
	m.material_override = b.material(q.piece.get_base_dir())
	m.transform = q.at
	add_child(m)
	var box := BoxMesh.new()
	var tall: float = q.lip.y - q.floor
	box.size = Vector3(0.34, tall, 0.26)
	var run := MeshInstance3D.new()
	run.mesh = box
	run.position = Vector3(q.lip.x, q.floor + tall / 2.0, q.lip.z)
	run.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/hd_stream.gdshader")
	mat.set_shader_parameter("tall", tall)
	mat.set_shader_parameter("grain", Kit.texture("ground_dirt"))
	run.material_override = mat
	materials.append(mat)
	add_child(run)
	var at := Vector3(q.lip.x, q.floor, q.lip.z)
	var shine: OmniLight3D = null
	if Light.Quality.level != "low":
		shine = _lamp(at + Vector3(0, 1.0, 0.8), Color("ff7a2c"), 1.2, 8.0)
		shine.light_cull_mask = 3 # the land too, as it swells
	_pours.append({"node": m, "basis": q.at.basis, "every": q.every, "stream": mat, "light": shine, "sparks": _sparks([[at, 1.0, 1.7, 0.62], [at, 0.6, 1.1, 0.47], [at, 1.3, 1.2, 0.81]])})


func _part_of(b: Builder, piece: String, at: Transform3D) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = Kit.mesh(piece)
	m.material_override = b.material(piece.get_base_dir())
	m.transform = at
	m.visibility_range_end = 90.0
	add_child(m)
	return m


## A crane that lifts its load at one end, sets it down at the other and later brings it back.
## {at, trolley, hook, load, rope: pieces, the rope 1 m long about its middle, way: metres either side, rail: height of the trolley, tall: of the load, every: seconds a trip}
func _carry(b: Builder, q: Dictionary) -> void:
	if not (Kit.has(q.trolley) and Kit.has(q.get("rope", "")) and Kit.has(q.hook) and Kit.has(q.load)):
		return
	var ropes := [_part_of(b, q.rope, q.at), _part_of(b, q.rope, q.at)]
	_loads.append({"at": q.at, "way": q.way, "rail": q.rail, "tall": q.tall, "every": q.every, "phase": q.at.origin.x * 0.37, "ropes": ropes,
		"trolley": _part_of(b, q.trolley, q.at), "hook": _part_of(b, q.hook, q.at), "load": _part_of(b, q.load, q.at)})


func _lift(q: Dictionary, t: float) -> void:
	var trip: float = t / q.every + q.phase
	var s := fmod(trip, 1.0)
	var side := 1.0 if int(trip) % 2 == 0 else -1.0
	var x: float = q.way * side * lerpf(-1.0, 1.0, smoothstep(0.40, 0.68, s))
	var high: float = q.rail - 2.6
	var up := smoothstep(0.26, 0.40, s) * smoothstep(0.84, 0.70, s) # the load, off the ground
	var drop: float = maxf(up, maxf(smoothstep(0.16, 0.02, s), smoothstep(0.88, 0.98, s))) # and the hook
	var foot: float = up * (high - q.tall)
	var hook: float = q.tall + drop * (high - q.tall)
	q.load.transform = q.at * Transform3D(Basis(), Vector3(x, foot, 0))
	q.hook.transform = q.at * Transform3D(Basis(), Vector3(x, hook, 0))
	q.trolley.transform = q.at * Transform3D(Basis(), Vector3(x, q.rail, 0))
	for i in 2:
		var from := hook + 0.7
		q.ropes[i].transform = q.at * Transform3D(Basis.from_scale(Vector3(1, q.rail + 0.5 - from, 1)), Vector3(x, (q.rail + 0.5 + from) / 2.0, 0.35 * (i * 2 - 1)))


## What goes along a line of land nobody walks on. {pieces, gap: metres between them, from, to: [x, y, height], speed: metres a second,
## back: it stops at the end and returns, trains: how many on the line, light: colour, size}
func _run(b: Builder, q: Dictionary) -> void:
	for piece: String in q.pieces:
		if not Kit.has(piece):
			return
	var from := Vector3(q.from[0], q.from[2], q.from[1])
	var to := Vector3(q.to[0], q.to[2], q.to[1])
	for n in int(q.get("trains", 1)):
		var parts: Array = []
		for piece: String in q.pieces:
			parts.append(_part_of(b, piece, Transform3D(Basis(), from)))
		var glow: OmniLight3D = _lamp(from, Color(q.light), 2.0, 5.0) if q.has("light") and Light.Quality.level != "low" else null
		_runs.append({"parts": parts, "from": from, "to": to, "gap": float(q.get("gap", 2.0)), "speed": float(q.speed), "back": q.get("back", false),
			"phase": n / float(q.get("trains", 1)) + from.x * 0.013, "size": float(q.get("size", 1.0)), "light": glow})


func _go(q: Dictionary, t: float) -> void:
	var way: Vector3 = q.to - q.from
	var long := way.length()
	var ahead := way / long
	var turn := atan2(-ahead.z, ahead.x)
	var s: float = fmod(t * q.speed / long / (2.6 if q.back else 1.0) + q.phase, 1.0)
	var along := s * long
	if q.back: # there, a rest and a turn, back, a rest and a turn
		along = long * (smoothstep(0.0, 0.38, s) - smoothstep(0.5, 0.88, s))
		turn += PI * (smoothstep(0.42, 0.47, s) + smoothstep(0.92, 0.97, s))
	for i in q.parts.size():
		q.parts[i].transform = Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * q.size), q.from + ahead * (along - i * q.gap))
	if q.light != null:
		q.light.position = q.from + ahead * (along - (q.parts.size() - 1) * q.gap / 2.0) + Vector3(0, 1.6, 0)


func _sparks(from: Array) -> ShaderMaterial:
	if from.is_empty() or Light.Quality.level == "low":
		return null
	var each := 14
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = from.size() * each
	for i in mm.instance_count:
		var q: Array = from[i / each]
		mm.set_instance_transform(i, Transform3D(Basis(), q[0]))
		mm.set_instance_custom_data(i, Color(fmod(i * 0.6180339, 1.0), q[3], q[1], q[2]))
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.custom_aabb = AABB(Vector3(-40, -10, -40), Vector3(300, 60, 300))
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/hd_spark.gdshader")
	m.material_override = mat
	materials.append(mat)
	_part("sparks", m)
	add_child(m)
	return mat


func _mist(map: Dictionary, look: Dictionary) -> void:
	# where slag lies below: a texel two metres, strongest first
	var w := int(map.size[0]) / 2 + 20
	var h := int(map.size[1]) / 2 + 20
	var glow := Image.create(w, h, false, Image.FORMAT_R8)
	for q: Array in look.get("slag", []): # x, y, reach, strength
		var r := ceili(q[2] / 2.0)
		var c := Vector2i(int(q[0]) / 2 + 10, int(q[1]) / 2 + 10)
		for y in range(maxi(0, c.y - r), mini(h, c.y + r + 1)):
			for x in range(maxi(0, c.x - r), mini(w, c.x + r + 1)):
				var k := clampf(1.0 - Vector2((x - 10) * 2 - q[0], (y - 10) * 2 - q[1]).length() / float(q[2]), 0.0, 1.0) * float(q[3])
				glow.set_pixel(x, y, Color(maxf(k, glow.get_pixel(x, y).r), 0, 0))
		if LAMPS[Light.Quality.level] > 0:
			_lamp(Vector3(q[0], -5.0, q[1]), Color(_theme.get("slag", "ff5a1e")), 5.0 * q[3], q[2] * 1.1)
	var glows := ImageTexture.create_from_image(glow)
	var waves := Kit.texture("ground_dirt")
	var sheets: Array = _theme.get("mist", []) # height, strength, colour, metres of a wave
	for q: Array in sheets.slice(0, 1 if Light.Quality.level == "low" else 3):
		var p := PlaneMesh.new()
		p.size = Vector2(map.size[0] + 60, map.size[1] + 40)
		var m := MeshInstance3D.new()
		m.mesh = p
		m.position = Vector3(map.size[0] / 2.0, q[0], map.size[1] / 2.0)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat := ShaderMaterial.new()
		mat.shader = load("res://view/shaders3d/hd_mist.gdshader")
		mat.set_shader_parameter("waves", waves)
		mat.set_shader_parameter("tone", Color(q[2]))
		mat.set_shader_parameter("strength", q[1])
		mat.set_shader_parameter("span", q[3])
		mat.set_shader_parameter("glows", glows)
		mat.set_shader_parameter("slag", Color(_theme.get("slag", "ff5a1e")))
		mat.set_shader_parameter("glow_size", Vector2(w, h) * 2.0)
		m.material_override = mat
		materials.append(mat)
		_part("mist", m)
		add_child(m)


func _wires(look: Dictionary) -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var runs: Array = look.get("wires", []) # each a row of masts: [x, y, height of the ground]
	if runs.is_empty():
		return
	for w: Array in runs:
		for i in w.size() - 1:
			var a := Vector3(w[i][0], w[i][2], w[i][1])
			var b := Vector3(w[i + 1][0], w[i + 1][2], w[i + 1][1])
			var side := (b - a).cross(Vector3.UP).normalized()
			for o: Vector2 in _theme.wires.map(func(q: Array) -> Vector2: return Vector2(q[0], q[1])):
				var last := Vector3.ZERO
				for k in 15:
					var t := k / 14.0
					var p := a.lerp(b, t) + side * o.x + Vector3(0, o.y - 5.2 * t * (1.0 - t), 0)
					if k > 0:
						for r: Vector3 in [side * 0.022, Vector3(0, 0.022, 0)]:
							for v: Vector3 in [last - r, last + r, p + r, last - r, p + r, p - r]:
								s.set_color(Color(0.3, 0.3, 0.34))
								s.add_vertex(v)
					last = p
	s.generate_normals()
	var m := MeshInstance3D.new()
	m.mesh = s.commit()
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/prop.gdshader")
	m.material_override = mat
	materials.append(mat)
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


## They go with the camera: the shader wraps them round it.
func _motes(tone: Color) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = 220
	for i in mm.instance_count:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(rng.randf() * 48.0, rng.randf_range(0.6, 7.0), rng.randf() * 48.0)))
		mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), 0))
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-40, -2, -40), Vector3(300, 14, 300))
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/hd_mote.gdshader")
	mat.set_shader_parameter("tone", tone)
	m.material_override = mat
	_part("motes", m)
	materials.append(mat)
	add_child(m)
