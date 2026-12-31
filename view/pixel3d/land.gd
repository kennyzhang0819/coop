extends RefCounted
## The land of the pixel look: the same heights as Ground where one walks, blocks of half a metre round it. See docs/art-pixel3d.md.

const Ground := preload("res://view/ground.gd")
const Atlas := preload("res://view/pixel3d/atlas.gd")
const Batch := preload("res://view/pixel3d/batch.gd")
const S := 0.5 # metres of a block
const CHUNK := 48 # blocks
const REGION := 40.0 # metres of props drawn together
const NONE := -99.0
const T := 1.0 / 24.0
const RISE := 0.84 # tangent of 40 degrees: rock is kept so low that nobody is hidden behind it

const KINDS := { # what stands where: [name, share, room in metres]
	"trains": {"rock": "rock", "tops": [["spire", 0.03, 1.0], ["rock", 0.10, 0.7], ["crate", 0.02, 1.4], ["pipes", 0.012, 1.3], ["deadtree", 0.03, 0.6], ["scrub", 0.05, 0.3]],
		"small": [["scrub", 0.012], ["drytuft", 0.02]], "rim": [["rock", 0.35], ["scrub", 0.2]]},
	"nights": {"rock": "mossrock", "tops": [["conifer", 0.30, 0.8], ["mossrock", 0.07, 0.7], ["deadtree", 0.02, 0.6], ["mushroom", 0.04, 0.5], ["tuft", 0.12, 0.2]],
		"small": [["tuft", 0.09]], "rim": [["mossrock", 0.3], ["tuft", 0.4], ["mushroom", 0.06]]},
	"bell": {"rock": "redrock", "tops": [["redrock", 0.10, 0.7], ["cactus", 0.05, 0.5], ["pillar", 0.02, 0.6], ["drytuft", 0.12, 0.2]],
		"small": [["drytuft", 0.035]], "rim": [["redrock", 0.35], ["drytuft", 0.3], ["cactus", 0.03]]},
}

const LEAFY := ["conifer", "tuft", "drytuft", "scrub", "reeds"] # sway in the wind

var ground: Ground
var node := Node3D.new()
var materials: Array[ShaderMaterial] = []
var tris := 0
var props := 0
var lamps: Array[Vector3] = []

var _look: Dictionary
var _w := 0 # blocks
var _h := 0
var _flat := PackedFloat32Array() # height of a block's top, NONE where it slopes or falls away
var _kind := PackedByteArray() # 0 low, 1 high, 2 rock, 3 nothing
var _face: ShaderMaterial


func _init(g: Ground, look: Dictionary, name: String, map: Dictionary, splat: Image, bare := false) -> void:
	Atlas.open()
	ground = g
	_look = look
	_w = g.w - 1
	_h = g.h - 1
	_shape()
	if bare: # only the heights
		return
	_face = _material("land")
	_face.set_shader_parameter("skin", _skin(name))
	_face.set_shader_parameter("splat", ImageTexture.create_from_image(splat))
	_face.set_shader_parameter("deep", g.deep)
	var tops := PackedFloat32Array()
	tops.resize(_w * _h)
	for i in tops.size():
		tops[i] = g.deep if _kind[i] == 3 else (_flat[i] if _flat[i] != NONE else _mean(g.walk, i % _w + i / _w * g.w))
	_face.set_shader_parameter("blocks", ImageTexture.create_from_image(Image.create_from_data(_w, _h, false, Image.FORMAT_RF, tops.to_byte_array())))
	_face.set_shader_parameter("wet", look.get("water", -999.0))
	var t := PackedFloat32Array([-999, -999, -999, -999])
	for i in map.get("tracks", []).size():
		t[i] = float(map.tracks[i][0][1])
	_face.set_shader_parameter("tracks", Vector4(t[0], t[1], t[2], t[3]))
	for cy in range(0, _h, CHUNK):
		for cx in range(0, _w, CHUNK):
			_chunk(cx, cy)
	_below(look)
	_props(KINDS[name], map)


func _material(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/pixel3d/%s.gdshader" % shader)
	m.set_shader_parameter("splat_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("splat_size", Vector2(ground.w, ground.h) * Ground.STEP)
	materials.append(m)
	return m


static func _skin(name: String) -> Texture2DArray:
	var all := Atlas.image(name)
	var each: Array[Image] = []
	for i in 6:
		each.append(all.get_region(Rect2i(0, i * 128, 128, 128)))
	var a := Texture2DArray.new()
	a.create_from_images(each)
	return a


func _mean(a: PackedFloat32Array, i: int) -> float:
	return (a[i] + a[i + 1] + a[i + ground.w] + a[i + ground.w + 1]) * 0.25


static func _hash(a: int, b: int) -> float:
	var q := (a * 73856093) ^ (b * 19349663)
	q = (q ^ (q >> 13)) * 1274126177
	return float((q ^ (q >> 16)) & 0xffff) / 65535.0


func _shape() -> void:
	var g := ground
	_flat.resize(_w * _h)
	_kind.resize(_w * _h)
	for y in _h:
		for x in _w:
			var b := x + y * _w
			var i := x + y * g.w
			var c := g.cell(floori(x * S - Ground.PAD), floori(y * S - Ground.PAD))
			_flat[b] = NONE
			if c != 0:
				var a := [g.walk[i], g.walk[i + 1], g.walk[i + g.w], g.walk[i + g.w + 1]]
				_kind[b] = 1 if _mean(g.walk, i) > 1.0 else 0
				if a.max() - a.min() < 0.001:
					_flat[b] = a[0]
				continue
			if _mean(g.rim, i) <= 0.0:
				_kind[b] = 3
				continue
			var l := 0
			for k in range(1, Ground.LAYERS):
				if _mean(g.field[k], i) > 0.0:
					l = k
			if l < Ground.ROCK:
				_kind[b] = l
				_flat[b] = 0.0 if l == 0 else roundf(_mean(g.top[1], i) * 4.0) / 4.0
				continue
			_kind[b] = 2
			var base := 0.0 if _mean(g.field[1], i) <= 0.0 else 2.0
			var tall := base + 1.5 * (l - Ground.ROCK + 1) + floorf(_hash(x / 3, y / 2) * 3.0) * 0.25
			for d in range(1, 13): # whoever stands north of it must be seen
				var j := b - d * _w
				if j < 0:
					break
				if g.cell(floori(x * S - Ground.PAD), floori((y - d) * S - Ground.PAD)) != 0:
					tall = minf(tall, g.walk[i - d * g.w] + 0.5 + (d - 1) * S * RISE)
					break
			_flat[b] = maxf(base + 0.5, floorf(tall * 4.0) / 4.0)


func height(p: Vector2) -> float:
	var x := clampi(int((p.x + Ground.PAD) / S), 0, _w - 1)
	var y := clampi(int((p.y + Ground.PAD) / S), 0, _h - 1)
	var h := _flat[x + y * _w]
	return h if h != NONE else ground.height_at(p)


## Heights of a block's corners: north west, north east, south west, south east.
func _corners(x: int, y: int) -> PackedFloat32Array:
	if x < 0 or y < 0 or x >= _w or y >= _h or _kind[x + y * _w] == 3:
		var d := ground.deep
		return PackedFloat32Array([d, d, d, d])
	var h := _flat[x + y * _w]
	if h != NONE:
		return PackedFloat32Array([h, h, h, h])
	var i := x + y * ground.w
	var a := ground.walk
	return PackedFloat32Array([a[i], a[i + 1], a[i + ground.w], a[i + ground.w + 1]])


func _slope(i: int) -> Vector3:
	var a := ground.walk
	var g := ground
	if g.open[i - 2] > 0.0 or g.open[i + 2] > 0.0 or g.open[i - 2 * g.w] > 0.0 or g.open[i + 2 * g.w] > 0.0:
		return Vector3(0, 1, 0)
	return Vector3(a[i - 2] - a[i + 2], 4.0 * S, a[i - 2 * g.w] - a[i + 2 * g.w]).normalized()


func _chunk(cx: int, cy: int) -> void:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var idx := PackedInt32Array()
	var add := func(p: Array, way: Vector3, col: Color, t: Array) -> void:
		var at := v.size()
		v.append_array(PackedVector3Array(p))
		n.append_array(PackedVector3Array([way, way, way, way]))
		c.append_array(PackedColorArray([col, col, col, col]))
		uv.append_array(PackedVector2Array(t))
		idx.append_array(PackedInt32Array([at, at + 1, at + 2, at, at + 2, at + 3]))
	var nil := [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]
	for y in range(cy, mini(cy + CHUNK, _h)):
		var x := cx
		var z0 := y * S - Ground.PAD
		while x < mini(cx + CHUNK, _w):
			var b := x + y * _w
			var k := _kind[b]
			if k == 3:
				x += 1
				continue
			var col := Color(1.0 if k == 1 or _flat[b] >= 1.9 else 0.0, 1.0 if k == 2 else 0.0, 0.0, 0.0)
			var from := x
			x += 1
			var x0 := from * S - Ground.PAD
			if _flat[b] != NONE:
				while x < mini(cx + CHUNK, _w) and _kind[x + y * _w] == k and _flat[x + y * _w] == _flat[b]:
					x += 1
			var a := _corners(from, y)
			var x1 := x * S - Ground.PAD
			var up := Vector3.UP
			if _flat[b] == NONE:
				col.a = 1.0
			var e0 := 0.004 # they overlap a little, or the dark shows between them
			add.call([Vector3(x0 - e0, a[0], z0 - e0), Vector3(x1 + e0, a[1], z0 - e0), Vector3(x1 + e0, a[3], z0 + S + e0), Vector3(x0 - e0, a[2], z0 + S + e0)], up, col, nil)
			if _flat[b] == NONE: # slopes are lit as one, not block by block
				for q in 4:
					n[n.size() - 4 + q] = _slope(from + [0, 1, 1, 0][q] + (y + [0, 0, 1, 1][q]) * ground.w)
			# where it is higher than its neighbours
			for q in range(from, x):
				var e := _corners(q, y)
				var xa := q * S - Ground.PAD
				var xb := xa + S
				for s in 4:
					var o := _corners(q + [0, 0, 1, -1][s], y + [1, -1, 0, 0][s])
					var hi := [[e[2], e[3]], [e[1], e[0]], [e[3], e[1]], [e[0], e[2]]][s] as Array
					var lo := [[o[0], o[1]], [o[3], o[2]], [o[2], o[0]], [o[1], o[3]]][s] as Array
					if hi[0] - lo[0] < 0.02 and hi[1] - lo[1] < 0.02:
						continue
					var ends: Array = [[Vector2(xa, z0 + S), Vector2(xb, z0 + S)], [Vector2(xb, z0), Vector2(xa, z0)], [Vector2(xb, z0 + S), Vector2(xb, z0)], [Vector2(xa, z0), Vector2(xa, z0 + S)]][s]
					var l0 := minf(lo[0], hi[0])
					var l1 := minf(lo[1], hi[1])
					var w := Color(col.r, col.g, 1.0, 1.0 if s > 1 else 0.0)
					add.call([Vector3(ends[0].x, hi[0], ends[0].y), Vector3(ends[1].x, hi[1], ends[1].y), Vector3(ends[1].x, l1, ends[1].y), Vector3(ends[0].x, l0, ends[0].y)],
						[Vector3(0, 0, 1), Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(-1, 0, 0)][s], w,
						[Vector2(0, hi[0] - l0), Vector2(0, hi[1] - l1), Vector2(hi[1] - l1, 0), Vector2(hi[0] - l0, 0)])
	if idx.is_empty():
		return
	tris += idx.size() / 3
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = n
	arrays[Mesh.ARRAY_COLOR] = c
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var i := MeshInstance3D.new()
	i.mesh = m
	i.material_override = _face
	node.add_child(i)


func _below(look: Dictionary) -> void:
	var wet := look.has("water")
	var m := _material("water")
	m.set_shader_parameter("haze", 0.0 if wet else 1.0)
	var b := PackedByteArray()
	b.resize(ground.w * ground.h)
	for i in b.size():
		b[i] = int(clampf(-ground.rim[i] / 3.0, 0.0, 1.0) * 255.0)
	m.set_shader_parameter("shore", ImageTexture.create_from_image(Image.create_from_data(ground.w, ground.h, false, Image.FORMAT_L8, b)))
	var p := PlaneMesh.new()
	p.size = Vector2(ground.size) + Vector2.ONE * Ground.PAD * 2.0
	var i := MeshInstance3D.new()
	i.mesh = p
	i.material_override = m
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.position = Vector3(ground.size.x / 2.0, look.water if wet else maxf(ground.deep + 1.0, -5.0), ground.size.y / 2.0)
	node.add_child(i)


## Metres of walkable ground a sprite so tall hides, if it stood here.
func _hides(p: Vector2, texels: int) -> bool:
	var far := (texels * T / 0.77 + height(p) - 0.4) / RISE
	var d := 0.3
	while d < far:
		if ground.cell(floori(p.x), floori(p.y - d)) != 0:
			return true
		d += 0.5
	return false


func _props(kinds: Dictionary, map: Dictionary) -> void:
	var g := ground
	var rng := RandomNumberGenerator.new()
	rng.seed = int(_look.seed) + 77
	var put := {} # region -> sprites
	var bare: Array = map.starts + map.expands
	var stand := func(kind: String, p: Vector2, y: float) -> void:
		var frames: Array = Atlas.sheets["prop/" + kind]
		var f: Array = frames[rng.randi() % frames.size()]
		var key := Vector2i((p / REGION).floor())
		if not put.has(key):
			put[key] = Batch.new(256)
		put[key].add(f, Vector3(p.x, y, p.y), rng.randf() < 0.5, Color(0.03, 0.025, 0.05), 0.0, 1.0 if kind in LEAFY else 0.0, 0.0, 0.25, 0.0, 0.0)
		props += 1
	var taken := {}
	for y in range(-Ground.PAD + 1, g.size.y + Ground.PAD - 1):
		for x in range(-Ground.PAD + 1, g.size.x + Ground.PAD - 1):
			var p := Vector2(x + rng.randf_range(0.2, 0.8), y + rng.randf_range(0.2, 0.8))
			var b := int((p.x + Ground.PAD) / S) + int((p.y + Ground.PAD) / S) * _w
			var k := _kind[b]
			var c := g.cell(x, y)
			if k == 3:
				if _look.has("water") and g.sample(g.rim, p) > -1.1 and rng.randf() < 0.4 and g._noise.get_noise_2d(p.x * 1.5, p.y * 1.5) > 0.0:
					stand.call("reeds", p, float(_look.water))
				continue
			if c != 0:
				if bare.any(func(q: Array) -> bool: return p.distance_to(Vector2(q[0], q[1])) < 7.0):
					continue
				var lush := smoothstep(-0.2, 0.4, g._noise.get_noise_2d(p.x * 1.1 + 70.0, p.y * 1.1)) * 6.0
				for q: Array in kinds.small:
					if rng.randf() < float(q[1]) * lush and c != 3:
						stand.call(q[0], p, g.height_at(p))
				continue
			var roll := rng.randf()
			var grove := 0.35 + 1.3 * smoothstep(-0.25, 0.35, g._noise.get_noise_2d(p.x * 0.7 + 300.0, p.y * 0.7)) if k == 2 else 1.0
			for q: Array in (kinds.tops if k == 2 else kinds.rim):
				roll -= float(q[1]) * grove
				if roll > 0.0:
					continue
				var tall: int = Atlas.sheets["prop/" + q[0]][0][3]
				if (tall > 24 and _hides(p, tall)) or (k == 2 and g.sample(g.open, p) < 0.9 and tall > 14):
					break
				var room: float = q[2] if q.size() > 2 else 0.4
				var clear := true
				for dy in range(-2, 3):
					for dx in range(-2, 3):
						var o: Variant = taken.get(Vector2i(x + dx, y + dy))
						clear = clear and (o == null or Vector2(o.x, o.y).distance_to(p) > (o.z + room) * 0.8)
				if clear:
					taken[Vector2i(x, y)] = Vector3(p.x, p.y, room)
					stand.call(q[0], p, height(p))
				break
	for t: Array in map.get("tracks", []):
		var z := float(t[0][1])
		for x in range(9, g.size.x - 3, 8):
			for s: float in [-1.0, 1.0]:
				var p := Vector2(x, z + s * 2.2)
				if g.cell(x, floori(p.y)) != 0 or height(p) < 1.0:
					stand.call("lamp", p, height(p))
					lamps.append(Vector3(p.x + 0.35, height(p) + 2.1, p.y + 0.3))
	for key: Vector2i in put:
		var leafy := Batch.nodes(put[key].mesh(), self, false)
		for i: Node3D in leafy:
			node.add_child(i)
