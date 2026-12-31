extends "res://view/hd/land.gd"
## The land of the moor: the cut and the heaped rock are view/hd/land.gd's, what lies where is told here. See docs/art-maps.md, The moor.

const SETS: Array[String] = ["peat", "grass", "heath", "mud", "pebbles", "rock", "flags", "litter"]
const LEVEL := -0.75 # of the water

var groves: Array[Vector3] = [] # x, y, reach: where leaves lie; filled before weigh()
var ground_mat := ShaderMaterial.new()
var shore: ImageTexture
var way := PackedFloat32Array()
var tracks: Array[PackedVector2Array] = [] # the ways as lines, each stretch once
var worn: Array[Vector3] = [] # round ore, vents and halls


func build_hd() -> ShaderMaterial:
	var g := ground
	var never := PackedFloat32Array()
	never.resize(g.w * g.h)
	never.fill(-1.0)
	for l in range(Ground.ROCK, Ground.LAYERS):
		_f[l] = never
	_draw_back()
	var skins: Array[Image] = []
	var bumps: Array[Image] = []
	for s in SETS:
		skins.append(Kit.image("moor/ground_" + s))
		bumps.append(Kit.image("moor/ground_%s_n" % s))
	var skin := Texture2DArray.new()
	skin.create_from_images(skins)
	var bump := Texture2DArray.new()
	bump.create_from_images(bumps)
	var m := ground_mat
	m.shader = load("res://view/shaders3d/moor_ground.gdshader")
	m.set_shader_parameter("skin", skin)
	m.set_shader_parameter("bump", bump)
	m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("lies_size", Vector2(g.w, g.h) * Ground.STEP)
	materials = [m]
	var span := CHUNK * 2
	for cy in range(0, g.h - 1, span):
		for cx in range(0, g.w - 1, span):
			var mesh := ArrayMesh.new()
			_caps(mesh, cx, cy, m)
			_rock(mesh, cx, cy, m)
			if mesh.get_surface_count() > 0:
				var i := MeshInstance3D.new()
				i.mesh = mesh
				i.name = "land_%d_%d" % [cx / span, cy / span]
				i.layers = 2 # lamps leave it out: theirs is painted
				node.add_child(i)
	_trace(_f[Ground.UPPER], Ground.UPPER)
	_trace(_f[0], "rim")
	var at := into.duplicate()
	for i in at.size():
		at[i] -= 0.45
	_trace(at, Ground.ROCK)
	for i in at.size():
		at[i] = into[i] - 3.6 + g._noise.get_noise_2dv(g.place(i) * 0.9) * 2.2
	_trace(at, "tier")
	var b := PackedByteArray()
	b.resize(g.w * g.h)
	for i in b.size():
		b[i] = int(clampf(-g.rim[i] / 3.0, 0.0, 1.0) * 255.0)
	shore = ImageTexture.create_from_image(Image.create_from_data(g.w, g.h, false, Image.FORMAT_L8, b))
	return m


## Turf of high ground ends where one walks no more, so that a cliff has the whole gap to come down in. Masonry stays upright.
func _draw_back() -> void:
	var g := ground
	var low := PackedByteArray()
	var up := PackedByteArray()
	low.resize(g.w * g.h)
	up.resize(g.w * g.h)
	for y in g.size.y:
		for x in g.size.x:
			var c := g.cell(x, y)
			if c == 0:
				continue
			var i := (x + Ground.PAD) * 2 + (y + Ground.PAD) * 2 * g.w
			for v in 3:
				for u in 3:
					if c == 2 or c == 3:
						up[i + u + v * g.w] = 1
					else:
						low[i + u + v * g.w] = 1
	var dl := g._spread(low)
	var du := g._spread(up)
	for i in dl.size():
		if up[i] == 1 or dl[i] + du[i] > 4.5 or g.rim[i] < 1.0:
			continue
		var p := g.place(i)
		if not look.get("built", []).any(func(q: Array) -> bool: return p.x >= q[0] - 1 and p.y >= q[1] - 1 and p.x < q[2] + 1 and p.y < q[3] + 1):
			_f[Ground.UPPER][i] = minf(_f[Ground.UPPER][i], 0.22 - du[i])


## The routes the ways were worn along; a stretch two of them share is kept once.
func follow() -> void:
	var g := real
	var a := AStarGrid2D.new()
	a.region = Rect2i(Vector2i.ZERO, g.size)
	a.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	a.update()
	for y in g.size.y:
		for x in g.size.x:
			var w := sample(x, y)
			if g.cell(x, y) == 0:
				a.set_point_solid(Vector2i(x, y))
			else: # keep to the middle of what is worn
				a.set_point_weight_scale(Vector2i(x, y), 1.0 + 6.0 * (1.0 - w))
	var gone := {}
	for q: Array in look.paths:
		var line := PackedVector2Array()
		for c in a.get_id_path(Vector2i(int(q[0][0]), int(q[0][1])), Vector2i(int(q[1][0]), int(q[1][1]))):
			if gone.has(c):
				if line.size() > 12:
					tracks.append(line)
				line = PackedVector2Array()
			else:
				line.append(Vector2(c) + Vector2(0.5, 0.5))
		for p in line:
			for v in range(-2, 3):
				for u in range(-2, 3):
					gone[Vector2i(p.floor()) + Vector2i(u, v)] = true
		if line.size() > 12:
			tracks.append(line)


func sample(x: int, y: int) -> float:
	return way[(x + Ground.PAD) * 2 + 1 + ((y + Ground.PAD) * 2 + 1) * ground.w]


## Told last, when everything stands: ways, groves and lamps.
func weigh(lamps: Array[Vector3], reach: float) -> void:
	_weigh()
	shine(lamps, reach)
	for i in 3:
		ground_mat.set_shader_parameter("lies_%d" % i, ImageTexture.create_from_image(weights[i]))


## Three pictures, a texel a node: grass, heath, mud, pebbles; rock, flags, litter, shade; ways, wet, lamps, -.
func _weigh() -> void:
	var g := ground
	var n := g.w * g.h
	var b: Array[PackedByteArray] = []
	for i in 3:
		b.append(PackedByteArray())
		b[i].resize(n * 4)
	if way.is_empty():
		way = _ways()
	var noise := FastNoiseLite.new()
	noise.seed = int(look.seed) + 31
	noise.frequency = 0.055
	noise.fractal_octaves = 3
	var leaf := _stamp(groves)
	var bare := _stamp(worn)
	var told := {}
	for k: String in ["flags", "mud", "heath", "grass", "peat", "litter", "pebbles"]:
		var at: Array[Vector3] = []
		for q: Array in look.get("spots", []):
			if q[0] == k:
				at.append(Vector3(q[1], q[2], q[3]))
		told[k] = _stamp(at)
	var upper: PackedFloat32Array = g.field[Ground.UPPER]
	var on := PackedByteArray()
	on.resize(n)
	for i in n:
		on[i] = int(into[i] > 0.0)
	var rocks := g._spread(on) # how far the nearest heaped rock is
	for i in n:
		var p := g.place(i)
		var v := noise.get_noise_2d(p.x, p.y)
		var u := noise.get_noise_2d(p.x + 200.0, p.y)
		var t := noise.get_noise_2d(p.x * 1.9, p.y * 1.9 + 200.0)
		var high := upper[i] > -0.05
		var rim := g.rim[i]
		var path := smoothstep(0.18, 0.72, way[i] + t * 0.75 + v * 0.35) * float(way[i] > 0.01)
		var rock := smoothstep(0.9, 0.0, rocks[i] + u * 1.2)
		var edge := smoothstep(3.4, 0.4, rocks[i] + t * 3.0) # beside rock
		var grass := smoothstep(-0.16, 0.14, v + (0.07 if high else 0.0)) * (1.0 - path * 0.95) * (1.0 - bare[i])
		var heath := maxf(smoothstep(0.24, 0.46, u) * 0.75, edge * 0.7) * (1.0 - path) * (1.0 - bare[i] * 0.8)
		var wet := smoothstep(4.5 + t * 4.0, 0.9, rim) if rim < 2.99 else 0.0
		var mud := maxf(wet * 0.95 * smoothstep(-0.35, 0.1, u), smoothstep(0.22, 0.42, t - v * 0.4) * path * 0.75)
		var pebbles := smoothstep(1.35 + t * 1.2, 0.4, rim)
		var flags := 0.0
		if g.open[i] <= 0.0 and g.walk[i] > 0.02 and g.walk[i] < Ground.HIGH - 0.02: # ramps are paved, more in their middle
			flags = 0.55 + path * 0.4 + t * 0.4
		flags = maxf(flags, path * smoothstep(0.12, 0.4, u) * 0.85)
		var litter := leaf[i] * (0.9 + t * 0.6) * (1.0 - path * 0.7)
		var k: float = told.flags[i]
		flags = maxf(flags, k * (1.05 + t * 0.7))
		grass = maxf(grass * (1.0 - maxf(told.peat[i], told.mud[i])) * (1.0 - k * 0.8), told.grass[i])
		heath = maxf(heath * (1.0 - told.peat[i]) * (1.0 - k * 0.6), told.heath[i] * (0.8 + t * 0.5))
		mud = maxf(mud, told.mud[i] * (0.9 + t * 0.6))
		litter = maxf(litter, told.litter[i])
		pebbles = maxf(pebbles, told.pebbles[i])
		# bare rock along the edge of a cliff, stones that fell from it at its foot
		if upper[i] > -0.1 and upper[i] < 1.5 and into[i] < 0.0 and g.walk[i] > 1.9:
			rock = maxf(rock, smoothstep(1.15 + t * 1.1, 0.35, upper[i]) * 0.95)
		elif not high and rim > 2.0:
			pebbles = maxf(pebbles, smoothstep(-1.9 + t * 1.4, -0.7, upper[i]) * 0.85)
		var shade := 0.0
		if not high: # where a cliff stands over it
			shade = smoothstep(-1.7, 0.0, upper[i]) * float(g.open[i] > 0.0 or g.walk[i] < 0.05) * 0.5
		shade = maxf(shade, smoothstep(1.5, 0.1, rocks[i]) * 0.75)
		if into[i] > 0.3:
			shade *= 1.0 - smoothstep(0.6, 1.6, into[i])
			grass = maxf(grass, 0.45)
		var put := [grass, heath, mud, pebbles, rock, flags, litter, shade, path, maxf(wet, told.mud[i]), 0.0, 0.0]
		for c in 12:
			b[c / 4][i * 4 + c % 4] = int(clampf(put[c], 0.0, 1.0) * 255.0)
	weights.clear()
	for i in 3:
		weights.append(Image.create_from_data(g.w, g.h, false, Image.FORMAT_RGBA8, b[i]))


## Round places, 1 in their middle, frayed at the rim.
func _stamp(all: Array[Vector3]) -> PackedFloat32Array:
	var g := ground
	var out := PackedFloat32Array()
	out.resize(g.w * g.h)
	for q in all:
		var r := q.z * 1.25
		var x0 := maxi(0, int((q.x - r + Ground.PAD) / Ground.STEP))
		var y0 := maxi(0, int((q.y - r + Ground.PAD) / Ground.STEP))
		for y in range(y0, mini(g.h, y0 + int(r * 4.0) + 2)):
			for x in range(x0, mini(g.w, x0 + int(r * 4.0) + 2)):
				var i := x + y * g.w
				var p := g.place(i)
				var d := p.distance_to(Vector2(q.x, q.y)) + g._noise.get_noise_2d(p.x * 2.0, p.y * 2.0 + 70.0) * q.z * 0.7
				out[i] = maxf(out[i], 1.0 - smoothstep(q.z * 0.45, q.z, d))
	return out
