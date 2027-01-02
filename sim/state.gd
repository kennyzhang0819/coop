extends RefCounted
## The first floor of the sim: what there is, where it is and who sees it. Each floor above extends the one below:
## state, move, combat, casts, economy, powers, world.

const Defs := preload("res://sim/defs.gd")
const Unit := preload("res://sim/unit.gd")
const TICK := Defs.TICK
const DT := Defs.DT
const BUCKET := 4

const COARSE := 8
const CLASS := 40.0 # further than anybody looks, so that whoever is of a better class of targets comes first
const ALERT := 12.0 # COARSE * 2 less what two walk in 12 ticks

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
var blocked := PackedByteArray() # 0 free, 1 rock, 2 building, 3 a barrier: a piece of wall or a gate the enemy may break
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
var cap := 0 # what an army may count
var waves := 1.0 # how much more the Blight sends than the difficulty says: a switch, 1 as long as the owner has not chosen
var state := "playing" # won, lost
var mission: RefCounted

var _bw := 0
var _bh := 0
var _cells := 0 # buckets of one team
var _doers: Array[Unit] = [] # units without the resources, in the same order
var _nodes: Array[Unit] = [] # the resources, and what is neutral
var _houses: Array[Unit] = [] # the buildings
var _who: Array[Unit] = [] # per slot
var _free: Array[int] = []
var _head := PackedInt32Array() # per bucket, first ours and then theirs: the first slot in it
var _gone: Array[int] = [] # slots free from the next tick on
var _next := PackedInt32Array() # per slot: the next one in its bucket
var _px := PackedVector2Array()
var _rad := PackedFloat32Array()
var _mask := PackedByteArray() # as a target of the other side: 1 ground, 2 air, 4 a building, 0 none now
var _layer := PackedByteArray() # who pushes whom: 0 nobody, 1 ground, 2 air, 3 a building, 4 a hero (move.gd, _stride)
var _pen := PackedFloat32Array()
var _hurts := PackedByteArray() # whom it is a danger to: 1 ground, 2 air, 4 a building
var _heft := PackedFloat32Array()
var _go := PackedVector2Array() # how it moves
var _push := PackedVector2Array()
var _bump := PackedInt32Array() # tick a body was last in its way
var _halt := PackedInt32Array() # tick a standing one was
var _foe := PackedInt32Array() # tick a foe was last in its way
var _held := PackedInt32Array() # tick a friend was who does not give way
var _round := PackedVector2Array() # and the way round it
var _want := PackedVector2Array() # where it would go if nobody were in its way
var _meet := PackedInt32Array() # tick somebody last came towards it
var _hand := PackedFloat32Array() # 1 or -1: on which hand it has it
var _off := PackedVector2Array() # and straight away from it
var _bars: Array[Unit] = [] # the barriers that stand
var _champions: Array[Unit] = []
var _land := PackedInt32Array() # while there are barriers: which part of the land it stands in, -1 if nobody knows
var _far := PackedByteArray() # whether it still has some way to go
var _wait := PackedInt32Array() # tick it last had to wait for somebody who moves
var _lean := PackedVector2Array() # and what that takes from its way
var _alert := [PackedByteArray(), PackedByteArray()] # per team and coarse cell: whether a foe is within ALERT
var _aw := 0
var _ah := 0
var walls := 0 # counts changes of what is blocked
var sight := Image.new() # what our team sees now
var _fresh := Image.new() # what it will see next
var _stamp_low := PackedInt32Array() # as _stamp, of who stands below high ground
var _high_sum := PackedInt32Array() # how many cells above and left of one are high ground
var _high_run := PackedInt32Array() # how many more cells of its kind, high or not, follow one in its row
var _below := {} # cell and radius -> what one sees from there
var _window := 1
var _stamp := PackedInt32Array()
var explored := Image.new()
var sees := PackedByteArray()
var knows := PackedByteArray()
var _discs := {}
var fort: RefCounted = null # walls and gates, where there are some: sim/fort.gd
var fields: Array = [] # [pos, radius, owner]
var fields_changed := 0


func load_map(m: Dictionary) -> void:
	map = m
	size = Vector2i(int(m.size[0]), int(m.size[1]))
	land.resize(size.x * size.y)
	blocked.resize(size.x * size.y)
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
	_survey()
	_bw = size.x / BUCKET + 1
	_bh = size.y / BUCKET + 1
	_cells = _bw * _bh
	_head.resize(_cells * 2)
	_head.fill(-1)
	_aw = size.x / COARSE + 1
	_ah = size.y / COARSE + 1
	_stamp.resize(size.x * size.y)
	_stamp_low.resize(size.x * size.y)
	_fresh = Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	_heights()
	sight = Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	explored = Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	sees.resize(size.x * size.y)
	knows.resize(size.x * size.y)


## Where the high ground is, for what is seen from below it.
func _heights() -> void:
	var w := size.x + 1
	_below.clear()
	_high_sum.resize(w * (size.y + 1))
	_high_run.resize(size.x * size.y)
	for y in size.y:
		for x in range(size.x - 1, -1, -1):
			var i := x + y * size.x
			_high_run[i] = _high_run[i + 1] + 1 if x < size.x - 1 and (land[i] == HIGH) == (land[i + 1] == HIGH) else 1
		for x in size.x:
			_high_sum[x + 1 + (y + 1) * w] = _high_sum[x + (y + 1) * w] + _high_sum[x + 1 + y * w] - _high_sum[x + y * w] + (1 if land[x + y * size.x] == HIGH else 0)


## What one on low ground sees of a round spot, without the high ground in it; empty if there is none.
func _from_below(c: Vector2i, radius: float) -> Array[Rect2i]:
	var key := (c.x + c.y * size.x) * 64 + int(radius)
	if _below.has(key):
		return _below[key]
	var out: Array[Rect2i] = []
	var n := int(radius)
	var x0 := maxi(c.x - n, 0)
	var x1 := mini(c.x + n + 1, size.x)
	var y0 := maxi(c.y - n, 0)
	var y1 := mini(c.y + n + 1, size.y)
	var w := size.x + 1
	if _high_sum[x1 + y1 * w] - _high_sum[x0 + y1 * w] - _high_sum[x1 + y0 * w] + _high_sum[x0 + y0 * w] > 0:
		for y in range(y0, y1):
			var half := int(sqrt(radius * radius - (y - c.y) * (y - c.y)))
			var x := maxi(c.x - half, 0)
			var end := mini(c.x + half + 1, size.x)
			while x < end:
				var i := x + y * size.x
				var run := mini(_high_run[i], end - x)
				if land[i] != HIGH:
					var last := out.size() - 1
					if last >= 0 and out[last].position.x == x and out[last].size.x == run and out[last].end.y == y:
						out[last].size.y += 1
					else:
						out.append(Rect2i(x, y, run, 1))
				x += run
	_below[key] = out
	return out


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
	return p.x >= 0.0 and p.y >= 0.0 and p.x < size.x and p.y < size.y and sees[int(p.x) + int(p.y) * size.x] > 0


func known_at(p: Vector2) -> bool:
	var c := Vector2i(p.floor())
	return inside_map(c) and knows[c.x + c.y * size.x] > 0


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


func block(rect: Rect2i, on: bool, what := 2) -> void:
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			if inside_map(Vector2i(x, y)) and land[x + y * size.x] != VOID:
				blocked[x + y * size.x] = what if on else 0
				astar.set_point_solid(Vector2i(x, y), on)
	walls += 1
	_remake(rect, on)


## The cells of a gate one walks through: its plot without the posts at both ends.
func way_of(u: Unit) -> Rect2i:
	var rect := plot(u.kind, u.pos)
	return rect.grow_individual(-1, 0, -1, 0) if rect.size.x > rect.size.y else rect.grow_individual(0, -1, 0, -1)


func _survey() -> void:
	pass


func _out(p: Vector2, _c: float) -> Vector2:
	return p


func _bar(_u: Unit, _on: bool) -> void:
	pass


func _land_of(_u: Unit) -> int:
	return -1


func _way_out(u: Unit) -> Vector2:
	return u.pos


func _remake(_rect: Rect2i, _on: bool) -> void:
	pass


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
	u.aim = u.face
	u.aim_t = tick
	_wear(u, kind)
	u.seen = not u.cloaked
	u.hp_max = max_hp(u)
	if u.team == 1 and not u.d.has("resource"):
		u.hp_max *= diff.get("hp", 1.0)
	u.hp = u.hp_max
	u.shield_max = float(u.d.shield)
	u.shield = u.shield_max
	if u.d.has("energy"):
		u.energy = u.d.energy[0] * (2.0 if owner < 2 and not u.structure and players[owner].up("g_storm") else 1.0)
		u.energy_max = u.d.energy[1]
	elif u.d.get("hall", false) and not u.d.abilities.is_empty():
		u.energy = 50.0
		u.energy_max = 200.0
	units.append(u)
	by_id[u.id] = u
	if u.d.has("resource"):
		u.left = int(Defs.RULES.patch[0] if u.d.resource == "ore" else Defs.RULES.vent)
	if u.d.has("resource") or u.team > 1:
		_nodes.append(u)
	else:
		_doers.append(u)
		if u.structure:
			_houses.append(u)
	if u.structure:
		u.breach = float(u.d.get("breach", 0.0)) # before the cells know of it
		block(plot(kind, at), true, 3 if u.breach > 0.0 else 2)
		if u.breach > 0.0:
			_bar(u, true)
		if u.d.has("way"): # a gate: our side walks through, and sim/fort.gd sees to it that no enemy does
			block(way_of(u), false)
		_renew_grounds()
	elif not u.flies and free_at(at):
		u.pos = _out(at, u.keep)
		u.pos = _way_out(u)
		u.was = u.pos
		u.home = u.pos
	_put(u)
	return u


## The numbers of a kind as `owner` has it: his nodes may have changed them.
func d_of(owner: int, kind: String) -> Dictionary:
	if owner < players.size() and players[owner].kinds.has(kind):
		return players[owner].kinds[kind]
	return Defs.UNITS[kind]


func _wear(u: Unit, kind: String) -> void:
	u.kind = kind
	u.d = d_of(u.owner, kind)
	u.air = u.d.air
	u.structure = u.d.has("structure")
	u.r = u.d.r
	u.cds.resize(maxi(u.cds.size(), u.d.w.size()))
	u.cloaked = u.d.get("cloaked", false)
	_facts(u)
	u.wake = 0
	u.coast = 0
	if u.slot >= 0:
		_enlist(u)


## Copies what is asked every tick out of a unit's data. Whoever changes `u.d` calls it.
func _facts(u: Unit) -> void:
	u.wet = true
	u.armed = u.d.armed
	u.half = Vector2(u.d.b, u.d.bh) / 2.0 if u.d.has("oblong") else Vector2(u.r, u.r)
	u.flies = u.air or u.d.has("cliff")
	u.girth = 0 if u.r <= 0.5 else 1 if u.r <= 1.0 else 2
	u.keep = minf(u.r, 0.45) if u.girth == 0 else clampf(u.r * 0.85, 0.45, 0.85)
	u.stays = u.d.speed <= 0.0 or u.d.has("rooted")
	u.lively = u.d.regen > 0.0 or u.d.has("mend") or u.d.has("energy") or u.d.get("hall", false) or u.d.has("heal") or u.d.has("charge_up")
	u.odd = u.d.has("resource") or u.d.has("ghost") or u.d.has("ignored")
	u.tall = u.d.get("tall", false)
	u.ghost = u.d.has("ghost")
	u.railed = u.d.has("rail")
	u.champion = u.d.has("hero")
	u.heavy = u.d.has("rooted") or u.d.has("rail")
	u.helps = u.d.has("heal") or u.d.has("charge_up") or u.d.get("auto", {}).has("lock_on")
	u.each_tick = u.structure or u.helps
	u.picky = u.armed and (u.d.w[0].has("zone") or u.d.w[0].min > 0.0)
	u.reach.resize(u.d.w.size())
	u.w_far = 0.0
	for i in u.reach.size():
		u.reach[i] = u.d.w[i].r
		u.w_far = maxf(u.w_far, u.reach[i])
	u.w_ground = -1
	u.w_air = -1
	u.w_house = -1
	u.bomb = false
	u.keeps = false
	for i in range(u.d.w.size() - 1, -1, -1):
		var w: Dictionary = u.d.w[i]
		if "g" in w.t:
			u.w_ground = i
			if not w.has("units"):
				u.w_house = i
		if "a" in w.t:
			u.w_air = i
		u.bomb = u.bomb or w.has("suicide")
		u.keeps = u.keeps or w.has("keep")
	u.aims = (1 if u.w_ground >= 0 else 0) | (2 if u.w_air >= 0 and not u.bomb else 0) | (4 if u.w_house >= 0 else 0)
	u.hurts = u.aims if u.armed else 7
	u.varies = u.structure and (u.armed or u.d.has("bunker"))
	u.mends = u.d.has("heal")
	u.planted = u.d.has("rooted")
	u.turret = deg_to_rad(u.d.get("turret", 0.0))
	u.strafes = u.d.has("move_fire")
	u.sight = u.d.sight
	u.pen = 0.0
	if u.structure:
		u.pen = 0.0 if u.armed or u.d.has("siege") else CLASS * (2.0 if u.d.has("drill") else 3.0) # a raid goes for the drills first
	elif not (u.armed or _dangerous(u.d)):
		u.pen = CLASS * 2.0
		u.hurts = 7


## Who has no weapon but heals, casts or can take a form that has one.
func _dangerous(d: Dictionary) -> bool:
	if d.has("heal") or d.has("energy"):
		return true
	for a: String in d.abilities:
		var ab: Dictionary = Defs.ABILITIES[a]
		if (ab.has("aim") and not a in ["load", "unload"]) or (ab.has("to") and not Defs.UNITS[ab.to].w.is_empty()):
			return true
	return false


func max_hp(u: Unit) -> float:
	var hp: float = u.d.hp
	if u.owner < players.size():
		var p: RefCounted = players[u.owner]
		if u.kind == "archer" and p.up("long_coats"):
			hp += 10
		elif u.kind == "puffer" and p.up("puffer_roll"):
			hp += 5
		hp *= 1.0 + 0.1 * u.level
	return hp


func unit(id: int) -> Unit:
	return by_id.get(id)


func _bucket(p: Vector2) -> int:
	return clampi(int(p.x) / BUCKET, 0, _bw - 1) + clampi(int(p.y) / BUCKET, 0, _bh - 1) * _bw


## Gives a new unit its slot and its place in the buckets.
func _put(u: Unit) -> void:
	if u.slot >= 0 or u.d.has("resource") or u.team > 1:
		return
	if _free.is_empty():
		u.slot = _who.size()
		_who.append(u)
		var n := _who.size()
		_next.resize(n)
		_px.resize(n)
		_rad.resize(n)
		_mask.resize(n)
		_layer.resize(n)
		_pen.resize(n)
		_hurts.resize(n)
		_heft.resize(n)
		_go.resize(n)
		_push.resize(n)
		_bump.resize(n)
		_halt.resize(n)
		_round.resize(n)
		_held.resize(n)
		_meet.resize(n)
		_far.resize(n)
		_land.resize(n)
		_land[n - 1] = -2
		_hand.resize(n)
		_off.resize(n)
		_foe.resize(n)
		_wait.resize(n)
		_lean.resize(n)
		_want.resize(n)
	else:
		u.slot = _free.pop_back()
		_who[u.slot] = u
	_px[u.slot] = u.pos
	_go[u.slot] = Vector2.ZERO
	_push[u.slot] = Vector2.ZERO
	_bump[u.slot] = -99
	_halt[u.slot] = -99
	_held[u.slot] = -99
	_meet[u.slot] = -99
	_foe[u.slot] = -99
	_wait[u.slot] = -99
	_land[u.slot] = -2
	if u.champion:
		_champions.append(u)
	_enlist(u)
	if u.inside == 0:
		var c := _bucket(u.pos) + u.team * _cells
		_next[u.slot] = _head[c]
		_head[c] = u.slot
	if u.team == 0:
		_peek(u)


func _leave(u: Unit) -> void:
	var s := u.slot
	_champions.erase(u)
	_who[s] = null
	_mask[s] = 0
	_layer[s] = 0
	_go[s] = Vector2.ZERO
	_px[s] = Vector2(-999.0, -999.0)
	_gone.append(s) # still in its bucket: taken anew before the next _fill_buckets, it would point at itself


## Renews what the packed arrays say of a unit; every fourth tick for each.
func _enlist(u: Unit) -> void:
	var s := u.slot
	var m := 0
	var layer := 0
	if u.inside == 0 and u.hp > 0.0:
		if u.structure:
			layer = 3
		elif u.up <= 0.0 and not u.lifted and not u.ghost and not u.buffs.has("leap") and u.thin <= tick:
			layer = 4 if u.champion else 2 if u.air else 1
		if not u.odd and not u.tame and (u.seen or not u.cloaked) and (u.team == 0 or seen_at(u.pos) or (u.structure and _edge_seen(u))) and (u.buffs.is_empty() or not u.buffs.has("stasis") and not u.buffs.has("leap")):
			m = 3 if u.tall else (2 if u.air or u.lifted else 4 if u.structure else 1)
	if u.breach > 0.0 and not u.armed:
		m = 0 # nobody stops at a wall by himself, only whose way leads through it (move.gd, _break)
	_rad[s] = u.r
	_mask[s] = m
	_layer[s] = layer
	if not _bars.is_empty():
		_land[s] = _land_of(u)
	_pen[s] = u.pen
	_hurts[s] = u.hurts
	if u.varies or not u.buffs.is_empty():
		_judge(u)
	if u.heavy or (u.holds and not u.moving):
		_heft[s] = u.r * u.r * 50.0
	elif u.moving:
		_heft[s] = u.r * u.r
	else: # who stands in a fight yields least
		_heft[s] = u.r * u.r * (6.0 if tick - u.fire_tick < TICK * 2 else 0.7)


## Whose danger depends on what it does just now.
func _judge(u: Unit) -> void:
	var s := u.slot
	if u.structure:
		if u.armed:
			if u.built < 1.0 or u.stunned:
				_pen[s] = CLASS * 3.0
				_hurts[s] = 7
		elif not u.cargo.is_empty() and u.d.has("bunker"):
			_pen[s] = 0.0
	if not u.buffs.is_empty() and u.buffs.has("egg"):
		_pen[s] = CLASS * 2.0
		_hurts[s] = 7


## Where everybody stands as the tick begins.
func _fill_buckets() -> void:
	_free.append_array(_gone)
	_gone.clear()
	_head.fill(-1)
	var most := _cells - 1
	for u in _doers:
		var p := u.pos
		var s := u.slot
		u.was = p
		_px[s] = p
		if u.inside == 0:
			var c := int(p.x) / BUCKET + int(p.y) / BUCKET * _bw
			if c < 0 or c > most or p.x < 0.0:
				c = _bucket(p)
			c += u.team * _cells
			_next[s] = _head[c]
			_head[c] = s
	if tick % 8 == 0 or _alert[0].is_empty():
		_warn()


## Marks for each side where a foe may be near, so that nobody else has to look.
func _warn() -> void:
	var here := PackedByteArray()
	for team in 2:
		here.resize(_aw * _ah)
		here.fill(0)
		for u in _doers:
			if u.team != team:
				here[clampi(int(u.pos.x) / COARSE, 0, _aw - 1) + clampi(int(u.pos.y) / COARSE, 0, _ah - 1) * _aw] = 1
		var out := PackedByteArray()
		out.resize(_aw * _ah)
		for i in here.size():
			if here[i] == 0:
				continue
			var x := i % _aw
			for y in range(maxi(0, i / _aw - 2), mini(_ah, i / _aw + 3)):
				for q in range(maxi(0, x - 2) + y * _aw, mini(_aw, x + 3) + y * _aw):
					out[q] = 1
		_alert[team] = out


func _warned(team: int, p: Vector2) -> bool:
	return _alert[team][clampi(int(p.x) / COARSE, 0, _aw - 1) + clampi(int(p.y) / COARSE, 0, _ah - 1) * _aw] > 0


## Everybody of a team whose edge is within `reach` of a point.
func near(p: Vector2, reach: float, team: int) -> Array[Unit]:
	var out: Array[Unit] = []
	var far := reach + 2.5
	var x0 := clampi(int(p.x - far) / BUCKET, 0, _bw - 1)
	var x1 := clampi(int(p.x + far) / BUCKET, 0, _bw - 1)
	var y1 := clampi(int(p.y + far) / BUCKET, 0, _bh - 1)
	for y in range(clampi(int(p.y - far) / BUCKET, 0, _bh - 1), y1 + 1):
		for c in range(x0 + y * _bw + team * _cells, x1 + y * _bw + team * _cells + 1):
			var s := _head[c]
			while s >= 0:
				if _px[s].distance_squared_to(p) <= far * far:
					var u := _who[s]
					var q := reach + u.r
					if u.hp > 0.0 and u.pos.distance_squared_to(p) <= q * q:
						out.append(u)
				s = _next[s]
	return out


func gap(a: Unit, b: Unit) -> float:
	if b.structure and not b.d.has("resource"):
		# to the edge of its square, not of a circle
		return Vector2(maxf(absf(a.pos.x - b.pos.x) - b.half.x, 0.0), maxf(absf(a.pos.y - b.pos.y) - b.half.y, 0.0)).length() - a.r
	return a.pos.distance_to(b.pos) - a.r - b.r


# --- sight ---

## A round spot as a few rectangles laid over one another, round its middle.
func _disc(radius: float) -> Array[Rect2i]:
	if _discs.has(radius):
		return _discs[radius]
	var out: Array[Rect2i] = []
	var n := int(radius)
	var y := n
	while y >= 0:
		var x := int(sqrt(radius * radius - y * y))
		var low := y
		while low > 0 and int(sqrt(radius * radius - (low - 1) * (low - 1))) == x:
			low -= 1
		out.append(Rect2i(-x, -y, x * 2 + 1, y * 2 + 1))
		y = low - 1
	_discs[radius] = out
	return out


## Looks all round at once, as when the game begins. Otherwise a sixth of our units look each tick, see _peek.
func _look() -> void:
	_window += 1
	_fresh.fill(Color.BLACK)
	for u in _doers:
		if u.team == 0:
			_peek(u)
	_show_sight()


## What one unit sees goes into the next picture, once for all who stand in the same cell.
func _peek(u: Unit) -> void:
	u.looked = _window
	if u.inside != 0:
		return
	var c := Vector2i(u.pos.floor())
	if not inside_map(c):
		return
	var i := c.x + c.y * size.x
	var radius := u.sight if u.built >= 1.0 else 5.0
	var mark := _window * 64 + int(radius)
	var at := -2 - i if u.air else i
	var known := u.spot == at
	if known and _stamp[i] >= mark:
		return
	var here := land[i]
	if not u.air and here != HIGH and here != RAMP: # flyers, and who stands up there or on the way, see up
		var part := _from_below(c, radius)
		if not part.is_empty():
			if _stamp_low[i] < mark and _stamp[i] < mark:
				_stamp_low[i] = mark
				for r in part:
					_fresh.fill_rect(r, Color.WHITE)
			if not known:
				if u.built >= 1.0:
					u.spot = at
				for r in part:
					explored.fill_rect(r, Color.WHITE)
			return
	var disc := _disc(radius)
	if _stamp[i] < mark:
		_stamp[i] = mark
		for r in disc:
			_fresh.fill_rect(Rect2i(r.position + c, r.size), Color.WHITE)
	if not known:
		if u.built >= 1.0:
			u.spot = at
		for r in disc:
			explored.fill_rect(Rect2i(r.position + c, r.size), Color.WHITE)


## The picture is done: it shows, and the next one begins.
func _show_sight() -> void:
	var was := sight
	sight = _fresh
	_fresh = was
	for z: Dictionary in zones:
		if z.team == 0 and z.has("sight"):
			_see(z.pos, z.sight)
	for u in _doers: # who fires on us shows himself for a moment
		if tick - u.fire_tick < 10 and u.team == 1 and u.tgt != 0:
			_see(u.pos, 1.5)
	sees = sight.get_data()
	knows = explored.get_data()
	_fresh.fill(Color.BLACK)
	_window += 1


func _see(p: Vector2, radius: float) -> void:
	var c := Vector2i(p.floor())
	for r in _disc(radius):
		sight.fill_rect(Rect2i(r.position + c, r.size), Color.WHITE)
		explored.fill_rect(Rect2i(r.position + c, r.size), Color.WHITE)


## Who hides, and whether the other side has an eye on him.
func _detect() -> void:
	for u in _doers:
		if not u.cloaked or u.inside != 0:
			u.seen = true
			continue
		u.seen = u.buff("shown") or u.hp < 0.0
		if u.seen:
			continue
		for o in near(u.pos, 14.0, 1 - u.team):
			var reach: float = o.d.get("detector", 0.0)
			if reach > 0.0 and o.built >= 1.0 and not o.stunned and not o.mirage and o.pos.distance_to(u.pos) <= reach + u.r:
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


# --- the ground plants need ---

func _renew_grounds() -> void:
	fields_changed = tick


func _grounds() -> void:
	fields.clear()
	for u in _doers:
		if u.built < 1.0:
			continue
		if u.d.has("power") and not u.mirage:
			fields.append([u.pos, float(u.d.power), u.owner])
