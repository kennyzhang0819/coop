extends "res://sim/state.gd"
## Walking and flying, and making room. Who walks thinks every STRIDE ticks and goes straight on in between (docs/speed.md).

const STRIDE := 4 # a power of two; 5 or 6 gain nothing worth having
const EFFORT := 2600 # what may be spent on finding ways in one tick, in steps of clear_way
const SEARCH := 8.0 # what a search costs of it for each cell of the distance
const LANES := 3.0 # how far apart they pass a corner
const MARGIN := 0.5 # pairs this much apart are kept until the next search for pairs

var _effort := EFFORT
var _routes := {} # start and goal -> the corners of the way, each followed by the room beside it
var _routes_of := -1
var _pairs: Array[PackedInt32Array] = [PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
var _needs: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]


func speed_of(u: Unit) -> float:
	var s: float = u.d.speed
	var p: RefCounted = players[u.owner]
	if u.d.has("creep") and on_moss(u.pos):
		s *= u.d.creep
	elif u.d.race == "beasts" and not u.air and on_moss(u.pos):
		s *= 1.3
	match u.kind:
		"wolf":
			if p.up("wolf_speed"): s *= 1.6
		"snapper":
			if p.up("snapper_speed"): s *= 1.33
		"quillback":
			if p.up("quill_speed"): s *= 1.25
		"puffer":
			if p.up("puffer_roll"): s *= 1.18
		"blowfly":
			if p.up("fly_speed"): s *= 2.92
		"gazer":
			if p.up("fly_speed"): s *= 1.8
		"chopper":
			if p.up("fast_rotors"): s *= 1.36
		"thornblade":
			if p.up("charge"): s *= 1.3
	if u.team == 1 and mutator == "fast" and not u.d.has("rail"):
		s *= 1.8
	return s * u.m_speed


## Whether a multiple of `n` ticks has gone by since a unit last thought.
func _each(u: Unit, n: int) -> bool:
	return (tick + u.id) / n != (u.last + u.id) / n


## Whether one can walk straight from a to b; only the first `far` cells of it are looked at.
func clear_way(a: Vector2, b: Vector2, far := 999.0) -> bool:
	var to := b - a
	var n := ceili(minf(to.length(), far) * 2.5)
	if n == 0:
		return true
	_effort -= n
	var step := to / (to.length() * 2.5) if to.length() > far else to / n
	var side := to.normalized().orthogonal() * 0.35
	var p := a + side
	var q := a - side
	if minf(minf(a.x, b.x), minf(a.y, b.y)) < 0.4 or maxf(a.x, b.x) > size.x - 0.4 or maxf(a.y, b.y) > size.y - 0.4:
		return false
	var w := size.x
	for i in n:
		p += step
		q += step
		if blocked[int(p.x) + int(p.y) * w] != 0 or blocked[int(q.x) + int(q.y) * w] != 0:
			return false
	return true


## A step towards `dest`; true once it is within `near_by` of it. Goes on by itself for up to STRIDE ticks, but thinks again
## when it is `brake` away.
func go(u: Unit, dest: Vector2, near_by := 0.15, brake := 0.0) -> bool:
	var at := u.pos
	var dist := at.distance_to(dest)
	near_by = maxf(near_by, 0.1)
	if dist <= near_by:
		u.moving = false
		return true
	if u.rooted or u.stunned or u.stays:
		return false
	var aim := dest
	var left := dist - maxf(near_by, brake)
	var last := true
	var s := u.slot
	var held := _halt[s] >= tick - 5
	if held and dist < u.r + 1.0 and brake == 0.0 and _has_point(u, dest): # its place is taken, this one is as good
		u.moving = false
		return true
	if not u.flies:
		if u.path_to.distance_squared_to(dest) > 1.0 and not _find(u, dest) and u.path_to == Vector2.INF:
			u.moving = false # waits for its turn
			return false
		var n := u.path.size()
		if u.path_i < n:
			aim = u.path[u.path_i]
			var see := u.worker or _each(u, 6)
			while u.path_i < n - 1 and (at.distance_squared_to(aim) < 0.36 or (see and at.distance_squared_to(aim) < 25.0 and clear_way(at, u.path[u.path_i + 1], 10.0))):
				u.path_i += 1
				aim = u.path[u.path_i]
			if u.path_i < n - 1:
				last = false
				left = minf(left, at.distance_to(aim) - 0.5)
	var step := (speed_of(u) if u.mossy else u.pace) * DT
	var way := aim - at
	var far := way.length()
	var dir := way / far if far > 0.001 else Vector2.ZERO
	var least := 1
	if _bump[s] >= tick - 4:
		dir = (dir * 0.6 + _round[s]).normalized()
		least = 2
	var turn := _until_turn(u)
	if u.worker and not last: # cuts corners as close as it can, for income's sake
		turn = 1
	if far < 0.05 and brake > 0.0: # at the end of a way that does not lead all the way
		u.moving = false
		u.coast = 0
		u.wake = tick + turn
		return false
	if brake > 0.0 and left > 2.0 and turn <= STRIDE and not u.worker: # still far from whom it goes for
		turn = STRIDE * 2 - ((tick + s) & (STRIDE * 2 - 1))
	var ticks := mini(maxi(int(minf(left, far) / step), least), turn)
	u.vel = dir * step
	u.coast = ticks - 1
	u.wake = tick + ticks
	at += dir * minf(step, far)
	if u.flies or blocked[int(at.x) + int(at.y) * size.x] != 0:
		_shift(u, at)
	else:
		u.pos = at
	if far > 0.001:
		u.face = dir.angle()
	u.moving = true
	if u.stuck_to.distance_squared_to(dest) > 4.0: # off to somewhere else
		u.stuck = 0
		u.stuck_to = dest
		u.stuck_at = at
		u.stuck_t = tick
		u.stuck_d = dist
	elif tick - u.stuck_t >= 10:
		var since := mini(tick - u.stuck_t, 20)
		var gone := u.stuck_d - dist if last and dist < 8.0 and u.stuck_d < 12.0 else u.pos.distance_to(u.stuck_at)
		if gone < step * since * 0.25:
			u.stuck += 1
			if u.stuck >= 2 and dist < 3.5 or held and _has_point(u, dest) and at.distance_to(u.orders[0].g) < u.orders[0].room + u.r:
				u.stuck = 0
				u.moving = false
				u.coast = 0
				return true
			if u.stuck >= 3:
				u.stuck = 0
				u.path_to = Vector2.INF
		else:
			u.stuck = 0
		u.stuck_at = u.pos
		u.stuck_t = tick
		u.stuck_d = dist
		u.stuck_to = dest
	return false


## Ticks until it is a unit's turn to think: every STRIDE ticks, and half as often if no foe is anywhere near.
func _until_turn(u: Unit) -> int:
	if u.worker:
		return STRIDE
	if u.alarmed:
		return STRIDE - ((tick + u.slot) & (STRIDE - 1))
	return STRIDE * 2 - ((tick + u.slot) & (STRIDE * 2 - 1))


## Whether it goes to a place of its own in a group.
func _has_point(u: Unit, dest: Vector2) -> bool:
	return not u.orders.is_empty() and u.orders[0].has("room") and u.orders[0].p == dest


## Finds the way, or false if too many are looking for one in this tick. All who go from about here to there share it.
func _find(u: Unit, dest: Vector2) -> bool:
	if _effort <= 0:
		return false
	var at := u.pos
	var goal := dest
	if not u.orders.is_empty() and u.orders[0].has("g") and u.orders[0].get("p") == dest:
		goal = u.orders[0].g
	if _routes_of != walls or _routes.size() > 4000:
		_routes.clear()
		_routes_of = walls
	var end := int(goal.x) + int(goal.y) * size.x
	var mine := (int(at.x) + int(at.y) * size.x + 65536) * 1048576 + end
	var key := mine if u.worker else (int(at.x) / 8 + int(at.y) / 8 * 64 + 4096) * 1048576 + end
	var crooked: bool = _routes.has(key) and _routes[key].size() > 4
	if not (crooked and at.distance_squared_to(dest) > 144.0) and clear_way(at, dest):
		u.path = PackedVector2Array([dest])
		u.path_i = 0
		u.path_to = dest
		return true
	if _effort <= 0:
		return false
	var route := _route(key, at, goal)
	var n := route.size() / 2
	var from := mini(1, n - 1)
	while from > 0 and not clear_way(at, route[from * 2], 8.0):
		from -= 1
	if from == 0 and n > 1 and not clear_way(at, route[0]):
		if _effort <= 0:
			return false
		route = _route(mine, at, goal)
		n = route.size() / 2
		from = mini(1, n - 1)
	var path := PackedVector2Array()
	var part := fposmod(u.id * 0.618034, 1.0) if goal != dest else 0.0 # only a group spreads out
	for i in range(maxi(from, 0), n):
		path.append(route[i * 2] + route[i * 2 + 1] * part)
	if n > 0:
		var tail := path[-1]
		if tail.distance_squared_to(dest) > 0.0001:
			if goal != dest and tail == goal: # _slots saw to it that one can walk there from the middle
				if path.size() > 1 and path[-2].distance_squared_to(dest) < 144.0 and clear_way(path[-2], dest):
					path[-1] = dest
				else:
					path.append(dest)
			elif Vector2i(tail.floor()) == Vector2i(dest.floor()):
				path[-1] = dest
	u.path = path
	u.path_i = 0
	u.path_to = dest
	return true


## The corners of the way from here to there, the start among them, and beside each how far the ground is open.
func _route(key: int, from: Vector2, goal: Vector2) -> PackedVector2Array:
	if _routes.has(key):
		return _routes[key]
	_effort -= 40 + int(from.distance_to(goal) * SEARCH)
	var a := Vector2i(near_free(from).floor())
	var b := _beside(goal, from)
	var raw := _search(a, b)
	var pts := PackedVector2Array()
	var n := raw.size()
	if n > 0:
		pts.append(raw[0])
		var i := 0
		while i < n - 1:
			var j := i + 1 # the furthest one can see from here, more or less
			var over := mini(n, i + 40)
			while over - j > 1:
				var k := (j + over) / 2
				if clear_way(raw[i], raw[k]):
					j = k
				else:
					over = k
			pts.append(raw[j])
			i = j
	if n > 0 and Vector2i(raw[-1].floor()) == Vector2i(goal.floor()):
		pts[-1] = goal
	var out := PackedVector2Array()
	var before := Vector2.ZERO
	for i in pts.size():
		var room := Vector2.ZERO
		if i > 0 and i < pts.size() - 1:
			var side := (pts[i + 1] - pts[i - 1]).normalized().orthogonal()
			var best := 0.0
			for s: float in [1.0, -1.0]:
				var wide := 0.0
				while wide < LANES and free_at(pts[i] + side * s * (wide + 0.9)):
					wide += 0.5
				if wide > best:
					best = wide
					room = side * s * wide
			while room != Vector2.ZERO and not (clear_way(pts[i - 1] + before, pts[i] + room) and clear_way(pts[i] + room, pts[i + 1])):
				room = room * 0.5 if room.length() > 0.5 else Vector2.ZERO
		out.append(pts[i])
		out.append(room)
		before = room
	_routes[key] = out
	return out


## The free cell at a place, or beside what stands there on the side one comes from.
func _beside(goal: Vector2, from: Vector2) -> Vector2i:
	var c := Vector2i(goal.floor())
	if free_at(goal):
		return c
	for ring in range(1, 20):
		var best := c
		var low := INF
		for y in range(-ring, ring + 1):
			for x in range(-ring, ring + 1, 1 if absi(y) == ring else ring * 2):
				var q := Vector2(c.x + x + 0.5, c.y + y + 0.5)
				var d := q.distance_to(from) + q.distance_to(goal)
				if d < low and free_at(q):
					low = d
					best = c + Vector2i(x, y)
		if best != c:
			return best
	return c


## From cell to cell. It is looked for from the goal, since a goal walled in is found out at once that way; the other way
## round the whole map would be searched. Then the nearest place outside will do.
func _search(a: Vector2i, b: Vector2i) -> PackedVector2Array:
	var raw := astar.get_point_path(b, a)
	if raw.is_empty():
		if _pocket(a):
			return astar.get_point_path(a, b, true)
		var there := _outside(b)
		raw = astar.get_point_path(there, a)
		if raw.is_empty():
			return astar.get_point_path(a, b, true)
	raw.reverse()
	return raw


func _outside(c: Vector2i) -> Vector2i:
	for ring in range(1, 12):
		for y in range(-ring, ring + 1):
			for x in range(-ring, ring + 1, 1 if absi(y) == ring else ring * 2):
				var q := c + Vector2i(x, y)
				if inside_map(q) and blocked[q.x + q.y * size.x] == 0 and not _pocket(q):
					return q
	return c


## Whether a cell is walled in with few others.
func _pocket(c: Vector2i) -> bool:
	var seen := {c: true}
	var open: Array[Vector2i] = [c]
	while not open.is_empty():
		var at: Vector2i = open.pop_back()
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var q := at + step
			if inside_map(q) and blocked[q.x + q.y * size.x] == 0 and not seen.has(q):
				if seen.size() > 60:
					return false
				seen[q] = true
				open.append(q)
	return true


## Moves a body as far as walls let it, along them if need be.
func _shift(u: Unit, to: Vector2) -> void:
	to = to.clamp(Vector2(0.3, 0.3), Vector2(size) - Vector2(0.3, 0.3))
	if u.flies or free_at(to) or not free_at(u.pos):
		u.pos = to
	elif free_at(Vector2(to.x, u.pos.y)):
		u.pos.x = to.x
	elif free_at(Vector2(u.pos.x, to.y)):
		u.pos.y = to.y
	else:
		u.path_to = Vector2.INF


## Bodies on one another push apart; who stands in a fight yields least. A quarter of the bodies look for their neighbours
## each tick, and half of the pairs are dealt with.
func _part() -> void:
	_pair(tick & 3)
	var moved := PackedInt32Array()
	for quarter: int in [tick & 3, (tick + 2) & 3]:
		var pairs := _pairs[quarter]
		var needs := _needs[quarter]
		for k in needs.size():
			var a := pairs[k * 2]
			var b := pairs[k * 2 + 1]
			var need := needs[k]
			var away := _px[a] - _px[b]
			var d2 := away.length_squared()
			if d2 >= need * need:
				continue
			var d := sqrt(d2)
			if d < 0.01:
				away = Vector2.from_angle(a * 2.4)
				d = 1.0
				d2 = 0.0
			var ga := _go[a]
			var gb := _go[b]
			var deep := need - sqrt(d2)
			var still := ga == Vector2.ZERO and gb == Vector2.ZERO
			if still and deep < 0.04:
				continue
			var ha := _heft[a]
			var part := _heft[b] / (ha + _heft[b])
			away /= d
			var pa := away * (deep * part)
			var pb := away * (deep * (part - 1.0))
			if gb == Vector2.ZERO:
				if ga.dot(away) < 0.0: # b stands in the way of a, who goes round
					_halt[a] = tick
					_slip(a, ga, away)
			elif ga == Vector2.ZERO:
				if gb.dot(away) > 0.0:
					_halt[b] = tick
					_slip(b, gb, -away)
			elif ga.dot(gb) <= 0.0 and (_halt[a] > tick - 20 or _halt[b] > tick - 20): # both go round somebody
				if ga.dot(away) < 0.0:
					_slip(a, ga, away)
				if gb.dot(away) > 0.0:
					_slip(b, gb, -away)
			elif ga.dot(gb) <= 0.0: # they meet: each steps aside
				var t := away.orthogonal()
				pa += t * (ga.dot(away) if ga.dot(t) < (0.0 if a & 1 else 0.02) else -ga.dot(away))
				pb += t * (gb.dot(away) if gb.dot(t) > (0.0 if b & 1 else 0.02) else -gb.dot(away))
			if _push[a] == Vector2.ZERO:
				moved.append(a)
			if _push[b] == Vector2.ZERO:
				moved.append(b)
			_push[a] += pa
			_push[b] += pb
	for s in moved:
		var push := _push[s]
		if push == Vector2.ZERO:
			continue
		_push[s] = Vector2.ZERO
		var u := _who[s]
		if u == null or u.inside != 0 or u.d.has("rail"):
			continue
		_shift(u, u.pos + push.limit_length(0.4))
		_px[s] = u.pos


## Somebody stands in the way of `s`, who comes along `way`: from now on it goes along him, on the side it is on already.
func _slip(s: int, way: Vector2, away: Vector2) -> void:
	var t := away.orthogonal()
	var side := way.dot(t)
	if _bump[s] >= tick - 6: # it keeps to a side it once took
		side = _round[s].dot(t)
	elif absf(side) < 0.02:
		side = 1.0 if s & 1 else -1.0
	t *= signf(side)
	_bump[s] = tick
	_round[s] = t
	var u := _who[s]
	if u != null:
		u.vel = t * way.length()
		u.wake = mini(u.wake, tick + 3)
		_go[s] = u.vel


## Who of a quarter of all bodies has whom beside it.
func _pair(quarter: int) -> void:
	var pairs := PackedInt32Array()
	var needs := PackedFloat32Array()
	for a in range(quarter, _who.size(), 4):
		var layer := _layer[a]
		if layer == 0 or layer == 3:
			continue
		var p := _px[a]
		var ra := _rad[a]
		var span := ra + 1.0 + MARGIN
		var x0 := maxi(int(p.x - span) / BUCKET, 0)
		var x1 := mini(int(p.x + span) / BUCKET, _bw - 1)
		var part := 1.0 if layer == 1 else 0.95
		for y in range(maxi(int(p.y - span) / BUCKET, 0), mini(int(p.y + span) / BUCKET, _bh - 1) + 1):
			for x in range(x0 + y * _bw, x1 + y * _bw + 1):
				for side in 2:
					var b := _head[x + side * _cells]
					while b >= 0:
						if b > a and _layer[b] == layer:
							var need := (ra + _rad[b]) * part
							if p.distance_squared_to(_px[b]) < (need + MARGIN) * (need + MARGIN):
								pairs.append(a)
								pairs.append(b)
								needs.append(need)
						b = _next[b]
	_pairs[quarter] = pairs
	_needs[quarter] = needs


func _soft(u: Unit) -> bool:
	return u.worker and not u.orders.is_empty() and u.orders[0].t in ["gather", "build"]
