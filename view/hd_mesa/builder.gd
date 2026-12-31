extends RefCounted
## Stands pieces on the mesa's land: cliffs along its lines and what lies about by rule, the rest from a list. All of one set
## in one region becomes one mesh, so what stands still costs a draw for each set. See docs/art-maps.md, The mesa.

const Kit := preload("res://view/hd/kit.gd")
const Ground := preload("res://view/ground.gd")
const Land := preload("res://view/hd_mesa/land.gd")
const Lod := preload("res://view/lod3d.gd")
const REGION := 24.0 # metres
const MODULE := 3.0
const MASONRY: Array[String] = ["twall_plain", "twall_pier", "twall_suns", "twall_plain", "twall_niche", "twall_bare", "twall_suns", "twall_broken"]
const LEDGES: Array[String] = ["ledge_a", "ledge_b", "ledge_c", "ledge_d", "ledge_e"]
const CLIFFS := [["cliff_c", 2.3, 3.8], ["cliff_a", 3.0, 3.6], ["cliff_e", 3.2, 4.2], ["cliff_b", 3.6, 3.6], ["cliff_d", 4.3, 3.4], ["cliff_tall_a", 6.0, 4.8], ["cliff_tall_b", 7.2, 4.6]] # height, width
const SETS := {"cliff": "cliffs", "chasm": "cliffs", "ledge": "ledges", "knuckle": "ledges", "boulder": "stones", "slab": "stones", "hoodoo": "stones", "arch": "stones", "butte": "stones",
	"twall": "walls", "tpost": "walls", "column": "walls", "drum": "walls", "rubble": "walls", "ruin": "temple", "obelisk": "temple", "pylon": "temple", "lintel": "temple", "hall": "temple",
	"terrace": "temple", "guardian": "temple", "face": "temple", "ribs": "bones", "skull": "bones", "spine": "bones", "tusk": "bones", "banner": "cloth", "awning": "cloth", "pennants": "cloth",
	"cactus": "green", "barrel": "green", "agave": "green", "shrub": "green", "grass": "green", "thorn": "green"} # by the first word; the rest is yard
const LOW := ["grass", "shrub"] # throw no shadow
const FLAT := ["mesa/green", "mesa/cloth"] # looked at from both sides

var placed: Array[Dictionary] = [] # {piece, at}, for tests
var missing := {} # nothing ever is, but who shows a land asks
var fires: Array[Vector3] = []
var decals_: Array = []

var _land: Land
var _rng := RandomNumberGenerator.new()
var _put := {}
var _shapes := {}
var _taken := {} # cells big things stand on, so that nothing is strewn into them


func _init(land: Land, seed_: int) -> void:
	_land = land
	_rng.seed = seed_


static func set_of(piece: String) -> String:
	return "mesa/" + SETS.get(piece.get_slice("_", 0), "yard")


func put(piece: String, at: Transform3D) -> void:
	var s := set_of(piece)
	var key := "%s|%d|%d" % [s, floori(at.origin.x / REGION), floori(at.origin.z / REGION)]
	if piece.get_slice("_", 0) in LOW:
		key += "|low"
	if not _put.has(key):
		_put[key] = []
	_put[key].append([piece, at])
	placed.append({"piece": s + "/" + piece, "at": at})


## key -> mesh, without materials.
func meshes() -> Dictionary:
	var out := {}
	for key: String in _put:
		var one := SurfaceTool.new()
		for q: Array in _put[key]:
			one.append_from(Kit.mesh(key.get_slice("|", 0) + "/" + q[0]), 0, q[1])
		out[key] = Lod.bare(one.commit())
	return out


## The outermost points of a piece at several heights: enough to say where it reaches.
func shape(piece: String) -> PackedVector3Array:
	if not _shapes.has(piece):
		var v: PackedVector3Array = Kit.mesh(set_of(piece) + "/" + piece).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var low := 1e9
		for q in v:
			low = minf(low, q.y)
		var far := {}
		for q in v:
			if q.y < low + (0.12 if set_of(piece) == "mesa/green" else 0.45):
				continue
			for a in 20:
				var way := Vector2.from_angle(a * TAU / 20.0)
				var d := way.dot(Vector2(q.x, q.z))
				if not far.has(a) or d > far[a][0]:
					far[a] = [d, q]
		var out := PackedVector3Array()
		for a: int in far:
			out.append(far[a][1])
			out.append(far[a][1] * Vector3(0.6, 1, 0.6))
		_shapes[piece] = out
	return _shapes[piece]


## The least room between a piece and ground one walks on; 0 when it stands on it.
func room(piece: String, at: Transform3D) -> float:
	var least := 99.0
	var g := _land.ground
	for p in shape(piece):
		var q := at * p
		var flat := Vector2(q.x, q.z)
		if g.cell(floori(q.x), floori(q.z)) != 0:
			return 0.0
		least = minf(least, g.sample(g.open, flat))
		if least <= 0.0:
			break
	return least


## Whether a piece rises over ground one walks on.
func _over(piece: String, at: Transform3D) -> bool:
	var g := _land.ground
	for p in shape(piece):
		var q := at * p
		if g.cell(floori(q.x), floori(q.z)) != 0 and q.y > g.height_at(Vector2(q.x, q.z)) + 0.3:
			return true
	return false


static func basis_of(out: Vector2, slope := 0.0, wide := 1.0) -> Basis:
	var x := Vector3(out.y, 0, -out.x)
	return Basis((x + Vector3(0, slope, 0)) * wide, Vector3.UP, Vector3(out.x, 0, out.y))


func _in(boxes: String, p: Vector2) -> bool:
	return _land.look.get(boxes, []).any(func(q: Array) -> bool: return p.x > q[0] and p.y > q[1] and p.x < q[2] and p.y < q[3])


# --- the edge of high ground, and the abyss ---

func edges() -> void:
	for l: Dictionary in _land.lines.high:
		_edge(l)
	for l: Dictionary in _land.lines.rim:
		_brink(l)


func _edge(l: Dictionary) -> void:
	var g := _land.ground
	var line: PackedVector2Array = l.line
	var n := line.size() - int(l.ring)
	var on := PackedByteArray()
	var tops := PackedFloat32Array()
	for i in n:
		var y := g.sample(g.top[Ground.UPPER], line[i])
		on.append(int(g.sample(_land.into, line[i]) < 0.5 and y > 0.12 and g.sample(g.open, line[i]) > 0.08))
		tops.append(y)
	var first := maxi(0, Array(on).find(0)) if l.ring else 0
	var i := 0
	while i < n:
		if on[(first + i) % n] == 0:
			i += 1
			continue
		var run := PackedVector2Array()
		var high := PackedFloat32Array()
		while i < n and on[(first + i) % n] == 1:
			run.append(line[(first + i) % n])
			high.append(tops[(first + i) % n])
			i += 1
		if run.size() > 3:
			_modules(run, high)


func _thin(line: PackedVector2Array, from: int, to: int, keep: Array[int], slack: float) -> void:
	var worst := 0.0
	var at := -1
	for i in range(from + 1, to):
		var d := line[i].distance_to(Geometry2D.get_closest_point_to_segment(line[i], line[from], line[to]))
		if d > worst:
			worst = d
			at = i
	if worst > slack:
		_thin(line, from, at, keep, slack)
		keep.append(at)
		_thin(line, at, to, keep, slack)


## Straight runs of wall or ledge between bends, a post or a boulder at each bend.
func _modules(run: PackedVector2Array, high: PackedFloat32Array) -> void:
	var g := _land.ground
	var made := _in("masonry", run[run.size() / 2])
	var keep: Array[int] = [0]
	_thin(run, 0, run.size() - 1, keep, 0.32)
	keep.append(run.size() - 1)
	var turn := _rng.randi() % 40
	var last_post := Vector2(-99, -99)
	for k in keep.size() - 1:
		var a := run[keep[k]]
		var b := run[keep[k + 1]]
		var ya := high[keep[k]]
		var yb := high[keep[k + 1]]
		var t := (b - a).normalized()
		var out := Vector2(t.y, -t.x)
		var f := g.field[Ground.UPPER]
		if g.sample(f, (a + b) / 2.0 + out * 0.5) > g.sample(f, (a + b) / 2.0 - out * 0.5):
			out = -out
		var l := a.distance_to(b)
		var many := maxi(1, roundi(l / MODULE)) if l >= 2.2 else maxi(1, roundi(l / (1.0 if made else 1.5)))
		var step := l / many
		for i in many:
			var s := (i + 0.5) * step
			var c := a + t * s + out * (0.08 if made else 0.2)
			if not made and lerpf(ya, yb, s / l) < 0.8: # too low for a ledge
				for j in 2:
					var lie := _spin(_rng.randf_range(0.45, 0.8), 0.1)
					_try(["boulder_a", "boulder_c", "slab_a", "slab_b"][_rng.randi() % 4], a + t * (s + (j - 0.5) * step * 0.5) + out * 0.35, -0.06, lie, 0.04)
				continue
			var slope := (yb - ya) / l * t.dot(Vector2(out.y, -out.x))
			var piece := ""
			var wide := step / MODULE
			if l < 2.2:
				piece = "twall_short" if made else "ledge_short"
				wide = step / (1.0 if made else 1.5)
			else:
				piece = (MASONRY if made else LEDGES)[turn % (MASONRY if made else LEDGES).size()]
				turn += 1
			var at := Transform3D(basis_of(out, slope, wide), Vector3(c.x, lerpf(ya, yb, s / l), c.y))
			for back in 7:
				if not _over(piece, at):
					break
				at.origin -= Vector3(out.x, 0, out.y) * 0.12
			put(piece, at)
		for e in 2:
			var p := (a if e == 0 else b) + out * 0.04
			if p.distance_to(last_post) < 1.3 or (e == 1 and k < keep.size() - 2):
				continue
			last_post = p
			var y := ya if e == 0 else yb
			if made:
				var at := Transform3D(Basis().scaled(Vector3.ONE * (0.78 if y < 0.6 else 1.0)), Vector3(p.x - out.x * 0.12, y, p.y - out.y * 0.12))
				put("tpost", at)
				if y > 1.2 and turn % 2 == 0:
					fire(at.origin + Vector3(0, 0.5, 0), 0.75)
			else:
				var b2 := Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3(0.62, minf(1.0, 0.32 + y * 0.48) * _rng.randf_range(0.9, 1.1), 0.62))
				put(["knuckle_a", "knuckle_b"][_rng.randi() % 2], Transform3D(b2, Vector3(p.x + out.x * 0.05, 0.0, p.y + out.y * 0.05)))


func fire(at: Vector3, size := 1.0) -> void:
	put("brazier", Transform3D(Basis.from_scale(Vector3.ONE * size), at))
	fires.append(at + Vector3(0, 0.95 * size, 0))


func _brink(l: Dictionary) -> void:
	var g := _land.ground
	var line: PackedVector2Array = l.line
	var gone := 0.0
	var next := 0.0
	for i in line.size() - 1:
		gone += line[i].distance_to(line[i + 1])
		if gone < next or not Rect2(-14, -14, g.size.x + 28, g.size.y + 28).has_point(line[i]):
			continue
		var p := line[i]
		var e := 0.8
		var way := Vector2(g.sample(g.rim, p + Vector2(e, 0)) - g.sample(g.rim, p - Vector2(e, 0)), g.sample(g.rim, p + Vector2(0, e)) - g.sample(g.rim, p - Vector2(0, e)))
		if way.length() < 0.01:
			continue
		var out := -way.normalized()
		put("chasm_" + "abc"[_rng.randi() % 3], Transform3D(basis_of(out.rotated(_rng.randf_range(-0.12, 0.12))), Vector3(p.x - out.x * 0.15, 0.02, p.y - out.y * 0.15)))
		var lip := Transform3D(basis_of(out.rotated(_rng.randf_range(-0.08, 0.08))), Vector3(p.x + out.x * 0.15, 0.03, p.y + out.y * 0.15))
		for back in 4:
			if not _over("ledge_a", lip):
				put(LEDGES[_rng.randi() % LEDGES.size()], lip)
				break
			lip.origin += Vector3(out.x, 0, out.y) * 0.1
		var shelf := _land._broad.get_noise_2d(p.x * 2.2, p.y + 77.0) # broken steps on the way down
		if shelf > -0.12:
			put("cliff_tall_b", Transform3D(basis_of(out.rotated(_rng.randf_range(-0.25, 0.25))), Vector3(p.x + out.x * 2.6, -10.6 + shelf * 4.0, p.y + out.y * 2.6)))
		if shelf > 0.08:
			put("cliff_e", Transform3D(basis_of(out.rotated(_rng.randf_range(-0.3, 0.3))).scaled(Vector3(1.2, 1.2, 1.2)), Vector3(p.x + out.x * 4.6, -9.6, p.y + out.y * 4.6)))
		next = gone + 2.9


# --- cliffs ---

func cliffs() -> void:
	for t in 3:
		for l: Dictionary in _land.lines[t]:
			var line: PackedVector2Array = l.line
			var next := 0.0
			var gone := 0.0
			for i in range(1, line.size()):
				gone += line[i - 1].distance_to(line[i])
				if gone >= next:
					next = gone + _cliff(line[i], t)


func _cliff(p: Vector2, tier: int) -> float:
	var g := _land.ground
	if not Rect2(-13, -13, g.size.x + 26, g.size.y + 26).has_point(p):
		return 1.0
	var e := 1.0
	var way := Vector2(g.sample(_land.into, p + Vector2(e, 0)) - g.sample(_land.into, p - Vector2(e, 0)), g.sample(_land.into, p + Vector2(0, e)) - g.sample(_land.into, p - Vector2(0, e)))
	if way.length() < 0.01:
		return 1.0
	var out := -way.normalized()
	if g.sample(g.rim, p + out * 0.8) < 0.3:
		return 1.0
	var foot := g.sample(_land.heap, p + out * 1.1) if tier > 0 else Ground.HIGH * smoothstep(-0.8, 0.8, g.sample(g.field[Ground.UPPER], p + out * 0.6))
	if tier > 0:
		foot -= 0.25
	var rise := maxf(g.sample(_land.heap, p - out * 1.7), g.sample(_land.heap, p - out * 1.0)) - foot - 0.04
	if rise > 1.6: # where the land drops beside it, its cut end would show
		var side := Vector2(out.y, -out.x)
		var drop := [0, 0]
		for k in 2:
			drop[k] = int(g.sample(_land.heap, p + side * (k * 2 - 1) * 1.8 - out * 1.3) < foot + rise - 1.1)
		p += side * 0.8 * (drop[0] - drop[1])
		if drop[0] + drop[1] == 2:
			rise *= 0.8
	if rise < 1.0: # only stones fit here
		if tier == 0 and rise > 0.25:
			var b := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.6, 1.0)), Vector3(p.x, foot, p.y))
			if room("boulder_c", b) > 0.05:
				put(["boulder_a", "boulder_c", "slab_a", "slab_b"][_rng.randi() % 4], b)
		return 1.3
	var fit: Array = CLIFFS.filter(func(q: Array) -> bool: return absf(log(rise / q[1])) < 0.24)
	var kind: Array = fit[_rng.randi() % fit.size()] if not fit.is_empty() else (CLIFFS[0] if rise < 2.5 else CLIFFS[6])
	var tall: float = rise / kind[1]
	var wide := clampf(tall, 0.62, 1.12) * _rng.randf_range(0.94, 1.08)
	var turn := basis_of(out.rotated(_rng.randf_range(-0.14, 0.14)))
	for step in 9:
		var at := Transform3D(turn * Basis.from_scale(Vector3(wide, tall, wide)), Vector3(p.x, foot, p.y) - Vector3(out.x, 0, out.y) * (0.16 * step - 0.55))
		if tier > 0 or room(kind[0], at) > 0.05:
			put(kind[0], at)
			return kind[2] * wide * 0.76
		if step == 5:
			wide *= 0.75
	return 0.8


# --- what lies about ---

func _free(p: Vector2, r := 0) -> bool:
	for v in range(-r, r + 1):
		for u in range(-r, r + 1):
			if _taken.has(Vector2i(floori(p.x) + u, floori(p.y) + v)):
				return false
	return true


func _spin(s: float, lean := 0.0) -> Basis:
	return Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * s) * Basis(Vector3.RIGHT, _rng.randfn(0.0, lean))


func strew() -> void:
	var g := _land.ground
	for y in range(-12, g.size.y + 12):
		for x in range(-12, g.size.x + 12):
			var p := Vector2(x + _rng.randf(), y + _rng.randf())
			var c := g.cell(floori(p.x), floori(p.y))
			if not _free(p) or _in("free", p):
				continue
			if c != 0:
				_on_foot(p, c)
				continue
			if g.sample(g.rim, p) < 0.8:
				continue
			var d := g.sample(_land.into, p)
			var top := g.sample(_land.heap, p)
			var space := g.sample(_land.cap, p) - top
			var lush := g._noise.get_noise_2d(p.x * 0.9 + 70.0, p.y * 0.9)
			var stony := g._noise.get_noise_2d(p.x * 0.8 + 300.0, p.y * 0.8)
			var roll := _rng.randf()
			var steep := absf(g.sample(_land.heap, p + Vector2(0.8, 0)) - top) + absf(g.sample(_land.heap, p + Vector2(0, 0.8)) - top)
			if d < 0.35: # the foot of a cliff
				if roll < 0.34:
					var s := _rng.randf_range(0.28, 0.75)
					_try(["boulder_a", "boulder_b", "boulder_c", "boulder_d", "slab_a", "slab_b"][_rng.randi() % 6], p, top - 0.04, _spin(s, 0.15), 0.05)
				elif roll < 0.5 and lush > -0.1:
					_growth(p, top, true)
				continue
			if steep > 1.0:
				continue
			if d > 2.6 and space > 6.0 and roll < 0.011:
				_try(["hoodoo_a", "hoodoo_b", "hoodoo_c"][_rng.randi() % 3], p, top - 0.1, _spin(_rng.randf_range(0.7, 1.15)), 0.1, 1)
			elif d > 7.0 and space > 7.0 and roll < 0.0145:
				_try(["butte_a", "butte_b"][_rng.randi() % 2], p, top - 0.2, _spin(_rng.randf_range(0.7, 1.1)), 0.1, 3)
			elif stony > 0.12 and roll < 0.20:
				var s := _rng.randf_range(0.4, 1.5) if _rng.randf() < 0.35 else _rng.randf_range(0.25, 0.6)
				_try(["boulder_a", "boulder_b", "boulder_c", "boulder_d", "slab_a", "slab_b"][_rng.randi() % 6], p, top - 0.05, _spin(minf(s, space * 0.6), 0.1), 0.05)
			elif lush > 0.10 and roll < 0.30:
				for k in 1 + _rng.randi() % 3:
					_growth(p + Vector2(_rng.randf_range(-0.6, 0.6), _rng.randf_range(-0.6, 0.6)), top, space > 2.5)


func _try(piece: String, p: Vector2, y: float, b: Basis, need: float, take := 0) -> void:
	var at := Transform3D(b, Vector3(p.x, y, p.y))
	if room(piece, at) > need and (take == 0 or _free(p, take)):
		put(piece, at)
		if take > 0:
			for v in range(-take, take + 1):
				for u in range(-take, take + 1):
					_taken[Vector2i(floori(p.x) + u, floori(p.y) + v)] = true


func _growth(p: Vector2, y: float, tall: bool) -> void:
	y = _land.top_at(p)
	var roll := _rng.randf()
	if tall and roll < 0.10:
		_try("cactus", p, y, _spin(_rng.randf_range(0.55, 1.05), 0.04), 0.1)
	elif tall and roll < 0.24:
		_try("thorn", p, y, _spin(_rng.randf_range(0.7, 1.2)), 0.12)
	elif roll < 0.36:
		_try("agave", p, y, _spin(_rng.randf_range(0.6, 1.0)), 0.02)
	elif roll < 0.48:
		_try("barrel", p, y, _spin(_rng.randf_range(0.6, 1.1)), 0.02)
	elif roll < 0.80:
		_try(["shrub_a", "shrub_b"][_rng.randi() % 2], p, y, _spin(_rng.randf_range(0.6, 1.15)), 0.12)
	else:
		_try("grass", p, y, _spin(_rng.randf_range(0.7, 1.2)), -1.0)


## On ground one walks on: marks, and growth no higher than an ankle, in clusters at its margins.
func _on_foot(p: Vector2, c: int) -> void:
	var g := _land.ground
	if c == 3:
		return
	var near := 9
	for v in range(-2, 3):
		for u in range(-2, 3):
			if g.cell(floori(p.x) + u, floori(p.y) + v) == 0:
				near = mini(near, maxi(absi(u), absi(v)))
	var roll := _rng.randf()
	var lush := g._noise.get_noise_2d(p.x * 1.1 + 70.0, p.y * 1.1) + (0.22 if near < 3 else 0.0)
	var turn := _rng.randf() * TAU
	if lush > 0.30 and roll < 0.40 and not _in("bare", p):
		for k in 1 + _rng.randi() % 3:
			var q := p + Vector2(_rng.randf_range(-0.6, 0.6), _rng.randf_range(-0.6, 0.6))
			if g.cell(floori(q.x), floori(q.y)) == c:
				put(["grass", "grass", "shrub_b"][_rng.randi() % 3], Transform3D(_spin(_rng.randf_range(0.4, 0.62)), Vector3(q.x, g.height_at(q), q.y)))
	elif near == 1:
		if roll < 0.75:
			decal(12, p, Vector2.ONE * _rng.randf_range(0.5, 1.1), turn, 0.9)
	elif roll < 0.012:
		decal([0, 1, 15][_rng.randi() % 3], p, Vector2.ONE * _rng.randf_range(0.9, 2.0), turn, 0.45)
	elif roll < 0.026:
		decal(12, p, Vector2.ONE * _rng.randf_range(0.5, 1.1), turn, 0.7)
	elif roll < 0.05:
		decal(10 + _rng.randi() % 2, p, Vector2.ONE * _rng.randf_range(1.5, 3.0), turn, 0.4)


# --- what is listed ---

func listed(all: Array) -> void:
	for q: Dictionary in all:
		var piece: String = q.piece.get_file()
		var p := Vector2(q.at[0], q.at[1])
		var y: float = q.at[2] if q.at.size() > 2 else _land.top_at(p)
		y += q.get("up", 0.0)
		var tip: Array = q.get("tip", [0, 0])
		var b := Basis.from_euler(Vector3(deg_to_rad(tip[0]), deg_to_rad(q.get("turn", 0.0)), deg_to_rad(tip[1])))
		var s: Variant = q.get("size", 1.0)
		var at := Transform3D(b.scaled_local(Vector3(s[0], s[1], s[2]) if s is Array else Vector3.ONE * float(s)), Vector3(p.x, y, p.y))
		if piece == "fire":
			fire(at.origin, q.get("size", 1.0))
			continue
		put(piece, at)
		if y > -1.0:
			for v in shape(piece):
				var w := at * (v * 0.8)
				_taken[Vector2i(floori(w.x), floori(w.z))] = true


## `kind`, on tools/hd_map/decals.py's sheet: 0 1 15 cracks, 2 3 stains, 5 scorch, 8 sign, 10 11 dust, 12 rubble, 14 shade
func decal(kind: int, p: Vector2, size: Vector2, turn: float, strength := 1.0) -> void:
	decals_.append([kind, p, size, turn, strength])


## By region, as what lies on the ground would else be drawn for the whole map at once.
func decal_nodes(mat: Material) -> Array[MultiMeshInstance3D]:
	var g := _land.ground
	var by := {}
	for d: Array in decals_:
		var key := Vector2i((d[1] / REGION).floor())
		if not by.has(key):
			by[key] = []
		by[key].append(d)
	var out: Array[MultiMeshInstance3D] = []
	for key: Vector2i in by:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		var q := PlaneMesh.new()
		q.size = Vector2(2, 2)
		mm.mesh = q
		mm.instance_count = by[key].size()
		var i := 0
		for d: Array in by[key]:
			var p: Vector2 = d[1]
			var e := 0.5
			var n := Vector3(g.height_at(p - Vector2(e, 0)) - g.height_at(p + Vector2(e, 0)), 2.0 * e, g.height_at(p - Vector2(0, e)) - g.height_at(p + Vector2(0, e))).normalized()
			if n.y < 0.75:
				n = Vector3.UP
			var lie := Basis(Quaternion(Vector3.UP, n)) * Basis(Vector3.UP, d[3])
			mm.set_instance_transform(i, Transform3D(lie.scaled_local(Vector3(d[2].x, 1, d[2].y)), Vector3(p.x, _land.top_at(p) + 0.012 + 0.0004 * (i % 40), p.y)))
			mm.set_instance_custom_data(i, Color(d[0], d[4], 0, 0))
			i += 1
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		out.append(m)
	return out
