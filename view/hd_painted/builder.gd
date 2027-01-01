extends "res://view/hd/builder.gd"
## Stands the painted moor's pieces: great blocks that step down from high ground, walls behind, banks by the water, and turf
## hanging over every edge. What is listed and the trees come from data/land/painted/moor.json.

var _sunk := false
var _rocks: String # a map has stone of its own, `art` in its theme; what grows is shared
var _stones: String
const Lod := preload("res://view/lod3d.gd")
const TURF: Array[String] = ["painted/turf/lip_a", "painted/turf/lip_b", "painted/turf/lip_c", "painted/turf/lip_d"]

const HAZE := -4.8 # where the abyss is closed by haze

var _posts: Array[Vector2] = []
var _lamps: Array[Vector2] = []
var _whole := {} # piece -> all its points


func _init(land: Land, t: Dictionary, seed_: int) -> void:
	super(land, t, seed_)
	_rocks = t.get("art", "painted/") + "rocks/"
	_stones = t.get("art", "painted/") + "stones/"


func material(set_name: String) -> ShaderMaterial:
	if not _skins.has(set_name):
		var m := ShaderMaterial.new()
		m.shader = load("res://view/shaders3d/painted_%s.gdshader" % ("leaf" if set_name == "painted/leaves" else "piece"))
		m.set_shader_parameter("skin", Kit.texture(set_name))
		if set_name != "painted/leaves":
			m.set_shader_parameter("bump", Kit.texture(set_name + "_n"))
		m.set_shader_parameter("sway", 1.0 if set_name == "painted/green" else 0.0)
		m.set_shader_parameter("turf", 1.0 if set_name == "painted/turf" else 0.0)
		if set_name == "painted/turf":
			m.set_shader_parameter("tiles", _land.tiles())
		m.set_shader_parameter("glow", 0.5 if set_name == "painted/ore" else (0.85 if set_name.ends_with("/lit") else 0.0))
		m.set_shader_parameter("sinks", 1.0 if theme.has("steep") else 0.0)
		if theme.has("day") and not set_name.ends_with("/lit") and set_name != "painted/ore":
			m.set_shader_parameter("day", Kit.texture(_land.ground_art() + "day"))
			m.set_shader_parameter("has_day", 1.0)
		if theme.has("under"):
			m.set_shader_parameter("under_col", Color(String(theme.under)))
		_skins[set_name] = m
		materials.append(m)
	return _skins[set_name]


const WHOLE := 32.0 # metres of a region that becomes one mesh
var merged := {} # "set|x|y" -> what stands there of that set, in one mesh


## What stands still and has one paint becomes one mesh a region: a draw instead of one for every kind of piece. Leaves and turf
## ask where each of them stands (MODEL_MATRIX), so they stay single.
func merge() -> void:
	var tools := {}
	var tones := {}
	for key: String in _put.keys():
		var piece := key.get_slice("|", 0)
		var set_name := piece.get_base_dir()
		if set_name in ["painted/leaves", "painted/turf"]:
			continue
		var mesh: ArrayMesh = Kit.mesh(piece)
		var n := mesh.surface_get_array_len(0)
		for q: Array in _put[key]:
			var to := "%s|%d|%d" % [set_name, floori(q[0].origin.x / WHOLE), floori(q[0].origin.z / WHOLE)]
			if not tools.has(to):
				tools[to] = SurfaceTool.new()
				tools[to].begin(Mesh.PRIMITIVE_TRIANGLES)
				tones[to] = PackedColorArray()
			tools[to].append_from(mesh, 0, q[0])
			var tone := PackedColorArray()
			tone.resize(n)
			tone.fill(q[1])
			tones[to].append_array(tone)
		_put.erase(key)
	var whole := {}
	for to: String in tools:
		var a: Array = tools[to].commit_to_arrays()
		a[Mesh.ARRAY_COLOR] = tones[to]
		whole[to] = ArrayMesh.new()
		whole[to].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	merged = Lod.all(whole)


func flush() -> void:
	super()
	for to: String in merged:
		var i := MeshInstance3D.new()
		i.mesh = merged[to]
		i.material_override = material(to.get_slice("|", 0))
		i.name = to.validate_node_name()
		node.add_child(i)
	for m: Node in node.get_children():
		if m is GeometryInstance3D:
			m.layers = 4 # the light from behind is for units only
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # painted into the ground


## The height it is given, or none: then on the rock there.
func _foot(y: Variant, x: float, z: float) -> float:
	return float(y) if y != null else _land.top_at(Vector2(x, z)) - 0.25


func listed(all: Array) -> void:
	for q: Dictionary in all:
		var b := Basis.from_euler(Vector3(deg_to_rad(q.tip), deg_to_rad(q.turn), 0.0)).scaled_local(Vector3(q.size[0], q.size[1], q.size[2]) if q.size is Array else Vector3.ONE * float(q.size))
		put(q.piece, Transform3D(b, Vector3(q.at[0], _foot(q.at[2], q.at[0], q.at[1]), q.at[1])), _tone(0.08))


## Trunk and crown; their shade is in the picture of the ground.
func trees(all: Array) -> void:
	for q: Dictionary in all:
		var at := Transform3D(Basis(Vector3.UP, deg_to_rad(q.turn)).scaled(Vector3.ONE * float(q.size)), Vector3(q.at[0], _foot(q.foot, q.at[0], q.at[1]), q.at[1]))
		var tone := _tone(0.06)
		put(q.piece, at, tone)
		put("painted/leaves/" + String(q.piece).get_file(), at, tone)


## The forest nobody walks in: crowns alone, on the height of the rock.
func forest(all: Array) -> void:
	for q: Array in all:
		var p := Vector2(q[1], q[2])
		var north := smoothstep(44.0, 16.0, p.y) # leaves turn there
		var tone := _tone(0.10) * Color.WHITE.lerp(Color(1.22, 0.92, 0.66), north * _rng.randf_range(0.2, 1.0))
		tone.a = 1.0
		put("painted/leaves/" + String(q[0]), Transform3D(Basis(Vector3.UP, deg_to_rad(q[4])).scaled(Vector3.ONE * float(q[3])), Vector3(p.x, _land.top_at(p) - 0.35, p.y)), tone)


func _tone(spread := 0.05) -> Color:
	var v := _rng.randf_range(1.0 - spread, 1.0 + spread)
	var warm := _rng.randf_range(-0.02, 0.02)
	return Color(v + warm, v, v - warm, 1.0)


func _hang(p: Vector2, y: float, out: Vector2, size := 1.0) -> void:
	put(TURF[_rng.randi() % 4], Transform3D(basis_of(out.rotated(_rng.randf_range(-0.08, 0.08))).scaled_local(Vector3.ONE * size * _rng.randf_range(0.9, 1.1)), Vector3(p.x, y - 0.02, p.y)), _tone(0.07))


## A wall is made in layers, sets of one name: brick, and on it iron, brass and what glows.
func put(piece: String, at: Transform3D, tint := Color.WHITE) -> void:
	if piece.get_file().begins_with("cloth_"):
		tint.a = 0.0 # it blows (painted_piece.gdshader)
	if theme.has("layers") and piece.get_file().begins_with("post_"): # one lamp a bend, and none crowds another
		var p := Vector2(at.origin.x, at.origin.z)
		var near := 99.0
		for q: Vector2 in _posts:
			near = minf(near, p.distance_to(q))
		if near < 2.4:
			return
		_posts.append(p)
		if piece.ends_with("post_lamp"):
			if _lamps.any(func(q: Vector2) -> bool: return p.distance_to(q) < 7.0):
				piece = piece.replace("post_lamp", "post_plain")
			else:
				_lamps.append(p)
	var found := false
	if theme.has("layers") and piece.get_base_dir().ends_with("/brick"):
		for l: String in theme.layers:
			var on := "%s/%s/%s" % [piece.get_base_dir().get_base_dir(), l, piece.get_file()]
			if Kit.has(on):
				found = true
				super(on, at, Color.WHITE)
	if not found or Kit.has(piece): # a chain has no brick
		super(piece, at, tint)


## With its layers: a lamp is wider than the post it stands on.
func shape(piece: String) -> PackedVector3Array:
	if _shapes.has(piece) or not theme.has("layers") or not piece.get_base_dir().ends_with("/brick"):
		return super(piece)
	var out := PackedVector3Array(super(piece))
	for l: String in theme.layers:
		var on := "%s/%s/%s" % [piece.get_base_dir().get_base_dir(), l, piece.get_file()]
		if Kit.has(on):
			out.append_array(Kit.mesh(on).surface_get_arrays(0)[Mesh.ARRAY_VERTEX])
	_shapes[piece] = out
	return out


func edges() -> void:
	if theme.edges.upper.style == "walls": # built, not grown
		super()
		return
	for l: Dictionary in _land.lines[Ground.UPPER]:
		_edge(l, false)
	for l: Dictionary in _land.lines["rim"]:
		_edge(l, true)


## Runs of an outline where it shows.
func _edge(l: Dictionary, wet: bool) -> void:
	var g := _land.ground
	var line: PackedVector2Array = l.line
	var n := line.size() - (1 if l.ring else 0)
	if n < 3:
		return
	var kind := PackedByteArray() # 1 where it shows
	var tops := PackedFloat32Array()
	for i in n:
		var p := line[i]
		var y := g.sample(g.top[Ground.UPPER], p)
		var good := _land.ground.sample(_land.into, p) < 0.3 and Rect2(-13, -13, g.size.x + 26, g.size.y + 26).has_point(p)
		if wet:
			y = Ground.HIGH if g.sample(g.field[Ground.UPPER], p) > 0.0 else 0.0
		else:
			good = good and y > 0.15 and g.sample(_land.real.open, p) > 0.08 and g.sample(g.rim, p) > 0.1
		kind.append(int(good))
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
		_banked(run, high, wet)


func _outward(p: Vector2, wet: bool) -> Vector2:
	var g := _land.ground
	var f: PackedFloat32Array = g.rim if wet else g.field[Ground.UPPER]
	var e := 0.7
	return -Vector2(g.sample(f, p + Vector2(e, 0)) - g.sample(f, p - Vector2(e, 0)), g.sample(f, p + Vector2(0, e)) - g.sample(f, p - Vector2(0, e))).normalized()


## As the check sees it: nothing higher than a knee inside a cell one walks on.
func _off(piece: String, at: Transform3D) -> bool:
	var g := _land.real
	if not _whole.has(piece):
		_whole[piece] = Kit.mesh(piece).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for p: Vector3 in _whole[piece]:
		var q := at * p
		if g.cell(floori(q.x), floori(q.z)) == 0 or minf(minf(fposmod(q.x, 1.0), 1.0 - fposmod(q.x, 1.0)), minf(fposmod(q.z, 1.0), 1.0 - fposmod(q.z, 1.0))) < 0.11:
			continue
		if q.y > g.height_at(Vector2(q.x, q.z)) + 0.32 and g.sample(g.open, Vector2(q.x, q.z)) <= 0.0:
			return false
	return true


func _banked(run: PackedVector2Array, high: PackedFloat32Array, wet: bool) -> void:
	var next := 0.7
	var turf := 0.4
	var gone := 0.0
	var turn := _rng.randi() % 5
	for i in range(1, run.size()):
		gone += run[i].distance_to(run[i - 1])
		var p := run[i]
		var y := high[i]
		var out := _outward(p, wet)
		if out == Vector2.ZERO:
			continue
		if gone >= turf and y > 0.5 and not wet and theme.has("growth"):
			turf = gone + 1.9
			_hang(p - out * _rng.randf_range(0.10, 0.34), y, out, _rng.randf_range(0.88, 1.12))
		if gone < next:
			continue
		turn += 1 + _rng.randi() % 2
		next = gone + 2.0
		if wet and _falls(p):
			next = gone + 2.7
			var size := _rng.randf_range(0.92, 1.08)
			put(_rocks + "wall_d", Transform3D(basis_of(out.rotated(_rng.randf_range(-0.10, 0.10))).scaled_local(Vector3(size, 1.0, size)), Vector3(p.x + out.x * 0.30, y - 5.44, p.y + out.y * 0.30)), _tone())
			if _rng.randf() < 0.25: # a ledge lower down
				put(_rocks + "wall_b", Transform3D(basis_of(out.rotated(_rng.randf_range(-0.3, 0.3))), Vector3(p.x + out.x * 1.5, _rng.randf_range(-6.6, -5.4), p.y + out.y * 1.5)), _tone())
		elif wet:
			var at := Transform3D(Basis(basis_of(out.rotated(_rng.randf_range(-0.1, 0.1)))), Vector3(p.x, y - 1.62, p.y) + Vector3(out.x, 0, out.y) * 0.10)
			if y > 1.0:
				at = Transform3D(at.basis, Vector3(at.origin.x, -1.05, at.origin.z))
				put(_rocks + "wall_a", at, _tone())
			elif _bare(p):
				next = gone + 1.1
				_hang(p - out * 0.10, y, out, 1.1)
			elif _rng.randf() < 0.20: # a gap, and the stone that left it
				next = gone + _rng.randf_range(0.9, 1.6)
				_hang(p - out * 0.10, y, out, 0.8)
				_stone_at(p + out * _rng.randf_range(0.7, 1.5), -0.95, _rng.randf_range(0.6, 1.0))
			else:
				at.basis = at.basis.scaled_local(Vector3(_rng.randf_range(0.72, 1.12), _rng.randf_range(0.90, 1.07), _rng.randf_range(0.8, 1.35)))
				next = gone + 2.0 * at.basis.x.length()
				if _off(_rocks + "bank_a", at):
					put(_rocks + "bank_" + ["a", "b", "c"][turn % 3], at, _tone())
		elif y < (0.9 if theme.has("steep") else 0.55):
			next = gone + 1.5
			_stone_at(p + out * 0.15, 0.0, _rng.randf_range(0.35, 0.6))
		else:
			var long := _long(p, out, y, _ahead(run, i))
			next = gone + (4.6 if long else (1.95 if _block(p, out, y, turn) else 0.6))
			if _rng.randf() < 0.55 and not _gate(p + out * 1.2):
				_scree(p, out)


## Whether something else stands in the cliff there.
func _gate(p: Vector2) -> bool:
	for q: Array in _land.look.get("gates", []):
		if p.distance_to(Vector2(q[0], q[1])) < q[2]:
			return true
	return false


func _falls(p: Vector2) -> bool:
	var q: Array = _land.look.get("abyss", [])
	return not q.is_empty() and p.y > q[1] - 3.0


## Where an outline stands two and a half cells further on.
func _ahead(run: PackedVector2Array, i: int) -> Vector2:
	var far := 0.0
	while i < run.size() - 1 and far < 2.4:
		far += run[i].distance_to(run[i + 1])
		i += 1
	return run[i] if far >= 2.4 else Vector2.INF


## One long bed instead of two or three pieces, where the edge runs straight and the rock has one.
func _long(p: Vector2, out: Vector2, y: float, ahead: Vector2) -> bool:
	var piece := _rocks + "block_l"
	if not theme.has("steep") or ahead == Vector2.INF or _gate(ahead) or _rng.randf() < 0.3:
		return false
	var side := (ahead - p).normalized()
	if absf(side.dot(out)) > 0.10 or _outward(ahead, false).dot(out) < 0.97:
		return false
	var mid := (p + ahead) / 2.0
	var g := _land.real
	var gap := 0.0
	while gap < 2.8 and g.sample(g.open, mid + out * (gap + 0.1)) > 0.0:
		gap += 0.1
	var b := basis_of(out)
	for shrink: float in [1.0, 0.8, 0.6]:
		var at := Transform3D(Basis(b.x, b.y * (y / 2.0), b.z * clampf(gap * shrink / 1.6, 0.22, 1.4)), Vector3(ahead.x, 0.0, ahead.y))
		if _off(piece, at) and not _juts(piece, at):
			put(piece, at, _tone())
			return true
	return false


## A great block that fills the gap between high ground and low.
func _block(p: Vector2, out: Vector2, y: float, turn: int) -> bool:
	if _gate(p):
		return false
	var g := _land.real
	var gap := 0.0
	while gap < 2.8 and g.sample(g.open, p + out * (gap + 0.1)) > 0.0:
		gap += 0.1
	var piece: String = _rocks + "block_" + ["a", "b", "c", "d", "e"][turn % 5]
	var b := basis_of(out.rotated(_rng.randf_range(-0.09, 0.09)))
	for shrink: float in [1.0, 0.85, 0.7, 0.55, 0.4]:
		for wide: float in [1.0, 0.75]:
			var at := Transform3D(Basis(b.x * wide, b.y * (y / 2.0), b.z * clampf(gap * shrink / 1.6, 0.22, 1.4)), Vector3(p.x, 0.0, p.y))
			if _off(piece, at) and not _juts(piece, at):
				put(piece, _lower(at), _tone())
				return true
	return false


## Fallen stones at the foot.
func _scree(p: Vector2, out: Vector2) -> void:
	var g := _land.real
	var gap := 0.0
	while gap < 4.0 and g.sample(g.open, p + out * (gap + 0.1)) > 0.0:
		gap += 0.1
	var piece: String = _stones + "scree_" + ["a", "b", "c"][_rng.randi() % 3]
	var b := basis_of(out.rotated(_rng.randf_range(-0.3, 0.3)))
	for size: float in [1.0, 0.8, 0.62]:
		for back: float in [0.1, 0.4, 0.7]:
			var q := p + out * (gap - back)
			var at := Transform3D(b.scaled_local(Vector3.ONE * size), Vector3(q.x, -0.05, q.y))
			if _off(piece, at):
				put(piece, at, _tone())
				return


## Where the meadow runs down to the water without stones.
func _bare(p: Vector2) -> bool:
	for q: Array in _land.look.get("bare", []):
		if p.distance_to(Vector2(q[0], q[1])) < q[2]:
			return true
	return false


## Whether rock comes up through the meadow behind the edge, more than a rim wide.
func _juts(piece: String, at: Transform3D) -> bool:
	var g := _land.real
	for v: Vector3 in _whole[piece]:
		var q := at * v
		var inside := true
		for d: Vector2i in [Vector2i.ZERO, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			inside = inside and g.cell(floori(q.x + d.x * 0.30), floori(q.z + d.y * 0.30)) != 0
		if inside and q.y > g.height_at(Vector2(q.x, q.z)) - 0.04:
			return true
	return false


func _stone_at(p: Vector2, y: float, size: float) -> void:
	var piece: String = _stones + ["stone_a", "stone_b", "stone_c"][_rng.randi() % 3]
	var at := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * size), Vector3(p.x, y - 0.04, p.y))
	if _off(piece, at):
		put(piece, at, _tone())


## Every second rock stands a little lower, or the tops of two that overlap cut through each other.
func _lower(at: Transform3D) -> Transform3D:
	_sunk = not _sunk
	return at.translated(Vector3.DOWN * 0.07) if _sunk else at


## The walls of what nobody walks on.
func _cliff(line: PackedVector2Array, i: int, tier: int) -> float:
	var g := _land.ground
	var p := line[i]
	if not Rect2(-12, -12, g.size.x + 24, g.size.y + 24).has_point(p):
		return 1.0
	if _gate(p):
		return 0.6
	var e := 0.8
	var way := Vector2(g.sample(_land.into, p + Vector2(e, 0)) - g.sample(_land.into, p - Vector2(e, 0)), g.sample(_land.into, p + Vector2(0, e)) - g.sample(_land.into, p - Vector2(0, e)))
	if way.length() < 0.01:
		return 1.0
	var out := -way.normalized()
	var foot := g.sample(_land.base, p) if tier == 0 else g.sample(_land.heap, p + out) - 0.4
	var behind := 0.0
	for d: float in [0.9, 1.6, 2.3]:
		behind = maxf(behind, g.sample(_land.heap, p - out * d))
	var tall := behind - foot + 0.15
	if tall < 0.9:
		_stone_at(p, foot, _rng.randf_range(0.7, 1.1))
		return 1.6
	var kind: Array = [["wall_c", 2.4], ["wall_a", 3.0]][_rng.randi() % 2] if tall < 3.0 else ([["wall_a", 3.0], ["wall_b", 3.8]][_rng.randi() % 2] if tall < 4.2 else ["wall_d", 5.4])
	var rise: float = tall / kind[1]
	var size := clampf(rise, 0.75, 1.1)
	if Kit.has(_rocks + "wall_l") and tall > 2.6 and _rng.randf() < 0.6 and i + 6 < line.size():
		var q := line[i + 6] # a step of the outline is half a cell or so
		var along := p.distance_to(q)
		if along > 2.2 and absf((q - p).normalized().dot(out)) < 0.14:
			var wide := clampf(along * 2.0 / 6.0, 0.8, 1.05)
			var b := basis_of(out)
			for step in 4:
				var at := Transform3D(Basis(b.x * wide, b.y * (tall / 3.8), b.z), Vector3(q.x, foot, q.y) - Vector3(out.x, 0, out.y) * (0.16 * step - 0.35))
				if room(_rocks + "wall_l", at) > 0.06 and _off(_rocks + "wall_l", at):
					put(_rocks + "wall_l", _lower(at), _tone())
					return 5.6 * wide
	var turn := basis_of(out.rotated(_rng.randf_range(-0.12, 0.12)))
	for step in 9:
		var at := Transform3D(Basis(turn.x * size, turn.y * rise, turn.z * size), Vector3(p.x, foot, p.y) - Vector3(out.x, 0, out.y) * (0.16 * step - 0.35))
		if room(_rocks + kind[0], at) > 0.06 and _off(_rocks + kind[0], at):
			put(_rocks + kind[0], _lower(at), _tone())
			return 2.7 * size
		if step == 5:
			size *= 0.72
	return 0.8
