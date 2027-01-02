extends RefCounted
## Small meshes that spells stand on the land or throw: they stand along +Y, a metre is a metre. UV.x of a corner is how light it is
## painted, UV.y 1 where it takes a second paint, and UV2.x which. Drawn by spell_body.gdshader.

const ALL: Array[String] = ["thorn", "crystal", "bud", "bomb", "nuke", "cap", "rock", "drop", "fang", "leaf", "ice", "bee", "horn", "slab", "blade", "mushroom", "skull"]
const Spells := preload("res://view/fx_spells.gd")

static var _made := {}


static func get_mesh(name: String) -> Mesh:
	if not _made.has(name):
		_made[name] = _make(name)
	return _made[name]


static func _make(name: String) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	match name:
		"thorn": # a horn that bends over
			_turn(s, [[0.0, 0.20, 0.2], [0.25, 0.17, 0.35], [0.5, 0.125, 0.5], [0.75, 0.07, 0.75], [1.0, 0.0, 1.0]], 7, func(y: float) -> Vector2: return Vector2(0.42 * y * y, 0.0))
		"fang":
			_turn(s, [[0.0, 0.10, 0.1], [0.3, 0.13, 0.4], [0.65, 0.08, 0.7], [1.0, 0.0, 1.0]], 6, func(y: float) -> Vector2: return Vector2(0.55 * y * (y - 0.35), 0.0))
		"crystal":
			_turn(s, [[-0.1, 0.10, 0.1], [0.55, 0.19, 0.45], [1.0, 0.0, 1.0]], 6, func(_y: float) -> Vector2: return Vector2.ZERO, true)
		"ice": # a block about a body, one metre about and high; every edge is cut and catches the light
			var rings: Array = []
			for row: Array in [[0.0, 0.94, 0.0], [0.62, 1.04, 0.05], [1.0, 0.56, 0.22]]:
				rings.append(range(6).map(func(j: int) -> Vector3:
					var a: float = TAU * (j + 0.22 * sin(j * 2.4)) / 6.0
					return Vector3(cos(a) * row[1] + row[2], row[0] + 0.10 * sin(j * 1.9) * row[0], sin(a) * row[1])))
			for i in 2:
				for j in 6:
					_facet(s, [rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % 6], rings[i][(j + 1) % 6]], 0.16 + 0.16 * (j % 2) + 0.14 * i)
			_facet(s, [rings[2][0], rings[2][5], rings[2][4], rings[2][3], rings[2][2], rings[2][1]], 0.62)
		"bud": # closed petals, each with a rib
			for i in 6:
				_petal(s, i * TAU / 6.0, 0.36, 1.0, i % 2)
		"horn": # a claw with rings, that bends far over; its tip is hot
			_turn(s, [[-0.1, 0.20, 0.05], [0.10, 0.20, 0.25], [0.13, 0.17, 0.02], [0.28, 0.17, 0.35], [0.31, 0.14, 0.05], [0.46, 0.135, 0.45], [0.49, 0.11, 0.15], [0.64, 0.10, 0.55], [0.80, 0.06, 0.75], [1.0, 0.0, 1.0]], 8, func(y: float) -> Vector2: return Vector2(0.62 * maxf(y, 0.0) * maxf(y, 0.0), 0.0))
		"blade": # an ivory plate, long and pointed, with a ridge
			for side: float in [1.0, -1.0]:
				_tri(s, [Vector3(0, 0, 0.0), Vector3(0.0, 0.62, 0.07), Vector3(0.15 * side, 0.62, 0.0)], [0.25, 0.75, 0.45], -1, side < 0.0)
				_tri(s, [Vector3(0.0, 0.62, 0.07), Vector3(0, 1.0, 0.0), Vector3(0.15 * side, 0.62, 0.0)], [0.75, 1.0, 0.45], -1, side < 0.0)
		"mushroom": # an acid cap with dark ribs on a dark stem, its gills lit; no face
			_turn(s, [[0.0, 0.17, 0.2], [0.25, 0.10, 0.45], [0.60, 0.085, 0.8]], 7, func(y: float) -> Vector2: return Vector2(0.10 * y * y, 0.0))
			_turn(s, [[0.60, 0.085, 1.0, Spells.SPORE], [0.50, 0.42, 0.75, Spells.SPORE], [0.46, 0.52, 0.95, Spells.SPORE]], 14, func(_y: float) -> Vector2: return Vector2(0.04, 0.0))
			var rows := [[0.46, 0.52, 0.95], [0.56, 0.51, 0.36], [0.74, 0.39, 0.50], [0.88, 0.20, 0.70], [0.93, 0.0, 0.92]]
			for i in rows.size() - 1:
				for j in 14:
					var v: Array = []
					var l: Array = []
					for c: Array in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
						var q: float = TAU * c[1] / 14.0
						v.append(Vector3(0.04 + cos(q) * rows[c[0]][1], rows[c[0]][0], sin(q) * rows[c[0]][1]))
						l.append(rows[c[0]][2] - (0.13 if j % 2 == 0 and i > 0 else 0.0))
					_tri(s, [v[0], v[1], v[2]], [l[0], l[1], l[2]], Spells.SPORE)
					if i < rows.size() - 2:
						_tri(s, [v[0], v[2], v[3]], [l[0], l[2], l[3]], Spells.SPORE)
		"slab": # a broken plate of the land, a metre across
			_turn(s, [[-0.14, 0.34, 0.0], [0.02, 0.50, 0.25], [0.13, 0.44, 0.85], [0.15, 0.0, 0.75]], 5, func(y: float) -> Vector2: return Vector2(0.10 * y, 0.06), true)
		"bee": # it flies towards +X
			for row: Array in [[[-0.55, 0.0, 0.2, Spells.EARTH], [-0.38, 0.16, 0.2, Spells.EARTH]], [[-0.38, 0.16, 0.6], [-0.18, 0.27, 0.7]], [[-0.18, 0.27, 0.1, Spells.EARTH], [0.0, 0.29, 0.15, Spells.EARTH]], [[0.0, 0.29, 0.6], [0.20, 0.25, 0.7]], [[0.20, 0.25, 0.1, Spells.EARTH], [0.42, 0.15, 0.2, Spells.EARTH], [0.50, 0.0, 0.2, Spells.EARTH]]]:
				_turn(s, row, 7, func(_y: float) -> Vector2: return Vector2.ZERO)
		"leaf":
			_petal(s, 0.0, 0.5, 1.0, 0)
		"bomb":
			_turn(s, _ball_rows(0.30, 0.30), 10, func(_y: float) -> Vector2: return Vector2.ZERO)
			_turn(s, [[0.24, 0.315, 0.7, Spells.SUN], [0.36, 0.315, 0.7, Spells.SUN]], 10, func(_y: float) -> Vector2: return Vector2.ZERO)
			_turn(s, [[0.56, 0.11, 0.5, Spells.SUN], [0.68, 0.09, 0.9, Spells.SUN], [0.68, 0.0, 0.9, Spells.SUN]], 8, func(_y: float) -> Vector2: return Vector2.ZERO)
		"nuke": # nose down
			_turn(s, [[0.0, 0.0, 0.9, Spells.FIRE], [0.18, 0.17, 0.6, Spells.FIRE], [0.45, 0.28, 0.3, Spells.FIRE]], 10, func(_y: float) -> Vector2: return Vector2.ZERO)
			_turn(s, [[0.45, 0.28, 0.5], [0.95, 0.30, 0.55], [1.35, 0.20, 0.4], [1.5, 0.12, 0.2], [1.5, 0.0, 0.1]], 10, func(_y: float) -> Vector2: return Vector2.ZERO)
			for i in 4:
				var d := Vector3(cos(i * PI / 2.0 + 0.4), 0, sin(i * PI / 2.0 + 0.4))
				for side in 2:
					_tri(s, [d * 0.2 + Vector3(0, 1.05, 0), d * 0.52 + Vector3(0, 1.75, 0), d * 0.12 + Vector3(0, 1.5, 0)], [0.5, 1.0, 0.4], Spells.SUN, side == 1)
		"cap": # a toadstool
			_turn(s, [[0.0, 0.11, 0.2, Spells.BONE], [0.45, 0.08, 0.6, Spells.BONE]], 7, func(_y: float) -> Vector2: return Vector2.ZERO)
			_turn(s, [[0.40, 0.07, 0.0], [0.36, 0.34, 0.1], [0.44, 0.36, 0.4], [0.60, 0.27, 0.7], [0.72, 0.0, 1.0]], 9, func(_y: float) -> Vector2: return Vector2.ZERO)
		"drop":
			_turn(s, _ball_rows(0.0, 0.5), 10, func(_y: float) -> Vector2: return Vector2.ZERO)
		"rock":
			_turn(s, [[-0.3, 0.0, 0.1], [-0.18, 0.30, 0.2], [0.06, 0.40, 0.5], [0.28, 0.22, 0.9], [0.34, 0.0, 1.0]], 6, func(y: float) -> Vector2: return Vector2(0.1 * sin(y * 9.0), 0.08 * cos(y * 7.0)), true)
		"skull": # it looks along +X
			_turn(s, [[-0.34, 0.0, 0.1], [-0.30, 0.17, 0.2], [-0.14, 0.24, 0.35], [0.0, 0.36, 0.55], [0.20, 0.35, 0.8], [0.36, 0.18, 1.0], [0.40, 0.0, 1.0]], 8, func(y: float) -> Vector2: return Vector2(0.10 if y < -0.1 else 0.0, 0.0))
			for side: float in [-1.0, 1.0]:
				for k: float in [0.0, 1.0]:
					var c := Vector3(0.36, -0.02, 0.16 * side)
					_tri(s, [c + Vector3(0.0, 0.14, -0.11), c + Vector3(-0.02, 0.12, 0.11), c + Vector3(0.0, -0.14, 0.10)] if k == 0.0 else [c + Vector3(0.0, 0.14, -0.11), c + Vector3(0.0, -0.14, 0.10), c + Vector3(0.0, -0.13, -0.08)], [0.05, 0.05, 0.05], Spells.NIGHT, true)
	return s.commit()


static func _ball_rows(mid: float, r: float) -> Array:
	var rows: Array = []
	for i in 8:
		var a := PI * (i / 7.0 - 0.5)
		rows.append([mid + sin(a) * r, cos(a) * r, 0.35 + 0.3 * sin(a)])
	return rows


## A body of turned rows [height, radius, light, second paint], its middle bent by `bend`.
static func _turn(s: SurfaceTool, rows: Array, n: int, bend: Callable, flat := false) -> void:
	for i in rows.size() - 1:
		for j in n:
			var v: Array[Vector3] = []
			var l: Array[float] = []
			for c: Array in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
				var row: Array = rows[c[0]]
				var a: float = TAU * (c[1] % n) / n
				var m: Vector2 = bend.call(row[0])
				v.append(Vector3(m.x + cos(a) * row[1], row[0], m.y + sin(a) * row[1]))
				l.append(row[2] + (0.12 if flat and j % 2 == 0 else 0.0))
			var paint: int = rows[i][3] if rows[i].size() > 3 else -1
			for t: Array in [[0, 1, 2], [0, 2, 3]]:
				if v[t[0]].is_equal_approx(v[t[1]]) or v[t[1]].is_equal_approx(v[t[2]]) or v[t[0]].is_equal_approx(v[t[2]]):
					continue
				var k: Array = t.map(func(q: int) -> Vector3: return v[q])
				if flat:
					_tri(s, k, t.map(func(q: int) -> float: return l[q]), paint)
				else:
					for q: int in t:
						var row: Array = rows[i if q in [0, 3] else i + 1]
						var m2: Vector2 = bend.call(row[0])
						var out := Vector3(v[q].x - m2.x, 0, v[q].z - m2.y)
						var slope: float = (rows[i][1] - rows[i + 1][1]) / maxf(absf(rows[i + 1][0] - rows[i][0]), 0.001)
						s.set_normal((out.normalized() + Vector3.UP * clampf(slope, -3.0, 3.0)).normalized() if out.length() > 0.001 else Vector3.UP * signf(slope))
						s.set_uv(Vector2(l[q], float(paint >= 0)))
						s.set_uv2(Vector2(paint, 0))
						s.add_vertex(v[q])


static func _tri(s: SurfaceTool, v: Array, l: Array, paint := -1, turned := false) -> void:
	var n: Vector3 = ((v[2] - v[0]) as Vector3).cross(v[1] - v[0]).normalized()
	for q: int in ([0, 2, 1] if turned else [0, 1, 2]):
		s.set_normal(-n if turned else n)
		s.set_uv(Vector2(l[q], float(paint >= 0)))
		s.set_uv2(Vector2(paint, 0))
		s.add_vertex(v[q])


## One petal of a bud, bowed outwards, in two halves with the rib between them.
static func _petal(s: SurfaceTool, turn: float, wide: float, tall: float, back: int) -> void:
	var n := 6
	var rows: Array = []
	for i in n + 1:
		var y := i / float(n)
		var out := (0.10 + 0.34 * sin(PI * minf(1.0, y * 0.95 + 0.05))) * (1.0 - 0.10 * back)
		var w := wide * 0.62 * sin(PI * pow(clampf(y * 0.97 + 0.03, 0.0, 1.0), 0.75))
		rows.append([y * tall, out if y < 1.0 else 0.03, w])
	for i in n:
		for side: float in [-1.0, 1.0]:
			var a: Array = rows[i]
			var b: Array = rows[i + 1]
			var v := [Vector3(a[1], a[0], 0), Vector3(b[1], b[0], 0), Vector3(b[1] * 0.80, b[0], b[2] * side), Vector3(a[1] * 0.80, a[0], a[2] * side)]
			v = v.map(func(q: Vector3) -> Vector3: return q.rotated(Vector3.UP, turn))
			var rib := 0.95
			var blade := 0.25 + 0.35 * (i / float(n))
			_tri(s, [v[0], v[1], v[2]], [rib, rib, blade], -1, side > 0.0)
			if a[2] > 0.001:
				_tri(s, [v[0], v[2], v[3]], [rib, blade, blade], -1, side > 0.0)


## A flat face with a light border, for what has cut edges.
static func _facet(s: SurfaceTool, v: Array, light: float) -> void:
	var mid := Vector3.ZERO
	for p: Vector3 in v:
		mid += p / v.size()
	if ((v[2] - v[0]) as Vector3).cross(v[1] - v[0]).dot(mid - Vector3(0.05, 0.5, 0)) < 0.0: # it looks outwards
		v.reverse()
	var step := func(far: float) -> Array: return v.map(func(p: Vector3) -> Vector3: return p + (mid - p).normalized() * minf(far, p.distance_to(mid) * far * 4.0))
	var rim: Array = step.call(0.035)
	var inner: Array = step.call(0.115)
	for i in v.size():
		var j := (i + 1) % v.size()
		for q: Array in [[v, rim, 0.0], [rim, inner, 1.0]]: # a dark seam towards the next block, then the light edge
			_tri(s, [q[0][i], q[0][j], q[1][j]], [q[2], q[2], q[2]])
			_tri(s, [q[0][i], q[1][j], q[1][i]], [q[2], q[2], q[2]])
		_tri(s, [inner[i], inner[j], mid], [light, light, light + 0.1])
