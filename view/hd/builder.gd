extends RefCounted
## Stands pieces on the land: cliffs along its outlines by the rules of a theme, the rest from the plan of a map.
## A piece is named by its file and its own name: "walls/wall_fan", "moor/rocks/cliff_a". See docs/art-maps.md.

const Kit := preload("res://view/hd/kit.gd")
const Ground := preload("res://view/ground.gd")
const Land := preload("res://view/hd/land.gd")
const REGION := 24.0 # metres; what is further off is not drawn

var node := Node3D.new()
var materials: Array[ShaderMaterial] = []
var placed: Array[Dictionary] = [] # {set, piece, at}, for tests
var lamps: Array[Vector3] = [] # tops of posts that are lit
var moving: Array[Dictionary] = [] # what turns or swings: {piece, at, axis, speed, swing}
var smokes: Array = [] # [place, size(, colour, rise)]
var pours: Array[Dictionary] = []
var carries: Array[Dictionary] = []
var bursts: Array = [] # [place, size, colour, rise, every]
var sparks: Array = [] # [place, how high, how wide, seconds]
var _groups := {}

var theme := {}
var missing := {} # pieces of a plan that nobody has made yet
var _taken := {} # cell of 4 m -> [place, radius] of what the plan put there
var _land: Land
var _rng := RandomNumberGenerator.new()
var _put := {}
var _skins := {}
var _shapes := {} # piece -> points that must keep off where one walks
var _decals: Array = []


func _init(land: Land, t: Dictionary, seed_: int) -> void:
	_land = land
	theme = t
	_rng.seed = seed_


func material(set_name: String) -> ShaderMaterial:
	if not _skins.has(set_name):
		var m := Kit.material(set_name)
		for k: String in theme.get("piece_look", {}): # dust, haze, sinks_from, sinks_to, glow
			var v: Variant = theme.piece_look[k]
			m.set_shader_parameter(k, Color(v) if v is String else v)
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
				if v[i].y > 0.2 or piece.get_base_dir().get_file().begins_with("walls"): # a wall hangs from its edge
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
			var acts: Dictionary = theme.get("acts", {}).get(piece, {})
			if acts.has("sparks"):
				sparks.append([here * Vector3(acts.sparks[0], acts.sparks[1], acts.sparks[2])] + acts.sparks.slice(3))
			if acts.has("burst"):
				bursts.append([here * Vector3(acts.burst[0], acts.burst[1], acts.burst[2])] + acts.burst.slice(3))
			return true
	return false


## How far a piece reaches over the line of sight to ground one walks on north of it.
func hides(piece: String, at: Transform3D) -> float:
	var most := -99.0
	for p in shape(piece):
		var q := at * p
		most = maxf(most, q.y - _land.ground.sample(_land.cap, Vector2(q.x, q.z)))
	return most


static func basis_of(out: Vector2, slope := 0.0, wide := 1.0) -> Basis:
	var x := Vector3(out.y, 0, -out.x)
	return Basis((x + Vector3(0, slope, 0)) * wide, Vector3.UP, Vector3(out.x, 0, out.y))


# --- made cliffs ---

## Builds along the three outlines as the theme says: "walls", "cliffs", "bank" or "none".
func edges() -> void:
	var e: Dictionary = theme.edges
	for name: String in ["upper", "rim"]:
		var rule: Dictionary = e[name]
		for l: Dictionary in _land.lines[Ground.UPPER if name == "upper" else "rim"]:
			if rule.style == "walls":
				_wall(l, name == "rim")
			elif rule.style == "cliffs":
				for r: Array in _runs(l, name == "rim"):
					_natural(r[0], r[1], rule, name == "rim")
	if e.rock.style == "cliffs":
		cliffs()
	_boulders()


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

## Chunks along a cliff of a given top, made as high as it is. Pieces: [name, height].
func _natural(line: PackedVector2Array, tops: PackedFloat32Array, rule: Dictionary, over_deep: bool) -> void:
	var g := _land.ground
	var field := g.rim if over_deep else g.field[Ground.UPPER]
	var next := 0.0
	var gone := 0.0
	for i in range(1, line.size()):
		gone += line[i].distance_to(line[i - 1])
		if gone < next or tops[i] < 0.35:
			continue
		var p := line[i]
		var t := (line[mini(i + 2, line.size() - 1)] - line[maxi(i - 2, 0)]).normalized()
		var out := Vector2(t.y, -t.x)
		if g.sample(field, p + out * 0.5) > g.sample(field, p - out * 0.5):
			out = -out
		var kind: Array = rule.pieces[_rng.randi() % rule.pieces.size()]
		var tall := tops[i] + (float(rule.get("fall", 5.0)) if over_deep else 0.0) + 0.12
		var wide: float = rule.get("size", 0.72) * _rng.randf_range(0.9, 1.12)
		var turn := basis_of(out.rotated(_rng.randf_range(-0.12, 0.12)))
		var step := 0.5
		for go in 8: # back into the cliff until it is off the ground one walks on
			var at := Transform3D(turn * Basis.from_scale(Vector3(wide, tall / float(kind[1]), wide * float(rule.get("depth", 0.7)))), Vector3(p.x, tops[i] - tall, p.y) + Vector3(out.x, 0, out.y) * (0.45 - 0.12 * go))
			var over := 0.0
			for v in shape(kind[0]):
				var q := at * v
				if _land.real.sample(_land.real.open, Vector2(q.x, q.z)) <= 0.0:
					over = maxf(over, q.y - _land.real.height_at(Vector2(q.x, q.z)))
			if over < 0.3:
				put(kind[0], at, _stone())
				step = float(rule.get("step", 2.4)) * wide
				break
		next = gone + step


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


func _cliff(line: PackedVector2Array, i: int, tier: int) -> float:
	var g := _land.ground
	var rule: Dictionary = theme.edges.rock
	var p := line[i]
	if not Rect2(-12, -12, g.size.x + 24, g.size.y + 24).has_point(p):
		return 1.0
	var e := 0.8
	var way := Vector2(g.sample(_land.into, p + Vector2(e, 0)) - g.sample(_land.into, p - Vector2(e, 0)), g.sample(_land.into, p + Vector2(0, e)) - g.sample(_land.into, p - Vector2(0, e)))
	if way.length() < 0.01:
		return 1.0
	var out := -way.normalized()
	var foot := g.sample(_land.base, p)
	if tier == 1:
		foot = g.sample(_land.heap, p + out * 1.0) - 0.4
	var cap := g.sample(_land.cap, p - out * 0.5) - foot
	var kinds: Array = rule.pieces if tier == 0 else rule.get("upper", rule.pieces)
	var kind: Array = kinds[_rng.randi() % kinds.size()]
	var size := (_rng.randf_range(0.82, 1.1) if tier == 0 else _rng.randf_range(1.0, 1.35)) * float(rule.get("size", 1.0))
	if cap < kind[1] * size:
		if cap < 1.3: # only stones fit here
			var b := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.8, 1.15)), Vector3(p.x, foot + 0.1, p.y))
			var stone: String = rule.stones[_rng.randi() % rule.stones.size()]
			if room(stone, b) > 0.05:
				put(stone, b, _stone())
			return 1.4
		kind = rule.pieces.reduce(func(a: Array, b: Array) -> Array: return a if a[1] < b[1] else b)
		size = clampf(cap / float(kind[1]), 0.55, 1.0)
	var turn := basis_of(out.rotated(_rng.randf_range(-0.16, 0.16)))
	for step in 9:
		var at := Transform3D(turn.scaled(Vector3.ONE * size), Vector3(p.x, foot, p.y) - Vector3(out.x, 0, out.y) * (0.16 * step - 0.35))
		if room(kind[0], at) > 0.08:
			put(kind[0], at, _stone())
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
	var rule: Dictionary = theme.edges.rock
	var stones: Array = rule.get("stones", [])
	var tall: Array = rule.get("spires", []) # what stands up here and there: spires, trees
	if stones.is_empty():
		return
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
			if not tall.is_empty() and d > float(rule.get("spires_from", 2.4)) and roll < float(rule.get("spires_many", 0.012)) and cap > 4.5:
				piece = tall[_rng.randi() % tall.size()]
				size = _rng.randf_range(0.9, 1.4)
			elif roll < float(rule.get("stones_many", 0.22)) * (smoothstep(0.05, 0.4, g._noise.get_noise_2d(p.x * 1.5 + 9.0, p.y * 1.5)) if d > 1.5 else 1.0):
				piece = stones[_rng.randi() % stones.size()]
				size = (_rng.randf_range(0.8, 2.6) if d > 1.5 else _rng.randf_range(0.4, 1.1)) if d > 0.5 else _rng.randf_range(0.25, 0.5)
				size = minf(size, maxf(0.0, cap) * 0.6 + 0.2)
			else:
				continue
			var at := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * size), Vector3(p.x, top + 0.12 * size, p.y))
			if g.sample(g.rim, p) > 0.6 and room(piece, at) > 0.06:
				put(piece, at, _stone())


# --- what is listed ---

## Each {piece, at: [x, y(, height)], turn, tip: [x, z], size, dust} or {group, at, turn, size}: a group of the theme or plan.
func listed(all: Array) -> void:
	for q: Dictionary in all:
		var p := Vector2(q.at[0], q.at[1])
		var y: float = q.at[2] if q.at.size() > 2 else _land.top_at(p)
		_stand(q, Transform3D(Basis(Vector3.UP, 0.0), Vector3(p.x, y, p.y)))


func _stand(q: Dictionary, at: Transform3D) -> void:
	var tip: Array = q.get("tip", [0, 0])
	var b := at.basis * Basis.from_euler(Vector3(deg_to_rad(tip[0]), deg_to_rad(q.get("turn", 0.0)), deg_to_rad(tip[1]))).scaled_local(Vector3.ONE * float(q.get("size", 1.0)))
	var here := Transform3D(b, at.origin)
	if q.has("group"):
		for m: Dictionary in groups()[q.group]:
			var o := here * Vector3(m.at[0], m.at[2] if m.at.size() > 2 else 0.0, m.at[1])
			_stand(m, Transform3D(here.basis, o))
		return
	var r := 0.0
	for v in shape(q.piece):
		r = maxf(r, Vector2(v.x, v.z).length())
	_take(Vector2(at.origin.x, at.origin.z), r * here.basis.get_scale().x)
	put(q.piece, here, Color(1, 1, 1, q.get("dust", 0.6)))
	var acts: Dictionary = theme.get("acts", {}).get(q.piece, {}) # what a piece does wherever it stands
	if acts.has("lamp"):
		lamps.append(here * _v3(acts.lamp))
	if acts.has("turns"): # {piece, at, axis, speed}
		moving.append({"piece": acts.turns.piece, "at": here * Transform3D(Basis(), _v3(acts.turns.at)), "axis": _v3(acts.turns.get("axis", [0, 1, 0])), "speed": float(acts.turns.get("speed", 2.4)), "swing": float(acts.turns.get("swing", 0.0))})
	if acts.has("pours"): # {piece, at: its axle, lip: where it flows from, floor: how high it lands, every: seconds}
		pours.append({"piece": acts.pours.piece, "at": here * Transform3D(Basis(), _v3(acts.pours.at)), "lip": here * _v3(acts.pours.lip), "floor": at.origin.y + float(acts.pours.floor), "every": float(acts.pours.get("every", 14.0))})
	if acts.has("slides"): # {parts: [[piece, place], ...], way: [x, y, z] in metres either side, speed}
		for s: Array in acts.slides.parts:
			moving.append({"piece": s[0], "at": here * Transform3D(Basis(), _v3(s[1])), "axis": here.basis * _v3(acts.slides.way), "speed": float(acts.slides.get("speed", 0.2)), "slide": true, "swing": 0.0, "phase": at.origin.x})
	if acts.has("sparks"): # [x, up, z, how high, how wide, seconds from burst to burst]
		sparks.append([here * Vector3(acts.sparks[0], acts.sparks[1], acts.sparks[2])] + acts.sparks.slice(3))
	if acts.has("burst"): # [x, up, z, size, colour, rise, seconds from burst to burst]
		bursts.append([here * Vector3(acts.burst[0], acts.burst[1], acts.burst[2])] + acts.burst.slice(3))
	if acts.has("carries"): # {trolley, hook, load, rope: pieces, way: metres either side, rail: height of the trolley, tall: of the load, every: seconds a trip}
		var c: Dictionary = acts.carries.duplicate()
		c["at"] = here
		carries.append(c)
	if acts.has("smoke"): # [x, up, z, size(, colour, rise)]
		var s: Array = acts.smoke
		smokes.append([here * Vector3(s[0], s[1], s[2]), float(s[3]) * here.basis.get_scale().x] + s.slice(4))


static func _v3(a: Array) -> Vector3: # as in a file: right, up, towards the camera
	return Vector3(a[0], a[1], a[2])


func groups() -> Dictionary:
	if _groups.is_empty():
		_groups = theme.get("groups", {}).duplicate()
		_groups.merge(_land.look.get("groups", {}), true)
	return _groups


func keep_free(p: Vector2, r: float) -> void:
	_take(p, r)


func _take(p: Vector2, r: float) -> void:
	var c := Vector2i((p / 4.0).floor())
	if not _taken.has(c):
		_taken[c] = []
	_taken[c].append([p, r])


func _free(p: Vector2, r: float) -> bool:
	var c := Vector2i((p / 4.0).floor())
	for y in range(c.y - 3, c.y + 4):
		for x in range(c.x - 3, c.x + 4):
			for q: Array in _taken.get(Vector2i(x, y), []):
				if p.distance_to(q[0]) < (r + float(q[1])) * 0.85:
					return false
	return true


## Fills land nobody walks on: {region: a name of the map's scenery, or box, pieces or groups: [...], many, size: [from, to],
## turn: degrees between two ways it may look, 0 for any, edge: least metres from where one walks}.
func scatter(all: Array) -> void:
	var g := _land.ground
	for f: Dictionary in all:
		var box: Array = f.get("box", [])
		if f.has("region"):
			for s: Dictionary in _land.look.map.scenery:
				if s.name == f.region:
					box = s.box
		assert(not box.is_empty(), "nowhere to fill: " + str(f))
		var left := int(f.many)
		for go in int(f.many) * 14:
			if left == 0:
				break
			var p := Vector2(_rng.randf_range(box[0], box[2]), _rng.randf_range(box[1], box[3]))
			if _land.real.sample(_land.real.open, p) < float(f.get("edge", 0.4)) or g.sample(g.rim, p) < 1.2:
				continue
			var size := _rng.randf_range(f.get("size", [1, 1])[0], f.get("size", [1, 1])[1])
			var turn: float = _rng.randf() * 360.0 if float(f.get("turn", 90)) == 0.0 else float(f.get("turn", 90)) * (_rng.randi() % 8) + _rng.randf_range(-4, 4)
			var y := _land.top_at(p) - float(f.get("sink", 0.05))
			var b := Basis(Vector3.UP, deg_to_rad(turn)).scaled(Vector3.ONE * size)
			var parts: Array = [] # [piece, place]
			if f.has("groups"):
				var name: String = f.groups[_rng.randi() % f.groups.size()]
				_parts(name, Transform3D(b, Vector3(p.x, y, p.y)), parts)
				if not _fits(parts):
					continue
				_stand({"group": name, "at": [0, 0], "turn": turn, "size": size}, Transform3D(Basis(), Vector3(p.x, y, p.y)))
			else:
				var piece: String = f.pieces[_rng.randi() % f.pieces.size()]
				if not _fits([[piece, Transform3D(b, Vector3(p.x, y, p.y))]]):
					continue
				_stand({"piece": piece, "at": [0, 0], "turn": turn, "size": size, "dust": f.get("dust", 0.6)}, Transform3D(Basis(), Vector3(p.x, y, p.y)))
			left -= 1


func _parts(group: String, at: Transform3D, out: Array) -> void:
	for m: Dictionary in groups()[group]:
		var here := at * Transform3D(Basis(Vector3.UP, deg_to_rad(m.get("turn", 0.0))).scaled(Vector3.ONE * float(m.get("size", 1.0))), Vector3(m.at[0], m.at[2] if m.at.size() > 2 else 0.0, m.at[1]))
		if m.has("group"):
			_parts(m.group, here, out)
		else:
			out.append([m.piece, here])


func _fits(parts: Array) -> bool:
	for q: Array in parts:
		var at: Transform3D = q[1]
		var r := 0.0
		for v in shape(q[0]):
			r = maxf(r, Vector2(v.x, v.z).length())
		if not _free(Vector2(at.origin.x, at.origin.z), r * at.basis.get_scale().x) or room(q[0], at) < 0.1 or hides(q[0], at) > 0.3:
			return false
	return true


## Tracks along x at each of `zs`; what the plan calls a bridge gets a deck and piers.
func rails(zs: Array, from: float, to: float) -> void:
	for z: float in zs:
		var x := from
		while x < to:
			put(theme.rails, Transform3D(Basis(Vector3.UP, PI * float(_rng.randi() % 2)), Vector3(x + 1.5, 0.0, z)), Color(1, 1, 1, 0.12))
			x += 3.0


## {box: [x, y, wide, long], deck, length: metres of a module, wide: that it was made for, pier, every, along: "x" or "y"}
func bridges(all: Array) -> void:
	for d: Dictionary in all:
		var q: Array = d.box
		var along_x: bool = d.get("along", "x") == "x"
		var l: float = q[2] if along_x else q[3]
		var w: float = q[3] if along_x else q[2]
		var more: float = d.get("beyond", 0.0) # goes on past the map
		var n := ceili((l + more) / float(d.length))
		var step := (l + more) / n
		var turn := Basis() if along_x else Basis(Vector3.UP, PI / 2.0)
		var mid := Vector2(q[0], q[1] + w / 2.0) if along_x else Vector2(q[0] + w / 2.0, q[1])
		for i in n:
			var p := mid + (Vector2.RIGHT if along_x else Vector2.DOWN) * step * (i + 0.5)
			var deck: Variant = d.deck # one piece, or several by turns
			var about := Basis(Vector3.UP, PI if deck is Array and i / 2 % 2 == 1 else 0.0)
			put(deck if deck is String else deck[(i * 5 + int(q[0])) % deck.size()], Transform3D(turn * about * Basis.from_scale(Vector3(step / float(d.length), 1, w / float(d.wide))), Vector3(p.x, 0, p.y)), Color(1, 1, 1, 0.15))
			if d.has("pier") and i % int(d.get("every", 2)) == 1:
				var o := mid + (Vector2.RIGHT if along_x else Vector2.DOWN) * step * i
				put(d.pier, Transform3D(turn * Basis.from_scale(Vector3(1, 1, w / float(d.wide))), Vector3(o.x, 0, o.y)), Color(1, 1, 1, 0.3))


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
	mat.set_shader_parameter("skin", Kit.texture(theme.get("decals", "decals")))
	mat.set_shader_parameter("bump", Kit.texture(theme.get("decals", "decals") + "_n"))
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	materials.append(mat)
	node.add_child(m)


func _by_rails(p: Vector2) -> bool:
	return _land.look.get("rails", []).any(func(z: float) -> bool: return absf(p.y - z) < 1.8)


## Tracks of wheels where people go, turned the way they go.
func treads() -> void:
	for path: PackedVector2Array in _land.trails:
		var i := 6
		while i < path.size() - 6:
			var way := path[mini(i + 2, path.size() - 1)] - path[maxi(i - 2, 0)]
			var p := path[i] + way.orthogonal().normalized() * _rng.randf_range(-0.9, 0.9)
			if _rng.randf() < 0.62 and _land.ground.cell(floori(p.x), floori(p.y)) != 0 and not _by_rails(p):
				decal(4, p, Vector2(1.05, 2.3), -way.angle() + PI / 2.0 + _rng.randf_range(-0.09, 0.09), _rng.randf_range(0.35, 0.85))
			i += 3 + _rng.randi() % 4


## Cracks, stains and stones where nothing else is told.
func litter() -> void:
	var g := _land.real
	var much: float = theme.get("litter", 1.0)
	for y in g.size.y:
		for x in g.size.x:
			var c := g.cell(x, y)
			if (c != 1 and c != 2) or _land.ground.cell(x, y) == 0: # nor on bridges
				continue
			var p := Vector2(x + _rng.randf(), y + _rng.randf())
			var free := true
			for v: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				free = free and g.cell(x + v.x, y + v.y) == c
			var turn := _rng.randf() * TAU
			var roll := _rng.randf() / maxf(0.01, much)
			var lush := g._noise.get_noise_2d(p.x * 1.2 + 70.0, p.y * 1.2) * 0.6 + (0.25 if not free else 0.0)
			var grown: Array = theme.get("growth", [])
			if not grown.is_empty() and (c == 1 or theme.get("growth_high", false)) and not _by_rails(p) and _rng.randf() < lush * float(theme.get("growth_many", 0.34)):
				for k in 1 + _rng.randi() % 3:
					var q := p + Vector2(_rng.randf_range(-0.5, 0.5), _rng.randf_range(-0.5, 0.5))
					put(grown[_rng.randi() % grown.size()], Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.55, 1.0)), Vector3(q.x, g.height_at(q), q.y)), Color(1, 1, 1, 0.0).darkened(_rng.randf() * 0.2))
			if not free:
				if roll < (0.10 if Kit.smooth else 0.22):
					decal(12, p, Vector2.ONE * _rng.randf_range(0.5, 1.0), turn, 0.6)
				elif roll < 0.4 and not Kit.smooth:
					decal(10 + _rng.randi() % 2, p, Vector2.ONE * _rng.randf_range(0.8, 1.6), turn, 0.45)
				continue
			if Kit.smooth and roll >= 0.006: # few marks, each plain to see
				continue
			if roll < 0.022:
				decal([0, 1, 15][_rng.randi() % 3], p, Vector2.ONE * _rng.randf_range(0.8, 1.8), turn, 0.45 if Kit.smooth else 0.7)
			elif roll < 0.040:
				decal(2 + _rng.randi() % 2, p, Vector2(_rng.randf_range(0.8, 2.2), _rng.randf_range(0.8, 1.6)), turn, 0.6)
			elif roll < 0.058:
				decal(12, p, Vector2.ONE * _rng.randf_range(0.4, 0.8), turn, 0.5)
			elif roll < 0.075:
				decal(10 + _rng.randi() % 2, p, Vector2.ONE * _rng.randf_range(1.2, 2.4), turn, 0.45)
			elif roll < 0.080 and c == 2:
				decal(13, p, Vector2.ONE * _rng.randf_range(0.6, 1.2), turn, 0.8)
