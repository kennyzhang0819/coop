extends RefCounted
## Small meshes of what flies, made once: they look along +X, a metre is a metre. Alpha of a corner is how much it glows.

const STEEL := Color(0.55, 0.57, 0.62, 0.0)
const DARK := Color(0.20, 0.19, 0.21, 0.0)
const BRASS := Color(0.80, 0.60, 0.28, 0.0)
const BONE := Color(0.88, 0.80, 0.64, 0.0)

static var _made := {}


static func get_mesh(name: String) -> Mesh:
	if not _made.has(name):
		_made[name] = _make(name)
	return _made[name]


static func _make(name: String) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	match name:
		"arrow":
			_turn(s, [[-0.62, 0.012, Color(1, 1, 1, 0.7)], [0.25, 0.018, Color(1, 1, 1, 0.9)], [0.26, 0.075, Color(1, 1, 1, 1.0)], [0.62, 0.0, Color(1, 1, 1, 1.0)]], 5)
			for i in 3:
				_fin(s, i * TAU / 3.0, [Vector2(-0.66, 0.01), Vector2(-0.70, 0.10), Vector2(-0.46, 0.05), Vector2(-0.40, 0.01)], Color(1, 1, 1, 0.75))
		"shell":
			_turn(s, [[-0.30, 0.0, Color(1, 1, 1, 1)], [-0.30, 0.095, Color(1, 1, 1, 1)], [-0.24, 0.11, BRASS], [-0.17, 0.115, BRASS], [-0.16, 0.10, DARK], [0.08, 0.105, STEEL], [0.24, 0.07, STEEL], [0.36, 0.0, Color(1, 0.9, 0.8, 0.35)]], 9)
		"grenade":
			_turn(s, [[-0.17, 0.0, DARK], [-0.17, 0.08, DARK], [-0.10, 0.13, STEEL], [-0.05, 0.135, STEEL], [-0.04, 0.138, Color(1, 1, 1, 0.8)], [0.01, 0.138, Color(1, 1, 1, 0.8)], [0.02, 0.135, STEEL], [0.09, 0.125, STEEL], [0.19, 0.0, DARK]], 8)
		"missile":
			_turn(s, [[-0.36, 0.0, Color(1, 1, 1, 1)], [-0.35, 0.05, Color(1, 1, 1, 1)], [-0.30, 0.062, DARK], [-0.10, 0.062, STEEL], [0.02, 0.066, Color(0.82, 0.80, 0.76, 0)], [0.10, 0.064, Color(0.75, 0.22, 0.12, 0)], [0.20, 0.055, Color(0.82, 0.80, 0.76, 0)], [0.36, 0.0, DARK]], 8)
			for i in 4:
				_fin(s, i * TAU / 4.0 + 0.4, [Vector2(-0.34, 0.05), Vector2(-0.38, 0.17), Vector2(-0.26, 0.16), Vector2(-0.12, 0.05)], STEEL)
		"spine":
			_turn(s, [[-0.50, 0.0, BONE.darkened(0.5)], [-0.46, 0.035, BONE.darkened(0.45)], [-0.15, 0.05, BONE.darkened(0.12)], [0.20, 0.034, BONE], [0.62, 0.0, Color(1.0, 0.97, 0.88, 0.25)]], 6)
		"bone": # a long one with two knobs at each end, white so that it takes any tint
			var w := Color(1, 1, 1, 0)
			_turn(s, [[-0.50, 0.0, w], [-0.46, 0.13, w], [-0.36, 0.13, w], [-0.26, 0.055, w], [0.26, 0.055, w], [0.36, 0.13, w], [0.46, 0.13, w], [0.50, 0.0, w]], 5)
		"skull": # a brow, two holes, a jaw
			var w := Color(1, 1, 1, 0)
			var b := Color(0.16, 0.12, 0.12, 0)
			_turn(s, [[-0.42, 0.0, w], [-0.34, 0.26, w], [-0.08, 0.38, w], [0.12, 0.34, w], [0.20, 0.27, b], [0.28, 0.24, w], [0.48, 0.18, w], [0.50, 0.0, b]], 7)
		"larva":
			var rows: Array = []
			for i in 13:
				var k := i / 12.0
				var ring := 0.5 + 0.5 * cos(i * PI)
				rows.append([-0.34 + 0.68 * k, (0.17 * sqrt(maxf(0.0, 1.0 - pow(absf(k * 2.0 - 1.0), 2.6)))) * (0.86 + 0.18 * ring), Color(0.78, 0.55, 0.42, 0.0).lerp(Color(0.95, 0.82, 0.55, 0.22), ring)])
			_turn(s, rows, 8)
		"pod":
			var rows: Array = []
			for i in 9:
				var k := i / 8.0
				rows.append([-0.26 + 0.56 * k, 0.17 * sin(PI * pow(k, 0.75)), Color(0.42, 0.26, 0.10, 0.0).lerp(Color(1.0, 0.85, 0.45, 1.0), 1.0 if i % 3 == 1 else 0.0)])
			_turn(s, rows, 7)
			for i in 3:
				_fin(s, i * TAU / 3.0, [Vector2(-0.25, 0.02), Vector2(-0.46, 0.16), Vector2(-0.30, 0.15), Vector2(-0.12, 0.10)], Color(0.35, 0.5, 0.16, 0.0))
		"ball":
			var rows: Array = []
			for i in 8:
				var k := i / 7.0
				rows.append([-0.2 * cos(PI * k), 0.2 * sin(PI * k), Color(0.9, 0.9, 0.9, 0.45)])
			_turn(s, rows, 9)
		"lamp": # a light of the Blight, torn off: white before, violet behind, drawn out to a tail
			_turn(s, [[-0.62, 0.0, Color(0.30, 0.12, 0.62, 0.0)], [-0.30, 0.075, Color(0.44, 0.18, 0.86, 0.06)], [-0.10, 0.165, Color(0.56, 0.24, 0.98, 0.16)], [0.06, 0.20, Color(0.66, 0.34, 1.0, 0.28)], [0.17, 0.15, Color(0.86, 0.70, 1.0, 0.55)], [0.23, 0.0, Color(1, 1, 1, 0.8)]], 8)
		"wisp": # the same light as it burns over the bog: white before, pale green behind
			_turn(s, [[-0.62, 0.0, Color(0.20, 0.42, 0.18, 0.0)], [-0.30, 0.075, Color(0.34, 0.62, 0.26, 0.10)], [-0.10, 0.165, Color(0.50, 0.80, 0.36, 0.22)], [0.06, 0.20, Color(0.68, 0.94, 0.52, 0.36)], [0.17, 0.15, Color(0.90, 1.0, 0.80, 0.6)], [0.23, 0.0, Color(1, 1, 1, 0.8)]], 8)
		"boulder":
			_turn(s, [[-0.25, 0.0, Color(0.30, 0.31, 0.32, 0.0)], [-0.20, 0.15, Color(0.36, 0.37, 0.38, 0.0)], [-0.02, 0.24, Color(0.50, 0.51, 0.52, 0.0)], [0.14, 0.19, Color(0.44, 0.45, 0.46, 0.0)], [0.25, 0.0, Color(0.52, 0.53, 0.54, 0.0)]], 5)
		"reed": # cut slantwise, with a knot
			_turn(s, [[-0.62, 0.0, Color(0.42, 0.52, 0.26, 0.0)], [-0.60, 0.040, Color(0.50, 0.62, 0.32, 0.0)], [-0.08, 0.038, Color(0.62, 0.76, 0.42, 0.05)], [-0.04, 0.055, Color(0.45, 0.56, 0.28, 0.0)], [0.0, 0.038, Color(0.70, 0.84, 0.50, 0.08)], [0.40, 0.034, Color(0.80, 0.92, 0.62, 0.12)], [0.66, 0.0, Color(0.95, 1.0, 0.82, 0.3)]], 5)
		"thorn":
			_turn(s, [[-0.40, 0.0, Color(0.25, 0.4, 0.2, 0.0)], [-0.30, 0.05, Color(0.3, 0.5, 0.25, 0.0)], [0.0, 0.055, Color(0.7, 0.95, 0.85, 0.5)], [0.55, 0.0, Color(1, 1, 1, 1.0)]], 5)
		"blade":
			for i in 3:
				_fin(s, i * TAU / 3.0, [Vector2(-0.06, 0.05), Vector2(-0.16, 0.42), Vector2(0.10, 0.52), Vector2(0.10, 0.10)], Color(0.9, 0.95, 0.9, 0.4))
		"moon": # the Glaive Bat's crescent of bone, lying flat
			for i in 8:
				var q: Array = []
				for j: int in [i, i + 1]:
					var a := (j / 8.0 - 0.5) * 4.1
					var w := 0.17 * pow(maxf(0.0, cos((j / 8.0 - 0.5) * PI)), 0.55) + 0.004
					q.append_array([Vector3(cos(a), 0, sin(a)) * (0.34 - w * 0.5), Vector3(cos(a), 0, sin(a)) * (0.34 + w * 0.5)])
				_plate(s, [q[0], q[1], q[3], q[2]], 0.03)
		"shard": # a bent plate torn from armour
			_plate(s, [Vector3(-0.5, 0.05, -0.32), Vector3(0.42, -0.02, -0.40), Vector3(0.55, 0.03, 0.18), Vector3(0.05, 0.14, 0.42), Vector3(-0.45, 0.02, 0.30)], 0.05)
		"splint":
			_turn(s, [[-0.6, 0.0, Color.WHITE], [-0.42, 0.10, Color(0.8, 0.8, 0.8)], [0.1, 0.13, Color.WHITE], [0.7, 0.0, Color(0.9, 0.9, 0.9)]], 3)
		"leaf":
			_plate(s, [Vector3(-0.6, 0.0, 0.0), Vector3(-0.1, 0.06, -0.26), Vector3(0.6, -0.04, 0.0), Vector3(-0.1, 0.06, 0.26)], 0.012)
	s.index()
	return s.commit()


## Turned on a lathe about X: rows of [x, radius, colour].
static func _turn(s: SurfaceTool, rows: Array, sides: int) -> void:
	for i in rows.size() - 1:
		var a: Array = rows[i]
		var b: Array = rows[i + 1]
		var lean := Vector2(a[1] - b[1], b[0] - a[0]).normalized()
		for k in sides:
			var u := TAU * k / sides
			var v := TAU * (k + 1) / sides
			var corners := [[a, u], [b, u], [b, v], [a, u], [b, v], [a, v]]
			for c: Array in corners:
				var r := Vector3(0, cos(c[1]), sin(c[1]))
				s.set_normal((Vector3(lean.x, 0, 0) + r * lean.y).normalized())
				s.set_color(c[0][2])
				s.add_vertex(Vector3(c[0][0], 0, 0) + r * float(c[0][1]))


static func _fin(s: SurfaceTool, turn: float, line: Array, tint: Color) -> void:
	var up := Vector3(0, cos(turn), sin(turn))
	var n := Vector3(1, 0, 0).cross(up)
	for side: float in [1.0, -1.0]:
		for i in range(1, line.size() - 1):
			var t := [line[0], line[i], line[i + 1]] if side > 0.0 else [line[0], line[i + 1], line[i]]
			for p: Vector2 in t:
				s.set_normal(n * side)
				s.set_color(tint)
				s.add_vertex(Vector3(p.x, 0, 0) + up * p.y)


static func _plate(s: SurfaceTool, line: Array, thick: float) -> void:
	var up := Vector3(0, thick, 0)
	var add := func(a: Vector3, b: Vector3, c: Vector3, shade: float) -> void:
		var n := (c - a).cross(b - a).normalized()
		for p: Vector3 in [a, b, c]:
			s.set_normal(n)
			s.set_color(Color(shade, shade, shade))
			s.add_vertex(p)
	for i in range(1, line.size() - 1):
		add.call(line[0] + up, line[i] + up, line[i + 1] + up, 1.0)
		add.call(line[0], line[i + 1], line[i], 0.6)
	for i in line.size():
		var a: Vector3 = line[i]
		var b: Vector3 = line[(i + 1) % line.size()]
		add.call(a, b, b + up, 1.25)
		add.call(a, b + up, a + up, 1.25)
