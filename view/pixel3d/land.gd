extends RefCounted
## The land of the pixel look: the same heights as Ground where one walks, blocks of half a metre round it. See docs/art-pixel3d.md.

const Ground := preload("res://view/ground.gd")
const Cache := preload("res://view/cache3d.gd")
const Atlas := preload("res://view/pixel3d/atlas.gd")
const Batch := preload("res://view/pixel3d/batch.gd")
const Places := preload("res://view/pixel3d/places.gd")
const Bake := preload("res://view/pixel3d/bake.gd")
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
	"foundry": {"rock": "rock", "tops": [["barrels", 0.008, 1.6], ["pipes", 0.02, 1.3], ["crate", 0.02, 1.4], ["rock", 0.03, 0.7], ["scrub", 0.03, 0.3]],
		"small": [["scrub", 0.008]], "rim": [["rock", 0.2], ["barrels", 0.015], ["scrub", 0.2]]},
	"moor": {"rock": "mossrock", "tops": [["conifer", 0.10, 0.8], ["oldtree", 0.035, 1.3], ["mossrock", 0.08, 0.7], ["tuft", 0.2, 0.2], ["mushroom", 0.03, 0.5]],
		"small": [["tuft", 0.075]], "rim": [["mossrock", 0.3], ["tuft", 0.5], ["reeds", 0.1]]},
	"mesa": {"rock": "redrock", "tops": [["redrock", 0.09, 0.7], ["cactus", 0.03, 0.5], ["pillar", 0.012, 0.6], ["deadtree", 0.012, 0.6], ["drytuft", 0.12, 0.2]],
		"small": [["drytuft", 0.03]], "rim": [["redrock", 0.35], ["drytuft", 0.35], ["cactus", 0.03]]},
}

const BIG := { # what stands in a map's scenery: [region, prop, how many, metres between them, which picture or -1]
	"foundry": [["steelworks", "furnace", 2, 9.0, -1], ["steelworks", "chimney", 3, 4.0, -1], ["steelworks", "hall", 3, 7.5, -1], ["steelworks", "stack", 2, 5.0, -1], ["steelworks", "barrels", 3, 4.0, -1],
		["crane yard", "crane", 2, 10.0, -1], ["crane yard", "stack", 4, 5.6, -1], ["crane yard", "barrels", 3, 2.0, -1], ["the stack", "chimney", 1, 4.0, -1], ["the stack", "hall", 1, 6.0, 1], ["the stack", "barrels", 3, 2.0, -1],
		["slag heap", "slag", 14, 2.1, -1], ["the wreck", "wreck", 1, 7.0, 0], ["the wreck", "wagon", 2, 5.0, 0], ["the wreck", "slag", 3, 2.0, -1],
		["north works", "hall", 14, 7.5, -1], ["north works", "chimney", 7, 9.0, -1], ["north works", "stack", 8, 5.6, -1], ["north works", "furnace", 2, 30.0, -1]],
	"moor": [["the fallen abbey", "tower", 1, 5.0, 0], ["the fallen abbey", "arch", 4, 5.4, -1], ["the fallen abbey", "graves", 5, 2.6, -1], ["the fallen abbey", "brazier", 2, 7.0, -1],
		["the dead forest", "oldtree", 16, 3.2, -1], ["the dead forest", "graves", 2, 3.0, -1], ["the dead forest", "wisp", 5, 4.0, -1],
		["standing stones", "menhir", 9, 2.3, -1], ["standing stones", "brazier", 1, 3.0, -1], ["the cairn", "greattree", 1, 6.0, 0], ["the cairn", "graves", 6, 2.4, -1], ["the cairn", "menhir", 2, 3.0, -1],
		["the lake", "sunken", 3, 9.0, 0], ["the lake", "wisp", 6, 7.0, -1], ["the black pool", "wisp", 8, 4.0, -1], ["the black pool", "bubbles", 12, 3.0, -1], ["the bog", "oldtree", 3, 6.0, -1], ["the bog", "bubbles", 10, 2.5, -1], ["the bog", "wisp", 3, 6.0, -1]],
	"mesa": [["the old temple", "temple", 1, 9.0, 0], ["the old temple", "statue", 2, 5.0, -1], ["the old temple", "brazier", 3, 3.0, -1], ["the old temple", "pillar", 3, 2.0, -1], ["the old temple", "banner", 2, 4.0, -1],
		["the hanging tombs", "tomb", 6, 4.4, -1], ["the hanging tombs", "statue", 2, 6.0, -1], ["the hanging tombs", "brazier", 4, 4.0, -1], ["the western wall", "rockarch", 1, 8.0, 0], ["the spire", "statue", 1, 5.0, 0], ["the spire", "banner", 2, 5.0, -1],
		["the eastern mesas", "deadtree", 6, 4.0, -1], ["the eastern mesas", "rockarch", 1, 9.0, 0], ["the slot's walls", "banner", 5, 6.0, -1], ["the river rocks", "ribs", 1, 6.0, 0]],
}
const MOVES := {"crane": 3.0, "wisp": 7.0, "brazier": 9.0, "torch": 9.0, "bubbles": 5.0, "banner": 6.0, "furnace": 2.0} # frames a second
const SHINES := { # what gives light: height, colour, reach, strength
	"furnace": [1.2, Color("ff8a30"), 9.0, 5.0], "slag": [0.6, Color("ff6a20"), 3.0, 1.3], "wisp": [0.6, Color("7fd8ff"), 4.4, 2.6], "brazier": [1.3, Color("ffa040"), 5.6, 3.6], "torch": [1.3, Color("ffa040"), 5.0, 3.0],
	"hall": [1.0, Color("ffc870"), 6.0, 2.6], "greattree": [3.4, Color("ffc060"), 9.0, 4.0], "menhir": [1.0, Color("60c8ff"), 3.0, 1.4], "greatgate": [1.6, Color("ff9a40"), 10.0, 3.4], "dwelling": [1.0, Color("ff9a40"), 4.0, 1.4], "flood": [2.6, Color("ffe0a0"), 9.0, 3.0], "deadcar": [0.5, Color("ff6a20"), 3.0, 1.2], "boat": [0.9, Color("ffc060"), 4.0, 2.2], "pier": [1.6, Color("ffc060"), 5.5, 3.0], "dolmen": [0.6, Color("60c8ff"), 4.0, 1.8], "tomb": [0.8, Color("ff9a40"), 4.0, 1.8], "temple": [2.2, Color("ff9a40"), 8.0, 2.4], "tower": [3.0, Color("ffb050"), 4.0, 1.0], "lamp": [2.1, Color("ffb45a"), 5.4, 3.4]}
const SMOKES := {"cooler": [0.0, 6.0, 2.8], "chimney": [0.0, 9.6, 2.6], "furnace": [0.9, 7.6, 1.4], "wreck": [-2.4, 2.8, 0.7]} # from where, how much

const LEAFY := ["conifer", "tuft", "drytuft", "scrub", "reeds"] # sway in the wind

var ground: Ground
var node := Node3D.new()
var materials: Array[ShaderMaterial] = []
var tris := 0
var props := 0
var lamps: Array = [] # {p, c, r, e}: place, colour, reach, strength
var moving: Array = [] # {f: frames, at, left, v, k}: drawn anew each frame by `draw`
var covered := {} # cells one walks on behind something tall
var marks: Array = [] # what lies on the ground, for bake.gd
var missed: Array[String] = [] # of places.gd: what found no room
var smokes: Array = [] # {p, n}: where smoke rises, how much

var _look: Dictionary
var _w := 0 # blocks
var _h := 0
var _flat := PackedFloat32Array() # height of a block's top, NONE where it slopes or falls away
var _kind := PackedByteArray() # 0 low, 1 high, 2 rock, 3 nothing
var _face: ShaderMaterial
var _deck := {} # cells of bridges -> true
var _flatten := PackedByteArray() # cells of ruins, which stand on level ground
var _put := {} # region -> sprites
var _taken := {}
var _rng := RandomNumberGenerator.new()
var _turned := false # whether the last thing put down was mirrored
var _bare: Array = [] # marks of the bases
var _map: Dictionary


func _init(g: Ground, look: Dictionary, name: String, map: Dictionary, splat: Image, bare := false) -> void:
	Atlas.open()
	ground = g
	_look = look
	_w = g.w - 1
	_h = g.h - 1
	_map = map
	if bare: # only the heights
		_regions()
		_shape()
		return
	var kept := Cache.keep("pixel_land", [g.key, map.get("scenery", []), "res://view/pixel3d/land.gd"], func() -> Dictionary:
		_regions()
		_shape()
		var meshes := []
		for cy in range(0, _h, CHUNK):
			for cx in range(0, _w, CHUNK):
				var m := _chunk(cx, cy)
				if m != null:
					meshes.append(m)
		return {"deck": _deck, "flat": _flat, "kind": _kind, "meshes": meshes, "tris": tris})
	_deck = kept.deck
	_flat = kept.flat
	_kind = kept.kind
	tris = kept.tris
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
	for m: ArrayMesh in kept.meshes:
		var i := MeshInstance3D.new()
		i.mesh = m
		i.material_override = _face
		node.add_child(i)
	_below(look, name)
	_rng.seed = int(look.seed) + 77
	_places(Places.STAND.get(name, []))
	_landmarks(BIG.get(name, []))
	if Places.BASES.has(name):
		_bases(Places.BASES[name])
	_rails(name)
	_props(KINDS[name], map, Places.ZONES.get(name, []))
	_lie(Places.LIE.get(name, []), Places.SCATTER.get(name, []))
	node.add_child(Bake.new(_face, kept.meshes, Vector2(_w, _h) * S, marks))
	for key: Vector2i in _put:
		for i: Node3D in Batch.nodes(_put[key].mesh(), self, false):
			node.add_child(i)
	_put.clear()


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
	for i in 8:
		each.append(all.get_region(Rect2i(0, i * 128, 128, 128)))
	var a := Texture2DArray.new()
	a.create_from_images(each)
	return a


## Bridges, and the level ground of ruins, from the map's `scenery`.
func _regions() -> void:
	var g := ground
	_flatten.resize(g.size.x * g.size.y)
	for s: Dictionary in _map.get("scenery", []):
		var b: Array = s.box
		for y in range(int(b[1]), int(b[3])):
			var x := int(b[0])
			while x < int(b[2]):
				if s.kind == "ruin" and g.cell(x, y) == 0:
					_flatten[x + y * g.size.x] = 1
				elif s.kind in ["chasm", "water"] and g.cell(x, y) == 1:
					var from := x
					while x < int(b[2]) and g.cell(x, y) == 1:
						x += 1
					var falls := func(cx: int) -> bool: return g.sample(g.rim, Vector2(cx + 0.5, y + 0.5)) <= 0.3
					if x - from <= 18 and falls.call(from - 2) and falls.call(x + 1):
						for q in range(from, x):
							_deck[Vector2i(q, y)] = true
					continue
				x += 1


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
			if _flatten[mini(floori(x * S - Ground.PAD), g.size.x - 1) + mini(floori(y * S - Ground.PAD), g.size.y - 1) * g.size.x] == 1 if x >= Ground.PAD * 2 and y >= Ground.PAD * 2 and x * S - Ground.PAD < g.size.x and y * S - Ground.PAD < g.size.y else false:
				l = 0 if _mean(g.field[1], i) <= 0.0 else 1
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


func _chunk(cx: int, cy: int) -> ArrayMesh:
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
			var on := _deck.has(Vector2i(floori(x * S - Ground.PAD), floori(y * S - Ground.PAD)))
			var col := Color(0.5 if on else (1.0 if k == 1 or _flat[b] >= 1.9 else 0.0), 1.0 if k == 2 else 0.0, 0.0, 0.0)
			var from := x
			x += 1
			var x0 := from * S - Ground.PAD
			if _flat[b] != NONE:
				while x < mini(cx + CHUNK, _w) and _kind[x + y * _w] == k and _flat[x + y * _w] == _flat[b] and _deck.has(Vector2i(floori(x * S - Ground.PAD), floori(y * S - Ground.PAD))) == on:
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
		return null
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
	return m


func _below(look: Dictionary, name: String) -> void:
	var wet := look.has("water")
	var m := _material("water")
	m.set_shader_parameter("haze", 0.0 if wet else 1.0)
	m.set_shader_parameter("lava", 1.0 if name == "foundry" else 0.0)
	if _look.get("skin", "") == "nights": # black water
		m.set_shader_parameter("tone", Vector3(0.42, 0.52, 0.55))
		m.set_shader_parameter("glints", 0.88)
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


## Whether a sprite so tall and wide would stand before ground one walks on.
func _hides(p: Vector2, texels: int, wide := 0.0) -> bool:
	var far := (texels * T / 0.77 + height(p) - 0.4) / RISE
	var x := p.x - wide
	while x <= p.x + wide + 0.01:
		var d := 0.3
		while d < far:
			if ground.cell(floori(x), floori(p.y - d)) != 0:
				return true
			d += 0.5
		x += 1.0
	return false


## Puts a prop down: into the picture of its region, or among what moves.
func _stand(kind: String, p: Vector2, y: float, frame := -1) -> void:
	var frames: Array = Atlas.sheets["prop/" + kind]
	var turned := _rng.randf() < 0.5 and not kind in ["wreck", "temple", "crane"]
	_turned = turned
	if MOVES.has(kind):
		moving.append({"f": frames, "at": Vector3(p.x, y, p.y), "left": turned, "v": MOVES[kind], "k": _rng.randf() * 10.0, "drifts": kind == "wisp"})
	else:
		var f: Array = frames[frame if frame >= 0 else _rng.randi() % frames.size()]
		var key := Vector2i((p / REGION).floor())
		if not _put.has(key):
			_put[key] = Batch.new(256)
		_put[key].add(f, Vector3(p.x, y, p.y), turned, Color(0.03, 0.025, 0.05), 0.0, 1.0 if kind in LEAFY else 0.0, 0.0, 0.25, 0.0, 0.0)
	var one: Array = frames[maxi(frame, 0)]
	if one[3] > 40:
		_cover(p, one[3], one[2] * T * 0.4)
	if SHINES.has(kind):
		var l: Array = SHINES[kind]
		lamps.append({"p": Vector3(p.x + (0.35 if kind == "lamp" else 0.0), y + l[0], p.y + 0.5), "c": l[1], "r": l[2], "e": l[3]})
	if SMOKES.has(kind):
		var m: Array = SMOKES[kind]
		smokes.append({"p": Vector3(p.x + m[0] * (-1.0 if turned else 1.0), y + m[1] / 0.74, p.y), "n": m[2]})
	props += 1


## The cells one walks on behind something, so that who is there can be shown through it.
func _cover(p: Vector2, texels: int, wide: float) -> void:
	var far := (texels * T / 0.77 * 0.9 + height(p) - 0.4) / RISE
	var x := p.x - wide
	while x <= p.x + wide:
		var d := 0.0
		while d < far:
			if ground.cell(floori(x), floori(p.y - d)) != 0:
				covered[Vector2i(floori(x), floori(p.y - d))] = true
			d += 0.5
		x += 0.5


## places.gd: each where it is told to stand, or as near to it as there is room beside where one walks.
func _places(list: Array, must := true) -> void:
	for q: Array in list:
		var f: Array = Atlas.sheets["prop/" + q[0]][maxi(0, q[3])]
		var half: float = f[2] * T * 0.5
		var want := Vector2(q[1], q[2])
		var best := Vector2.INF
		var least := INF
		for ring in 15:
			for i in maxi(1, ring * 6):
				var p := want + Vector2.from_angle(i * TAU / maxi(1, ring * 6)) * ring * 0.5
				var ok := true
				var dx := -half * 0.85
				while ok and dx <= half * 0.85:
					ok = ground.cell(floori(p.x + dx), floori(p.y)) == 0 and ground.cell(floori(p.x + dx), floori(p.y + 0.5)) == 0 and _taken.get(Vector2i(floori(p.x + dx), floori(p.y)), Vector3.ZERO) == Vector3.ZERO
					if q.size() > 4: # over water or a drop
						ok = ok and ground.sample(ground.rim, p + Vector2(dx, 0)) < -0.4
					else:
						ok = ok and absf(height(p + Vector2(dx, 0)) - height(p)) < 0.8
					dx += 0.7
				var cost := ring * 0.5 + (2.0 if ok and _hides(p, int(f[3] * 0.7), half * 0.5) else 0.0)
				if ok and cost < least:
					least = cost
					best = p
			if best != Vector2.INF and least <= ring * 0.5 + 0.5:
				break
		if best == Vector2.INF:
			if must:
				missed.append("%s %d,%d" % [q[0], q[1], q[2]])
			continue
		for ty in range(floori(best.y - 1.0), floori(best.y + 1.0)):
			for tx in range(floori(best.x - half), ceili(best.x + half)):
				_taken[Vector2i(tx, ty)] = Vector3(tx + 0.5, ty + 0.5, 1.0)
		_stand(q[0], best, height(best) if q.size() < 5 else (float(_look.water) if _look.has("water") else 0.0) + float(q[4]), q[3])
		if q.size() > 4 and _look.has("water"):
			_mirror(q[0], best, maxi(0, q[3]), half)


## Upside down on the water before it, and the line round its foot.
func _mirror(kind: String, p: Vector2, frame: int, half: float) -> void:
	if not Atlas.sheets.has("prop/%s_mirror" % kind):
		return
	var frames: Array = Atlas.sheets["prop/%s_mirror" % kind]
	var key := Vector2i((p / REGION).floor())
	var at := Vector3(p.x, float(_look.water) + 0.02, p.y)
	var f: Array = frames[mini(frame, frames.size() - 1)]
	var turned: bool = _turned
	_put[key].add(f, at, turned, Color(0.03, 0.05, 0.08), f[5], 0.0, 0.0, 0.05, 0.0, 0.0)
	if kind in ["mourner", "gate", "arch", "oldtree"]:
		var w: Array = Atlas.sheets["prop/foam"][0 if half < 1.0 else (2 if half > 2.2 else 1)]
		_put[key].add(w, at + Vector3(0, 0, -0.18), turned, Color(0.03, 0.05, 0.08), w[5], 0.0, 0.0, 0.3, 0.0, 0.0)


## What makes a base one: a border round its pad, a way in from the side without ore, a few things at the rim.
func _bases(b: Dictionary) -> void:
	for q: Array in _map.starts + _map.expands:
		var mid := Vector2(q[0], q[1])
		var ore := Vector2.ZERO
		for o: Array in _map.ore:
			var d := Vector2(o[0], o[1]) - mid
			if d.length() < 13.0:
				ore += d
		var out := -ore.normalized() if ore != Vector2.ZERO else Vector2.DOWN
		out = Vector2(signf(out.x), 0) if absf(out.x) > absf(out.y) else Vector2(0, signf(out.y))
		_bare.append({"k": "court", "at": mid, "n": b.court})
		_bare.append({"k": b.way[0], "at": mid + out * 9.6, "n": b.way[1] + (0 if out.x != 0.0 else 1)})
		var list := []
		for i in b.rim.size():
			var p: Vector2 = mid + out.rotated([-0.7, 0.7, -1.7, 1.7][i]) * 13.0
			list.append([b.rim[i], p.x, p.y, 0])
		_places(list, false)


## Marks on the ground: first those of a place, then others all over the open land, never two alike beside each other.
func _lie(list: Array, more: Array) -> void:
	if list.is_empty() and more.is_empty():
		return
	var sheets: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art3d/pixel3d/marks.json"))
	for q: Dictionary in _bare:
		var f: Array = sheets[q.k][q.n]
		if q.k == "court" or _open(q.at, Vector2(f[2] * T, f[3] * T / 0.743) * 0.4):
			marks.append({"f": f, "at": q.at, "turned": false, "k": q.k})
	for q: Array in list:
		marks.append({"f": sheets[q[0]][q[3]], "at": Vector2(q[1], q[2]), "turned": q.size() > 4, "k": q[0]})
	if more.is_empty():
		return
	var bare: Array = _map.starts + _map.expands
	for i in 2600:
		var p := Vector2(_rng.randf() * ground.size.x, _rng.randf() * ground.size.y)
		var kind: String = more[_rng.randi() % more.size()]
		var some: Array = sheets[kind] if kind != "plates" else sheets[kind].slice(2) # those over fire are for places only
		var f: Array = some[_rng.randi() % some.size()]
		var half := Vector2(f[2] * T, f[3] * T / 0.743) * 0.5
		if bare.any(func(q: Array) -> bool: return p.distance_to(Vector2(q[0], q[1])) < 9.0):
			continue
		if marks.any(func(o: Dictionary) -> bool: return p.distance_to(o.at) < (19.0 if o.k == kind else 8.0) + half.x * 0.5):
			continue
		var ok := _open(p, half)
		for t: Array in _map.get("tracks", []):
			ok = ok and absf(p.y - float(t[0][1])) > half.y + 2.0
		if ok:
			marks.append({"f": f, "at": p, "turned": _rng.randf() < 0.5, "k": kind})


## Whether all of a place is level ground one walks on, and no bridge.
func _open(p: Vector2, half: Vector2) -> bool:
	for dy in 5:
		for dx in 5:
			var c := p + half * Vector2(dx - 2, dy - 2) / 2.0
			if not ground.cell(floori(c.x), floori(c.y)) in [1, 2] or _deck.has(Vector2i(c.floor())) or absf(height(c) - height(p)) >= 0.1:
				return false
	return true


## The big things of each region: as far north as they may stand without hiding anybody, for from there one sees them.
func _landmarks(list: Array) -> void:
	var boxes := {}
	for s: Dictionary in _map.get("scenery", []):
		boxes[s.name] = s
	var here: Array[Vector3] = []
	for q: Array in list:
		if not boxes.has(q[0]):
			continue
		var box: Array = boxes[q[0]].box
		var f: Array = Atlas.sheets["prop/" + q[1]][maxi(0, q[4])]
		var half: float = f[2] * T * 0.5
		var wet: bool = boxes[q[0]].kind == "water"
		var spots: Array = []
		for y in range(int(box[1]) - (6 if box[1] <= 0 else 0), int(box[3])):
			for x in range(int(box[0]), int(box[2])):
				spots.append(Vector3(x + _rng.randf(), y + _rng.randf(), _rng.randf()))
		var spread: float = 0.12 if q[2] <= 4 else 1.0 # a few stand in front, many all over
		spots.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.y * spread + a.z * (box[3] - box[1]) * (1.0 - spread * 0.6 if spread == 1.0 else 0.06) < b.y * spread + b.z * (box[3] - box[1]) * (1.0 - spread * 0.6 if spread == 1.0 else 0.06))
		var many: int = q[2]
		for v: Vector3 in spots:
			if many == 0:
				break
			var p := Vector2(v.x, v.y)
			var ok := true
			var reach := half * (0.7 if q[2] == 1 else 1.0)
			var dx := -reach
			while ok and dx <= reach:
				for dy: float in [-0.6, 0.4]:
					ok = ok and ground.cell(floori(p.x + dx), floori(p.y + dy)) == 0
				if wet:
					ok = ok and ground.sample(ground.rim, p + Vector2(dx, 0)) < -0.5
				else:
					ok = ok and _kind[clampi(int((p.x + dx + Ground.PAD) / S), 0, _w - 1) + clampi(int((p.y + Ground.PAD) / S), 0, _h - 1) * _w] != 3 and absf(height(p + Vector2(dx, 0)) - height(p)) < 0.6
				dx += 0.9
			if not ok or here.any(func(o: Vector3) -> bool: return Vector2((o.x - p.x), (o.y - p.y) * 1.3).length() < (o.z + q[3]) * 0.5) or _hides(p, int(f[3] * (0.45 if q[2] == 1 else 1.0)), half * 0.6): # the one great thing may hide a little: who is behind it shows as an outline
				continue
			here.append(Vector3(p.x, p.y, q[3]))
			for ty in range(floori(p.y - 1.0), floori(p.y + 2.0)):
				for tx in range(floori(p.x - half), ceili(p.x + half)):
					_taken[Vector2i(tx, ty)] = Vector3(tx + 0.5, ty + 0.5, 1.0)
			_stand(q[1], p, float(_look.water) if wet else height(p), q[4])
			many -= 1


## Posts along the bridges.
func _rails(name: String) -> void:
	var kind := {"foundry": 0, "moor": 1, "mesa": 2}.get(name, 0) as int
	for c: Vector2i in _deck:
		for side in [-1, 1]:
			if not _deck.has(c + Vector2i(side, 0)) and ground.cell(c.x + side, c.y) == 0:
				_stand("rail", Vector2(c) + Vector2(0.5 + side * 0.42, 0.5), 0.0, kind)
				if c.y % 7 == 3 and name == "foundry":
					_stand("lamp", Vector2(c) + Vector2(0.5 + side * 0.42, 0.7), 0.0)
				elif c.y % 6 == 2 and name == "moor":
					_stand("torch", Vector2(c) + Vector2(0.5 + side * 0.42, 0.7), 0.55)


## What moves, into the batch of the units.
func draw(b: RefCounted, at: Vector2, far: float, now: float) -> void:
	for m: Dictionary in moving:
		if absf(m.at.x - at.x) > far * 1.2 or absf(m.at.z - at.y) > far:
			continue
		var f: Array = m.f[int(now * m.v + m.k) % m.f.size()]
		var p: Vector3 = m.at
		if m.drifts:
			p += Vector3(sin(now * 0.31 + m.k) * 1.4, 0.0, cos(now * 0.23 + m.k * 2.0) * 0.8)
		b.add(f, p, m.left, Color(0.03, 0.025, 0.05), 0.0 if not m.drifts else -8.0, 0.0, 0.0, 0.25, 0.0, 0.0)


func _props(kinds: Dictionary, map: Dictionary, zones: Array) -> void:
	var g := ground
	var rng := _rng
	var bare: Array = map.starts + map.expands
	var stand := func(kind: String, p: Vector2, y: float) -> void: _stand(kind, p, y)
	var taken := _taken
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
				if _deck.has(Vector2i(x, y)) or bare.any(func(q: Array) -> bool: return p.distance_to(Vector2(q[0], q[1])) < 7.0):
					continue
				var lush := smoothstep(-0.2, 0.4, g._noise.get_noise_2d(p.x * 1.1 + 70.0, p.y * 1.1)) * 6.0
				var small: Array = kinds.small
				if not zones.is_empty(): # every part of the map has its own, in clumps with nothing between them
					small = zones[clampi(int((g._noise.get_noise_2d(p.x * 0.45 + 510.0, p.y * 0.45) * 1.3 + 0.5) * zones.size()), 0, zones.size() - 1)]
					lush = smoothstep(0.02, 0.42, g._noise.get_noise_2d(p.x * 1.6 + 70.0, p.y * 1.6)) * 9.0
				for q: Array in small:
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
