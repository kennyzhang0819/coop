extends "res://view/terrain3d.gd"
## The mesa's land from its cells: floor, high ground, rock that rises in tables, what lies where, and the lines cliffs
## stand along. Everything it finds out is plain data, so that it can be kept (cache3d.gd). See docs/art-maps.md, The mesa.

const SKINS: Array[String] = ["pan", "ripple", "clay", "gravel", "rock", "court", "bed", "red"]
const TIERS := [0.45, 3.4, 8.2] # metres into the rock where each table begins
const RISES := [3.0, 3.1, 4.0]
const REGION := 48 # nodes

var lines := {} # "high", "rim", 0, 1, 2 -> outlines
var into := PackedFloat32Array() # how deep in the rock a node lies, below 0 outside
var heap := PackedFloat32Array() # height of what one sees, rock or not
var cap := PackedFloat32Array() # what rises higher here hides walkable ground behind it
var weights: Array[Image] = []
var stairs := PackedByteArray()

var _to: Variant
var _broad := FastNoiseLite.new()


func _init(g: Ground, l: Dictionary) -> void:
	super(g, l)
	_broad.seed = int(l.seed) + 31
	_broad.frequency = 0.05
	_broad.fractal_octaves = 3
	for q: Array in l.get("flats", []): # what is built on lies at one height: 0 or 2
		for y in range(int((q[1] + Ground.PAD) * 2), int((q[3] + Ground.PAD) * 2) + 1):
			for x in range(int((q[0] + Ground.PAD) * 2), int((q[2] + Ground.PAD) * 2) + 1):
				var i := x + y * g.w
				if q.size() > 4 and g.open[i] > 0.6:
					_f[Ground.UPPER][i] = 0.9 if q[4] > 0 else -0.9
					g.field[Ground.UPPER][i] = _f[Ground.UPPER][i]


## Meshes a region, without materials, and all that is traced and weighed.
func work() -> Dictionary:
	_heap()
	var g := ground
	var never := PackedFloat32Array()
	never.resize(g.w * g.h)
	never.fill(-1.0)
	for l in range(Ground.ROCK, Ground.LAYERS):
		_f[l] = never
	_weigh()
	var meshes := {}
	for cy in range(0, g.h - 1, REGION):
		for cx in range(0, g.w - 1, REGION):
			var m := _cloth(cx, cy)
			if m != null:
				meshes[Vector2i(cx / REGION, cy / REGION)] = m
	_trace(_f[Ground.UPPER], "high")
	_trace(_f[0], "rim")
	for t in 3:
		var at := PackedFloat32Array()
		at.resize(into.size())
		for i in at.size():
			at[i] = _depth(i, t)
		_trace(at, t)
	return {"meshes": meshes, "lines": lines, "into": into, "heap": heap, "cap": cap, "weights": weights, "tris": tris}


func take(kept: Dictionary) -> void:
	lines = kept.lines
	into = kept.into
	heap = kept.heap
	cap = kept.cap
	tris = kept.tris
	weights.assign(kept.weights)


func _trace(field: PackedFloat32Array, name: Variant) -> void:
	var was := _f[0]
	_f[0] = field
	_to = name
	lines[name] = []
	_cliff(0)
	_f[0] = was


func _hang(_l: int, line: PackedVector2Array, ring: bool) -> void:
	lines[_to].append({"line": line, "ring": ring})


## Above 0 on table `t`.
func _depth(i: int, t: int) -> float:
	var p := ground.place(i)
	var v := _broad.get_noise_2d(p.x + t * 60.0, p.y * 1.1)
	return into[i] - TIERS[t] - (v * [0.0, 3.0, 6.0][t] + (0.0 if t == 0 else ground._noise.get_noise_2d(p.x, p.y + t * 30.0) * 1.0))


func _heap() -> void:
	var g := ground
	var n := g.w * g.h
	into = g.field[Ground.ROCK].duplicate()
	heap.resize(n)
	cap.resize(n)
	var flats: Array = look.get("flats", [])
	for x in g.w:
		var last := -999.0 # height of a sight line that just clears the last walkable node to the north
		for y in g.h:
			var i := x + y * g.w
			last = g.walk[i] + 0.25 if g.open[i] <= 0.0 else last + Ground.STEP * 1.35
			cap[i] = last if last > -9.0 else 99.0
	for i in n: # field[ROCK] ends at 6; deeper in it is the distance itself
		var p := g.place(i)
		if into[i] > 3.0:
			into[i] = maxf(into[i], g.open[i] - 1.2)
		if g.rim[i] < 2.8:
			into[i] = minf(into[i], (g.rim[i] - 1.5) * 1.6)
		for q: Array in flats:
			into[i] = minf(into[i], maxf(maxf(q[0] - p.x, p.x - q[2]), maxf(q[1] - p.y, p.y - q[3])))
	var wide := into.duplicate() # how deep the rock is somewhere near: a narrow strip of it stays low
	for turn in 2:
		for i in range(1, n - 1):
			var j := i if turn == 0 else n - 1 - i
			var o := -1 if turn == 0 else 1
			var up := j + o * g.w
			if up > 0 and up < n - 1:
				wide[j] = maxf(wide[j], maxf(wide[j + o], maxf(wide[up], maxf(wide[up + 1], wide[up - 1]))) - 0.14)
	for i in n:
		var p := g.place(i)
		if g.open[i] <= 0.0:
			heap[i] = g.walk[i]
			continue
		var base := Ground.HIGH * smoothstep(-0.8, 0.8, g.field[Ground.UPPER][i])
		var h := base
		var tall := 1.0 + 0.45 * _broad.get_noise_2d(p.x * 0.7 + 300.0, p.y * 0.7)
		tall *= smoothstep(0.3, 2.3, wide[i])
		for t in 3:
			h += RISES[t] * tall * smoothstep(-0.15, 1.1, _depth(i, t))
		var d := into[i]
		h += (g._noise.get_noise_2d(p.x * 1.6, p.y * 1.6) * 0.45 + d * 0.03) * smoothstep(1.2, 3.0, d)
		if d > 0.0:
			h = base + minf(h - base, maxf(0.35, cap[i] - base))
		heap[i] = h


## What one sees from above.
func top_at(p: Vector2) -> float:
	if ground.cell(floori(p.x), floori(p.y)) != 0:
		return ground.height_at(p)
	if ground.sample(ground.rim, p) < 0.0:
		return ground.deep
	return ground.sample(heap, p)


## One mesh of floor, high ground and rock. COLOR: high ground, rock.
func _cloth(cx: int, cy: int) -> ArrayMesh:
	var m := ArrayMesh.new()
	var g := ground
	var span := REGION
	var half: int = CHUNK * 2
	for y in range(cy, mini(cy + span, g.h - 1), half): # terrain3d cuts in chunks of its own size
		for x in range(cx, mini(cx + span, g.w - 1), half):
			_caps(m, x, y, null)
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var col := PackedColorArray()
	var idx := PackedInt32Array()
	var known := {}
	for y in range(maxi(1, cy), mini(cy + span, g.h - 2)):
		for x in range(maxi(1, cx), mini(cx + span, g.w - 2)):
			var i := x + y * g.w
			if into[i] <= 0.0 and into[i + 1] <= 0.0 and into[i + g.w] <= 0.0 and into[i + g.w + 1] <= 0.0:
				continue
			var q := [i, i + 1, i + g.w + 1, i + g.w]
			for k: int in q:
				if not known.has(k):
					known[k] = v.size()
					var p := g.place(k)
					v.append(Vector3(p.x, heap[k] if into[k] > 0.0 else heap[k] - 0.4, p.y))
					nn.append(Vector3(heap[k - 1] - heap[k + 1], Ground.STEP * 2.0, heap[k - g.w] - heap[k + g.w]).normalized())
					col.append(Color(float(g.field[Ground.UPPER][k] > 0.0), 1.0, 0.0))
			for k: int in [0, 1, 2, 0, 2, 3]:
				idx.append(known[q[k]])
	if not idx.is_empty():
		tris += idx.size() / 3
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v
		a[Mesh.ARRAY_NORMAL] = nn
		a[Mesh.ARRAY_COLOR] = col
		a[Mesh.ARRAY_INDEX] = idx
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	if m.get_surface_count() == 0:
		return null
	for key: Vector2i in _walls: # a plain sheet under the edge of high ground, behind the pieces that stand there
		var a: Array = _walls[key]
		for i in a[Mesh.ARRAY_VERTEX].size():
			a[Mesh.ARRAY_VERTEX][i] -= a[Mesh.ARRAY_NORMAL][i] * 0.3
		var c := PackedColorArray()
		c.resize(a[Mesh.ARRAY_VERTEX].size())
		c.fill(Color(0, 1, 0))
		a[Mesh.ARRAY_COLOR] = c
		a[Mesh.ARRAY_TEX_UV] = null
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	_walls.clear()
	var one := SurfaceTool.new() # one draw a region
	for s in m.get_surface_count():
		one.append_from(m, s, Transform3D())
	return one.commit()


func height_picture() -> ImageTexture:
	var low := heap.duplicate()
	return ImageTexture.create_from_image(Image.create_from_data(ground.w, ground.h, false, Image.FORMAT_RF, low.to_byte_array()))


static func _along(p: Vector2, line: Array) -> float:
	var d := 999.0
	for i in line.size() - 1:
		d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, Vector2(line[i][0], line[i][1]), Vector2(line[i + 1][0], line[i + 1][1]))))
	return d


## Four pictures of a texel a node: ripple, clay, gravel, rock; court, bed, red, shade; ways, scorch, stairs, light of fires.
func _weigh() -> void:
	var g := ground
	var n := g.w * g.h
	var b: Array[PackedByteArray] = []
	for i in 3:
		b.append(PackedByteArray())
		b[i].resize(n * 4)
	var ways := _ways()
	var smooth := g._blur(heap, 10)
	var stony := PackedByteArray() # on open ground `into` is no distance: it hardly changes there
	stony.resize(n)
	for i in n:
		stony[i] = int(into[i] > 0.0)
	var away := g._spread(stony)
	var spots: Array = look.get("spots", [])
	var strokes: Array = look.get("strokes", [])
	var steps: Array = look.get("stairs", [])
	var near := strokes.map(func(q: Array) -> Rect2: # where each may reach
		var r := Rect2(q[2][0][0], q[2][0][1], 0, 0)
		for v: Array in q[2]:
			r = r.expand(Vector2(v[0], v[1]))
		return r.grow(q[1] * 1.6))
	for i in n:
		var p := g.place(i)
		var v := _broad.get_noise_2d(p.x * 1.5, p.y * 1.5)
		var u := _broad.get_noise_2d(p.x * 1.5 + 200.0, p.y * 1.5)
		var t := _broad.get_noise_2d(p.x * 0.8, p.y * 0.8 + 200.0)
		var fine := g._noise.get_noise_2d(p.x * 2.0, p.y * 2.0)
		var high := g.field[Ground.UPPER][i] > -0.05
		var d := into[i]
		var w := {"ripple": smoothstep(0.08, 0.42, v) * 0.85, "clay": 0.0, "gravel": smoothstep(0.12, 0.42, u) * 0.75, "rock": 0.0, "court": 0.0, "bed": 0.0, "red": smoothstep(0.16, 0.45, t) * 0.8}
		# bare stone shows by cliffs and on them, sand gathers in between
		w.rock = maxf(smoothstep(2.4, 0.6, away[i] + fine * 1.6) * 0.8 * float(d <= 0.0), 0.7 * smoothstep(-0.3, 0.2, d) * smoothstep(1.2, 0.2, d + fine))
		if d > 1.5:
			w.ripple = smoothstep(0.05, 0.3, v + fine * 0.4) * smoothstep(1.5, 3.0, d)
			w.rock = maxf(w.rock, smoothstep(0.12, 0.35, u + fine * 0.3) * 0.9 * smoothstep(1.8, 3.2, d))
			w.gravel *= 0.6
		if high and g.field[Ground.UPPER][i] < 2.5:
			w.rock = maxf(w.rock, 0.75 * smoothstep(2.4, 0.4, g.field[Ground.UPPER][i] + fine))
		for q: Vector2 in look.pads:
			w.court = maxf(w.court, 1.05 * (1.0 - smoothstep(4.6, 7.5, p.distance_to(q) + fine * 2.0)))
		for s in strokes.size(): # what, half its width, points
			if not near[s].has_point(p):
				continue
			var q: Array = strokes[s]
			var k := 1.0 - smoothstep(q[1] * 0.55, q[1], _along(p, q[2]) + (v + fine * 0.5) * q[1] * 0.35)
			w[q[0]] = maxf(w[q[0]], k * 1.15)
			if q[0] in ["bed", "clay"]:
				w.red *= 1.0 - k
				w.ripple *= 1.0 - k * 0.6
		var scorch := 0.0
		for q: Array in spots: # what, x, y, radius
			var far := p.distance_to(Vector2(q[1], q[2]))
			if far > q[3] * 1.5:
				continue
			var k := 1.0 - smoothstep(q[3] * 0.45, q[3], far + (v + fine) * q[3] * 0.3)
			if q[0] == "scorch":
				scorch = maxf(scorch, k)
			else:
				w[q[0]] = maxf(w[q[0]], k * 1.15)
				if q[0] in ["court", "clay"]:
					w.red *= 1.0 - k * 0.8
					w.gravel *= 1.0 - k * 0.7
		var stair := 0.0
		if g.open[i] <= 0.0 and g.walk[i] > 0.02 and g.walk[i] < Ground.HIGH - 0.02:
			var made := steps.any(func(q: Array) -> bool: return p.x > q[0] and p.y > q[1] and p.x < q[2] and p.y < q[3])
			stair = float(made)
			if made:
				w.court = 1.0
			else:
				w.rock = 0.55 + 0.5 * v
				w.gravel = maxf(w.gravel, 0.45 + 0.6 * u)
		var shade := clampf((smooth[i] - heap[i]) * 0.42, 0.0, 1.0) if g.rim[i] > 0.0 else 0.0
		var put := [w.ripple, w.clay, w.gravel, w.rock, w.court, w.bed, w.red, shade, ways[i], scorch, stair, 0.0]
		for k in 12:
			b[k / 4][i * 4 + k % 4] = int(clampf(put[k] * 0.8, 0.0, 1.0) * 255.0) if k < 7 else int(clampf(put[k], 0.0, 1.0) * 255.0)
	for i in 3:
		weights.append(Image.create_from_data(g.w, g.h, false, Image.FORMAT_RGBA8, b[i]))


## The ways between places, trodden.
func _ways() -> PackedFloat32Array:
	var g := ground
	var a := AStarGrid2D.new()
	a.region = Rect2i(Vector2i.ZERO, g.size)
	a.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	a.update()
	for y in g.size.y:
		for x in g.size.x:
			var c := Vector2i(x, y)
			if g.cell(x, y) == 0:
				a.set_point_solid(c)
			else: # a little wandering, and room at the sides
				var tight := 0.0
				for d: Vector2i in [Vector2i(2, 0), Vector2i(-2, 0), Vector2i(0, 2), Vector2i(0, -2)]:
					tight += float(g.cell(x + d.x, y + d.y) == 0)
				a.set_point_weight_scale(c, 1.0 + tight + 1.8 * absf(g._noise.get_noise_2d(x * 0.9, y * 0.9 + 40.0)))
	var out := PackedFloat32Array()
	out.resize(g.w * g.h)
	for q: Array in look.get("paths", []):
		for c in a.get_id_path(Vector2i(int(q[0][0]), int(q[0][1])), Vector2i(int(q[1][0]), int(q[1][1]))):
			for v in range(-5, 6):
				for u in range(-5, 6):
					var i := (c.x + Ground.PAD) * 2 + 1 + u + ((c.y + Ground.PAD) * 2 + 1 + v) * g.w
					out[i] = maxf(out[i], 1.0 - smoothstep(0.7, 2.5, Vector2(u, v).length() * Ground.STEP))
	return out


## Fires light the ground from a picture, not as lights.
func shine(fires: Array, reach: float) -> void:
	var g := ground
	var b := weights[2].get_data()
	var r := ceili(reach / Ground.STEP)
	for p: Vector3 in fires:
		var c := Vector2i(((Vector2(p.x, p.z) + Vector2.ONE * Ground.PAD) / Ground.STEP).round())
		for y in range(maxi(0, c.y - r), mini(g.h, c.y + r + 1)):
			for x in range(maxi(0, c.x - r), mini(g.w, c.x + r + 1)):
				var i := x + y * g.w
				var d := Vector3(g.place(i).x, heap[i], g.place(i).y) - p
				if d.y < 0.2:
					b[i * 4 + 3] = mini(255, b[i * 4 + 3] + int(pow(clampf(1.0 - d.length() / reach, 0.0, 1.0), 1.7) * 255.0))
	weights[2] = Image.create_from_data(g.w, g.h, false, Image.FORMAT_RGBA8, b)
