extends "res://view/terrain3d.gd"
## The land of a map in the detailed look: floor and upper ground cut out of a Ground, rock heaped up behind where one
## walks, what lies where, and the lines cliffs are built along. See docs/art-maps.md.

const Kit := preload("res://view/hd/kit.gd")
const ROLES: Array[String] = ["earth", "loose", "crust", "dark", "rock", "floor", "paving", "junk"] # what the eight pictures of ground are for
const RISE := 2.2 # of the first step of rock

var real: Ground # with the bridges, which `ground` lacks
var lines := {} # Ground.UPPER, Ground.ROCK, "rim" or "tier" -> outlines
var heap := PackedFloat32Array() # height of the rock at each node, where there is rock
var into := PackedFloat32Array() # how deep in the rock a node lies, below 0 outside
var base := PackedFloat32Array() # of the ground the rock stands on
var cap := PackedFloat32Array() # what rises higher here hides walkable ground behind it
var weights: Array[Image] = []
var theme := {}
var trails: Array[PackedVector2Array] = [] # where people go

var _to: Variant


func _init(walked: Ground, solid: Ground, l: Dictionary, t: Dictionary) -> void:
	super(solid, l)
	real = walked
	theme = t
	_heap()


func build_hd() -> ShaderMaterial:
	var g := ground
	var kept := Cache.keep("hdland", _hangs_on(), _shape)
	weights.assign(kept.weights)
	lines = kept.lines
	trails.assign(kept.trails)
	tris = kept.tris
	var skins: Array[Image] = []
	var bumps: Array[Image] = []
	for s in ROLES:
		skins.append(Kit.image(theme.ground[s]))
		bumps.append(Kit.image(theme.ground[s] + "_n"))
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
	for k: String in theme.get("ground_look", {}): # lamp_col, wet, slab ...
		var v: Variant = theme.ground_look[k]
		m.set_shader_parameter(k, Color(v) if v is String else v)
	m.set_shader_parameter("tint_low", look.tint_low)
	m.set_shader_parameter("tint_high", look.tint_high)
	m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("lies_size", Vector2(g.w, g.h) * Ground.STEP)
	materials = [m]
	for q: Array in kept.meshes:
		var i := MeshInstance3D.new()
		i.mesh = q[1]
		i.name = q[0]
		i.material_override = m
		i.layers = 2 # lamps leave it out: theirs is baked
		node.add_child(i)
	return m


## All that shapes the land: cells, the theme's rules and what a plan says of the ground.
func _hangs_on() -> Array:
	var of: Array = [ground.key, real.key, theme.lay, theme.edges.rim.style, look.map.starts, look.map.expands, look.map.get("waves", []), look.seed, look.pads]
	for k: String in ["paths", "rails", "spots", "flats", "rock_rise"]:
		of.append(look.get(k, []))
	return of + ["res://view/hd/land.gd", "res://view/terrain3d.gd", "res://view/ground.gd"]


## What takes long: meshes without materials, what lies where, the lines cliffs follow.
func _shape() -> Dictionary:
	var g := ground
	var meshes: Array = []
	var m: Material = null
	var never := PackedFloat32Array()
	never.resize(g.w * g.h)
	never.fill(-1.0)
	for l in range(Ground.ROCK, Ground.LAYERS):
		_f[l] = never
	_weigh()
	var span := CHUNK * 2
	for cy in range(0, g.h - 1, span):
		for cx in range(0, g.w - 1, span):
			var mesh := ArrayMesh.new()
			_caps(mesh, cx, cy, m)
			var key := Vector2i(cx / span, cy / span)
			if _walls.has(key): # rock behind the pieces, so that no gap between them shows through
				var w: Array = _walls[key]
				w[Mesh.ARRAY_TEX_UV] = null
				var tones: PackedColorArray = w[Mesh.ARRAY_COLOR]
				tones.fill(Color(0.0, 1.0, 0.0))
				w[Mesh.ARRAY_COLOR] = tones
				mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, w)
			_rock(mesh, cx, cy, m)
			if mesh.get_surface_count() > 0:
				meshes.append(["land_%d_%d" % [cx / span, cy / span], mesh])
	_trace(_f[Ground.UPPER], Ground.UPPER)
	_trace(_f[0], "rim")
	if theme.edges.rim.style == "bank":
		meshes.append_array(_banks())
	var at := into.duplicate()
	for i in at.size():
		at[i] -= 0.45
	_trace(at, Ground.ROCK)
	for i in at.size():
		at[i] = into[i] - 3.6 + g._noise.get_noise_2dv(g.place(i) * 0.9) * 2.2
	_trace(at, "tier")
	return {"meshes": meshes, "weights": weights, "lines": lines, "trails": trails, "tris": tris}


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
	for q: Array in flats: # only what lies in the box is touched, so that many boxes cost little
		var lo := _node_of(Vector2(q[0], q[1]))
		var hi := _node_of(Vector2(q[2], q[3]))
		for y in range(lo.y - 6, hi.y + 7):
			for x in range(lo.x - 6, hi.x + 7):
				if x >= 0 and y >= 0 and x < g.w and y < g.h:
					var i := x + y * g.w
					var p := g.place(i)
					into[i] = minf(into[i], maxf(maxf(q[0] - p.x, p.x - q[2]), maxf(q[1] - p.y, p.y - q[3])))
	var rows := _by_rows(func(y: int) -> Array:
		var hs := PackedFloat32Array()
		var bs := PackedFloat32Array()
		var ds := PackedFloat32Array()
		for x in g.w:
			var i := x + y * g.w
			var p := g.place(i)
			var low := Ground.HIGH * smoothstep(-0.8, 0.8, g.field[Ground.UPPER][i])
			var d := minf(into[i], g.rim[i] - 1.5)
			var h := low - 0.4
			if d > 0.0:
				var v := g._noise.get_noise_2d(p.x * 1.3, p.y * 1.3)
				var up := RISE * smoothstep(0.1, 1.5, d) + 2.6 * smoothstep(3.2, 4.8, d + v * 2.2) + maxf(0.0, d - 2.0) * 0.12 + v * 0.7 * smoothstep(0.5, 2.5, d)
				h = low + minf(up * float(look.get("rock_rise", 1.0)), maxf(0.25, cap[i] - low))
			hs.append(h)
			bs.append(low)
			ds.append(d)
		return [hs, bs, ds])
	heap.clear()
	base.clear()
	into.clear()
	for r: Array in rows:
		heap.append_array(r[0])
		base.append_array(r[1])
		into.append_array(r[2])


func _node_of(p: Vector2) -> Vector2i:
	return Vector2i(((p + Vector2.ONE * Ground.PAD) / Ground.STEP).round())


## Runs `f` for every row of nodes on all cores; each gives what it found.
func _by_rows(f: Callable) -> Array:
	var out := []
	out.resize(ground.h)
	var id := WorkerThreadPool.add_group_task(func(y: int) -> void: out[y] = f.call(y), ground.h, -1, true)
	WorkerThreadPool.wait_for_group_task_completion(id)
	return out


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


## Whence and whither people go: what the plan says, else as roads3d.gd has it.
func _ends() -> Array:
	if look.has("paths"):
		return look.paths
	var m: Dictionary = look.map
	var out: Array = []
	if m.starts.size() > 1:
		out.append([m.starts[0], m.starts[1]])
	for s: Array in m.starts:
		var near: Array = m.expands.duplicate()
		near.sort_custom(func(a: Array, b: Array) -> bool: return Vector2(a[0] - s[0], a[1] - s[1]).length() < Vector2(b[0] - s[0], b[1] - s[1]).length())
		if not near.is_empty():
			out.append([s, near[0]])
	for w: Dictionary in m.get("waves", []):
		out.append([m.starts[clampi(int(w.to), 0, m.starts.size() - 1)], w.from])
	return out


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
	for q: Array in _ends():
		var path := a.get_id_path(Vector2i(int(q[0][0]), int(q[0][1])), Vector2i(int(q[1][0]), int(q[1][1])), true)
		var trail := PackedVector2Array()
		for c in path:
			trail.append(Vector2(c) + Vector2.ONE * 0.5)
		for turn in 8:
			for k in range(1, trail.size() - 1):
				trail[k] = (trail[k - 1] + trail[k + 1]) * 0.25 + trail[k] * 0.5
		trails.append(trail)
		for c in path:
			for v in range(-5, 6):
				for u in range(-5, 6):
					var i := (c.x + Ground.PAD) * 2 + 1 + u + ((c.y + Ground.PAD) * 2 + 1 + v) * g.w
					if i >= 0 and i < out.size():
						out[i] = maxf(out[i], 1.0 - smoothstep(0.6, 2.4, Vector2(u, v).length() * Ground.STEP))
	return out


## A strip of ground from the edge down into the water.
func _banks() -> Array:
	var g := ground
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps := [[0.0, 0.0], [-0.45, -0.18], [-1.2, -0.7], [-2.4, -1.6]]
	for l: Dictionary in lines["rim"]:
		var line: PackedVector2Array = l.line
		var outs := PackedVector2Array()
		for i in line.size():
			var t := (line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]).normalized()
			var o := Vector2(t.y, -t.x)
			if g.sample(g.rim, line[i] + o * 0.6) > g.sample(g.rim, line[i] - o * 0.6):
				o = -o
			outs.append(o)
		for i in line.size() - 1:
			for k in steps.size() - 1:
				var q: Array[Vector3] = []
				for c: Array in [[i, k], [i + 1, k], [i + 1, k + 1], [i, k + 1]]:
					var wob := 1.0 + 0.35 * g._noise.get_noise_2dv(line[c[0]] * 5.0)
					var p: Vector2 = line[c[0]] - outs[c[0]] * steps[c[1]][0] * wob
					q.append(Vector3(p.x, steps[c[1]][1], p.y))
				if (q[1] - q[0]).cross(q[2] - q[0]).y > 0.0: # seen from above
					q = [q[1], q[0], q[3], q[2]]
				for j: int in [0, 1, 2, 0, 2, 3]:
					st.set_color(Color(0, 0, 0))
					st.set_normal(Vector3(0, 1, 0))
					st.add_vertex(q[j])
	var m := st.commit()
	return [["banks", m]] if m.get_surface_count() > 0 else []


## How much of a role lies somewhere: [from, to, amount, always] of a slow noise.
static func _some(rule: Variant, v: float) -> float:
	return smoothstep(float(rule[0]), float(rule[1]), v) * float(rule[2]) + (float(rule[3]) if rule.size() > 3 else 0.0) if rule is Array else 0.0


## Three pictures, a texel a node: loose, crust, dark, rock; floor, paving, junk, shade; ways, scorch, lamps, chasm.
func _weigh() -> void:
	var g := ground
	var n := g.w * g.h
	var ways := _ways()
	var noise := FastNoiseLite.new()
	noise.seed = int(look.seed) + 31
	noise.frequency = 0.075
	noise.fractal_octaves = 3
	var lay: Dictionary = theme.lay
	var spots := {} # node -> [role index, amount]...
	for q: Array in look.get("spots", []):
		var role: int = ["loose", "crust", "dark", "rock", "floor", "paving", "junk", "", "", "scorch", "", "", "bare"].find(q[0])
		assert(role >= 0, "no role " + str(q[0]))
		var c := _node_of(Vector2(q[1], q[2]))
		var r := ceili(q[3] * 1.3 / Ground.STEP) + 2
		for y in range(maxi(0, c.y - r), mini(g.h, c.y + r + 1)):
			for x in range(maxi(0, c.x - r), mini(g.w, c.x + r + 1)):
				var i := x + y * g.w
				var p := g.place(i)
				var k := 1.0 - smoothstep(q[3] * 0.35, q[3], p.distance_to(Vector2(q[1], q[2])) + noise.get_noise_2d(p.x, p.y) * 1.5)
				if k > 0.0:
					if not spots.has(i):
						spots[i] = []
					spots[i].append([role, k])
	var pads := {}
	for q: Vector2 in look.pads:
		var c := _node_of(q)
		for y in range(maxi(0, c.y - 14), mini(g.h, c.y + 15)):
			for x in range(maxi(0, c.x - 14), mini(g.w, c.x + 15)):
				var d := (g.place(x + y * g.w) - q).abs()
				pads[x + y * g.w] = 1.0 - smoothstep(4.0, 6.4, maxf(maxf(d.x, d.y), (d.x + d.y) * 0.75))
	var at := {"loose": 0, "crust": 1, "dark": 2, "rock": 3, "floor": 4, "paving": 5, "junk": 6}
	# metres to the nearest rock: `into` says nothing of it out in the open
	var stony := PackedByteArray()
	stony.resize(n)
	for i in n:
		stony[i] = int(into[i] > 0.0)
	var off := g._spread(stony)
	var rows := _by_rows(func(y: int) -> Array:
		var b := [PackedByteArray(), PackedByteArray(), PackedByteArray()]
		var put := PackedFloat32Array()
		put.resize(12)
		for x in g.w:
			var i := x + y * g.w
			var p := g.place(i)
			var u := noise.get_noise_2d(p.x + 200.0, p.y)
			var upper := g.field[Ground.UPPER][i]
			var high := upper > -0.05
			var rules: Dictionary = lay.high if high else lay.low
			put.fill(0.0)
			var k := 0
			for role: String in at:
				if rules.has(role):
					put[at[role]] = _some(rules[role], noise.get_noise_2d(p.x * (0.6 if role == "dark" else 1.0) + 137.0 * k, p.y))
				k += 1
			put[3] = maxf(put[3], smoothstep(0.9, 0.1, off[i] - u * 0.6))
			if high and lay.has("edge"): # a walk along the edge
				var e: int = at[lay.edge[0]]
				put[e] = maxf(put[e], float(lay.edge[1]) * smoothstep(2.6, 1.6, upper + 0.4) * float(upper < 2.9) * smoothstep(0.5, -0.5, into[i]))
			if g.open[i] <= 0.0 and g.walk[i] > 0.02 and g.walk[i] < Ground.HIGH - 0.02 and lay.has("ramp"):
				put[at[lay.ramp]] = 1.0
			if pads.has(i) and lay.has("pad"):
				put[at[lay.pad]] = maxf(put[at[lay.pad]], pads[i])
			if lay.has("ways"): # what lies where people go on high ground
				if high:
					put[at[lay.ways[0]]] = maxf(put[at[lay.ways[0]]], ways[i] * float(lay.ways[1]))
			for z: float in look.get("rails", []):
				var d := absf(p.y - z)
				if d < 6.0:
					put[0] = maxf(put[0], 1.2 * (1.0 - smoothstep(1.3, 2.5, d + u * 1.2)))
					put[1] *= smoothstep(1.5, 3.0, d)
			for s: Array in spots.get(i, []):
				if s[0] == 12:
					for j in 7:
						put[j] *= 1.0 - s[1]
				else:
					put[s[0]] = maxf(put[s[0]], s[1] * (0.74 if s[0] == 4 and not high and g.open[i] <= 0.3 else 1.0))
			var shade := 0.0
			if not high:
				shade = smoothstep(-1.9, 0.0, upper) * float(g.open[i] > 0.0 or g.walk[i] < 0.05)
			shade = maxf(shade, smoothstep(1.6, -0.2, off[i]) * 0.9)
			if into[i] > 0.3:
				shade *= 1.0 - smoothstep(0.6, 1.6, into[i])
			put[0] = maxf(put[0], shade * float(lay.get("foot", 0.75)) * float(not high))
			put[7] = shade
			put[8] = ways[i]
			put[11] = smoothstep(0.5, -0.5, g.rim[i] - 1.0)
			for j in 12:
				b[j / 4].append(int(clampf(put[j], 0.0, 1.0) * 255.0))
		return b)
	for i in 3:
		var all := PackedByteArray()
		for r: Array in rows:
			all.append_array(r[i])
		weights.append(Image.create_from_data(g.w, g.h, false, Image.FORMAT_RGBA8, all))
