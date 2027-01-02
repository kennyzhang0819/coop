extends RefCounted
## Stands pieces on the land along its outlines: what view/hd_painted/builder.gd stands on.
## A piece is named by its file and its own name: "painted/rocks/wall_a". See docs/land.md.

const Kit := preload("res://view/hd/kit.gd")
const Ground := preload("res://view/ground.gd")
const Land := preload("res://view/hd/land.gd")
const REGION := 24.0 # metres; what is further off is not drawn

var node := Node3D.new()
var materials: Array[ShaderMaterial] = []
var placed: Array[Dictionary] = [] # {set, piece, at}, for tests
var lamps: Array[Vector3] = [] # tops of posts that are lit

var theme := {}
var missing := {} # pieces of a plan that nobody has made yet
var _land: Land
var _rng := RandomNumberGenerator.new()
var _put := {}
var _skins := {}
var _shapes := {} # piece -> points that must keep off where one walks


func _init(land: Land, t: Dictionary, seed_: int) -> void:
	_land = land
	theme = t
	_rng.seed = seed_


func material(set_name: String) -> ShaderMaterial:
	if not _skins.has(set_name):
		var m := Kit.material(set_name)
		_skins[set_name] = m
		materials.append(m)
	return _skins[set_name]


func put(piece: String, at: Transform3D, tint := Color.WHITE) -> void:
	if not Kit.has(piece):
		if not missing.has(piece):
			push_warning("no piece " + piece)
		missing[piece] = true
		return
	var key := "%s|%d|%d" % [piece, floori(at.origin.x / REGION), floori(at.origin.z / REGION)]
	if not _put.has(key):
		_put[key] = []
	_put[key].append([at, tint])
	placed.append({"piece": piece, "at": at})


func flush() -> void:
	for key: String in _put:
		var k := key.split("|")
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = Kit.mesh(k[0])
		var all: Array = _put[key]
		mm.instance_count = all.size()
		for i in all.size():
			mm.set_instance_transform(i, all[i][0])
			mm.set_instance_color(i, all[i][1])
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = material(k[0].get_base_dir())
		m.name = key.validate_node_name()
		if k[0] in theme.get("growth", []) or mm.mesh.get_aabb().size.y < 0.5: # what is low throws none
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(m)
	_put.clear()


## Points of a piece above its foot; a third of them is plenty.
func shape(piece: String) -> PackedVector3Array:
	if not _shapes.has(piece):
		var out := PackedVector3Array()
		if Kit.has(piece):
			var v: PackedVector3Array = Kit.mesh(piece).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			for i in range(0, v.size(), 2):
				if v[i].y > 0.2 or piece.get_file().begins_with("wall_") or piece.ends_with("/short"): # a wall hangs from its edge
					out.append(v[i])
		_shapes[piece] = out
	return _shapes[piece]


## The least room between a piece and ground one walks on; below 0 it stands on it.
func room(piece: String, at: Transform3D) -> float:
	var least := 99.0
	var open := _land.real.open
	for p in shape(piece):
		var q := at * p
		var flat := Vector2(q.x, q.z)
		least = minf(least, _land.real.sample(open, flat))
		if at.origin.y > -1.0: # nor on a wall over a chasm
			least = minf(least, _land.ground.sample(_land.ground.rim, flat) - 0.95)
		if least <= 0.0:
			break
	return least


## Puts a part of a wall, flatter if it would stand where one walks, or not at all.
func _slim(piece: String, at: Transform3D, tint: Color) -> bool:
	var g := _land.real
	for flat: float in [1.0, 0.7, 0.45]:
		var here := Transform3D(at.basis * Basis.from_scale(Vector3(1, 1, flat)), at.origin)
		var over := false
		for v in shape(piece):
			var q := here * v
			var c := Vector2i(floori(q.x), floori(q.z))
			if g.cell(c.x, c.y) != 0 and minf(minf(q.x - c.x, c.x + 1 - q.x), minf(q.z - c.y, c.y + 1 - q.z)) > 0.11 and q.y > g.height_at(Vector2(q.x, q.z)) + 0.34:
				over = true
				break
		if not over:
			put(piece, here, tint)
			return true
	return false


static func basis_of(out: Vector2, slope := 0.0, wide := 1.0) -> Basis:
	var x := Vector3(out.y, 0, -out.x)
	return Basis((x + Vector3(0, slope, 0)) * wide, Vector3.UP, Vector3(out.x, 0, out.y))


# --- made cliffs ---

## Straight walls along high ground and chasms; the painted builder stands rock where a theme has no walls.
func edges() -> void:
	for l: Dictionary in _land.lines[Ground.UPPER]:
		_wall(l, false)
	for l: Dictionary in _land.lines["rim"]:
		_wall(l, true)


func _wall(l: Dictionary, over_deep: bool) -> void:
	for r: Array in _runs(l, over_deep):
		_modules(r[0], r[1], over_deep)


## The parts of an outline that want a cliff, with the height of its top.
func _runs(l: Dictionary, over_deep: bool) -> Array:
	var out: Array = []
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
			out.append([run, high])
	return out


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


## The modules for a place: a district of the plan may have its own.
func _kinds(p: Vector2, rule: Dictionary) -> Array:
	for d: Dictionary in _land.look.get("districts", []):
		if p.x >= d.box[0] and p.y >= d.box[1] and p.x < d.box[2] and p.y < d.box[3]:
			return d.modules
	return rule.modules


## Straight walls between bends, a post at each bend.
func _modules(run: PackedVector2Array, high: PackedFloat32Array, over_deep: bool) -> void:
	var g := _land.ground
	var slack: float = (theme.edges.rim if over_deep else theme.edges.upper).get("slack", 0.32) # metres a wall may leave its outline
	var keep: Array[int] = [0]
	if run[0].distance_to(run[-1]) < 0.01: # a ring has no ends to hold it
		var far := 0
		for i in run.size():
			if run[i].distance_to(run[0]) > run[far].distance_to(run[0]):
				far = i
		_thin(run, 0, far, keep, slack)
		keep.append(far)
		_thin(run, far, run.size() - 1, keep, slack)
	else:
		_thin(run, 0, run.size() - 1, keep, slack)
	keep.append(run.size() - 1)
	var rule: Dictionary = theme.edges.rim if over_deep else theme.edges.upper
	var module: float = rule.get("length", 3.0)
	var depth: float = rule.get("depth", 1.0) # under 1 it is flattened, where cliffs are a cell wide
	var push: float = rule.get("push", 0.17 if over_deep else 0.1) # outwards, off where one walks
	var turn := _rng.randi() % 97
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
		var full := roundi(l / module)
		if l < 2.2:
			for i in maxi(1, roundi(l)):
				pieces.append(rule.short)
		else:
			for i in maxi(1, full):
				var kinds := _kinds((a + b) / 2.0, rule)
				pieces.append(kinds[turn % kinds.size()])
				turn += 1
		var step := l / pieces.size()
		for i in pieces.size():
			var s := (i + 0.5) * step
			var c := a + t * s + out * push
			var way := t.dot(Vector2(out.y, -out.x))
			var slope := (yb - ya) / l * way
			var wide := step / (1.0 if pieces[i] == rule.short else module)
			var y := lerpf(ya, yb, s / l)
			_slim(pieces[i], Transform3D(basis_of(out, slope, wide) * Basis.from_scale(Vector3(1, 1, depth)), Vector3(c.x, y, c.y)), Color(0.84, 0.91, 1.0, 0.25))
			if pieces[i] in rule.get("lit", []) and absf(slope) < 0.05:
				lamps.append(Vector3(c.x + out.x * 0.7, y - 1.0, c.y + out.y * 0.7))
			if over_deep and rule.has("deep"):
				put(rule.deep[(i + k) % rule.deep.size()], Transform3D(basis_of(out, 0.0, step / module), Vector3(c.x, y, c.y)), Color(1, 1, 1, 0.3))
		if not rule.has("posts"):
			continue
		for e in 2:
			var p := (a if e == 0 else b) + out * push * 0.5
			if p.distance_to(last_post) < 1.3 or (e == 1 and k < keep.size() - 2):
				continue
			last_post = p
			var y := ya if e == 0 else yb
			var low := y < 0.6 and not over_deep
			var lit := (keep[k] + e) % 2 == 0 or low
			lit = _slim(rule.posts[0 if lit else 1], Transform3D(Basis.from_scale(Vector3(depth, 1, depth) * (0.8 if low else 1.0)), Vector3(p.x, y, p.y) - Vector3(out.x, 0, out.y) * 0.18 * depth), Color(0.88, 0.93, 1.0, 0.25)) and lit
			if lit:
				lamps.append(Vector3(p.x, y + 0.7, p.y))
			if over_deep and rule.has("deep_post"):
				put(rule.deep_post, Transform3D(Basis(), Vector3(p.x, y, p.y)), Color(1, 1, 1, 0.3))


# --- natural cliffs ---


## Chunks round the rock nobody walks on, in two tiers.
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


# --- what is listed ---


# --- on the ground ---


## One piece, and how far it is to the next: view/hd_painted/builder.gd.
func _cliff(_line: PackedVector2Array, _i: int, _tier: int) -> float:
	return 99.0
