extends "res://view/terrain3d.gd"
## The land of a map in the detailed look: floor and upper ground cut out of a Ground, rock heaped up behind where one
## walks, what lies where, and the lines cliffs are built along. See docs/art-maps.md.

const Kit := preload("res://view/hd/kit.gd")
const SKINS: Array[String] = ["dirt", "gravel", "crust", "ash", "rock", "plates", "stone", "scrap"]
const RISE := 2.2 # of the first step of rock

var real: Ground # with the bridges, which `ground` lacks
var lines := {} # Ground.UPPER, Ground.ROCK, "rim" or "tier" -> outlines
var heap := PackedFloat32Array() # height of the rock at each node, where there is rock
var into := PackedFloat32Array() # how deep in the rock a node lies, below 0 outside
var base := PackedFloat32Array() # of the ground the rock stands on
var cap := PackedFloat32Array() # what rises higher here hides walkable ground behind it
var weights: Array[Image] = []

var _to: Variant


func _init(walked: Ground, solid: Ground, l: Dictionary) -> void:
	super(solid, l)
	real = walked
	_heap()


func build_hd() -> ShaderMaterial:
	var g := ground
	var never := PackedFloat32Array()
	never.resize(g.w * g.h)
	never.fill(-1.0)
	for l in range(Ground.ROCK, Ground.LAYERS):
		_f[l] = never
	_weigh()
	var skins: Array[Image] = []
	var bumps: Array[Image] = []
	for s in SKINS:
		skins.append(Kit.image("ground_" + s))
		bumps.append(Kit.image("ground_%s_n" % s))
	var skin := Texture2DArray.new()
	skin.create_from_images(skins)
	var bump := Texture2DArray.new()
	bump.create_from_images(bumps)
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/hd_ground.gdshader")
	m.set_shader_parameter("skin", skin)
	m.set_shader_parameter("bump", bump)
	for i in 3:
		m.set_shader_parameter("lies_%d" % i, ImageTexture.create_from_image(weights[i]))
	m.set_shader_parameter("even", float(Kit.smooth))
	m.set_shader_parameter("calm", look.get("calm", 0.82))
	m.set_shader_parameter("tint_low", look.tint_low)
	m.set_shader_parameter("tint_high", look.tint_high)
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
				i.layers = 2 # lamps leave it out: theirs is baked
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
	return m


## Lamps shine on the ground from a picture, not as lights.
func shine(lamps: Array[Vector3], reach: float) -> void:
	var g := ground
	var b := weights[2].get_data()
	var r := ceili(reach / Ground.STEP)
	for p in lamps:
		var c := Vector2i(((Vector2(p.x, p.z) + Vector2.ONE * Ground.PAD) / Ground.STEP).round())
		for y in range(maxi(0, c.y - r), mini(g.h, c.y + r + 1)):
			for x in range(maxi(0, c.x - r), mini(g.w, c.x + r + 1)):
				var i := x + y * g.w
				var h := 2.0 if g.field[Ground.UPPER][i] > 0.0 and g.open[i] > -1.0 and g.walk[i] > 1.0 else 0.0
				var d := Vector3(g.place(i).x, h, g.place(i).y) - p
				if h > p.y + 0.1:
					continue
				var k := pow(clampf(1.0 - d.length() / reach, 0.0, 1.0), 1.6) * clampf(0.35 - d.y / 2.5, 0.0, 1.0)
				b[i * 4 + 2] = mini(255, b[i * 4 + 2] + int(k * 255.0))
	weights[2] = Image.create_from_data(g.w, g.h, false, Image.FORMAT_RGBA8, b)
	materials[0].set_shader_parameter("lies_2", ImageTexture.create_from_image(weights[2]))


func _trace(field: PackedFloat32Array, name: Variant) -> void:
	var was := _f[0]
	_f[0] = field
	_to = name
	lines[name] = []
	_cliff(0)
	_f[0] = was


func _hang(_l: int, line: PackedVector2Array, ring: bool) -> void:
	lines[_to].append({"line": line, "ring": ring})


## How the rock rises, never so high that it hides ground one walks on from the camera.
func _heap() -> void:
	var g := ground
	var n := g.w * g.h
	into = g.field[Ground.ROCK].duplicate()
	base.resize(n)
	heap.resize(n)
	cap.resize(n)
	var flats: Array = look.get("flats", [])
	for x in g.w:
		var last := -999.0 # height of a sight line that just clears the last walkable node to the north
		for y in g.h:
			var i := x + y * g.w
			last = real.walk[i] + 0.3 if real.open[i] <= 0.0 else last + Ground.STEP * 1.3
			cap[i] = last if last > -9.0 else 99.0
	for i in n:
		var p := g.place(i)
		base[i] = Ground.HIGH * smoothstep(-0.8, 0.8, g.field[Ground.UPPER][i])
		into[i] = minf(into[i], g.rim[i] - 1.5)
		for q: Array in flats:
			var out := maxf(maxf(q[0] - p.x, p.x - q[2]), maxf(q[1] - p.y, p.y - q[3]))
			into[i] = minf(into[i], out)
		var d := into[i]
		var v := g._noise.get_noise_2d(p.x * 1.3, p.y * 1.3)
		var up := RISE * smoothstep(0.1, 1.5, d) + 2.6 * smoothstep(3.2, 4.8, d + v * 2.2) + maxf(0.0, d - 2.0) * 0.12 + v * 0.7 * smoothstep(0.5, 2.5, d)
		heap[i] = base[i] + (minf(up, maxf(0.25, cap[i] - base[i])) if d > 0.0 else -0.4)


## What one sees from above, rock included.
func top_at(p: Vector2) -> float:
	var d := ground.sample(into, p)
	var y := real.height_at(p) if real.cell(floori(p.x), floori(p.y)) != 0 else (Ground.HIGH if ground.sample(ground.field[Ground.UPPER], p) > 0.0 else 0.0)
	if real.cell(floori(p.x), floori(p.y)) == 0 and ground.sample(ground.rim, p) < 0.0:
		return ground.deep
	return maxf(y, ground.sample(heap, p)) if d > 0.0 else y


func _rock(m: ArrayMesh, cx: int, cy: int, mat: Material) -> void:
	var g := ground
	var span := CHUNK * 2
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var col := PackedColorArray()
	var idx := PackedInt32Array()
	var known := {}
	for y in range(maxi(1, cy), mini(cy + span, g.h - 2)):
		for x in range(maxi(1, cx), mini(cx + span, g.w - 2)):
			var i := x + y * g.w
			var q := [i, i + 1, i + g.w + 1, i + g.w]
			if q.all(func(k: int) -> bool: return into[k] <= 0.0):
				continue
			for k: int in q:
				if not known.has(k):
					known[k] = v.size()
					var p := g.place(k)
					v.append(Vector3(p.x, heap[k], p.y))
					nn.append(Vector3(heap[k - 1] - heap[k + 1], Ground.STEP * 2.0, heap[k - g.w] - heap[k + g.w]).normalized())
					col.append(Color(base[k] / Ground.HIGH, 1.0, 0.0))
			for k: int in [0, 1, 2, 0, 2, 3]:
				idx.append(known[q[k]])
	if idx.is_empty():
		return
	tris += idx.size() / 3
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = nn
	a[Mesh.ARRAY_COLOR] = col
	a[Mesh.ARRAY_INDEX] = idx
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.surface_set_material(m.get_surface_count() - 1, mat)


## Cells most worn: the ways between places, kept off the edges.
func _ways() -> PackedFloat32Array:
	var g := real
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
				a.set_point_weight_scale(c, 1.0 + tight + 1.5 * absf(g._noise.get_noise_2d(x * 1.4, y * 1.4 + 40.0)))
	var out := PackedFloat32Array()
	out.resize(g.w * g.h)
	for q: Array in look.get("paths", []):
		for c in a.get_id_path(Vector2i(int(q[0][0]), int(q[0][1])), Vector2i(int(q[1][0]), int(q[1][1]))):
			for v in range(-5, 6):
				for u in range(-5, 6):
					var i := (c.x + Ground.PAD) * 2 + 1 + u + ((c.y + Ground.PAD) * 2 + 1 + v) * g.w
					if i >= 0 and i < out.size():
						out[i] = maxf(out[i], 1.0 - smoothstep(0.6, 2.4, Vector2(u, v).length() * Ground.STEP))
	return out


## Three pictures, a texel a node: gravel, crust, ash, rock; plates, stone, scrap, shade; ways, scorch, height, soot.
func _weigh() -> void:
	var g := ground
	var n := g.w * g.h
	var b: Array[PackedByteArray] = []
	for i in 3:
		b.append(PackedByteArray())
		b[i].resize(n * 4)
	var ways := _ways()
	var noise := FastNoiseLite.new()
	noise.seed = int(look.seed) + 31
	noise.frequency = 0.075
	noise.fractal_octaves = 3
	for i in n:
		var p := g.place(i)
		var v := noise.get_noise_2d(p.x, p.y)
		var u := noise.get_noise_2d(p.x + 200.0, p.y)
		var t := noise.get_noise_2d(p.x * 0.6, p.y * 0.6 + 200.0)
		var high := g.field[Ground.UPPER][i] > -0.05
		var rock := smoothstep(-0.9, -0.1, into[i] + u * 0.6)
		var gravel := smoothstep(0.12, 0.45, v) * 0.8
		var crust := smoothstep(0.0, 0.4, u) * (0.35 if high else 1.0)
		var ash := smoothstep(0.1, 0.4, t) * 0.9
		var plates := 0.0
		var stone := 0.0
		var scrap := 0.0
		var scorch := 0.0
		if high:
			stone = 0.62 + v * 0.5
			# an iron walk along the edge
			plates = 0.62 * smoothstep(2.6, 1.6, g.field[Ground.UPPER][i] + 0.4) * float(g.field[Ground.UPPER][i] < 2.9) * smoothstep(0.5, -0.5, into[i])
		if g.open[i] <= 0.0 and g.walk[i] > 0.02 and g.walk[i] < Ground.HIGH - 0.02:
			plates = 1.0
		for q: Vector2 in look.pads:
			var d := (p - q).abs()
			plates = maxf(plates, 1.0 - smoothstep(4.0, 6.4, maxf(maxf(d.x, d.y), (d.x + d.y) * 0.75)))
		if high:
			plates = maxf(plates, ways[i] * 0.75)
		for z: float in look.rails:
			var d := absf(p.y - z)
			gravel = maxf(gravel, 1.2 * (1.0 - smoothstep(1.3, 2.5, d + u * 1.2)))
			crust *= smoothstep(1.5, 3.0, d)
		for q: Array in look.get("spots", []): # what, x, y, radius
			var k := 1.0 - smoothstep(q[3] * 0.35, q[3], p.distance_to(Vector2(q[1], q[2])) + v * 1.5)
			match q[0]:
				"plates": plates = maxf(plates, k * (1.0 if high or g.open[i] > 0.3 else 0.74))
				"scrap": scrap = maxf(scrap, k)
				"ash": ash = maxf(ash, k * 1.2)
				"gravel": gravel = maxf(gravel, k)
				"stone": stone = maxf(stone, k)
				"scorch": scorch = maxf(scorch, k)
				"crust": crust = maxf(crust, k * 1.1)
		# dark where a cliff stands over it
		var shade := 0.0
		if not high:
			shade = smoothstep(-1.9, 0.0, g.field[Ground.UPPER][i]) * float(g.open[i] > 0.0 or g.walk[i] < 0.05)
		shade = maxf(shade, smoothstep(-1.6, 0.2, into[i]) * 0.9)
		if into[i] > 0.3:
			shade *= 1.0 - smoothstep(0.6, 1.6, into[i])
		gravel = maxf(gravel, shade * 0.75 * float(not high))
		var put := [gravel, crust, ash, rock, plates, stone, scrap, shade, ways[i], scorch, 0.0, smoothstep(0.5, -0.5, g.rim[i] - 1.0)]
		for k in 12:
			b[k / 4][i * 4 + k % 4] = int(clampf(put[k], 0.0, 1.0) * 255.0)
	for i in 3:
		weights.append(Image.create_from_data(g.w, g.h, false, Image.FORMAT_RGBA8, b[i]))
