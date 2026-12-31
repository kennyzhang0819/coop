extends RefCounted
## The first floor of the sim: what there is, where it is and who sees it. Each floor above extends the one below:
## state, move, combat, casts, economy, powers, world.

const Defs := preload("res://sim/defs.gd")
const Unit := preload("res://sim/unit.gd")
const TICK := Defs.TICK
const DT := Defs.DT
const BUCKET := 4

const VOID := 0
const LOW := 1
const HIGH := 2
const RAMP := 3
const RAIL := 4 # low ground nobody builds on

var tick := 0
var rng := RandomNumberGenerator.new()
var size := Vector2i.ZERO
var map := {}
var land := PackedByteArray()
var blocked := PackedByteArray() # 0 free, 1 rock, 2 building
var astar := AStarGrid2D.new()
var units: Array[Unit] = []
var by_id := {}
var next_id := 1
var players: Array = []
var events: Array = [] # of this tick and of the commands before it, for the view
var _told := 0 # how many of them were there when the last tick ended
var zones: Array = []
var shots: Array = []
var difficulty := "normal"
var mutator := "none"
var diff: Dictionary
var state := "playing" # won, lost
var mission: RefCounted

var _bw := 0
var _bh := 0
var _buckets := [[], []] # per team
var sight := Image.new() # what our team sees now
var explored := Image.new()
var sees := PackedByteArray()
var knows := PackedByteArray()
var _discs := {}
var moss: Array = [] # [pos, radius] of the ground beasts like
var fields: Array = [] # [pos, radius, owner]
var moss_map := PackedByteArray()
var moss_changed := 0


func load_map(m: Dictionary) -> void:
	map = m
	size = Vector2i(int(m.size[0]), int(m.size[1]))
	land.resize(size.x * size.y)
	blocked.resize(size.x * size.y)
	moss_map.resize(size.x * size.y)
	astar.region = Rect2i(Vector2i.ZERO, size)
	astar.cell_size = Vector2.ONE
	astar.offset = Vector2(0.5, 0.5)
	astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.update()
	for y in size.y:
		var row: String = m.rows[y]
		for x in size.x:
			var c := row.unicode_at(x) - 48
			land[x + y * size.x] = c
			if c == VOID:
				blocked[x + y * size.x] = 1
				astar.set_point_solid(Vector2i(x, y), true)
	_bw = size.x / BUCKET + 1
	_bh = size.y / BUCKET + 1
	for t in 2:
		_buckets[t].resize(_bw * _bh)
		for i in _bw * _bh:
			_buckets[t][i] = []
	sight = Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	explored = Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	sees.resize(size.x * size.y)
	knows.resize(size.x * size.y)


func emit(what: String, at: Vector2, more := {}) -> void:
	more["e"] = what
	more["pos"] = at
	events.append(more)


# --- cells ---

func inside_map(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < size.x and c.y < size.y


func free_at(p: Vector2) -> bool:
	var x := int(p.x)
	var y := int(p.y)
	return p.x >= 0.0 and p.y >= 0.0 and x < size.x and y < size.y and blocked[x + y * size.x] == 0


func land_at(p: Vector2) -> int:
	var c := Vector2i(p.floor())
	return land[c.x + c.y * size.x] if inside_map(c) else VOID


func seen_at(p: Vector2) -> bool:
	var c := Vector2i(p.floor())
	return inside_map(c) and sees[c.x + c.y * size.x] > 0


func known_at(p: Vector2) -> bool:
	var c := Vector2i(p.floor())
	return inside_map(c) and knows[c.x + c.y * size.x] > 0


func on_moss(p: Vector2) -> bool:
	var c := Vector2i(p.floor())
	return inside_map(c) and moss_map[c.x + c.y * size.x] > 0


func in_field(p: Vector2) -> bool:
	for f: Array in fields:
		if p.distance_squared_to(f[0]) <= f[1] * f[1]:
			return true
	return false


func near_free(p: Vector2, reach := 12) -> Vector2:
	p = p.clamp(Vector2(0.5, 0.5), Vector2(size) - Vector2(0.5, 0.5))
	if free_at(p):
		return p
	var c := Vector2i(p.floor())
	var best := Vector2.INF
	var d2 := INF
	for ring in range(1, reach):
		for y in range(-ring, ring + 1):
			for x in range(-ring, ring + 1):
				if maxi(absi(x), absi(y)) != ring:
					continue
				var q := Vector2(c.x + x + 0.5, c.y + y + 0.5)
				if free_at(q) and q.distance_squared_to(p) < d2:
					d2 = q.distance_squared_to(p)
					best = q
		if best != Vector2.INF:
			return best
	return p


## The cells a building covers.
func plot(kind: String, center: Vector2) -> Rect2i:
	var d: Dictionary = Defs.UNITS[kind]
	var w := int(d.b)
	var h := int(d.get("bh", d.b))
	return Rect2i(roundi(center.x - w / 2.0), roundi(center.y - h / 2.0), w, h)


func block(rect: Rect2i, on: bool) -> void:
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			if inside_map(Vector2i(x, y)) and land[x + y * size.x] != VOID:
				blocked[x + y * size.x] = 2 if on else 0
				astar.set_point_solid(Vector2i(x, y), on)


# --- bodies ---

func spawn(kind: String, owner: int, at: Vector2) -> Unit:
	var u := Unit.new()
	u.id = next_id
	next_id += 1
	u.owner = owner
	u.team = players[owner].team if owner < players.size() else 2 # 2: neutral, nobody's foe
	u.pos = at
	u.was = at
	u.home = at
	u.born = tick
	u.face = 0.0 if u.team == 0 else PI
	_wear(u, kind)
	u.seen = not u.cloaked
	u.hp_max = max_hp(u)
	if u.team == 1 and not u.d.has("resource"):
		u.hp_max *= diff.get("hp", 1.0)
	u.hp = u.hp_max
	u.shield_max = float(u.d.shield)
	u.shield = u.shield_max
	if u.d.has("energy"):
		u.energy = u.d.energy[0] * (2.0 if owner < 2 and players[owner].commander == "gardener" and not u.structure else 1.0)
		u.energy_max = u.d.energy[1]
	elif u.d.get("hall", false):
		u.energy = 50.0
		u.energy_max = 200.0
	u.amount = int(u.d.get("amount", 0))
	units.append(u)
	by_id[u.id] = u
	if u.structure:
		block(plot(kind, at), true)
		_renew_grounds()
	_put(u)
	return u


func _wear(u: Unit, kind: String) -> void:
	u.kind = kind
	u.d = Defs.UNITS[kind]
	u.air = u.d.air
	u.structure = u.d.has("structure")
	u.r = u.d.r
	u.cds.resize(maxi(u.cds.size(), u.d.w.size()))
	u.cloaked = u.d.get("cloaked", false)


func max_hp(u: Unit) -> float:
	var hp: float = u.d.hp
	if u.owner < players.size():
		var p: RefCounted = players[u.owner]
		if u.kind == "archer" and p.up("long_coats"):
			hp += 10
		elif u.kind == "puffer" and p.up("puffer_roll"):
			hp += 5
	return hp


func unit(id: int) -> Unit:
	return by_id.get(id)


func _bucket(p: Vector2) -> int:
	return clampi(int(p.x) / BUCKET, 0, _bw - 1) + clampi(int(p.y) / BUCKET, 0, _bh - 1) * _bw


func _put(u: Unit) -> void:
	if not u.d.has("resource") and u.inside == 0 and u.team < 2:
		_buckets[u.team][_bucket(u.pos)].append(u)


func _fill_buckets() -> void:
	for t in 2:
		for b: Array in _buckets[t]:
			b.clear()
	for u in units:
		if u.inside == 0 and u.team < 2 and not u.d.has("resource") and u.hidden <= 0.0:
			_buckets[u.team][clampi(int(u.pos.x) / BUCKET, 0, _bw - 1) + clampi(int(u.pos.y) / BUCKET, 0, _bh - 1) * _bw].append(u)


## Everybody of a team whose edge is within `reach` of a point.
func near(p: Vector2, reach: float, team: int) -> Array[Unit]:
	var out: Array[Unit] = []
	var far := reach + 2.5
	var x0 := clampi(int(p.x - far) / BUCKET, 0, _bw - 1)
	var x1 := clampi(int(p.x + far) / BUCKET, 0, _bw - 1)
	var y1 := clampi(int(p.y + far) / BUCKET, 0, _bh - 1)
	var all: Array = _buckets[team]
	for y in range(clampi(int(p.y - far) / BUCKET, 0, _bh - 1), y1 + 1):
		for x in range(x0, x1 + 1):
			for u: Unit in all[x + y * _bw]:
				var q := reach + u.r
				if u.hp > 0.0 and u.pos.distance_squared_to(p) <= q * q:
					out.append(u)
	return out


func gap(a: Unit, b: Unit) -> float:
	if b.structure and not b.d.has("resource"):
		# to the edge of its square, not of a circle
		var h := b.r
		return Vector2(maxf(absf(a.pos.x - b.pos.x) - h, 0.0), maxf(absf(a.pos.y - b.pos.y) - h, 0.0)).length() - a.r
	return a.pos.distance_to(b.pos) - a.r - b.r


# --- sight ---

func _disc(radius: float) -> Array:
	var n := ceili(radius)
	if not _discs.has(radius):
		var side := n * 2 + 1
		var full := Image.create_empty(side, side, false, Image.FORMAT_L8)
		full.fill(Color.WHITE)
		var mask := Image.create_empty(side, side, false, Image.FORMAT_RGBA8)
		for y in side:
			for x in side:
				if Vector2(x - n, y - n).length() <= radius:
					mask.set_pixel(x, y, Color.WHITE)
		_discs[radius] = [full, mask, side, n]
	return _discs[radius]


func _look() -> void:
	sight.fill(Color.BLACK)
	for u in units:
		if u.team == 0 and u.inside == 0 and not u.d.has("resource"):
			_see(u.pos, float(u.d.sight) if u.built >= 1.0 else 5.0)
	for z: Dictionary in zones:
		if z.team == 0 and z.has("sight"):
			_see(z.pos, z.sight)
	for u in units: # who fires on us shows himself for a moment
		if u.team == 1 and tick - u.fire_tick < 10 and u.tgt != 0:
			_see(u.pos, 1.5)
	sees = sight.get_data()
	knows = explored.get_data()


func _see(p: Vector2, radius: float) -> void:
	var disc := _disc(radius)
	var at := Vector2i(p.floor()) - Vector2i.ONE * int(disc[3])
	var src := Rect2i(0, 0, disc[2], disc[2])
	sight.blit_rect_mask(disc[0], disc[1], src, at)
	explored.blit_rect_mask(disc[0], disc[1], src, at)


## Who hides, and whether the other side has an eye on him.
func _detect() -> void:
	for u in units:
		if not u.cloaked or u.inside != 0:
			u.seen = true
			continue
		u.seen = u.buff("shown") or u.hp < 0.0
		if u.seen:
			continue
		for o in near(u.pos, 14.0, 1 - u.team):
			var reach: float = o.d.get("detector", 0.0)
			if reach > 0.0 and o.built >= 1.0 and not o.stunned and o.powered and not o.mirage and o.pos.distance_to(u.pos) <= reach + u.r:
				u.seen = true
				break
		if not u.seen:
			for z: Dictionary in zones:
				if z.has("detects") and z.team != u.team and z.pos.distance_to(u.pos) <= z.r:
					u.seen = true
					break


func can_see(team: int, t: Unit) -> bool:
	if t.team == team:
		return true
	return (t.seen or not t.cloaked) and (team == 1 or seen_at(t.pos) or (t.structure and _edge_seen(t)))


func _edge_seen(t: Unit) -> bool:
	for o: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
		if seen_at(t.pos + o * t.r):
			return true
	return false


# --- the ground beasts and plants need ---

func _renew_grounds() -> void:
	moss_changed = tick


func _grounds() -> void:
	fields.clear()
	moss.clear()
	for u in units:
		if u.built < 1.0:
			continue
		if u.d.has("power") and not u.mirage:
			fields.append([u.pos, float(u.d.power), u.owner])
		if u.d.has("creepr"):
			moss.append([u.pos, minf(u.d.creepr, u.r + 1.0 + (tick - u.born) * DT * 0.35)])
	for z: Dictionary in zones:
		if z.k == "moss":
			moss.append([z.pos, z.r])
	moss_map.fill(0)
	for m: Array in moss:
		var p: Vector2 = m[0]
		var r: float = m[1]
		for y in range(maxi(0, int(p.y - r)), mini(size.y, int(p.y + r) + 1)):
			var half := sqrt(maxf(0.0, r * r - (y + 0.5 - p.y) * (y + 0.5 - p.y)))
			for x in range(maxi(0, int(p.x - half)), mini(size.x, int(p.x + half) + 1)):
				if land[x + y * size.x] != VOID:
					moss_map[x + y * size.x] = 1
