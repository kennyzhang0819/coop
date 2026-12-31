extends RefCounted
## Meshes of the land, by chunks: the tops of the layers of a Ground, and cliffs where a layer ends.

const Ground := preload("res://view/ground.gd")
const Cache := preload("res://view/cache3d.gd")
const Lod := preload("res://view/lod3d.gd")
const CHUNK := 16 # cells
const NEVER := -1

var ground: Ground
var look := {}
var node := Node3D.new()
var materials: Array[ShaderMaterial] = [] # all that fog lies on
var splat: Image
var tris := 0
var cliffs := 0.0 # metres

var _f: Array[PackedFloat32Array] = []
var _w := 0
var _kept := {}
var _walls := {} # chunk -> arrays


func _init(g: Ground, l: Dictionary) -> void:
	ground = g
	look = l
	_w = g.w
	for i in Ground.LAYERS:
		var a := g.field[i].duplicate()
		for k in a.size():
			a[k] = minf(a[k], g.rim[k])
		_f.append(a)


func build(skin: Texture2DArray, bump: Texture2DArray, wall: Texture2D, wall_bump: Texture2D) -> void:
	_kept = Cache.keep("land", [ground.key, look.pads, look.worn, look.wall, look.seed, "res://view/terrain3d.gd", "res://view/lod3d.gd"], _shape)
	splat = _kept.splat
	tris = _kept.tris
	cliffs = _kept.cliffs
	var over := ShaderMaterial.new()
	over.shader = load("res://view/shaders3d/ground.gdshader")
	over.set_shader_parameter("skin", skin)
	over.set_shader_parameter("bump", bump)
	over.set_shader_parameter("splat", ImageTexture.create_from_image(splat))
	over.set_shader_parameter("splat_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	over.set_shader_parameter("splat_size", Vector2(ground.w, ground.h) * Ground.STEP)
	over.set_shader_parameter("tint_low", look.tint_low)
	over.set_shader_parameter("tint_high", look.tint_high)
	over.set_shader_parameter("relief", look.relief)
	over.set_shader_parameter("drift", look.drift)
	over.set_shader_parameter("swell", look.get("swell", 0.5))
	over.set_shader_parameter("slabs", look.get("slabs", 0.0))
	over.set_shader_parameter("gloss", look.get("gloss", 0.1))
	var face := ShaderMaterial.new()
	face.shader = load("res://view/shaders3d/wall.gdshader")
	face.set_shader_parameter("skin", wall)
	face.set_shader_parameter("bump", wall_bump)
	face.set_shader_parameter("caps", skin)
	face.set_shader_parameter("facets", {"columns": 0.7, "boulders": 0.45}.get(look.wall, 0.15))
	face.set_shader_parameter("deep", ground.deep)
	face.set_shader_parameter("sinks", 0.0 if look.has("water") else 1.0)
	materials = [over, face]
	for name: String in _kept.meshes:
		var m: ArrayMesh = _kept.meshes[name][0]
		for i in m.get_surface_count():
			m.surface_set_material(i, materials[_kept.meshes[name][1][i]])
		var n := MeshInstance3D.new()
		n.mesh = m
		n.name = name
		node.add_child(n)
	_kept = {}


## The land without its materials: a mesh for each chunk, and which material each of its surfaces takes.
func _shape() -> Dictionary:
	_paint()
	var meshes := {}
	for l in Ground.LAYERS:
		_cliff(l)
	var span := CHUNK * 2
	for cy in range(0, ground.h - 1, span):
		for cx in range(0, ground.w - 1, span):
			var m := ArrayMesh.new()
			_caps(m, cx, cy, null)
			var wears: Array[int] = []
			if m.get_surface_count() > 0:
				wears.append(0)
			var key := Vector2i(cx / span, cy / span)
			if _walls.has(key):
				var a: Array = _walls[key]
				tris += a[Mesh.ARRAY_INDEX].size() / 3
				m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
				wears.append(1)
			if m.get_surface_count() > 0:
				meshes["land_%d_%d" % [key.x, key.y]] = [Lod.bare(m), wears]
	_walls.clear()
	return {"splat": splat, "tris": tris, "cliffs": cliffs, "meshes": meshes}


func _covered(l: int, i: int) -> bool:
	for j in range(l + 1, Ground.LAYERS):
		var a := _f[j]
		if a[i] > 0.3 and a[i + 1] > 0.3 and a[i + _w] > 0.3 and a[i + _w + 1] > 0.3:
			return true
	return false


func _caps(m: ArrayMesh, cx: int, cy: int, mat: Material) -> void:
	var span := CHUNK * 2
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var col := PackedColorArray()
	var idx := PackedInt32Array()
	for l in Ground.LAYERS:
		var f := _f[l]
		var t := ground.top[l]
		var known := PackedInt32Array()
		known.resize((span + 1) * (span + 1))
		known.fill(NEVER)
		for y in range(cy, mini(cy + span, ground.h - 1)):
			for x in range(cx, mini(cx + span, ground.w - 1)):
				var i := x + y * _w
				if (f[i] <= 0.0 and f[i + 1] <= 0.0 and f[i + _w] <= 0.0 and f[i + _w + 1] <= 0.0) or (l < Ground.LAYERS - 1 and _covered(l, i)):
					continue
				for half in 2:
					var q := [i, i + 1, i + _w + 1] if half == 0 else [i, i + _w + 1, i + _w]
					var poly: Array[int] = []
					var cut: Array[int] = [] # where the layer ends, first out then in
					for k in 3:
						var a: int = q[k]
						var b: int = q[(k + 1) % 3]
						if f[a] > 0.0:
							var at := a % _w - cx + (a / _w - cy) * (span + 1)
							if known[at] == NEVER:
								known[at] = v.size()
								_corner(v, nn, col, l, ground.place(a), t[a], a)
							poly.append(known[at])
						if (f[a] > 0.0) != (f[b] > 0.0):
							var s := f[a] / (f[a] - f[b])
							poly.append(v.size())
							if f[a] > 0.0:
								cut.push_front(v.size())
							else:
								cut.append(v.size())
							_corner(v, nn, col, l, ground.place(a).lerp(ground.place(b), s), lerpf(t[a], t[b], s), a)
					if l > 0 and cut.size() == 2:
						_seal(Vector2i(cx / span, cy / span), v[cut[0]], v[cut[1]], l)
					for k in range(1, poly.size() - 1):
						idx.append_array([poly[0], poly[k], poly[k + 1]])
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
	m.surface_set_material(0, mat)


func _open(key: Vector2i) -> Array:
	if not _walls.has(key):
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = PackedVector3Array()
		a[Mesh.ARRAY_NORMAL] = PackedVector3Array()
		a[Mesh.ARRAY_TEX_UV] = PackedVector2Array()
		a[Mesh.ARRAY_COLOR] = PackedColorArray()
		a[Mesh.ARRAY_INDEX] = PackedInt32Array()
		_walls[key] = a
	return _walls[key]


## A plain sheet straight down from a layer's edge, behind the rock face: closes the gaps where the face leaves room.
func _seal(key: Vector2i, a: Vector3, b: Vector3, l: int) -> void:
	var foot := ground.deep if ground.sample(ground.rim, Vector2(a.x, a.z)) < 0.12 else 0.0
	if maxf(a.y, b.y) - foot < 0.05 or a.distance_to(b) < 0.001:
		return
	var w := _open(key)
	var at: int = w[Mesh.ARRAY_VERTEX].size()
	var out := Vector3(b.z - a.z, 0, a.x - b.x).normalized()
	for p: Vector3 in [b, a, Vector3(a.x, foot, a.z), Vector3(b.x, foot, b.z)]:
		w[Mesh.ARRAY_VERTEX].append(p)
		w[Mesh.ARRAY_NORMAL].append(out)
		w[Mesh.ARRAY_TEX_UV].append(Vector2(p.x + p.z, -p.y) / 4.6)
		w[Mesh.ARRAY_COLOR].append(Color(clampf(p.y - foot, 0.0, 1.0), 0.0, 1.0, 1.0 if l >= Ground.ROCK else 0.0))
	w[Mesh.ARRAY_INDEX].append_array(PackedInt32Array([at, at + 1, at + 2, at, at + 2, at + 3]))


func _corner(v: PackedVector3Array, nn: PackedVector3Array, col: PackedColorArray, l: int, p: Vector2, y: float, i: int) -> void:
	v.append(Vector3(p.x, y, p.y))
	var t := ground.top[l]
	if l == 0 or i < _w or i >= t.size() - _w - 1:
		nn.append(Vector3.UP)
	else:
		nn.append(Vector3(t[i - 1] - t[i + 1], Ground.STEP * 2.0, t[i - _w] - t[i + _w]).normalized())
	col.append(Color(clampf(y / Ground.HIGH, 0.0, 1.0), 1.0 if l >= Ground.ROCK else 0.0, 0.0))


## Follows the line where a layer ends, smooths it, and hangs a rock face from it.
func _cliff(l: int) -> void:
	var f := _f[l]
	var next := {}
	var spot := {}
	var ends := {}
	for y in ground.h - 1:
		for x in _w - 1:
			var i := x + y * _w
			var n := int(f[i] > 0.0) + int(f[i + 1] > 0.0) + int(f[i + _w] > 0.0) + int(f[i + _w + 1] > 0.0)
			if n == 0 or n == 4:
				continue
			for half in 2:
				var q := [i, i + 1, i + _w + 1] if half == 0 else [i, i + _w + 1, i + _w]
				var out := NEVER
				var back := NEVER
				for k in 3:
					var a: int = q[k]
					var b: int = q[(k + 1) % 3]
					if (f[a] > 0.0) == (f[b] > 0.0):
						continue
					var lo := mini(a, b)
					var key := lo * 3 + (0 if absi(a - b) == 1 else (1 if absi(a - b) == _w else 2))
					if not spot.has(key):
						spot[key] = ground.place(a).lerp(ground.place(b), f[a] / (f[a] - f[b]))
					if f[a] > 0.0:
						out = key
					else:
						back = key
				if out != NEVER:
					next[out] = back
					ends[back] = true
	var starts: Array = next.keys().filter(func(k: int) -> bool: return not ends.has(k))
	for s: int in starts + next.keys():
		if not next.has(s):
			continue
		var line := PackedVector2Array([spot[s]])
		var k: int = s
		while next.has(k):
			var to: int = next[k]
			next.erase(k)
			k = to
			line.append(spot[k])
		_hang(l, _smooth(line, k == s), k == s)


func _smooth(line: PackedVector2Array, ring: bool) -> PackedVector2Array:
	for turn in 3:
		var was := line.duplicate()
		for i in range(1, line.size() - 1):
			line[i] = was[i] * 0.5 + (was[i - 1] + was[i + 1]) * 0.25
		if ring and line.size() > 3:
			line[0] = was[0] * 0.5 + (was[1] + was[was.size() - 2]) * 0.25
			line[line.size() - 1] = line[0]
	# even steps along it
	var length := 0.0
	for i in line.size() - 1:
		length += line[i].distance_to(line[i + 1])
	var n := maxi(3, roundi(length / 0.42))
	var out := PackedVector2Array()
	var i := 0
	var gone := 0.0
	for k in n + 1:
		var want := length * k / n
		while i < line.size() - 2 and gone + line[i].distance_to(line[i + 1]) < want:
			gone += line[i].distance_to(line[i + 1])
			i += 1
		out.append(line[i].lerp(line[i + 1], clampf((want - gone) / maxf(1e-5, line[i].distance_to(line[i + 1])), 0.0, 1.0)))
	return out


static func _hash(a: int, b: int) -> float:
	var q := (a * 73856093) ^ (b * 19349663)
	q = (q ^ (q >> 13)) * 1274126177
	return float((q ^ (q >> 16)) & 0xffff) / 65535.0


func _hang(l: int, line: PackedVector2Array, ring: bool) -> void:
	var n := line.size()
	if n < 4:
		return
	if l != Ground.UPPER: # smoothing may have drawn it too near to where one walks
		var a := ground.open
		for i in n:
			var p := line[i]
			var near := ground.sample(a, p)
			if near < 0.3:
				var e := 0.3
				var way := Vector2(ground.sample(a, p + Vector2(e, 0)) - ground.sample(a, p - Vector2(e, 0)), ground.sample(a, p + Vector2(0, e)) - ground.sample(a, p - Vector2(0, e)))
				line[i] = p + way.normalized() * (0.3 - near)
	var seen := PackedByteArray()
	var tops := PackedFloat32Array()
	var feet := PackedFloat32Array()
	for p in line:
		var y := ground.sample(ground.top[l], p)
		var foot := 0.0
		if ground.sample(ground.rim, p) < 0.12:
			foot = ground.deep
		elif l > Ground.ROCK:
			foot = ground.sample(ground.top[l - 1], p)
		elif l == Ground.ROCK and ground.sample(ground.field[1], p) > 0.0:
			foot = ground.sample(ground.top[1], p)
		var near := ground.sample(ground.open, p) < 0.14
		var hidden := y - foot < 0.05 or near
		for j in range(l + 1, Ground.LAYERS):
			hidden = hidden or ground.sample(ground.field[j], p) > 0.15
		seen.append(2 if near else (0 if hidden else 1))
		tops.append(y)
		feet.append(foot)
	# runs of what shows, a step longer at both ends unless one walks there
	var i := 0
	while i < n:
		if seen[i] != 1:
			i += 1
			continue
		var from := i
		while i < n and seen[i] == 1:
			i += 1
		if from > 0 and seen[from - 1] == 0:
			from -= 1
		var to := i if i < n and seen[i] == 0 else i - 1
		if to - from >= 2:
			_face(l, line, tops, feet, from, to, ring and from == 0 and to == n - 1)


func _face(l: int, line: PackedVector2Array, tops: PackedFloat32Array, feet: PackedFloat32Array, from: int, to: int, ring: bool) -> void:
	var n := to - from + 1
	var tallest := 0.0
	for i in range(from, to + 1):
		tallest = maxf(tallest, tops[i] - feet[i])
	var mids := clampi(roundi(tallest / 0.65), 2, 9)
	var rows := mids + 4
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var col := PackedColorArray()
	var u := 0.0
	var way: String = look.wall
	var rock := l >= Ground.ROCK
	for i in n:
		var g := from + i
		var before := line[g - 1] if g > 0 else (line[line.size() - 2] if ring else line[g])
		var after := line[g + 1] if g < line.size() - 1 else (line[1] if ring else line[g])
		var t := (after - before).normalized()
		var o := Vector2(t.y, -t.x)
		if i > 0:
			u += line[g].distance_to(line[g - 1])
		var p := line[g]
		var y := tops[g]
		var tall := y - feet[g]
		var small := clampf(tall / 1.2, 0.0, 1.0)
		var room := maxf(0.0, ground.sample(ground.open, p) - 0.14)
		var block := int(floorf(p.x * 0.8 + 0.3 * p.y)) * 57 + int(floorf(p.y * 0.8 - 0.3 * p.x))
		var out := _hash(block, l + 3)
		var lip := small * (0.14 + 0.2 * out if way == "columns" else (0.22 * absf(ground._noise.get_noise_2d(p.x * 9.0, p.y * 9.0)) + 0.12 if way == "boulders" else 0.12))
		if rock:
			lip *= 0.3
		for r in rows:
			var off := 0.0
			var h := 0.0
			var share := 0.0
			var cap := 0.0
			if r == 0:
				off = -0.62
				h = y - 0.12
				cap = 1.0
			elif r == 1:
				off = -0.34 - 0.12 * out
				h = y + lip
				cap = 0.25
			elif r == 2:
				off = -0.02 + 0.12 * out * small
				h = y + lip * 0.6 - 0.03
				cap = 0.15
			else:
				share = float(r - 2) / (mids + 1)
				h = lerpf(y - 0.1 * small, feet[g] - 0.12, pow(share, 0.9))
				var bulge := 0.0
				match way:
					"columns":
						bulge = out * 0.5 + 0.26 * _hash(block + r * 7, 5) - 0.12
						h += (_hash(block, r) - 0.5) * 0.3 * tall / mids if r < rows - 1 else 0.0
					"boulders":
						bulge = 0.42 * ground._noise.get_noise_3d(p.x * 7.0, h * 9.0, p.y * 7.0) + 0.16
					_:
						bulge = 0.34 * _hash(r, 11 + l) + 0.25 * ground._noise.get_noise_3d(p.x * 4.0, h * 3.0, p.y * 4.0)
				off = (bulge + 0.3 * share * share) * small
				if r == rows - 1:
					off += 0.12 * small
			off = clampf(off, -maxf(0.05, room), room)
			v.append(Vector3(p.x + o.x * off, h, p.y + o.y * off))
			uv.append(Vector2(u / 4.6, -h / 4.6 + off * 0.1))
			col.append(Color(clampf((h - feet[g]) / 1.1, 0.0, 1.0), cap, clampf(y / Ground.HIGH, 0.0, 1.0), 1.0 if rock else 0.0))
	cliffs += u
	var nn := PackedVector3Array()
	nn.resize(v.size())
	for i in n - 1:
		for r in rows - 1:
			var a := i * rows + r
			var x := (v[a] - v[a + rows]).cross(v[a + rows + 1] - v[a + rows])
			for q: int in [a, a + rows, a + 1, a + rows + 1]:
				nn[q] -= x
	if ring:
		for r in rows:
			var s := nn[r] + nn[(n - 1) * rows + r]
			nn[r] = s
			nn[(n - 1) * rows + r] = s
	for q in nn.size():
		nn[q] = nn[q].normalized()
	var i := 0
	while i < n - 1:
		var e := mini(i + 22, n - 1)
		var mid := line[from + (i + e) / 2]
		var key := Vector2i(int((mid.x + Ground.PAD) / CHUNK), int((mid.y + Ground.PAD) / CHUNK))
		_open(key)
		var w: Array = _walls[key]
		var at: int = w[Mesh.ARRAY_VERTEX].size()
		w[Mesh.ARRAY_VERTEX].append_array(v.slice(i * rows, (e + 1) * rows))
		w[Mesh.ARRAY_NORMAL].append_array(nn.slice(i * rows, (e + 1) * rows))
		w[Mesh.ARRAY_TEX_UV].append_array(uv.slice(i * rows, (e + 1) * rows))
		w[Mesh.ARRAY_COLOR].append_array(col.slice(i * rows, (e + 1) * rows))
		var idx := PackedInt32Array()
		for c in e - i:
			for r in rows - 1:
				var a := at + c * rows + r
				idx.append_array([a + rows, a, a + 1, a + rows, a + 1, a + rows + 1])
		w[Mesh.ARRAY_INDEX].append_array(idx)
		i = e


## Which texture lies where: patches, pads, shade under cliffs, rubble where nobody walks. A texel per node.
func _paint() -> void:
	var g := ground
	var n := g.w * g.h
	var out := PackedByteArray()
	out.resize(n * 4)
	var noise := FastNoiseLite.new()
	noise.seed = int(look.seed) + 9
	noise.frequency = 0.06
	var pads: Array = look.pads
	var worn := PackedFloat32Array()
	worn.resize(n)
	for q: Vector3 in look.worn:
		var c := Vector2i(((Vector2(q.x, q.y) + Vector2.ONE * Ground.PAD) / Ground.STEP).round())
		var r := ceili(q.z / Ground.STEP)
		for y in range(maxi(0, c.y - r), mini(g.h, c.y + r + 1)):
			for x in range(maxi(0, c.x - r), mini(g.w, c.x + r + 1)):
				var i := x + y * g.w
				worn[i] = maxf(worn[i], 1.0 - smoothstep(q.z * 0.25, q.z, g.place(i).distance_to(Vector2(q.x, q.y))))
	for i in n:
		var p := g.place(i)
		var v := noise.get_noise_2d(p.x, p.y)
		var patch := smoothstep(0.05, 0.5, v)
		var pad := 0.0
		for q: Vector2 in pads:
			if absf(p.x - q.x) < 9.0 and absf(p.y - q.y) < 9.0:
				var d := (p - q).abs()
				pad = maxf(pad, 1.0 - smoothstep(4.6, 6.2, maxf(maxf(d.x, d.y), (d.x + d.y) * 0.72)))
		patch = maxf(patch, worn[i])
		if g.open[i] <= 0.0: # ramps are paved where they climb
			pad = maxf(pad, 0.66 * smoothstep(0.06, 0.3, g.walk[i]) * (1.0 - smoothstep(Ground.HIGH - 0.12, Ground.HIGH - 0.02, g.walk[i])))
		if g.open[i] <= 0.0: # what is left of older paving
			pad = maxf(pad, 0.62 * smoothstep(0.3, 0.55, noise.get_noise_2d(p.x * 1.7 + 500.0, p.y * 1.7)))
		var on := 0
		var shade := 0.0
		if g.rim[i] > 0.0:
			for l in range(1, Ground.LAYERS):
				if g.field[l][i] > 0.0:
					on = l
			for l in range(on + 1, Ground.LAYERS):
				var rise := clampf((g.top[l][i] - g.top[on][i]) / 2.0, 0.0, 1.0)
				shade = maxf(shade, smoothstep(-1.7, 0.1, g.field[l][i]) * rise)
		if g.open[i] <= 0.0:
			patch = maxf(patch, shade * 0.75)
		out[i * 4] = int(patch * 255.0)
		out[i * 4 + 1] = int(pad * 255.0)
		out[i * 4 + 2] = int(shade * 255.0)
		out[i * 4 + 3] = int(clampf(g.open[i] * 1.3 - 0.1, 0.0, 1.0) * 255.0)
	splat = Image.create_from_data(g.w, g.h, false, Image.FORMAT_RGBA8, out)
