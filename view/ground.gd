extends RefCounted
## The shape of a map's land in metres, from its cells alone: Ground.new(map).height_at(Vector2(x, y)). See docs/3d.md.
## Layers lie on each other: floor, upper ground with its ramps, three steps of rock. Each is where its field is above 0,
## cut off by `rim`, beyond which the land falls into a chasm or water.

const Cache := preload("res://view/cache3d.gd")
const STEP := 0.5 # metres between nodes
const PAD := 16 # cells of land drawn round the map
const HIGH := 2.0
const FLOOR := 0
const UPPER := 1
const ROCK := 2
const LAYERS := 5
const FAR := 1e9

var key := "" # what stands on this ground is as old as it
var size := Vector2i.ZERO # cells
var w := 0 # nodes
var h := 0
var cells := PackedByteArray()
var walk := PackedFloat32Array() # height of walkable ground at each node
var open := PackedFloat32Array() # distance to walkable ground
var rim := PackedFloat32Array()
var field: Array[PackedFloat32Array] = []
var top: Array[PackedFloat32Array] = []
var deep := -7.0 # how far down the land falls
var over := 0.0 # where one points at nothing but water or a chasm: the water, or as high as low ground
var steep: Array[Rect2i] = []

var _noise := FastNoiseLite.new()
var _near := PackedInt32Array() # of the last _spread


func _init(map: Dictionary, look: Dictionary) -> void:
	size = Vector2i(int(map.size[0]), int(map.size[1]))
	w = (size.x + PAD * 2) * 2 + 1
	h = (size.y + PAD * 2) * 2 + 1
	for row: String in map.rows:
		for i in row.length():
			cells.append(row.unicode_at(i) - 48)
	deep = look.get("deep", -7.0)
	over = look.get("water", 0.0)
	_noise.seed = int(look.get("seed", 1))
	_noise.frequency = 0.09
	_noise.fractal_octaves = 3
	key = Cache.key([map.rows, look.get("sunk", []), look.get("tall", 2.4), deep, _noise.seed, "res://view/ground.gd"])
	var kept := Cache.keep("ground", [key], func() -> Dictionary:
		_build(look)
		return {"walk": walk, "open": open, "rim": rim, "field": field, "top": top, "steep": steep})
	walk = kept.walk
	open = kept.open
	rim = kept.rim
	field.assign(kept.field)
	top.assign(kept.top)
	steep.assign(kept.steep)


func cell(x: int, y: int) -> int:
	return cells[x + y * size.x] if x >= 0 and y >= 0 and x < size.x and y < size.y else 0


func place(i: int) -> Vector2:
	return Vector2(i % w, i / w) * STEP - Vector2(PAD, PAD)


## Height of what one sees from above at a point: exactly the mesh on walkable cells, the top of the rock elsewhere.
func height_at(p: Vector2) -> float:
	var g := (p + Vector2(PAD, PAD)) / STEP
	var x := clampi(int(g.x), 0, w - 2)
	var y := clampi(int(g.y), 0, h - 2)
	if cell(floori(p.x), floori(p.y)) != 0:
		return _tri(walk, x, y, g)
	if _tri(rim, x, y, g) <= 0.0:
		return deep
	for l in range(LAYERS - 1, 0, -1):
		if _tri(field[l], x, y, g) > 0.0:
			return _tri(top[l], x, y, g)
	return 0.0


## The same for the pointer, marks and whoever flies: never the bed of a lake or a chasm.
func face_at(p: Vector2) -> float:
	return height_at(p) if cell(floori(p.x), floori(p.y)) != 0 else maxf(height_at(p), over)


func sample(a: PackedFloat32Array, p: Vector2) -> float:
	var g := (p + Vector2(PAD, PAD)) / STEP
	return _tri(a, clampi(int(g.x), 0, w - 2), clampi(int(g.y), 0, h - 2), g)


## Each square of nodes is two triangles, parted from its top left to its bottom right.
func _tri(a: PackedFloat32Array, x: int, y: int, g: Vector2) -> float:
	var f := Vector2(clampf(g.x - x, 0.0, 1.0), clampf(g.y - y, 0.0, 1.0))
	var i := x + y * w
	if f.x >= f.y:
		return a[i] + (a[i + 1] - a[i]) * f.x + (a[i + w + 1] - a[i + 1]) * f.y
	return a[i] + (a[i + w] - a[i]) * f.y + (a[i + w + 1] - a[i + w]) * f.x


func _build(look: Dictionary) -> void:
	var n := w * h
	var low := PackedByteArray() # nodes of each kind of ground
	var up := PackedByteArray()
	var ramp := PackedByteArray()
	for a: PackedByteArray in [low, up, ramp]:
		a.resize(n)
	# where upper and lower ground touch with no ramp, the upper cells slope as one
	var soft := {}
	for y in size.y:
		for x in size.x:
			if cell(x, y) == 2:
				for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
					if cell(x + d.x, y + d.y) in [1, 4]:
						steep.append(Rect2i(x, y, 1, 1))
						for v in range(-2, 3):
							for u in range(-2, 3):
								if cell(x + u, y + v) == 2:
									soft[Vector2i(x + u, y + v)] = true
	for y in size.y:
		for x in size.x:
			var c := cell(x, y)
			if c == 0:
				continue
			var i := (x + PAD) * 2 + (y + PAD) * 2 * w
			for v in 3:
				for u in 3:
					var j := i + u + v * w
					if c == 1 or c == 4:
						low[j] = 1
					else:
						up[j] = 1
						if c == 3 or soft.has(Vector2i(x, y)):
							ramp[j] = maxi(ramp[j], 1)
						else:
							ramp[j] = 2
	# ramps: as even a slope as their ends allow
	walk.resize(n)
	var loose := PackedInt32Array()
	for i in n:
		if up[i] == 1 and low[i] == 0:
			walk[i] = HIGH
			if ramp[i] == 1:
				loose.append(i)
				walk[i] = HIGH / 2.0
	for turn in 260:
		for i in loose:
			var sum := 0.0
			var k := 0
			for j: int in [i - 1, i + 1, i - w, i + w]:
				if low[j] == 1 or up[j] == 1:
					sum += walk[j]
					k += 1
			if k > 0:
				walk[i] += (sum / k - walk[i]) * 1.7

	var dl := _spread(low)
	var du := _spread(up)
	var high := walk.duplicate()
	for i in n:
		if up[i] == 0 and _near[i] >= 0:
			high[i] = walk[_near[i]]
	for turn in 4:
		var was := high.duplicate()
		for y in range(1, h - 1):
			for x in range(1, w - 1):
				var i := x + y * w
				if up[i] == 0:
					high[i] = (was[i - 1] + was[i + 1] + was[i - w] + was[i + w]) * 0.25
	open.resize(n)
	for i in n:
		open[i] = minf(dl[i], du[i])

	# where the land falls away instead of rising
	var sunk := PackedByteArray()
	sunk.resize(n)
	sunk.fill(1)
	var sinks := false
	for y in range(-PAD, size.y + PAD):
		for x in range(-PAD, size.x + PAD):
			var falls := false
			if cell(x, y) == 0:
				for q: Array in look.get("sunk", []):
					falls = falls or (x >= q[0] and y >= q[1] and x < q[2] and y < q[3])
			sinks = sinks or falls
			if not falls:
				var i := (x + PAD) * 2 + (y + PAD) * 2 * w
				for v in 3:
					for u in 3:
						sunk[i + u + v * w] = 0
	rim.resize(n)
	rim.fill(3.0)
	if sinks:
		var solid := PackedByteArray()
		solid.resize(n)
		for i in n:
			solid[i] = 1 - sunk[i]
		var dn := _spread(solid)
		var inner := _spread(sunk)
		for i in n:
			rim[i] = clampf(0.75 - dn[i] + inner[i], -3.0, 3.0)
		rim = _blur(rim, 2)
		for i in n:
			if open[i] <= 0.0:
				rim[i] = maxf(rim[i], 0.4)

	var a := PackedFloat32Array()
	a.resize(n)
	field.append(a.duplicate())
	field[0].fill(1.0)
	top.append(a.duplicate())
	# upper ground ends halfway to the lower
	for i in n:
		a[i] = clampf((dl[i] - du[i]) * 0.5, -3.0, 3.0)
	a = _blur(a, 2)
	for i in n:
		if up[i] == 1:
			a[i] = maxf(a[i], 0.02) if low[i] == 0 else 0.0
		elif low[i] == 1:
			a[i] = minf(a[i], 0.0)
	field.append(a)
	top.append(high)
	# rock, in steps
	var base := PackedFloat32Array()
	base.resize(n)
	for i in n:
		base[i] = 0.0 if dl[i] < du[i] else high[i]
	base = _blur(base, 24)
	var tall: float = look.get("tall", 2.4)
	for s in 3:
		var f := PackedFloat32Array()
		f.resize(n)
		var t := PackedFloat32Array()
		t.resize(n)
		var need: float = [0.75, 4.4, 9.5][s]
		for i in n:
			var p := place(i)
			var v := _noise.get_noise_2d(p.x + s * 50.0, p.y)
			f[i] = clampf(minf(open[i] - need, maxf(dl[i], du[i]) - 2.6 - need * 0.4) + v * [0.6, 5.0, 8.0][s], -3.0, 6.0)
			if s > 0:
				f[i] = minf(f[i], rim[i] - 1.5)
		f = _blur(f, 2)
		for i in n:
			if open[i] <= 0.0:
				f[i] = minf(f[i], -0.4)
			var p := place(i)
			# tops swell from their edge, so that none looks like a basin
			t[i] = base[i] + tall * (s + 1) + 0.75 * smoothstep(-0.1, 2.4, f[i]) + (_noise.get_noise_2d(p.x * 2.2, p.y * 2.2 + 90.0) + 0.1) * 1.1 * smoothstep(0.4, 2.6, f[i])
		field.append(f)
		top.append(t)


## Distance from every node to the nearest marked one, and which one that is (`_near`).
func _spread(on: PackedByteArray) -> PackedFloat32Array:
	var n := w * h
	var near := PackedInt32Array()
	near.resize(n)
	var d := PackedFloat32Array()
	d.resize(n)
	for x in w: # along columns
		var last := -1
		for y in h:
			var i := x + y * w
			if on[i] == 1:
				last = y
			near[i] = last
		last = -1
		for y in range(h - 1, -1, -1):
			var i := x + y * w
			if on[i] == 1:
				last = y
			if last >= 0 and (near[i] < 0 or last - y < y - near[i]):
				near[i] = last
	_near.resize(n)
	var v := PackedInt32Array()
	v.resize(w)
	var z := PackedFloat32Array()
	z.resize(w + 1)
	var g := PackedFloat32Array()
	g.resize(w)
	for y in h: # along rows, the lower envelope of parabolas
		var row := y * w
		var k := -1
		for q in w:
			if near[row + q] < 0:
				continue
			var e := float(near[row + q] - y)
			g[q] = e * e
			var s := -FAR
			while k >= 0:
				var o := v[k]
				s = (g[q] + q * q - g[o] - o * o) / (2.0 * (q - o))
				if s > z[k]:
					break
				k -= 1
				s = -FAR
			k += 1
			v[k] = q
			z[k] = s
			z[k + 1] = FAR
		if k < 0:
			for q in w:
				d[row + q] = 99.0
				_near[row + q] = -1
			continue
		k = 0
		for q in w:
			while z[k + 1] < q:
				k += 1
			var o := v[k]
			d[row + q] = sqrt((q - o) * (q - o) + g[o]) * STEP
			_near[row + q] = o + near[row + o] * w
	return d


func _blur(a: PackedFloat32Array, turns: int) -> PackedFloat32Array:
	for t in turns:
		var b := a.duplicate()
		for i in range(1, w * h - 1):
			b[i] = (a[i - 1] + a[i + 1]) * 0.25 + a[i] * 0.5
		a = b.duplicate()
		for i in range(w, w * h - w):
			a[i] = (b[i - w] + b[i + w]) * 0.25 + b[i] * 0.5
	return a
