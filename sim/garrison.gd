extends RefCounted
## Allies who hold a fortress by themselves: on the walls and behind them. They meet who breaks in near them, fall back to the next ring when
## their side is lost, and mend walls when it is calm. docs/fortress.md.

const Unit := preload("res://sim/unit.gd")
const Defs := preload("res://sim/defs.gd")
const TICK := Defs.TICK
const SIDES: Array[String] = ["north", "west", "east"]
const INWARD := {"north": Vector2.DOWN, "west": Vector2.RIGHT, "east": Vector2.LEFT, "south": Vector2.UP}
const HELP := 13.0 # so far from their place they go for who broke in
const LEFT := 0.35 # a side with a hole in it is lost when so few of its men are left
var flooded := [25, 12, 8] # so long after the first side, and with more enemies than that inside, a ring is lost; and no sooner than that after the one before
const CALM := 14.0 # nobody mends with an enemy this near
const MEND := 0.0015 # share of a piece's health a second for each pair of hands
const MOST := 0.02 # and at most

var fort: RefCounted
var ring := 1 # the ring they hold: 1, 2, and 3 is the court before the keep
var men := {} # id -> {side, ring, p, on: the piece, or 0, climbs}
var lost := [{}, {}, {}, {}] # per ring: side -> the tick it was given up
var _n := {} # ring and side -> how many were ever posted there
var _since := -999 # when the last ring was lost
var _bad := {} # ring and side -> seconds it has looked lost


func _init(f: RefCounted) -> void:
	fort = f


## The ring somebody new of that side belongs to.
func ring_for(side: String) -> int:
	var r := ring
	while r < 3 and lost[r].has(side):
		r += 1
	return r


## Gives one a place. `where`: "wall", on the wall, for who shoots; "line", close behind it; "gate", in rows behind the gate; or "" for what suits
## him; a gun has its place already, `at`.
func post(w: RefCounted, u: Unit, side: String, at_ring := 0, where := "", at := Vector2.INF) -> void:
	var r := at_ring if at_ring > 0 else ring_for(side)
	var far: float = u.d.w[0].r if u.armed else 3.0
	if where == "":
		where = "wall" if far >= 4.0 and not u.stays and u.girth == 0 and r < 3 else "line" if far >= 2.0 else "gate"
	var m := {"side": side, "ring": r, "p": u.pos, "on": 0, "climbs": false}
	men[u.id] = m
	var key := "%d%s" % [r, side]
	_n[key] = _n.get(key, 0) + 1
	if u.stays or at != Vector2.INF:
		if at != Vector2.INF:
			m.p = at
			_send(u, m, false)
		return
	if where == "wall" and r < 3 and _climb(w, u, m):
		return
	m.p = _place(w, u, side, r, where)
	_send(u, m, false)


## Spawns some and posts them, standing in their places at once: how a fortress begins. Gives back who they are.
func muster(w: RefCounted, kind: String, many: int, side: String, at_ring := 0, where := "", owner := 1) -> Array[Unit]:
	var out: Array[Unit] = []
	var mid: Vector2 = fort.keep.pos + Vector2(0, 8)
	for i in many:
		var u: Unit = w.spawn(kind, owner, w.near_free(mid + Vector2.from_angle(i * 2.4) * 0.6 * sqrt(i)))
		post(w, u, side, at_ring, where)
		var m: Dictionary = men[u.id]
		if m.on != 0:
			fort.perch(w, u, w.unit(m.on), m.p)
			m.climbs = false
		else:
			u.pos = w.near_free(m.p)
			u.was = u.pos
			u.home = u.pos
		u.face = -INWARD[side].angle() if side in ["north", "south"] else INWARD[side].angle() + PI
		out.append(u)
	return out


func _send(u: Unit, m: Dictionary, hurry: bool) -> void:
	u.orders = [{"t": "post", "p": m.p}]
	if hurry:
		u.orders.push_front({"t": "move", "p": m.p})
	u.tgt = 0
	u.wake = 0
	u.home = m.p


## The next free spot on a wall or tower of that side, near the gate first. False if all are taken.
func _climb(w: RefCounted, u: Unit, m: Dictionary) -> bool:
	var taken := {}
	for o: Dictionary in men.values():
		if o.on != 0:
			taken[o.p] = true
	var mine: Array = fort.pieces.filter(func(q: Unit) -> bool: return fort.ring_of(q) == m.ring and fort.side_of(q) == m.side and not fort.spots(q).is_empty())
	var gate := _gate(w, m.side, m.ring)
	mine.sort_custom(func(a: Unit, b: Unit) -> bool:
		var da := a.pos.distance_squared_to(gate)
		var db := b.pos.distance_squared_to(gate)
		return da < db if da != db else a.id < b.id)
	for even in 2: # first every other spot, so that the wall looks manned all along
		for q: Unit in mine:
			var all: Array[Vector2] = fort.spots(q)
			for i in all.size():
				if i % 2 == even and not taken.has(all[i]):
					m.on = q.id
					m.p = all[i]
					m.climbs = true
					u.orders = [{"t": "move", "p": _foot(w, m)}]
					u.wake = 0
					return true
	return false


## Where one climbs up: behind the wall.
func _foot(w: RefCounted, m: Dictionary) -> Vector2:
	var on: Unit = w.unit(m.on)
	var n: Vector2 = INWARD[m.side]
	return w.near_free(m.p + n * (2.6 if on != null and on.half.x == on.half.y else 1.6))


func _gate(w: RefCounted, side: String, r: int) -> Vector2:
	for g: Dictionary in w.map.gates:
		if g.side == side and int(g.ring) == r:
			return Vector2(g.at[0], g.at[1])
	return fort.keep.pos


## A free place in the yard: behind the gate in rows with a lane between them, or along the wall. In the last ring round the court.
func _place(w: RefCounted, u: Unit, side: String, r: int, where: String) -> Vector2:
	var taken: Array = []
	for id: int in men:
		if men[id].ring == r and men[id].on == 0 and id != u.id:
			taken.append(men[id].p)
	var gap := maxf(1.0, u.r * 2.0 + 0.3)
	var at := _gate(w, side, r)
	var n: Vector2 = INWARD[side]
	if r >= 3:
		at = fort.keep.pos + Vector2(0, 5)
		n = Vector2.DOWN
	var t := n.orthogonal()
	for i in 400:
		var deep: float
		var off: float
		if where == "line" and r < 3:
			deep = 2.0 + gap * (i / 40)
			off = 5.0 + gap * (i % 40 / 2)
		else:
			deep = (3.4 if r < 3 else 1.6) + gap * (i / 12)
			off = 1.7 + gap * (i % 12 / 2)
		var p: Vector2 = at + n * deep + t * off * (1.0 if i % 2 == 0 else -1.0)
		if w.free_at(p) and w._fits(p, u.keep) and not taken.any(func(q: Vector2) -> bool: return q.distance_to(p) < gap * 0.9):
			return p
	return w.near_free(at + n * 4.0)


# --- what they do ---

func step(w: RefCounted) -> void:
	if w.tick % TICK == 11:
		for id: int in men.keys():
			if w.unit(id) == null:
				men.erase(id)
		_judge(w)
		_mend(w)
	for id: int in men:
		if (w.tick + id) % 10 == 0:
			var u: Unit = w.unit(id)
			if u != null and u.hp > 0.0 and not u.stays:
				_mind(w, u, men[id])


func _mind(w: RefCounted, u: Unit, m: Dictionary) -> void:
	if u.up > 0.0:
		return
	if u.fleeing and (u.pos.distance_to(m.p) < 3.0 or m.climbs and u.pos.distance_to(_foot(w, m)) < 2.0):
		u.fleeing = false
	if m.climbs:
		var on: Unit = w.unit(m.on)
		if on == null or on.hp <= 0.0:
			m.on = 0
			m.climbs = false
			m.p = _place(w, u, m.side, m.ring, "line")
			_send(u, m, true)
		elif u.pos.distance_to(_foot(w, m)) < 1.3:
			fort.perch(w, u, on, m.p)
			m.climbs = false
		elif u.orders.is_empty():
			u.orders = [{"t": "move", "p": _foot(w, m)}]
		return
	if not u.orders.is_empty() and u.orders[0].t == "move" and u.pos.distance_to(m.p) > 3.0:
		return # on its way to another ring, whoever hits it
	var foe := _inside(w, m)
	if foe != null and u.armed:
		if u.tgt == 0 and (u.orders.is_empty() or u.orders[0].t != "amove" or u.orders[0].p.distance_to(foe.pos) > 4.0):
			u.orders = [{"t": "amove", "p": foe.pos}]
			u.wake = 0
	elif u.orders.is_empty() or u.orders[0].t != "post":
		_send(u, m, false)


## The enemy nearest to one's place who is inside the ring one holds, near enough to go for.
func _inside(w: RefCounted, m: Dictionary) -> Unit:
	var best: Unit = null
	var low := INF
	if fort.breaches.is_empty():
		return null
	for f: Unit in w.near(m.p, HELP, 1):
		if f.flies or not within(w, int(m.ring), f.pos):
			continue
		var d := f.pos.distance_squared_to(m.p)
		if d < low:
			low = d
			best = f
	return best


## Whether a place is inside a ring, by the towers at its corners.
func within(w: RefCounted, r: int, p: Vector2) -> bool:
	if r >= 3:
		return p.distance_to(fort.keep.pos + Vector2(0, 8)) < 16.0
	var n := _gate(w, "north", r)
	return p.y > n.y + 0.5 and p.x > _gate(w, "west", r).x + 0.5 and p.x < _gate(w, "east", r).x - 0.5


## A side with a hole in it, and too few left or too many in the yard, is given up, and who is left of it goes back. A ring is lost with two
## sides of it, or some time after the first if the enemy fills its yard; the inner one with its first side.
func _judge(w: RefCounted) -> void:
	for r in range(ring, 3):
		for side in SIDES:
			if lost[r].has(side) or not fort.breaches.any(func(b: Array) -> bool: return b[1] == r and b[2] == side):
				continue
			var key := "%d%s" % [r, side]
			var mine := men.keys().filter(func(id: int) -> bool: return men[id].side == side and men[id].ring == r)
			var at: Vector2 = _gate(w, side, r) + INWARD[side] * 5.0
			var foes := _foes(w, at, 12.0, r)
			var bad: bool = mine.size() < LEFT * float(_n.get(key, 0)) or foes > mine.size() * 1.3 + 4.0
			_bad[key] = _bad.get(key, 0) + 1 if bad and foes > 0 else 0
			if _bad[key] >= 3:
				give_up(w, side, r)
	while ring < 3 and w.tick - _since >= flooded[2] * TICK and _gone(w):
		for side in SIDES:
			if not lost[ring].has(side):
				give_up(w, side, ring)
		w.emit("ring_lost", fort.keep.pos, {"ring": ring})
		ring += 1
		_since = w.tick


func _gone(w: RefCounted) -> bool:
	if ring == 2:
		return not lost[2].is_empty()
	if lost[1].size() >= 2 or not lost[2].is_empty():
		return true
	return lost[1].size() == 1 and w.tick - lost[1].values()[0] > flooded[0] * TICK and _foes(w, fort.keep.pos, 45.0, 1) > flooded[1]


func _foes(w: RefCounted, at: Vector2, far: float, r: int) -> int:
	return w.near(at, far, 1).filter(func(f: Unit) -> bool: return not f.flies and within(w, r, f.pos)).size()


func give_up(w: RefCounted, side: String, r: int) -> void:
	lost[r][side] = w.tick
	w.emit("side_lost", _gate(w, side, r), {"ring": r, "side": side})
	for id: int in men.keys():
		var m: Dictionary = men[id]
		var u: Unit = w.unit(id)
		if u == null or u.hp <= 0.0 or u.stays or m.side != side or m.ring != r:
			continue
		if u.up > 0.0:
			fort.climb_down(w, u, _foot(w, m))
		men.erase(id)
		post(w, u, side, 3 if r == 2 or lost[2].has(side) else 2)
		u.fleeing = true
		if not men[id].climbs:
			_send(u, men[id], true)


## Those who have nobody to fight cheer: a boss is dead. For who draws them.
func cheer(w: RefCounted) -> void:
	for id: int in men:
		var u: Unit = w.unit(id)
		if u != null and u.hp > 0.0 and not u.stays and not u.fleeing and u.tgt == 0:
			w.emit("cheer", u.pos, {"u": id})


## The wall breaks under him: he falls into the yard, hurt, and fights on there.
func fell_off(w: RefCounted, piece: Unit) -> void:
	for id: int in men:
		var m: Dictionary = men[id]
		if m.on != piece.id:
			continue
		var u: Unit = w.unit(id)
		if u == null or u.hp <= 0.0:
			continue
		if u.up > 0.0:
			u.hp = maxf(1.0, u.hp - u.hp_max * 0.3)
			fort.climb_down(w, u, _foot(w, m))
		m.on = 0
		m.climbs = false
		m.p = _place(w, u, m.side, m.ring, "line")
		_send(u, m, false)


## When it is calm whoever stands near mends the walls, and wounds close.
func _mend(w: RefCounted) -> void:
	for q: Unit in fort.pieces:
		if q.hp >= q.hp_max or q.hp <= 0.0 or w.tick - q.hit_tick < TICK * 4 or not w.near(q.pos, CALM, 1).is_empty():
			continue
		var hands := 0
		for id: int in men:
			var u: Unit = w.unit(id)
			hands += int(u != null and u.hp > 0.0 and u.pos.distance_to(q.pos) < 10.0)
		if hands > 0:
			q.hp = minf(q.hp_max, q.hp + q.hp_max * minf(MOST, MEND * hands))
			w.emit("mend", q.pos, {"u": q.id, "r": q.r})
	for id: int in men:
		var u: Unit = w.unit(id)
		if u != null and u.hp > 0.0 and w.tick - u.hit_tick > TICK * 6:
			u.hp = minf(u.hp_max, u.hp + u.hp_max * 0.02)
