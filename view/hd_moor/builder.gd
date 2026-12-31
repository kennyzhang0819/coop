extends "res://view/hd/builder.gd"
## Stands the moor's pieces: cliffs of slate along every edge, masonry where the look says people built, banks and reeds by
## the water, trees and growth by rule, the rest from data/art_maps/moor.look.json.

const LEVEL := -0.75
const STEPS: Array[String] = ["step_a", "step_c", "step_e", "step_b", "step_f", "step_d"]
const MASONRY: Array[String] = ["wall_a", "wall_b", "wall_a", "wall_c", "wall_a", "wall_d", "wall_b", "wall_a", "wall_c"]
const TREES := { # what grows on it, how tall, how wide it stands
	"dead_a": ["twigs_a", 8.0, 1.5], "dead_b": ["twigs_b", 6.6, 1.3], "dead_c": ["twigs_c", 4.8, 0.9], "live_a": ["crown_a", 7.6, 1.6], "live_b": ["crown_b", 6.0, 1.3]}
const DECALS := {"puddle": 0, "puddle_long": 1, "ruts": 2, "leaves": 3, "leaves_red": 4, "stones": 5, "stones_large": 6, "flags": 7, "flags_few": 8, "moss": 9, "cuttings": 10, "roots": 11, "bones": 12, "sigil": 13, "shade": 14, "foundation": 15}
const GROWTH := ["tuft_a", "tuft_b", "rush", "heather", "fern", "shrooms", "reeds", "bush", "bush_dry", "pads", "ivy", "beard", "lip"]

var mirrored := Node3D.new()
var groves: Array[Vector3] = []
var held := [] # Vector3 x, y, reach: kept clear of what grows by rule
var _seen := {} # set -> its mirror's material


func _init(land: Land, seed_: int) -> void:
	super(land, seed_)
	node.add_child(mirrored)


func material(set_name: String) -> ShaderMaterial:
	if not _skins.has(set_name):
		var m := ShaderMaterial.new()
		if set_name == "moor_leaves":
			m.shader = load("res://view/shaders3d/moor_leaf.gdshader")
			m.set_shader_parameter("skin", Kit.texture(set_name))
		else:
			m = Kit.material(set_name)
			m.set_shader_parameter("grain", Kit.texture("ground_moor_rock" if set_name != "moor_yard" else "ground_moor_peat"))
			m.set_shader_parameter("grainy", 0.30)
			m.set_shader_parameter("grain_size", 5.0)
			m.set_shader_parameter("dust", Color("4e5a38"))
			m.set_shader_parameter("sinks_from", -30.0)
			m.set_shader_parameter("sinks_to", -40.0)
		_skins[set_name] = m
		materials.append(m)
	return _skins[set_name]


func _mirror_of(set_name: String) -> ShaderMaterial:
	if not _seen.has(set_name):
		var m := ShaderMaterial.new()
		m.shader = load("res://view/shaders3d/moor_mirror.gdshader")
		m.set_shader_parameter("skin", Kit.texture(set_name))
		m.set_shader_parameter("cut", float(set_name == "moor_leaves"))
		m.set_shader_parameter("level", LEVEL)
		_seen[set_name] = m
		materials.append(m)
	return _seen[set_name]


func flush() -> void:
	_mirror()
	super()
	for m: Node in node.get_children():
		if m is MultiMeshInstance3D and (GROWTH.any(func(g: String) -> bool: return String(m.name).contains(g)) and not String(m.name).contains("bush")):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Everything near water stands under it once more, upside down.
func _mirror() -> void:
	var g := _land.ground
	var all := {}
	for key: String in _put:
		var k := key.split("|")
		if k[1] in ["pads", "planks", "lip"]:
			continue
		for q: Array in _put[key]:
			var at: Transform3D = q[0]
			var tall: float = Kit.mesh(k[0], k[1]).get_aabb().size.y * at.basis.y.length() + at.origin.y - LEVEL
			var near := false # is there water where its picture falls, to the south of it?
			var p := Vector2(at.origin.x, at.origin.z)
			for d: float in [0.0, 0.7, 1.4, 2.4, 3.6, 5.0]:
				near = near or (d < tall * 0.68 + 0.8 and g.sample(g.rim, p + Vector2(0, d)) < -0.2)
			if near:
				if not all.has(key):
					all[key] = []
				all[key].append([Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, LEVEL * 2.0, 0)) * at, q[1]])
	for key: String in all:
		var k := key.split("|")
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = Kit.mesh(k[0], k[1])
		mm.instance_count = all[key].size()
		for i in all[key].size():
			mm.set_instance_transform(i, all[key][i][0])
			mm.set_instance_color(i, all[key][i][1])
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = _mirror_of(k[0])
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.name = ("mirror_" + key).validate_node_name()
		mirrored.add_child(m)


func grow(piece: String, p: Vector2, y: float, size: float, tone := Color(1, 1, 1, 1), turn := -1.0) -> void:
	put("moor_leaves", piece, Transform3D(Basis(Vector3.UP, _rng.randf() * TAU if turn < 0.0 else turn).scaled(Vector3.ONE * size), Vector3(p.x, y, p.y)), tone)


func _low() -> Color:
	var c := _green()
	return Color(c.r * 0.66, c.g * 0.62, c.b * 0.66, 1.0)


func _green() -> Color:
	var v := _rng.randf_range(0.78, 1.08)
	var dry := _rng.randf()
	return Color(v * lerpf(0.90, 1.10, dry), v * lerpf(1.0, 0.96, dry), v * lerpf(1.0, 0.80, dry), 1.0)


func tree(kind: String, p: Vector2, y: float, size: float, turn: float) -> void:
	var at := Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), Vector3(p.x, y - 0.05, p.y))
	put("moor_trees", kind, at, Color(1, 1, 1, 0.4))
	put("moor_leaves", TREES[kind][0], at, _green() if kind.begins_with("live") else Color(0.62, 0.56, 0.50, 0.5))
	groves.append(Vector3(p.x, p.y, TREES[kind][1] * 0.55 * size))


## No branch hangs so low over ground one walks on that it is in the way.
func _lifts(leaves: String, at: Transform3D) -> bool:
	var g := _land.real
	for p: Vector3 in Kit.mesh("moor_leaves", leaves).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		var q := at * p
		if g.cell(floori(q.x), floori(q.z)) != 0 and q.y < g.height_at(Vector2(q.x, q.z)) + 2.0:
			return false
	return true


func _slate() -> Color:
	var v := _rng.randf_range(0.82, 1.06)
	var warm := _rng.randf()
	return Color(v * lerpf(0.95, 1.05, warm), v, v * lerpf(1.04, 0.92, warm), 0.45)


func _stone() -> Color:
	return _slate()


# --- edges ---

func _built(p: Vector2) -> bool:
	for q: Array in _land.look.get("built", []):
		if p.x >= q[0] and p.y >= q[1] and p.x < q[2] and p.y < q[3]:
			return true
	return false


func edges() -> void:
	for l: Dictionary in _land.lines[Ground.UPPER]:
		_edge(l, false)
	for l: Dictionary in _land.lines["rim"]:
		_edge(l, true)


## Runs of an outline where it shows, each of one kind: slate or masonry.
func _edge(l: Dictionary, wet: bool) -> void:
	var g := _land.ground
	var line: PackedVector2Array = l.line
	var n := line.size() - (1 if l.ring else 0)
	if n < 3:
		return
	var kind := PackedByteArray() # 0 none, 1 slate, 2 masonry
	var tops := PackedFloat32Array()
	for i in n:
		var p := line[i]
		var y := g.sample(g.top[Ground.UPPER], p)
		var good := _land.ground.sample(_land.into, p) < 0.3 and Rect2(-13, -13, g.size.x + 26, g.size.y + 26).has_point(p)
		if wet:
			y = Ground.HIGH if g.sample(g.field[Ground.UPPER], p) > 0.0 else 0.0
		else:
			good = good and y > 0.15 and g.sample(_land.real.open, p) > 0.08 and g.sample(g.rim, p) > 0.1
		kind.append(0 if not good else (2 if _built(p) else 1))
		tops.append(y)
	var first := 0
	if l.ring:
		for i in n:
			if kind[i] != kind[(i + n - 1) % n]:
				first = i
				break
	var i := 0
	while i < n:
		var what := kind[(first + i) % n]
		var run := PackedVector2Array()
		var high := PackedFloat32Array()
		while i < n and kind[(first + i) % n] == what:
			run.append(line[(first + i) % n])
			high.append(tops[(first + i) % n])
			i += 1
		if i < n or l.ring:
			run.append(line[(first + i) % n])
			high.append(tops[(first + i) % n])
		if what == 0 or run.size() < 3:
			continue
		if what == 2 and run.size() > 5:
			_masonry(run, high, wet)
		else:
			_natural(run, high, wet)


func _outward(p: Vector2, wet: bool) -> Vector2:
	var g := _land.ground
	var f: PackedFloat32Array = g.rim if wet else g.field[Ground.UPPER]
	var e := 0.7
	return -Vector2(g.sample(f, p + Vector2(e, 0)) - g.sample(f, p - Vector2(e, 0)), g.sample(f, p + Vector2(0, e)) - g.sample(f, p - Vector2(0, e))).normalized()


func _natural(run: PackedVector2Array, high: PackedFloat32Array, wet: bool) -> void:
	var next := 0.6
	var gone := 0.0
	var turn := _rng.randi() % STEPS.size()
	for i in range(1, run.size()):
		gone += run[i].distance_to(run[i - 1])
		if gone < next:
			continue
		var p := run[i]
		var y := high[i]
		var out := _outward(p, wet)
		if out == Vector2.ZERO:
			continue
		turn += 1 + _rng.randi() % 2
		var foot := 0.0
		var piece := STEPS[turn % STEPS.size()]
		var tall := 2.0
		if wet:
			piece = ["bank_a", "bank_b", "bank_c"][turn % 3] if y < 1.0 else ["cliff_a", "cliff_b"][turn % 2]
			tall = 1.75 if y < 1.0 else 3.3
			foot = y - (1.55 if y < 1.0 else 3.3)
		var rise := (y - foot) / tall * _rng.randf_range(0.90, 0.965)
		var wide := _rng.randf_range(0.84, 1.04)
		if not wet and y < 0.65: # where a ramp runs out only stones lie
			for k in 2:
				var q := p + out * _rng.randf_range(0.0, 0.3) + Vector2(_rng.randf_range(-0.4, 0.4), _rng.randf_range(-0.4, 0.4))
				var b := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.35, 0.6)), Vector3(q.x, 0.05, q.y))
				if room("moor_rocks", "boulder_c", b) > 0.0:
					put("moor_rocks", "boulder_c", b, _slate())
			next = gone + 0.9
			continue
		var basis_ := basis_of(out.rotated(_rng.randf_range(-0.10, 0.10)))
		var done := false
		for step in 7:
			var at := Transform3D(Basis(basis_.x * wide, basis_.y * rise, basis_.z * 0.92), Vector3(p.x, foot, p.y) + Vector3(out.x, 0, out.y) * (0.36 - 0.11 * step))
			if _clear("moor_rocks", piece, at, y):
				put("moor_rocks", piece, at, _slate())
				done = true
				break
			if step == 4:
				wide *= 0.66
		next = gone + (2.05 * wide if done else 0.7)
		if done:
			_dress(p, out, y, wet)


## Off where one walks: above its top nothing, beside it nothing below.
func _clear(set_name: String, piece: String, at: Transform3D, top: float) -> bool:
	var g := _land.real
	var in_ := 0
	for p in shape(set_name, piece):
		var q := at * p
		var c := g.cell(floori(q.x), floori(q.z))
		if c == 0:
			continue
		var h := g.height_at(Vector2(q.x, q.z))
		if q.y > h + 0.16:
			in_ += 1
			if g.sample(g.open, Vector2(q.x, q.z)) <= 0.0 and in_ > 0:
				var deep := minf(minf(q.x - floorf(q.x), ceilf(q.x) - q.x), minf(q.z - floorf(q.z), ceilf(q.z) - q.z))
				if deep > 0.10 or q.y > h + 0.33:
					return false
	return true


## As the check sees it: nothing higher than a knee inside a cell one walks on.
func _fits(set_name: String, piece: String, at: Transform3D) -> bool:
	var g := _land.real
	for p in shape(set_name, piece):
		var q := at * p
		if g.cell(floori(q.x), floori(q.z)) == 0 or minf(minf(fposmod(q.x, 1.0), 1.0 - fposmod(q.x, 1.0)), minf(fposmod(q.z, 1.0), 1.0 - fposmod(q.z, 1.0))) < 0.11:
			continue
		if q.y > g.height_at(Vector2(q.x, q.z)) + 0.32 and g.sample(g.open, Vector2(q.x, q.z)) <= 0.0:
			return false
	return true


func _dress(p: Vector2, out: Vector2, y: float, wet: bool) -> void:
	var b := basis_of(out)
	var roll := _rng.randf()
	var edge := Vector3(p.x, y, p.y) + Vector3(out.x, 0, out.y) * 0.30
	if roll < 0.55:
		put("moor_leaves", "lip", Transform3D(b.scaled_local(Vector3.ONE * _rng.randf_range(0.7, 0.95)), edge - Vector3(out.x, 0.02, out.y) * 0.15), _green())
	if y < 1.2:
		return
	if roll > 0.42 and roll < 0.62:
		put("moor_leaves", "beard" if roll < 0.47 else "ivy", Transform3D(b.scaled_local(Vector3.ONE * _rng.randf_range(0.8, 1.15)), edge + Vector3(out.x, 0.0, out.y) * 0.08), _low())
	elif roll > 0.86 and not wet:
		var at := Transform3D(b, Vector3(p.x, 0, p.y) + Vector3(out.x, 0, out.y) * 0.20)
		if _clear("moor_trees", "roots_a", at, y):
			put("moor_trees", ["roots_a", "roots_b"][_rng.randi() % 2], at, Color(1, 1, 1, 0.3))


func _masonry(run: PackedVector2Array, high: PackedFloat32Array, wet: bool) -> void:
	var keep: Array[int] = [0]
	if run[0].distance_to(run[-1]) < 0.01:
		var far := 0
		for i in run.size():
			if run[i].distance_to(run[0]) > run[far].distance_to(run[0]):
				far = i
		_thin(run, 0, far, keep, 0.30)
		keep.append(far)
		_thin(run, far, run.size() - 1, keep, 0.30)
	else:
		_thin(run, 0, run.size() - 1, keep, 0.30)
	keep.append(run.size() - 1)
	var turn := _rng.randi() % MASONRY.size()
	var last := Vector2(-99, -99)
	for k in keep.size() - 1:
		var a := run[keep[k]]
		var b := run[keep[k + 1]]
		var ya := high[keep[k]]
		var yb := high[keep[k + 1]]
		var l := a.distance_to(b)
		if l < 0.05:
			continue
		var t := (b - a) / l
		var out := Vector2(t.y, -t.x)
		if out.dot(_outward((a + b) / 2.0, wet)) < 0.0:
			out = -out
		var many := maxi(1, roundi(l / (1.0 if l < 2.0 else MODULE)))
		var step := l / many
		for i in many:
			var s := (i + 0.5) * step
			var y := lerpf(ya, yb, s / l)
			var c := a + t * s + out * 0.22
			var slope := (yb - ya) / l * t.dot(Vector2(out.y, -out.x))
			var piece: String = "short" if l < 2.0 else MASONRY[turn % MASONRY.size()]
			var tall := 2.0
			if wet:
				piece = ["quay_a", "quay_a", "quay_b"][turn % 3]
				tall = 1.75
			elif absf(slope) > 0.05 and piece in ["wall_c", "wall_d"]:
				piece = "wall_a"
			turn += 1
			var wide := step / (1.0 if piece == "short" else MODULE)
			var sheared := basis_of(out, slope, wide)
			var foot := y - tall if absf(slope) > 0.05 or wet else 0.0
			var turned_ := sheared if foot != 0.0 else Basis(sheared.x, sheared.y * (y / tall), sheared.z)
			var fits := false
			for try in 8:
				var at := Transform3D(turned_ if try < 5 else turned_.scaled_local(Vector3(0.94, 1, 0.6)), Vector3(c.x, foot, c.y))
				if _fits("moor_walls", piece, at):
					put("moor_walls", piece, at, Color(0.94, 0.97, 1.0, 0.35))
					fits = true
					break
				if try == 3:
					piece = piece if piece.begins_with("quay") or piece == "short" else "wall_a"
				c -= out * 0.09
			if not fits:
				continue
			if _rng.randf() < 0.30 and y > 1.0:
				put("moor_leaves", "ivy", Transform3D(basis_of(out).scaled_local(Vector3.ONE * _rng.randf_range(0.8, 1.2)), Vector3(c.x + out.x * 0.12, y + 0.02, c.y + out.y * 0.12)), _low())
		if wet:
			continue
		for e in 2:
			var p := a if e == 0 else b
			var y := ya if e == 0 else yb
			if p.distance_to(last) < 1.4 or (e == 1 and k < keep.size() - 2) or y < 0.4:
				continue
			last = p
			for size: float in [1.0, 0.86, 0.72]:
				var at := Transform3D(basis_of(out).scaled_local(Vector3(size, 1, size)), Vector3(p.x + out.x * 0.1, y - 2.0, p.y + out.y * 0.1))
				if _fits("moor_walls", "pier", at):
					put("moor_walls", "pier", at, Color(0.94, 0.97, 1.0, 0.4))
					break


# --- rock behind, and what grows there ---

func room(set_name: String, piece: String, at: Transform3D) -> float:
	return super("moor_rocks" if set_name == "rocks" else set_name, piece, at)


func put(set_name: String, piece: String, at: Transform3D, tint := Color.WHITE) -> void:
	super("moor_rocks" if set_name == "rocks" else set_name, piece, at, tint)


func _held(p: Vector2) -> bool:
	for q: Vector3 in held:
		if p.distance_squared_to(Vector2(q.x, q.y)) < q.z * q.z:
			return true
	return false


func _region(p: Vector2) -> String:
	for s: Dictionary in _land.look.scenery:
		if p.x >= s.box[0] and p.y >= s.box[1] and p.x < s.box[2] and p.y < s.box[3]:
			return s.name
	return ""


## As the works' cliffs, but each as high as the land behind it.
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
	var foot := g.sample(_land.base, p) if tier == 0 else g.sample(_land.heap, p + out) - 0.4
	var behind := 0.0
	for d: float in [0.9, 1.6, 2.3]:
		behind = maxf(behind, g.sample(_land.heap, p - out * d))
	var tall := behind - foot + _rng.randf_range(0.0, 0.45)
	var kinds: Array = [["cliff_c", 2.5], ["step_a", 2.0], ["step_d", 2.0], ["step_f", 2.0]]
	if tall > 2.4:
		kinds = [["cliff_a", 3.0], ["cliff_b", 3.6], ["cliff_c", 2.5]]
	if tall > 3.6:
		kinds = [["cliff_b", 3.6], ["cliff_d", 4.2], ["cliff_tall", 5.8]]
	var kind: Array = kinds[_rng.randi() % kinds.size()]
	if tall < 0.9:
		var b := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.6, 1.0)), Vector3(p.x, foot + 0.05, p.y))
		if room("moor_rocks", "boulder_c", b) > 0.05:
			put("moor_rocks", ["boulder_a", "boulder_c"][_rng.randi() % 2], b, _slate())
		return 1.4
	var rise: float = tall / kind[1]
	var size := clampf(rise, 0.75, 1.15) * _rng.randf_range(0.9, 1.05)
	var turn := basis_of(out.rotated(_rng.randf_range(-0.16, 0.16)))
	for step in 9:
		var at := Transform3D(Basis(turn.x * size, turn.y * rise, turn.z * size), Vector3(p.x, foot, p.y) - Vector3(out.x, 0, out.y) * (0.16 * step - 0.35))
		if room("moor_rocks", kind[0], at) > 0.08:
			put("moor_rocks", kind[0], at, _slate())
			if _rng.randf() < 0.45:
				var q := p - out * (0.16 * step + _rng.randf_range(0.3, 0.9))
				grow(["fern", "tuft_b", "heather", "tuft_a"][_rng.randi() % 4], q, foot + tall - 0.12, _rng.randf_range(0.7, 1.1), _low())
			return 2.4 * size
		if step == 5:
			size *= 0.72
	return 0.8


## On the heaped rock: trees as tall as the view allows, thicket at its foot, stones.
func _boulders() -> void:
	var g := _land.ground
	var stood: Array[Vector2] = []
	for y in range(-12, g.size.y + 12):
		for x in range(-12, g.size.x + 12):
			var p := Vector2(x + _rng.randf(), y + _rng.randf())
			var d := g.sample(_land.into, p)
			if d < -0.35 or d > 14.0:
				continue
			if _held(p) or g.sample(g.rim, p) < 0.8:
				continue
			var roll := _rng.randf()
			var top := g.sample(_land.heap, p) if d > 0.0 else _land.top_at(p)
			var cap := g.sample(_land.cap, p) - top
			var wood := g._noise.get_noise_2d(p.x * 0.55 + 30.0, p.y * 0.55)
			var dead := _region(p) == "the dead forest"
			if d > 1.3 and cap > 4.0 and roll < (0.14 if wood > -0.05 or dead else 0.03):
				var fits: Array = TREES.keys().filter(func(k: String) -> bool: return TREES[k][1] * 0.86 < cap and (k.begins_with("dead") or not dead))
				if fits.is_empty() or stood.any(func(q: Vector2) -> bool: return q.distance_squared_to(p) < (7.0 if dead else 13.0)):
					continue
				if not dead and wood > 0.12 and _rng.randf() < 0.75:
					fits = fits.filter(func(k: String) -> bool: return k.begins_with("live"))
				if fits.is_empty():
					continue
				var kind: String = fits[_rng.randi() % fits.size()]
				var size := minf(_rng.randf_range(0.82, 1.15), cap / float(TREES[kind][1]) / 0.86)
				var turn := _rng.randf() * TAU
				var stands := Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), Vector3(p.x, top, p.y))
				if room("moor_trees", kind, stands.scaled_local(Vector3.ONE * 0.8)) > 0.0 and _lifts(TREES[kind][0], stands):
					tree(kind, p, top, size, turn)
					stood.append(p)
			elif roll < (0.20 if d < 1.2 else 0.17) and cap > 0.9:
				var piece: String = ["boulder_a", "boulder_b", "boulder_c", "slab"][_rng.randi() % 4]
				var size := _rng.randf_range(0.35, 1.0) if d > 1.2 else _rng.randf_range(0.28, 0.6)
				size = minf(size, cap * 0.7)
				var at := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * size), Vector3(p.x, top - 0.12 * size, p.y))
				at.basis = Basis.from_euler(Vector3(_rng.randf_range(-0.35, 0.35), 0.0, _rng.randf_range(-0.35, 0.35))) * at.basis
				if room("moor_rocks", piece, at) > 0.05:
					put("moor_rocks", piece, at, _slate())
			elif roll < 0.50:
				var k: String = ["bush", "fern", "tuft_b", "heather", "bush_dry", "tuft_a"][_rng.randi() % 6]
				var size := _rng.randf_range(0.75, 1.25)
				if k.begins_with("bush") and (cap < 1.2 or room("moor_leaves", k, Transform3D(Basis.from_scale(Vector3.ONE * size * 1.1), Vector3(p.x, top, p.y))) < 0.7):
					k = "fern"
				grow(k, p, top - 0.05, size, _green() if k.begins_with("bush") else _low())


# --- the shore ---

func reeds() -> void:
	var g := _land.ground
	for y in range(-8, g.size.y + 8):
		for x in range(-8, g.size.x + 8):
			var p := Vector2(x + _rng.randf(), y + _rng.randf())
			var s := -g.sample(g.rim, p)
			if s < 0.15 or s > 2.9 or _held(p) or _built(p):
				continue
			var stand := g._noise.get_noise_2d(p.x * 1.1 + 11.0, p.y * 1.1)
			# before ground one walks on they stay low
			var south := g.sample(_land.real.open, p + Vector2(0, -1.6))
			var roll := _rng.randf()
			if _region(p) == "the bog" and s > 0.7 and roll < 0.05: # what drowned here
				var k: String = ["dead_c", "stump", "log", "stump"][_rng.randi() % 4]
				var turn := _rng.randf() * TAU
				if k == "dead_c":
					if room("moor_trees", k, Transform3D(Basis(Vector3.UP, turn), Vector3(p.x, LEVEL - 0.3, p.y))) < 0.3:
						continue
					tree(k, p, LEVEL - 0.3, _rng.randf_range(0.6, 0.95), turn)
				else:
					put("moor_trees", k, Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * _rng.randf_range(0.7, 1.1)), Vector3(p.x, LEVEL - 0.15, p.y)), Color(0.8, 0.85, 0.8, 0.7))
				continue
			if stand > 0.02 and s < 1.6 and roll < 0.75:
				grow("reeds", p, LEVEL - 0.05, _rng.randf_range(0.75, 1.1) if south > 0.3 else _rng.randf_range(0.55, 0.75), _green() * Color(0.85, 0.95, 1.0))
			elif stand < -0.05 and s > 0.7 and roll < 0.17:
				grow("pads", p, LEVEL + 0.01 + 0.004 * _rng.randf(), _rng.randf_range(0.8, 1.5), _green())
			elif s < 0.9 and roll > 0.86:
				put("moor_rocks", ["slab", "boulder_c", "boulder_a"][_rng.randi() % 3], Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.35, 0.8)), Vector3(p.x, LEVEL - 0.05, p.y)), _slate())


## Posts with a light by the ways, on cells nobody walks on.
func lanterns() -> void:
	var g := _land.ground
	var stood: Array[Vector2] = []
	for p in lamps:
		stood.append(Vector2(p.x, p.z))
	for y in range(3, g.size.y - 3):
		for x in range(3, g.size.x - 3):
			if g.cell(x, y) != 0:
				continue
			var p := Vector2(x + 0.5, y + 0.5)
			var near := g.sample(g.open, p)
			if near < 0.35 or near > 1.3 or g.sample(g.rim, p) < 0.75 or stood.any(func(q: Vector2) -> bool: return q.distance_squared_to(p) < 210.0):
				continue
			var busy := 0.0
			for a in 8:
				busy = maxf(busy, g.sample(_land.way, p + Vector2.from_angle(a * TAU / 8.0) * 2.6))
			if busy < 0.5:
				continue
			var y0 := g.sample(_land.heap, p) if g.sample(_land.into, p) > 0.0 else _land.top_at(p)
			for k in 8:
				var turn := k * TAU / 8.0
				var at := Transform3D(Basis(Vector3.UP, turn), Vector3(p.x, y0 - 0.05, p.y))
				if room("moor_yard", "lantern", at) > 0.03:
					put("moor_yard", "lantern", at, Color(1, 1, 1, 0.3))
					lamps.append(at * Vector3(0.68, 1.95, 0))
					stood.append(p)
					held.append(Vector3(p.x, p.y, 1.0))
					break


# --- where one walks: low, in clumps, and little of it ---

func mark(kind: String, p: Vector2, size: Vector2, turn: float, strength := 1.0) -> void:
	decal(DECALS[kind], p, size, turn, strength)


## Whether a mark this wide lies on even ground.
func _even(p: Vector2, r: float) -> bool:
	var g := _land.real
	var c := g.cell(floori(p.x), floori(p.y))
	if not c in [1, 2]:
		return false
	for a in 8:
		var q := p + Vector2.from_angle(a * TAU / 8.0) * r
		if g.cell(floori(q.x), floori(q.y)) != c:
			return false
	return true


func litter() -> void:
	var g := _land.real
	for y in g.size.y:
		for x in g.size.x:
			if not g.cell(x, y) in [1, 2]:
				continue
			var p := Vector2(x + _rng.randf(), y + _rng.randf())
			var worn: float = g.sample(_land.way, p) if not _land.way.is_empty() else 0.0
			var free := g.cell(x + 1, y) != 0 and g.cell(x - 1, y) != 0 and g.cell(x, y + 1) != 0 and g.cell(x, y - 1) != 0
			var lush := g._noise.get_noise_2d(p.x * 1.3 + 70.0, p.y * 1.3)
			var chance := (0.55 if not free else maxf(0.0, (lush - 0.08) * 0.75)) * (1.0 - worn)
			if _rng.randf() < chance and not _held(p):
				for k in 1 + _rng.randi() % 3:
					var q := p + Vector2(_rng.randf_range(-0.7, 0.7), _rng.randf_range(-0.7, 0.7))
					var kind: String = ["tuft_a", "tuft_b", "tuft_a", "heather", "rush"][_rng.randi() % 5] if lush < 0.3 else ["heather", "tuft_a", "fern"][_rng.randi() % 3]
					if g.cell(floori(q.x), floori(q.y)) in [1, 2]:
						grow(kind, q, g.height_at(q) - 0.02, _rng.randf_range(0.45, 0.75), _low())
			elif not free and _rng.randf() < 0.20:
				var at := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.16, 0.30)), Vector3(p.x, g.height_at(p), p.y))
				put("moor_rocks", ["boulder_a", "boulder_c", "slab"][_rng.randi() % 3], at, _slate())
			_marks(p, worn, free, lush)


## Marks tell the ways from the rest: water and wheels here, moss and stones there.
func _marks(p: Vector2, worn: float, free: bool, lush: float) -> void:
	var roll := _rng.randf()
	var turn := _rng.randf() * TAU
	var size := _rng.randf_range(0.8, 1.7)
	if not free:
		if roll < 0.10:
			mark("stones" if roll < 0.07 else "stones_large", p, Vector2.ONE * size * 0.8, turn, 0.9)
		elif roll < 0.18:
			mark("moss", p, Vector2.ONE * size * 1.2, turn, 0.8)
		return
	if not _even(p, size * 1.1):
		return
	if worn > 0.35:
		if roll < 0.010:
			mark("puddle" if roll < 0.006 else "puddle_long", p, Vector2(size, size * _rng.randf_range(0.6, 0.9)), turn)
		elif roll < 0.070:
			mark("flags_few", p, Vector2.ONE * size * 1.3, turn, 0.8)
		elif roll < 0.115:
			mark("stones", p, Vector2.ONE * size * 0.8, turn, 0.8)
	elif roll < 0.012:
		mark("moss", p, Vector2.ONE * size * 1.6, turn, 0.6)
	elif roll < 0.032:
		mark("stones_large" if lush > 0.0 else "stones", p, Vector2.ONE * size * 0.8, turn, 0.85)
	elif roll < 0.0328:
		mark("puddle", p, Vector2(size, size * 0.8), turn)
	elif roll < 0.0336:
		mark("flags", p, Vector2.ONE * size * 1.5, turn, 0.75)
	for q: Vector3 in groves:
		if absf(q.x - p.x) < q.z and absf(q.y - p.y) < q.z and _rng.randf() < 0.10:
			mark(["leaves", "leaves_red"][int(q.x) & 1], p, Vector2.ONE * size, turn, 0.9)
			break


## Wheels went along the ways, here and there.
func ruts() -> void:
	for line: PackedVector2Array in _land.tracks:
		var i := 4 + _rng.randi() % 6
		while i < line.size() - 5:
			var d := (line[i + 3] - line[i - 3]).normalized()
			var bend := (line[i + 3] - line[i]).normalized().dot((line[i] - line[i - 3]).normalized())
			if bend > 0.9 and _even(line[i], 2.0):
				mark("ruts", line[i], Vector2(2.3, 1.2), -d.angle(), _rng.randf_range(0.45, 0.8))
				i += 4 if _rng.randf() < 0.6 else 12 + _rng.randi() % 14
			else:
				i += 3


func decals() -> void:
	var from := node.get_child_count()
	super()
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/moor_decal.gdshader")
	mat.set_shader_parameter("skin", Kit.texture("moor_decals"))
	mat.set_shader_parameter("bump", Kit.texture("moor_decals_n"))
	mat.set_shader_parameter("clouds", Kit.texture("moor_clouds"))
	materials[-1] = mat
	(node.get_child(from) as MultiMeshInstance3D).material_override = mat


# --- what is listed ---

func listed(all: Array) -> void:
	for q: Dictionary in all:
		var p := Vector2(q.at[0], q.at[1])
		var y: float = q.at[2] if q.at.size() > 2 else _land.top_at(p)
		var size: float = q.get("size", 1.0)
		var turn := deg_to_rad(q.get("turn", 0.0))
		if TREES.has(q.piece):
			tree(q.piece, p, y, size, turn)
			held.append(Vector3(p.x, p.y, 2.0 * size))
			continue
		var tip: Array = q.get("tip", [0, 0])
		var b := Basis.from_euler(Vector3(deg_to_rad(tip[0]), turn, deg_to_rad(tip[1])))
		put(q.set, q.piece, Transform3D(b.scaled_local(Vector3.ONE * size), Vector3(p.x, y, p.y)), Color(1, 1, 1, q.get("dust", 0.45) if q.set != "moor_leaves" else 1.0) if q.piece != "ivy" else _low())
		held.append(Vector3(p.x, p.y, float(q.get("clear", 0.8))))
		match q.piece:
			"lantern":
				lamps.append(Vector3(p.x, y, p.y) + b * Vector3(0.68, 1.95, 0) * size)
			"lantern_low":
				lamps.append(Vector3(p.x, y + 0.6 * size, p.y))
			"brazier":
				lamps.append(Vector3(p.x, y + 1.3 * size, p.y))
