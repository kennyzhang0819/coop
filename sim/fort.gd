extends RefCounted
## A fortress of pieces that break: walls, towers, gates, a keep, from the `walls` of a map. docs/fortress.md.
## The way through a gate is free in the nets, so the enemy walks to it by himself; whom it is shut to is pushed back here.

const Unit := preload("res://sim/unit.gd")
const Garrison := preload("res://sim/garrison.gd")
const HIGH := {"fort_wall": 2.4, "fort_tower": 4.0, "old_wall": 2.4, "old_tower": 3.2} # where somebody stands on it
const DETOUR := 10.0 # how much dearer a cell of a standing gate is than open ground: a breach near by is the better way
const NEAR_BREACH := 12.0 # so far one walks to a breach rather than through a wall
const SIDES: Array[String] = ["north", "west", "east"]

var pieces: Array[Unit] = []
var gates: Array[Unit] = [] # those that stand
var breaches: Array = [] # [pos, ring, side]
var garrison: RefCounted
var keep: Unit
var _about := {} # id -> what the map says of it: ring, side, run
var _at := PackedInt32Array() # cell -> id of the piece on it
var _wide := 0


## Puts up what the map has, for `owner`, before anybody is spawned who is to stand on it. `health`: of a kind, where it is not that of the data.
static func lay(w: RefCounted, owner := 1, health := {}) -> RefCounted:
	var f: RefCounted = load("res://sim/fort.gd").new()
	f._wide = w.size.x
	f._at.resize(w.size.x * w.size.y)
	for q: Dictionary in w.map.walls:
		var u: Unit = w.spawn(q.k, owner, Vector2(q.at[0], q.at[1]))
		u.face = deg_to_rad(q.face)
		u.aim = u.face
		u.born = -600
		var kind := u.kind.trim_suffix("_up")
		if health.has(kind):
			u.hp_max = float(health[kind])
			u.hp = u.hp_max
		f.pieces.append(u)
		f._about[u.id] = q
		f._mark(w, u, u.id)
		if u.d.has("way"):
			f.gates.append(u)
			f._weigh(w, u, DETOUR)
		if int(q.ring) == 3:
			f.keep = u
	w.fort = f
	f.garrison = Garrison.new(f)
	return f


func _mark(w: RefCounted, u: Unit, id: int) -> void:
	var rect: Rect2i = w.plot(u.kind, u.pos)
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			_at[x + y * _wide] = id


func _weigh(w: RefCounted, u: Unit, much: float) -> void:
	for net: AStarGrid2D in w._nets:
		net.fill_weight_scale_region(w.way_of(u), much)


func ring_of(u: Unit) -> int:
	return int(_about[u.id].ring) if _about.has(u.id) else 0


func side_of(u: Unit) -> String:
	return _about[u.id].side if _about.has(u.id) else ""


## The standing piece on a cell, or null.
func piece_at(w: RefCounted, p: Vector2) -> Unit:
	if p.x < 0.0 or p.y < 0.0 or p.x >= w.size.x or p.y >= w.size.y:
		return null
	var id := _at[int(p.x) + int(p.y) * _wide]
	return w.unit(id) if id != 0 else null


## What bars the straight way from an enemy to his target, unless there is a hole near by to go through.
func between(w: RefCounted, u: Unit, t: Unit) -> Unit:
	var way := t.pos - u.pos
	var long := way.length()
	if long > 16.0:
		return null
	var step := way / maxf(long, 0.01) * 0.5
	var p := u.pos
	for i in int(long * 2.0) + 1:
		var id := _at[int(p.x) + int(p.y) * _wide]
		if id != 0:
			if id == t.id:
				return null
			for b: Array in breaches:
				if b[0].distance_to(u.pos) < NEAR_BREACH:
					return null
			return w.unit(id)
		p += step
	return null


func step(w: RefCounted) -> void:
	for g in gates:
		if g.hp > 0.0:
			_bar(w, g)
	if w.tick % 4 == 0:
		for u: Unit in pieces.duplicate():
			if u.hp <= 0.0:
				_broke(w, u)
	garrison.step(w)


## Nobody of the other side gets through a gate that stands; who tries turns on it.
func _bar(w: RefCounted, g: Unit) -> void:
	var way := Rect2(w.way_of(g))
	var long := way.size.x > way.size.y
	for u: Unit in w.near(g.pos, 3.6, 1 - g.team):
		if u.flies or u.railed:
			continue
		var r := u.keep
		var box := way.grow_individual(0.0, r, 0.0, r) if long else way.grow_individual(r, 0.0, r, 0.0)
		if not box.has_point(u.pos):
			continue
		var was := u.was
		if long:
			u.pos.y = box.position.y if (was.y if absf(was.y - g.pos.y) > 0.3 else u.pos.y) < g.pos.y else box.end.y
		else:
			u.pos.x = box.position.x if (was.x if absf(was.x - g.pos.x) > 0.3 else u.pos.x) < g.pos.x else box.end.x
		w._px[u.slot] = u.pos
		u.coast = 0
		u.vel = Vector2.ZERO
		if u.armed and u.tgt != g.id and w.weapon_for(u, g) >= 0 and (u.orders.is_empty() or u.orders[0].t != "attack" or u.orders[0].u != g.id):
			u.orders.push_front({"t": "attack", "u": g.id})
			u.tgt = g.id
			u.moving = false
			u.wake = 0
	if w.tick % 5 == 0:
		g.open = w.near(g.pos, 5.0, g.team).any(func(u: Unit) -> bool: return not u.structure and u.up <= 0.0 and u.moving and way.grow(2.0).has_point(u.pos))


func _broke(w: RefCounted, u: Unit) -> void:
	pieces.erase(u)
	_mark(w, u, 0)
	if u in gates:
		gates.erase(u)
		_weigh(w, u, 1.0)
	var q: Dictionary = _about[u.id]
	if int(q.ring) < 3:
		breaches.append([u.pos, int(q.ring), q.side])
	w.emit("breach", u.pos, {"kind": u.kind, "ring": int(q.ring), "side": q.side, "r": u.r, "half": u.half})
	garrison.fell_off(w, u)


## Where one can stand on a wall or a tower: one a cell along its middle line, on a tower four.
func spots(u: Unit) -> Array[Vector2]:
	var out: Array[Vector2] = []
	if not HIGH.has(u.kind.trim_suffix("_up")) or u.hp <= 0.0:
		return out
	if u.half.x == u.half.y:
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			out.append(u.pos + q * (u.half.x - 0.8))
		return out
	var along := Vector2.RIGHT if u.half.x > u.half.y else Vector2.DOWN
	for i in int(maxf(u.half.x, u.half.y) * 2.0):
		out.append(u.pos + along * (i + 0.5 - maxf(u.half.x, u.half.y)))
	return out


## Puts one up there. He stays until it breaks or somebody takes him down.
func perch(w: RefCounted, u: Unit, on: Unit, at: Vector2) -> void:
	u.up = HIGH[on.kind.trim_suffix("_up")]
	u.pos = at
	u.was = at
	u.home = at
	u.path_to = Vector2.INF
	u.orders = []
	u.moving = false
	u.wet = true
	u.wake = 0
	w._caught.erase(u)
	w._enlist(u)


func climb_down(w: RefCounted, u: Unit, to := Vector2.INF) -> void:
	u.up = 0.0
	u.pos = w.near_free(u.pos if to == Vector2.INF else to)
	u.home = u.pos
	u.wet = true
	u.wake = 0
	w._enlist(u)


## For the HUD: how much of its health each gate of the outer ring and the keep have left, 0 to 1; which rings still hold.
func state() -> Dictionary:
	var out := {"north": 0.0, "west": 0.0, "east": 0.0, "keep": keep.hp / keep.hp_max if keep != null and keep.hp > 0.0 else 0.0, "ring": garrison.ring}
	for g in gates:
		if ring_of(g) == garrison.ring and g.hp > 0.0:
			out[side_of(g)] = g.hp / g.hp_max
	return out
