extends RefCounted
## Stands pieces on the land: cliffs along its outlines by rule, the rest from a list. See docs/art-maps.md.

const Kit := preload("res://view/hd/kit.gd")
const Ground := preload("res://view/ground.gd")
const Land := preload("res://view/hd/land.gd")
const Props := preload("res://view/props3d.gd")
const REGION := 24.0 # metres; what is further off is not drawn
const MODULE := 3.0
const WALLS: Array[String] = ["wall_arches", "wall_pipes", "wall_panels", "wall_fan", "wall_plain", "wall_arches", "wall_panels", "wall_pipes", "wall_plain"]
const FLAT := ["rails", "bridge"] # what one walks over

var node := Node3D.new()
var materials: Array[ShaderMaterial] = []
var placed: Array[Dictionary] = [] # {set, piece, at}, for tests
var lamps: Array[Vector3] = [] # tops of posts that are lit
var fans: Array[Vector3] = []

var _land: Land
var _rng := RandomNumberGenerator.new()
var _put := {}
var _skins := {}
var _shapes := {} # piece -> points that must keep off where one walks
var _decals: Array = []


func _init(land: Land, seed_: int) -> void:
	_land = land
	_rng.seed = seed_


func material(set_name: String) -> ShaderMaterial:
	if not _skins.has(set_name):
		if set_name == "small": # dry growth, as the maps have it already
			_skins[set_name] = ShaderMaterial.new()
			_skins[set_name].shader = load("res://view/shaders3d/prop.gdshader")
			_skins[set_name].set_shader_parameter("sway", 1.0)
		else:
			_skins[set_name] = Kit.material(set_name)
		materials.append(_skins[set_name])
	return _skins[set_name]


func put(set_name: String, piece: String, at: Transform3D, tint := Color.WHITE) -> void:
	var key := "%s|%s|%d|%d" % [set_name, piece, floori(at.origin.x / REGION), floori(at.origin.z / REGION)]
	if not _put.has(key):
		_put[key] = []
	_put[key].append([at, tint])
	placed.append({"set": set_name, "piece": piece, "at": at})


func flush() -> void:
	for key: String in _put:
		var k := key.split("|")
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = Props.make(k[1], int(k[2]) & 3) if k[0] == "small" else Kit.mesh(k[0], k[1])
		var all: Array = _put[key]
		mm.instance_count = all.size()
		for i in all.size():
			mm.set_instance_transform(i, all[i][0])
			mm.set_instance_color(i, all[i][1])
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = material(k[0])
		m.name = key.validate_node_name()
		if k[0] == "small":
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(m)
	_put.clear()


## Points of a piece above its foot; a third of them is plenty.
func shape(set_name: String, piece: String) -> PackedVector3Array:
	if not _shapes.has(piece):
		var out := PackedVector3Array()
		var m := Kit.mesh(set_name, piece)
		var v: PackedVector3Array = m.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for i in range(0, v.size(), 3):
			if v[i].y > 0.2:
				out.append(v[i])
		_shapes[piece] = out
	return _shapes[piece]


## The least room between a piece and ground one walks on; below 0 it stands on it.
func room(set_name: String, piece: String, at: Transform3D) -> float:
	var least := 99.0
	var open := _land.real.open
	for p in shape(set_name, piece):
		var q := at * p
		var flat := Vector2(q.x, q.z)
		least = minf(least, _land.real.sample(open, flat))
		if at.origin.y > -1.0: # nor on a wall over a chasm
			least = minf(least, _land.ground.sample(_land.ground.rim, flat) - 0.95)
		if least <= 0.0:
			break
	return least


static func basis_of(out: Vector2, slope := 0.0, wide := 1.0) -> Basis:
	var x := Vector3(out.y, 0, -out.x)
	return Basis((x + Vector3(0, slope, 0)) * wide, Vector3.UP, Vector3(out.x, 0, out.y))


# --- made cliffs ---

func walls() -> void:
	for l: Dictionary in _land.lines[Ground.UPPER]:
		_wall(l, false)
	for l: Dictionary in _land.lines["rim"]:
		_wall(l, true)


func _wall(l: Dictionary, over_deep: bool) -> void:
	var g := _land.ground
	var line: PackedVector2Array = l.line
	var n := line.size()
	if l.ring:
		n -= 1
	var on := PackedByteArray()
	var tops := PackedFloat32Array()
	for i in n:
		var p := line[i]
		var y := 0.0 if over_deep else g.sample(g.top[Ground.UPPER], p)
		var good := _land.ground.sample(_land.into, p) < (0.9 if over_deep else 0.25) and Rect2(-9, -9, g.size.x + 18, g.size.y + 18).has_point(p)
		if over_deep and g.sample(g.field[Ground.UPPER], p) > 0.0:
			y = Ground.HIGH
		good = good and g.sample(_land.real.open, p) > 0.4 if over_deep else good
		if not over_deep:
			good = good and y > 0.12 and g.sample(_land.real.open, p) > 0.12
		on.append(int(good))
		tops.append(y)
	var first := 0
	if l.ring and 0 in on: # begin where there is no wall
		first = Array(on).find(0)
	var i := 0
	while i < n:
		if on[(first + i) % n] == 0:
			i += 1
			continue
		var run := PackedVector2Array()
		var high := PackedFloat32Array()
		while i < n and on[(first + i) % n] == 1:
			run.append(line[(first + i) % n])
			high.append(tops[(first + i) % n])
			i += 1
		if l.ring and not 0 in on:
			run.append(run[0])
			high.append(high[0])
		if run.size() > 3:
			_modules(run, high, over_deep)


func _thin(line: PackedVector2Array, from: int, to: int, keep: Array[int], slack: float) -> void:
	var worst := 0.0
	var at := -1
	for i in range(from + 1, to):
		var d := line[i].distance_to(Geometry2D.get_closest_point_to_segment(line[i], line[from], line[to]))
		if d > worst:
			worst = d
			at = i
	if worst > slack:
		_thin(line, from, at, keep, slack)
		keep.append(at)
		_thin(line, at, to, keep, slack)


## Straight walls between bends, a post at each bend.
func _modules(run: PackedVector2Array, high: PackedFloat32Array, over_deep: bool) -> void:
	var g := _land.ground
	var keep: Array[int] = [0]
	if run[0].distance_to(run[-1]) < 0.01: # a ring has no ends to hold it
		var far := 0
		for i in run.size():
			if run[i].distance_to(run[0]) > run[far].distance_to(run[0]):
				far = i
		_thin(run, 0, far, keep, 0.32)
		keep.append(far)
		_thin(run, far, run.size() - 1, keep, 0.32)
	else:
		_thin(run, 0, run.size() - 1, keep, 0.32)
	keep.append(run.size() - 1)
	var push := 0.17 if over_deep else 0.1 # outwards, off where one walks
	var turn := _rng.randi() % WALLS.size()
	var last_post := Vector2(-99, -99)
	for k in keep.size() - 1:
		var a := run[keep[k]]
		var b := run[keep[k + 1]]
		var ya := high[keep[k]]
		var yb := high[keep[k + 1]]
		var t := (b - a).normalized()
		var out := Vector2(t.y, -t.x)
		if g.sample(g.rim if over_deep else g.field[Ground.UPPER], (a + b) / 2.0 + out * 0.5) > g.sample(g.rim if over_deep else g.field[Ground.UPPER], (a + b) / 2.0 - out * 0.5):
			out = -out
		var l := a.distance_to(b)
		var pieces: Array[String] = []
		var full := roundi(l / MODULE)
		if l < 2.2:
			for i in maxi(1, roundi(l)):
				pieces.append("short")
		else:
			for i in maxi(1, full):
				pieces.append(WALLS[turn % WALLS.size()])
				turn += 1
		var step := l / pieces.size()
		for i in pieces.size():
			var s := (i + 0.5) * step
			var c := a + t * s + out * push
			var way := t.dot(Vector2(out.y, -out.x))
			var slope := (yb - ya) / l * way
			var wide := step / (1.0 if pieces[i] == "short" else MODULE)
			var y := lerpf(ya, yb, s / l)
			put("walls", pieces[i], Transform3D(basis_of(out, slope, wide), Vector3(c.x, y, c.y)), Color(0.84, 0.91, 1.0, 0.25))
			if pieces[i] == "wall_arches" and absf(slope) < 0.05:
				lamps.append(Vector3(c.x + out.x * 0.7, y - 1.0, c.y + out.y * 0.7))
			if over_deep:
				var deep := "deep_a" if (i + k) % 3 else "deep_b"
				var many := maxi(1, roundi(step / MODULE)) if pieces[i] != "short" else 1
				put("walls", deep, Transform3D(basis_of(out, 0.0, step / MODULE), Vector3(c.x, y, c.y)), Color(1, 1, 1, 0.3))
		for e in 2:
			var p := (a if e == 0 else b) + out * push * 0.5
			if p.distance_to(last_post) < 1.3 or (e == 1 and k < keep.size() - 2):
				continue
			last_post = p
			var y := ya if e == 0 else yb
			var low := y < 0.6 and not over_deep
			var lit := (keep[k] + e) % 2 == 0 or low
			put("walls", "post_lamp" if lit else "post_plain", Transform3D(Basis.from_scale(Vector3.ONE * (0.8 if low else 1.0)), Vector3(p.x, y, p.y) - Vector3(out.x, 0, out.y) * 0.18), Color(0.88, 0.93, 1.0, 0.25))
			if lit:
				lamps.append(Vector3(p.x, y + 0.7, p.y))
			if over_deep:
				put("walls", "deep_post", Transform3D(Basis(), Vector3(p.x, y, p.y)), Color(1, 1, 1, 0.3))


# --- natural cliffs ---

func cliffs() -> void:
	for tier in 2:
		for l: Dictionary in _land.lines[Ground.ROCK if tier == 0 else "tier"]:
			var line: PackedVector2Array = l.line
			var next := 0.0
			var gone := 0.0
			var i := 0
			while i < line.size() - 1:
				gone += line[i].distance_to(line[i + 1])
				i += 1
				if gone >= next:
					next = gone + _cliff(line, i, tier)
	_boulders()


func _cliff(line: PackedVector2Array, i: int, tier: int) -> float:
	var g := _land.ground
	var p := line[i]
	if not Rect2(-12, -12, g.size.x + 24, g.size.y + 24).has_point(p):
		return 1.0
	var e := 0.8
	var way := Vector2(g.sample(_land.into, p + Vector2(e, 0)) - g.sample(_land.into, p - Vector2(e, 0)), g.sample(_land.into, p + Vector2(0, e)) - g.sample(_land.into, p - Vector2(0, e)))
	if way.length() < 0.01:
		return 1.0
	var out := -way.normalized()
	var y := g.sample(_land.base, p)
	var foot := y
	if tier == 1:
		foot = g.sample(_land.heap, p + out * 1.0) - 0.4
	if g.sample(g.rim, p + out) < 0.4: # over a chasm it goes down to the bottom
		y = -5.0
	var cap := g.sample(_land.cap, p - out * 0.5) - foot
	var kinds: Array = [["cliff_a", 2.9], ["cliff_b", 3.4], ["cliff_c", 2.6], ["cliff_d", 3.9]]
	if tier == 1:
		kinds = [["cliff_tall", 5.6], ["cliff_b", 3.4], ["cliff_d", 3.9]]
	var kind: Array = kinds[_rng.randi() % kinds.size()]
	var size := _rng.randf_range(0.82, 1.1) if tier == 0 else _rng.randf_range(1.0, 1.35)
	if y < -1.0:
		kind = ["cliff_tall", 5.6]
		size = 1.15
	elif cap < kind[1] * size:
		if cap < 1.3: # only stones fit here
			var b := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.8, 1.15)), Vector3(p.x, foot + 0.1, p.y))
			if room("rocks", "boulder_c", b) > 0.05:
				put("rocks", ["boulder_a", "boulder_c"][_rng.randi() % 2], b, _stone())
			return 1.4
		kind = kinds[2]
		size = clampf(cap / 2.6, 0.55, 1.0)
	var turn := basis_of(out.rotated(_rng.randf_range(-0.16, 0.16)))
	for step in 9:
		var at := Transform3D(turn.scaled(Vector3(size, size if y > -1.0 else 1.25, size)), Vector3(p.x, foot if y > -1.0 else y, p.y) - Vector3(out.x, 0, out.y) * (0.16 * step - 0.35))
		if room("rocks", kind[0], at) > 0.08:
			put("rocks", kind[0], at, _stone())
			return 2.5 * size
		if step == 5:
			size *= 0.72
	return 0.8


func _stone() -> Color:
	var v := _rng.randf_range(0.80, 1.05)
	var warm := _rng.randf()
	return Color(v * lerpf(0.92, 1.06, warm), v * lerpf(0.94, 0.97, warm), v * lerpf(1.02, 0.86, warm), 0.45)


func _boulders() -> void:
	var g := _land.ground
	for y in range(-10, g.size.y + 10):
		for x in range(-10, g.size.x + 10):
			var p := Vector2(x + _rng.randf(), y + _rng.randf())
			var d := g.sample(_land.into, p)
			if d < -0.35 or d > 7.0:
				continue
			var roll := _rng.randf()
			var top := g.sample(_land.heap, p) if d > 0.0 else _land.top_at(p)
			var cap := g.sample(_land.cap, p) - top
			var piece := ""
			var size := 1.0
			if d > 2.4 and roll < 0.012 and cap > 4.5:
				piece = ["spire_a", "spire_b"][_rng.randi() % 2]
				size = _rng.randf_range(0.9, 1.4)
			elif roll < (0.22 * smoothstep(0.05, 0.4, g._noise.get_noise_2d(p.x * 1.5 + 9.0, p.y * 1.5)) if d > 1.5 else 0.22):
				piece = ["boulder_a", "boulder_b", "boulder_c"][_rng.randi() % 3]
				size = (_rng.randf_range(0.8, 2.6) if d > 1.5 else _rng.randf_range(0.4, 1.1)) if d > 0.5 else _rng.randf_range(0.25, 0.5)
				size = minf(size, maxf(0.0, cap) * 0.6 + 0.2)
			else:
				continue
			var at := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * size), Vector3(p.x, top + 0.12 * size, p.y))
			if g.sample(g.rim, p) > 0.6 and room("rocks", piece, at) > 0.06:
				put("rocks", piece, at, _stone())


# --- what is listed ---

func listed(all: Array) -> void:
	for q: Dictionary in all:
		var p := Vector2(q.at[0], q.at[1])
		var y: float = q.at[2] if q.at.size() > 2 else _land.top_at(p)
		var b := Basis.from_euler(Vector3(deg_to_rad(q.get("tip", [0, 0])[0]), deg_to_rad(q.get("turn", 0.0)), deg_to_rad(q.get("tip", [0, 0])[1])))
		put(q.set, q.piece, Transform3D(b.scaled_local(Vector3.ONE * float(q.get("size", 1.0))), Vector3(p.x, y, p.y)), Color(1, 1, 1, q.get("dust", 0.6)))
		if q.piece == "lamp":
			var o := b * Vector3(0, 2.3, 0.62)
			lamps.append(Vector3(p.x, y, p.y) + o)
		if q.piece == "cooler":
			fans.append(Vector3(p.x, y + 1.25, p.y))


func rails(z: float, from: float, to: float, bridges: Array) -> void:
	var x := from
	while x < to:
		put("yard", "rails", Transform3D(Basis(Vector3.UP, PI * float(_rng.randi() % 2)), Vector3(x + 1.5, 0.0, z)), Color(1, 1, 1, 0.12))
		x += 3.0
	for q: Array in bridges:
		var n := ceili((q[2] + 16.0) / 3.5)
		for i in n:
			put("works", "bridge", Transform3D(Basis(), Vector3(q[0] - 0.3 + 3.5 * (i + 0.5), 0.0, z)), Color(1, 1, 1, 0.15))
			if i % 2 == 1:
				put("works", "pier", Transform3D(Basis(), Vector3(q[0] - 0.3 + 3.5 * i, 0.0, z)), Color(1, 1, 1, 0.3))


# --- on the ground ---

## `kind`: 0 1 15 cracks, 2 3 stains, 4 treads, 5 scorch, 6 grate, 7 hazard, 8 sigil, 9 arrow, 10 11 dust, 12 rubble, 13 rust, 14 shade
func decal(kind: int, p: Vector2, size: Vector2, turn: float, strength := 1.0) -> void:
	_decals.append([kind, p, size, turn, strength])


func decals() -> void:
	var g := _land.real
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	var q := PlaneMesh.new()
	q.size = Vector2(2, 2)
	mm.mesh = q
	mm.instance_count = _decals.size()
	var i := 0
	for d: Array in _decals:
		var p: Vector2 = d[1]
		var e := 0.5
		var n := Vector3(g.height_at(p - Vector2(e, 0)) - g.height_at(p + Vector2(e, 0)), 2.0 * e, g.height_at(p - Vector2(0, e)) - g.height_at(p + Vector2(0, e))).normalized()
		if n.y < 0.75:
			n = Vector3.UP
		var lie := Basis(Quaternion(Vector3.UP, n)) * Basis(Vector3.UP, d[3])
		mm.set_instance_transform(i, Transform3D(lie.scaled_local(Vector3(d[2].x, 1, d[2].y)), Vector3(p.x, _land.top_at(p) + 0.012 + 0.0004 * (i % 40), p.y)))
		mm.set_instance_custom_data(i, Color(d[0], d[4], 0, 0))
		i += 1
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.name = "decals"
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/hd_decal.gdshader")
	mat.set_shader_parameter("skin", Kit.texture("decals"))
	mat.set_shader_parameter("bump", Kit.texture("decals_n"))
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	materials.append(mat)
	node.add_child(m)


## Cracks, stains and stones where nothing else is told.
func litter() -> void:
	var g := _land.real
	for y in g.size.y:
		for x in g.size.x:
			var c := g.cell(x, y)
			if c != 1 and c != 2:
				continue
			var p := Vector2(x + _rng.randf(), y + _rng.randf())
			var free := true
			for v: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				free = free and g.cell(x + v.x, y + v.y) == c
			var turn := _rng.randf() * TAU
			var roll := _rng.randf()
			var lush := g._noise.get_noise_2d(p.x * 1.2 + 70.0, p.y * 1.2) * 0.6 + (0.25 if not free else 0.0)
			if c == 1 and absf(p.y - _land.look.rails[0]) > 1.8 and _rng.randf() < lush:
				for k in 1 + _rng.randi() % 3:
					var q := p + Vector2(_rng.randf_range(-0.5, 0.5), _rng.randf_range(-0.5, 0.5))
					put("small", "drytuft" if _rng.randf() < 0.8 else "scrub", Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.55, 1.0)), Vector3(q.x, g.height_at(q), q.y)), Color(0.62, 0.60, 0.55).darkened(_rng.randf() * 0.3))
			if not free:
				if roll < 0.35:
					decal(12, p, Vector2.ONE * _rng.randf_range(0.5, 1.0), turn, 0.9)
				elif roll < 0.5:
					decal(10 + _rng.randi() % 2, p, Vector2.ONE * _rng.randf_range(0.8, 1.6), turn, 0.45)
				continue
			if roll < 0.022:
				decal([0, 1, 15][_rng.randi() % 3], p, Vector2.ONE * _rng.randf_range(0.8, 1.8), turn, 0.8)
			elif roll < 0.040:
				decal(2 + _rng.randi() % 2, p, Vector2(_rng.randf_range(0.8, 2.2), _rng.randf_range(0.8, 1.6)), turn, 0.6)
			elif roll < 0.058:
				decal(12, p, Vector2.ONE * _rng.randf_range(0.4, 0.8), turn, 0.8)
			elif roll < 0.075:
				decal(10 + _rng.randi() % 2, p, Vector2.ONE * _rng.randf_range(1.2, 2.4), turn, 0.45)
			elif roll < 0.080 and c == 2:
				decal(13, p, Vector2.ONE * _rng.randf_range(0.6, 1.2), turn, 0.8)
