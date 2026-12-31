extends RefCounted
## Things that stand about, made in code: a small mesh maker and what it makes.

var v := PackedVector3Array()
var n := PackedVector3Array()
var c := PackedColorArray()
var uv := PackedVector2Array()
var rng := RandomNumberGenerator.new()


func _init(s := 1) -> void:
	rng.seed = s


func tri(a: Vector3, b: Vector3, d: Vector3, col: Color) -> void:
	var up := (d - a).cross(b - a).normalized()
	v.append_array([a, b, d])
	n.append_array([up, up, up])
	c.append_array([col, col, col])
	var k := up.abs()
	for p: Vector3 in [a, b, d]:
		uv.append((Vector2(p.x, p.z) if k.y > k.x and k.y > k.z else (Vector2(p.z, -p.y) if k.x > k.z else Vector2(p.x, -p.y))) / 3.0)


func quad(a: Vector3, b: Vector3, d: Vector3, e: Vector3, col: Color) -> void:
	tri(a, b, d, col)
	tri(a, d, e, col)


## A box standing on `at`, turned by `turn`; `slim` narrows its top.
func box(at: Vector3, s: Vector3, col: Color, turn := 0.0, slim := 1.0) -> void:
	var b := Basis(Vector3.UP, turn)
	var p: Array[Vector3] = []
	for y in 2:
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var k := slim if y == 1 else 1.0
			p.append(at + b * Vector3(q.x * s.x / 2.0 * k, y * s.y, q.y * s.z / 2.0 * k))
	quad(p[4], p[5], p[6], p[7], col)
	for i in 4:
		var j := (i + 1) % 4
		quad(p[i + 4], p[i], p[j], p[j + 4], col.darkened(0.06))


## A tube of `k` sides through rings of [centre, radius].
func tube(rings: Array, k: int, col: Color, tip := Color.TRANSPARENT, twist := 0.0) -> void:
	var last: Array[Vector3] = []
	for r in rings.size():
		var now: Array[Vector3] = []
		for i in k:
			var a := TAU * i / k + twist * r
			now.append(rings[r][0] + Vector3(cos(a), 0, sin(a)) * rings[r][1])
		if r > 0:
			var tone := col if tip.a == 0.0 else col.lerp(tip, float(r) / (rings.size() - 1))
			for i in k:
				var j := (i + 1) % k
				quad(last[i], last[j], now[j], now[i], tone)
		last = now
	if rings[-1][1] > 0.01:
		for i in range(1, k - 1):
			tri(last[0], last[i], last[i + 1], col if tip.a == 0.0 else tip)


func blob(at: Vector3, s: Vector3, col: Color, rough := 0.3, detail := 5) -> void:
	var noise := FastNoiseLite.new()
	noise.seed = rng.randi() % 9999
	noise.frequency = 0.9
	var cuts: Array = []
	for i in 9:
		cuts.append([Vector3(rng.randfn(), rng.randfn() * 0.7 + 0.2, rng.randfn()).normalized(), rng.randf_range(0.62, 0.92)])
	var grid: Array = []
	for y in detail + 1:
		var row: Array[Vector3] = []
		for x in detail * 2:
			var a := TAU * x / (detail * 2) + (0.3 if y % 2 else 0.0)
			var b := PI * y / detail
			var p := Vector3(cos(a) * sin(b), cos(b), sin(a) * sin(b))
			for q: Array in cuts:
				var over := p.dot(q[0]) - float(q[1])
				if over > 0.0:
					p -= q[0] * over
			p *= 1.0 + noise.get_noise_3dv(p * 1.3) * rough
			row.append(at + p * s)
		grid.append(row)
	for y in detail:
		for x in detail * 2:
			var j := (x + 1) % (detail * 2)
			var tone := col.lightened(rng.randf() * 0.12)
			if y > 0:
				tri(grid[y][j], grid[y][x], grid[y + 1][x], tone)
			if y < detail - 1:
				tri(grid[y][j], grid[y + 1][x], grid[y + 1][j], tone)


func mesh() -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = n
	a[Mesh.ARRAY_COLOR] = c
	a[Mesh.ARRAY_TEX_UV] = uv
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


# --- what there is ---

static func make(kind: String, s: int) -> ArrayMesh:
	var p: RefCounted = new(s * 7 + kind.hash() % 1000)
	p.call("_" + kind)
	return p.mesh()


func _rock() -> void: # radius 1
	blob(Vector3(0, 0.25, 0), Vector3(0.95, rng.randf_range(0.7, 1.05), 0.8), Color(0.9, 0.9, 0.9), 0.35, 5)


func _spire() -> void:
	for i in 3 + rng.randi() % 2:
		var a := rng.randf() * TAU
		var d := 0.0 if i == 0 else rng.randf_range(0.4, 0.7)
		var tall := rng.randf_range(2.6, 3.4) if i == 0 else rng.randf_range(0.9, 1.9)
		var at := Vector3(cos(a) * d, -0.3, sin(a) * d)
		var lean := Vector3(rng.randf_range(-0.25, 0.25), 0, rng.randf_range(-0.25, 0.25))
		var r := 0.55 if i == 0 else 0.38
		tube([[at, r], [at + Vector3(0, tall * 0.45, 0) + lean * 0.4, r * 0.85], [at + Vector3(0, tall * 0.8, 0) + lean, r * 0.55], [at + Vector3(0, tall, 0) + lean * 1.2, 0.05]], 6, Color(0.85, 0.85, 0.85), Color(1.15, 1.15, 1.15), 0.12)


func _conifer() -> void:
	tube([[Vector3(0, -0.3, 0), 0.16], [Vector3(0, 1.2, 0), 0.1]], 5, Color("3a2c22"))
	var tall := rng.randf_range(3.2, 4.2)
	var n_tiers := 6
	for t in n_tiers:
		var s := float(t) / n_tiers
		var y := 0.55 + s * (tall - 0.9)
		var r := lerpf(1.15, 0.28, s) * rng.randf_range(0.9, 1.1)
		var tip := Vector3(0, y + 1.05 - s * 0.35, 0)
		var k := 9
		var turn := rng.randf() * TAU
		for i in k:
			var a := turn + TAU * i / k
			var b := turn + TAU * (i + 1) / k
			var m := (a + b) / 2.0
			var out := r * rng.randf_range(0.82, 1.12)
			var e := Vector3(cos(m) * out, y - 0.12 - 0.12 * rng.randf(), sin(m) * out)
			var l := Vector3(cos(a) * r * 0.55, y + 0.22, sin(a) * r * 0.55)
			var q := Vector3(cos(b) * r * 0.55, y + 0.22, sin(b) * r * 0.55)
			var col := Color("4b6f62").lerp(Color("88a57e"), s * 0.6 + rng.randf() * 0.35)
			tri(tip, l, e, col)
			tri(tip, e, q, col.darkened(0.12))


func _deadtree() -> void:
	_branch(Vector3(0, -0.2, 0), Vector3(rng.randf_range(-0.2, 0.2), 1, rng.randf_range(-0.2, 0.2)).normalized(), 1.3, 0.15, 0)


func _branch(at: Vector3, way: Vector3, l: float, r: float, deep: int) -> void:
	var mid := at + way * l * 0.5 + Vector3(rng.randfn(), 0, rng.randfn()) * 0.07 * l
	var end := at + way * l
	tube([[at, r], [mid, r * 0.8], [end, r * 0.6]], 5 if deep < 2 else 3, Color("4a4038"), Color("6d6054"))
	if deep < 3:
		for i in 2 + int(deep == 0):
			_branch(end if i < 2 else mid, (way + Vector3(rng.randfn(), rng.randf_range(-0.1, 0.6), rng.randfn()) * 0.62).normalized(), l * rng.randf_range(0.55, 0.78), r * 0.58, deep + 1)


func _blades(count: int, tall: float, spread: float, a: Color, b: Color) -> void:
	for i in count:
		var w := rng.randf() * TAU
		var d := spread * sqrt(rng.randf()) * 0.6
		var at := Vector3(cos(w) * d, -0.02, sin(w) * d)
		var out := Vector3(cos(w), 0, sin(w))
		var side := Vector3(-sin(w), 0, cos(w)) * 0.045 * (tall + 0.4)
		var h := tall * rng.randf_range(0.6, 1.1)
		var col := a.lerp(b, rng.randf())
		tri(at - side, at + side, at + out * spread * rng.randf_range(0.3, 0.9) + Vector3(0, h, 0), col)


func _tuft() -> void:
	_blades(12, 0.38, 0.35, Color("54784a"), Color("93ad68"))


func _drytuft() -> void:
	_blades(11, 0.34, 0.35, Color("8a6a3c"), Color("c9a868"))


func _reeds() -> void:
	_blades(16, 1.25, 0.45, Color("3f5a3c"), Color("8b9a5c"))


func _scrub() -> void:
	for i in 7:
		var a := rng.randf() * TAU
		_branch(Vector3.ZERO, Vector3(cos(a), rng.randf_range(0.5, 1.2), sin(a)).normalized(), 0.42, 0.035, 2)


func _mushroom() -> void:
	for i in 4:
		var a := rng.randf() * TAU
		var d := 0.0 if i == 0 else rng.randf_range(0.3, 0.55)
		var s := 1.0 if i == 0 else rng.randf_range(0.35, 0.65)
		var at := Vector3(cos(a) * d, -0.05, sin(a) * d)
		tube([[at, 0.09 * s], [at + Vector3(0, 0.6 * s, 0), 0.06 * s]], 6, Color("b9c4b0"))
		tube([[at + Vector3(0, 0.52 * s, 0), 0.36 * s], [at + Vector3(0, 0.62 * s, 0), 0.38 * s], [at + Vector3(0, 0.78 * s, 0), 0.22 * s], [at + Vector3(0, 0.84 * s, 0), 0.02]], 9, Color(0.2, 0.75, 0.72, 0.25), Color(0.5, 0.95, 0.85, 0.2))


func _cactus() -> void:
	var g := Color("7d9a58")
	var tall := rng.randf_range(1.5, 2.1)
	tube([[Vector3(0, -0.1, 0), 0.2], [Vector3(0, tall * 0.6, 0), 0.23], [Vector3(0, tall, 0), 0.17], [Vector3(0, tall + 0.14, 0), 0.03]], 8, g, Color("a9c07a"))
	for s: float in [-1.0, 1.0]:
		var y := tall * rng.randf_range(0.35, 0.6)
		var o := 0.52 * s
		tube([[Vector3(0, y, 0), 0.13], [Vector3(o * 0.75, y + 0.08, 0), 0.13], [Vector3(o, y + 0.3, 0), 0.13], [Vector3(o, y + 0.75, 0), 0.11], [Vector3(o, y + 0.85, 0), 0.02]], 7, g, Color("a9c07a"))


func _pillar() -> void:
	var s := Color("cdb996")
	box(Vector3(0, -0.1, 0), Vector3(1.1, 0.35, 1.1), s.darkened(0.15))
	var y := 0.25
	for i in 2 + rng.randi() % 3:
		tube([[Vector3(0, y, 0), 0.4], [Vector3(rng.randf_range(-0.04, 0.04), y + 0.66, 0), 0.38]], 10, s.darkened(rng.randf() * 0.12))
		y += 0.7
	if rng.randf() < 0.4:
		box(Vector3(0, y, 0), Vector3(1.0, 0.25, 1.0), s)
	else:
		blob(Vector3(0.85, 0.15, 0.3), Vector3(0.36, 0.3, 0.42), s, 0.2, 4)


func _crate() -> void: # a freight container
	var col: Color = [Color("8a4630"), Color("3f6273"), Color("8b7a45"), Color("5c6b4a")][rng.randi() % 4]
	var l := 3.2
	box(Vector3(0, 0.06, 0), Vector3(l, 1.35, 1.35), col)
	for i in 13:
		var x := -l / 2.0 + 0.2 + i * (l - 0.4) / 12.0
		for s: float in [-1.0, 1.0]:
			box(Vector3(x, 0.14, s * 0.69), Vector3(0.12, 1.18, 0.07), col.lightened(0.07))
		if i % 2:
			box(Vector3(x, 1.4, 0), Vector3(0.14, 0.05, 1.2), col.lightened(0.05))
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			box(Vector3(x * (l / 2.0 - 0.03), 0, z * 0.66), Vector3(0.16, 1.48, 0.16), col.darkened(0.35))


func _lamp() -> void:
	var m := Color("7c8290")
	box(Vector3(0, -0.1, 0), Vector3(0.42, 0.3, 0.42), m.darkened(0.2))
	tube([[Vector3(0, 0.1, 0), 0.07], [Vector3(0, 2.7, 0), 0.05]], 6, m)
	box(Vector3(0.32, 2.62, 0), Vector3(0.75, 0.08, 0.1), m)
	box(Vector3(0.6, 2.5, 0), Vector3(0.36, 0.12, 0.24), Color(1.0, 0.72, 0.36, 0.0))


func _pool() -> void: # light on the ground under a lamp
	for i in 24:
		var a := TAU * i / 24.0
		var b := TAU * (i + 1) / 24.0
		tri(Vector3.ZERO, Vector3(cos(a), 0, sin(a)), Vector3(cos(b), 0, sin(b)), Color.WHITE)
	for i in uv.size():
		uv[i] = Vector2(v[i].x, v[i].z)


func _pipes() -> void:
	var m := Color("77706c")
	for k in 2:
		var z := k * 0.5 - 0.25
		var a: Array[Vector3] = [Vector3(-2.2, -0.2, z), Vector3(-2.2, 0.55, z), Vector3(2.2, 0.55, z), Vector3(2.2, -0.2, z)]
		var col := m if k else Color("8a5a3c")
		for i in 3:
			_pipe(a[i], a[i + 1], 0.17, col)
	for x: float in [-1.1, 0.4, 1.5]:
		box(Vector3(x, -0.1, 0), Vector3(0.14, 0.9, 1.0), Color("6a6c76"))


func _pipe(a: Vector3, b: Vector3, r: float, col: Color) -> void:
	var d := (b - a).normalized()
	var s := d.cross(Vector3.BACK if absf(d.z) < 0.9 else Vector3.UP).normalized()
	var t := d.cross(s)
	for i in 8:
		var p := (s * cos(TAU * i / 8) + t * sin(TAU * i / 8)) * r
		var q := (s * cos(TAU * (i + 1) / 8) + t * sin(TAU * (i + 1) / 8)) * r
		quad(a + p, a + q, b + q, b + p, col)


func _ore() -> void: # fills two cells by one
	for i in 11:
		var lead := i < 3
		var x := (i - 1) * 0.55 if lead else rng.randf_range(-0.88, 0.88)
		var z := rng.randf_range(-0.12, 0.1) if lead else rng.randf_range(-0.36, 0.38)
		var tall := rng.randf_range(1.05, 1.5) if lead else rng.randf_range(0.35, 0.85)
		var r := rng.randf_range(0.2, 0.27) if lead else rng.randf_range(0.1, 0.17)
		var lean := Vector3(x * 0.35 + rng.randfn() * 0.1, 0, z * 0.7 + rng.randfn() * 0.1)
		var at := Vector3(x, -0.1, z)
		var col := Color(rng.randf_range(0.2, 0.9), 0, 0)
		tube([[at, r * 0.8], [at + lean * 0.25 + Vector3(0, tall * 0.3, 0), r], [at + lean * 0.75 + Vector3(0, tall * 0.75, 0), r * 0.9], [at + lean + Vector3(0, tall, 0), 0.02]], 6, col)


func _vent() -> void: # three cells across
	var k := 20
	var shape := [[1.46, -0.1], [1.3, 0.16], [1.12, 0.3], [0.94, 0.62], [0.74, 0.86], [0.56, 0.8], [0.46, 0.45], [0.0, 0.4]]
	var jag: Array[float] = []
	for i in k * 8:
		jag.append(rng.randf_range(0.82, 1.1))
	for r in shape.size() - 1:
		for i in k:
			var j := (i + 1) % k
			var p: Array[Vector3] = []
			for q: Array in [[r, i], [r, j], [r + 1, j], [r + 1, i]]:
				var a: float = TAU * (q[1] + 0.5 * (q[0] % 2)) / k
				var w: float = jag[(int(q[1]) / 2) + q[0] * k] * jag[q[1]] if q[0] < 6 else 1.0
				p.append(Vector3(cos(a) * shape[q[0]][0] * minf(w, 1.0), shape[q[0]][1] * w, sin(a) * shape[q[0]][0] * minf(w, 1.0)))
			var col := Color("8d827b").lightened(rng.randf() * 0.14)
			if r == 4:
				col = Color("a9ae88")
			elif r > 4:
				col = Color(0.4, 0.46, 0.38) if r == 5 else Color(0.62, 0.86, 0.7, 0.8)
			quad(p[0], p[1], p[2], p[3], col)
	for i in 8:
		var a := TAU * (i + rng.randf() * 0.6) / 8.0
		var s := rng.randf_range(0.18, 0.36)
		blob(Vector3(cos(a), 0.1, sin(a)) * Vector3(1.42 - s, 1, 1.42 - s), Vector3(s, s * rng.randf_range(0.8, 1.6), s), Color("958a83"), 0.3, 4)


func _portal() -> void: # a tunnel's mouth, looks to +x
	var s := Color("8d8994")
	for z: float in [-1.0, 1.0]:
		box(Vector3(-1.2, -0.3, z * 2.2), Vector3(3.4, 3.1, 0.7), s)
		box(Vector3(0.35, -0.3, z * 2.2), Vector3(0.6, 3.3, 0.95), s.darkened(0.15), 0.0, 0.94)
		box(Vector3(0.68, 2.2, z * 2.2), Vector3(0.1, 0.24, 0.3), Color(1.0, 0.6, 0.35, 0.0))
	box(Vector3(-1.2, 2.7, 0), Vector3(3.4, 0.35, 5.1), s)
	for i in 4:
		box(Vector3(-2.5 + i * 0.85, 3.0, 0), Vector3(0.3, 0.2, 5.2), s.darkened(0.2))
	box(Vector3(0.35, 2.55, 0), Vector3(0.6, 0.75, 5.4), s.darkened(0.1), 0.0, 0.94)
	for i in 8:
		box(Vector3(0.64, 2.66, -1.92 + i * 0.55), Vector3(0.06, 0.34, 0.3), Color("e8b84c") if i % 2 else Color("3c3a40"))
	box(Vector3(-0.4, -0.2, 0), Vector3(0.2, 3.0, 3.8), Color("141216"))
