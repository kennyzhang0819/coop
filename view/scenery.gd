extends RefCounted
## Everything on the land that is not a unit: rails, rocks and plants where nobody walks, small growth where they do.

const Ground := preload("res://view/ground.gd")
const Cache := preload("res://view/cache3d.gd")
const Lod := preload("res://view/lod3d.gd")
const Props := preload("res://view/props3d.gd")
const REGION := 32.0 # metres; what is further off is not drawn

const KINDS := { # what stands on rock and at its foot, and what grows where one walks: [name, share, least size, most, room]
	"trains": {"tops": [["spire", 0.05, 0.8, 1.5, 1.0], ["rock", 0.16, 0.5, 1.3, 1.0], ["crate", 0.03, 1.0, 1.15, 1.9], ["pipes", 0.02, 1.0, 1.2, 2.4], ["deadtree", 0.03, 0.8, 1.2, 0.6]],
		"small": [["scrub", 0.010, 0.7, 1.2], ["rock", 0.02, 0.07, 0.17]], "rim": [["rock", 0.45], ["scrub", 0.15]]},
	"nights": {"tops": [["conifer", 0.42, 0.75, 1.25, 0.8], ["rock", 0.12, 0.5, 1.2, 1.0], ["deadtree", 0.04, 1.0, 1.4, 0.6], ["mushroom", 0.05, 0.9, 1.6, 0.6]],
		"small": [["tuft", 0.10, 0.7, 1.3], ["rock", 0.008, 0.07, 0.17]], "rim": [["rock", 0.35], ["tuft", 0.4], ["mushroom", 0.05]]},
	"bell": {"tops": [["rock", 0.14, 0.5, 1.5, 1.0], ["cactus", 0.05, 0.8, 1.3, 0.6], ["pillar", 0.025, 0.9, 1.2, 0.9], ["drytuft", 0.2, 0.9, 1.5, 0.4]],
		"small": [["drytuft", 0.035, 0.7, 1.3], ["rock", 0.025, 0.07, 0.2]], "rim": [["rock", 0.42], ["drytuft", 0.3], ["cactus", 0.03]]},
}
const LEAFY := ["conifer", "tuft", "drytuft", "reeds", "scrub"]

var node := Node3D.new()
var materials: Array[ShaderMaterial] = []
var count := 0

var _ground: Ground
var _look: Dictionary
var _put := {} # kind, variant and region -> transforms and colours
var _stone: ShaderMaterial
var _plain: ShaderMaterial
var _leaf: ShaderMaterial
var _pool: ShaderMaterial


func _init(g: Ground, look: Dictionary, name: String, map: Dictionary, wall: Texture2D) -> void:
	_ground = g
	_look = look
	_plain = _material("prop")
	_stone = _material("prop")
	_stone.set_shader_parameter("skin", wall)
	_stone.set_shader_parameter("skinned", 1.0)
	_leaf = _material("prop")
	_pool = _material("pool")
	_leaf.set_shader_parameter("sway", 1.0)
	var kept := Cache.keep("props", [g.key, KINDS[name], look.seed, look.get("water", 0.0), map.starts, map.expands, "res://view/scenery.gd"], func() -> Dictionary:
		var rng := RandomNumberGenerator.new()
		rng.seed = int(look.seed)
		_tops(KINDS[name], rng)
		_rims(KINDS[name], rng)
		_small(KINDS[name], rng, map)
		return {"put": _put, "count": count})
	_put = kept.put
	count = kept.count
	for t: Array in map.get("tracks", []):
		_rails(float(t[0][1]))
	_flush()


func _material(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/%s.gdshader" % shader)
	materials.append(m)
	return m


func put(kind: String, at: Vector2, size: float, turn: float, y: float, tone := Color.WHITE, variant := 0) -> void:
	var key := "%s|%d|%d|%d" % [kind, variant, floori(at.x / REGION), floori(at.y / REGION)]
	if not _put.has(key):
		_put[key] = []
	_put[key].append([Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), Vector3(at.x, y, at.y)), tone])
	count += 1


func _flush() -> void:
	var made := {}
	for key: String in _put:
		var k := key.split("|")
		var id := k[0] + k[1]
		if not made.has(id):
			made[id] = Props.make(k[0], int(k[1]))
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = made[id]
		var all: Array = _put[key]
		mm.instance_count = all.size()
		for i in all.size():
			mm.set_instance_transform(i, all[i][0])
			mm.set_instance_color(i, all[i][1])
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = _stone if k[0] in ["rock", "spire"] else (_leaf if k[0] in LEAFY else (_pool if k[0] == "pool" else _plain))
		if k[0] in ["tuft", "drytuft", "pool"]:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if k[0] != "pool":
				Lod.reach(m, 95.0)
		node.add_child(m)
	_put.clear()


func _layer(p: Vector2) -> int:
	if _ground.sample(_ground.rim, p) <= 0.25:
		return -1
	for l in range(Ground.LAYERS - 1, 0, -1):
		if _ground.sample(_ground.field[l], p) > 0.0:
			return l
	return 0


## Whether something `tall` here would stand before a place one walks on, as the camera sees it.
func _hides(p: Vector2, tall: float) -> bool:
	for s in range(1, 9):
		if _ground.sample(_ground.open, p - Vector2(0, tall * 0.7 * s / 8.0)) < 0.1:
			return true
	return false


func _tops(kinds: Dictionary, rng: RandomNumberGenerator) -> void:
	var g := _ground
	var taken: Array[Vector3] = []
	for y in range(-Ground.PAD + 2, g.size.y + Ground.PAD - 2):
		for x in range(-Ground.PAD + 2, g.size.x + Ground.PAD - 2):
			var p := Vector2(x + rng.randf(), y + rng.randf())
			var roll := rng.randf()
			var l := _layer(p)
			if l < Ground.ROCK:
				continue
			var grove := 0.35 + 1.3 * smoothstep(-0.25, 0.35, g._noise.get_noise_2d(p.x * 0.7 + 300.0, p.y * 0.7))
			for k: Array in kinds.tops:
				roll -= float(k[1]) * grove
				if roll > 0.0:
					continue
				var size := rng.randf_range(k[2], k[3])
				var r: float = k[4] * size
				if g.sample(g.field[l], p) < r + 0.1 or (l < Ground.LAYERS - 1 and g.sample(g.field[l + 1], p) > -r - 0.2) or taken.slice(-260).any(func(q: Vector3) -> bool: return Vector2(q.x, q.y).distance_to(p) < q.z + r * 0.8):
					break
				var tall: float = {"conifer": 4.0, "spire": 3.0, "deadtree": 3.0, "pillar": 2.5, "cactus": 2.0}.get(k[0], 1.0) * size
				if _hides(p, g.height_at(p) + tall):
					break
				taken.append(Vector3(p.x, p.y, r))
				var turn := rng.randf() * TAU
				if k[0] in ["crate", "pipes"]:
					turn = roundf(turn / (PI / 2.0)) * PI / 2.0 + rng.randf_range(-0.12, 0.12)
				put(k[0], p, size, turn, g.height_at(p) - 0.05, Color.WHITE.darkened(rng.randf() * 0.18), rng.randi() % 3)
				break


## Cells one cannot enter but that lie open: stones say so.
func _rims(kinds: Dictionary, rng: RandomNumberGenerator) -> void:
	var g := _ground
	for y in g.size.y:
		for x in g.size.x:
			if g.cell(x, y) != 0:
				continue
			var p := Vector2(x + rng.randf_range(0.3, 0.7), y + rng.randf_range(0.3, 0.7))
			var room := g.sample(g.open, p)
			var l := _layer(p)
			if l < 0 or l >= Ground.ROCK or room > 2.0 or g.sample(g.field[Ground.ROCK], p) > -0.25:
				continue
			var cliff := absf(g.sample(g.field[1], p)) if g.sample(g.field[1], p) > -1.5 else 9.0
			var roll := rng.randf()
			for k: Array in kinds.rim:
				roll -= float(k[1]) * (1.5 if cliff > 0.8 else 0.6)
				if roll > 0.0:
					continue
				var size := clampf(room * rng.randf_range(0.75, 1.0), 0.18, 0.95) if k[0] == "rock" else rng.randf_range(0.6, 1.0)
				put(k[0], p, size, rng.randf() * TAU, g.height_at(p) - size * 0.12, Color.WHITE.darkened(rng.randf() * 0.2), rng.randi() % 3)
				if k[0] == "rock" and room > 0.4: # a smaller one leans on it
					var q := p + Vector2.from_angle(rng.randf() * TAU) * room * 0.6
					if g.cell(floori(q.x), floori(q.y)) == 0 and _layer(q) == l and g.sample(g.open, q) > 0.2:
						put("rock", q, g.sample(g.open, q) * 0.6, rng.randf() * TAU, g.height_at(q) - 0.04, Color.WHITE.darkened(rng.randf() * 0.2), rng.randi() % 3)
				break
	if _look.has("water"):
		for y in g.size.y * 2:
			for x in g.size.x * 2:
				var p := Vector2(x + rng.randf(), y + rng.randf()) * 0.5
				var s := g.sample(g.rim, p)
				if s < -0.35 and s > -1.3 and rng.randf() < 0.22 and g._noise.get_noise_2d(p.x * 1.5, p.y * 1.5) > 0.0:
					put("reeds", p, rng.randf_range(0.7, 1.15), rng.randf() * TAU, float(_look.water) - 0.1, Color.WHITE, rng.randi() % 3)


func _small(kinds: Dictionary, rng: RandomNumberGenerator, map: Dictionary) -> void:
	var g := _ground
	var bare: Array = map.starts + map.expands
	for y in g.size.y * 2:
		for x in g.size.x * 2:
			var c := g.cell(x / 2, y / 2)
			if c != 1 and c != 2:
				continue
			var p := Vector2(x + rng.randf(), y + rng.randf()) * 0.5
			for k: Array in kinds.small:
				var lush := smoothstep(-0.2, 0.4, g._noise.get_noise_2d(p.x * 1.1 + 70.0, p.y * 1.1)) * 1.8
				if rng.randf() < float(k[1]) * lush and not bare.any(func(q: Array) -> bool: return p.distance_to(Vector2(q[0], q[1])) < 7.0):
					put(k[0], p, rng.randf_range(k[2], k[3]), rng.randf() * TAU, g.height_at(p), Color.WHITE.darkened(rng.randf() * 0.25), rng.randi() % 3)


func _rails(z: float) -> void:
	var x0 := -1.0
	var x1 := _ground.size.x + 1.0
	var steel := Color("85848c")
	var x := x0
	while x < x1: # in pieces, so that only what is near is drawn
		var e := minf(x + REGION / 2.0, x1)
		var p := Props.new(int(x) + 500)
		for s: float in [-1.0, 1.0]:
			for q: Array in [[0.0, 0.15, 0.26, 0.09], [0.0, 0.18, 0.12, 0.17]]:
				var a: float = q[2] / 2.0
				var c := z + s * 0.72
				var y: float = q[1] + q[3] / 2.0
				p.quad(Vector3(x, y, c + a), Vector3(x, y, c - a), Vector3(e, y, c - a), Vector3(e, y, c + a), steel if q[2] < 0.2 else Color("4a3a34"))
				p.quad(Vector3(x, 0.05, c + a), Vector3(x, y, c + a), Vector3(e, y, c + a), Vector3(e, 0.05, c + a), Color("6a5448"))
				p.quad(Vector3(x, y, c - a), Vector3(x, 0.05, c - a), Vector3(e, 0.05, c - a), Vector3(e, y, c - a), Color("4a3c38"))
		var t := x
		while t < e - 0.01:
			p.box(Vector3(t + 0.35, 0.0, z), Vector3(0.34, 0.14, 2.35), Color("4a3527").lightened(p.rng.randf() * 0.16), p.rng.randf_range(-0.025, 0.025))
			t += 0.7
		var i := MeshInstance3D.new()
		i.mesh = p.mesh()
		i.material_override = _plain
		node.add_child(i)
		x = e
	for s: float in [-1.0, 1.0]:
		put("portal", Vector2(-0.75 if s < 0 else _ground.size.x + 0.75, z), 1.0, 0.0 if s < 0 else PI, 0.0)
	x = 9.0
	while x < x1 - 4.0:
		for s: float in [-1.0, 1.0]:
			# lamps stand by the line where rock leaves room for them
			var at := Vector2(x, z + s * 2.6)
			for step in 24:
				if _ground.sample(_ground.open, at) > 0.4 and _layer(at) >= 0:
					if _layer(at) < Ground.ROCK and range(1, 5).all(func(k: int) -> bool: return _layer(at + Vector2(0, k * 0.6)) < Ground.ROCK):
						put("lamp", at, 1.0, s * PI / 2.0, _ground.height_at(at))
						put("pool", Vector2(at.x, z + s * 0.6), 4.2, 0.0, 0.16)
					break
				at.y += s * 0.25
		x += 8.0
