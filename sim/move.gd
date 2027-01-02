extends "res://sim/ways.gd"
## Walking and flying, and making room. Who walks thinks every STRIDE ticks and goes straight on in between (docs/speed.md).

const STRIDE := 4 # a power of two; 5 or 6 gain nothing worth having
const SAP := 12.0 # so near to a barrier on its way a unit turns to it
const SMALL := 0.8 # bodies smaller than this a hero pushes aside
const MARGIN := 0.5 # pairs this much apart are kept until the next search for pairs

var _shoved := PackedInt32Array() # slots with a push not yet spent
var _pairs: Array[PackedInt32Array] = [PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
var _needs: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]


func speed_of(u: Unit) -> float:
	var s: float = u.d.speed
	var p: RefCounted = players[u.owner]
	match u.kind:
		"wolf":
			if p.up("wolf_speed"): s *= 1.6
		"snapper":
			if p.up("snapper_speed"): s *= 1.33
		"quillback":
			if p.up("quill_speed"): s *= 1.25
		"puffer":
			if p.up("puffer_roll"): s *= 1.18
		"gazer":
			if p.up("fly_speed"): s *= 1.8
		"chopper":
			if p.up("fast_rotors"): s *= 1.36
		"thornblade":
			if p.up("charge"): s *= 1.3
	if u.team == 1 and mutator == "fast" and not u.d.has("rail"):
		s *= 1.8
	if u.in_step > 0.0:
		s = minf(s, u.in_step)
	return s * u.m_speed


## Along a track, whatever is in the way; a car keeps behind its engine. True at the end of it.
func _roll(u: Unit, o: Dictionary) -> bool:
	var way: Vector2 = (o.p - u.pos).normalized()
	var to: Vector2 = u.pos.move_toward(o.p, float(o.v) * DT)
	if o.has("lead"):
		var lead := unit(o.lead)
		if lead == null:
			u.moving = false
			return false
		to = u.pos.move_toward(lead.pos - way * float(o.gap), float(o.v) * DT * 1.5)
	u.vel = to - u.pos
	u.moving = u.vel != Vector2.ZERO
	u.pos = to
	if u.moving:
		u.face = way.angle()
	return not o.has("lead") and to.distance_to(o.p) < 0.01


## Whether a multiple of `n` ticks has gone by since a unit last thought.
func _each(u: Unit, n: int) -> bool:
	return (tick + u.id) / n != (u.last + u.id) / n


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
	if brake == 0.0 and dist < 14.0 and not u.orders.is_empty() and u.orders[0].has("lot") and u.orders[0].p == dest and dist < u.orders[0].room + 4.0:
		dest = _claim(u, u.orders[0])
		dist = at.distance_to(dest)
	var aim := dest
	var left := dist - maxf(near_by, brake)
	var last := true
	var s := u.slot
	var held := _halt[s] >= tick - 5
	if held and brake == 0.0 and _has_point(u, dest):
		var o: Dictionary = u.orders[0]
		if dist < u.r + 1.0: # its place is taken, this one is as good
			u.moving = false
			return true
		if at.distance_to(o.g) < o.room + u.r * 2.0: # among those who stand already: it does not try for long
			if not o.has("late"):
				o["late"] = tick + TICK
			elif tick > o.late:
				u.moving = false
				return true
	if not u.flies:
		if (u.laid != walls or u.path_to.distance_squared_to(dest) > maxf(2.0, dist * dist * 0.01)) and not _find(u, dest) and u.path_to.distance_squared_to(dest) > 64.0:
			u.moving = false # waits for its turn
			return false
		if u.bar != 0 and brake == 0.0 and u.sap == 0:
			var bar: Unit = by_id.get(u.bar)
			if bar != null and at.distance_squared_to(bar.pos) < SAP * SAP:
				u.sap = _leaf(u, bar)
				u.sap_t = 0
				u.sap_n = 0
				u.sap_d = INF
				u.sap_to = u.orders[0].get("p", dest) if not u.orders.is_empty() else dest
				u.sap_laid = walls
				return false
		var n := u.path.size()
		if u.path_i < n:
			aim = u.path[u.path_i]
			while u.path_i < n - 1 and (at.distance_squared_to(aim) < 0.09 or (at.distance_squared_to(aim) < 25.0 and _each(u, 6) and clear_way(at, u.path[u.path_i + 1], 10.0, u.keep))):
				u.path_i += 1
				aim = u.path[u.path_i]
			if u.path_i < n - 1:
				last = false
				left = minf(left, at.distance_to(aim) - 0.1)
			elif not u.short:
				aim = dest
			elif brake == 0.0 and at.distance_to(aim) < (0.3 if not held else u.r + 1.0 + (u.orders[0].room if _has_point(u, dest) else 0.0)): # as near as one can come
				u.moving = false
				return true
	if brake > 0.0 and brake < u.r + 3.0 and dist < brake + (4.0 if last else 2.0) and u.tgt != 0 and (_halt[s] >= tick - 10 or u.ring_t > tick):
		aim = _beside(u, dest, brake)
		if aim == Vector2.INF: # no room round it for now
			u.moving = false
			u.coast = 0
			u.wake = tick + STRIDE * 2
			return false
		left = at.distance_to(aim)
	var step := u.pace * DT
	var way := aim - at
	var far := way.length()
	var dir := way / far if far > 0.001 else Vector2.ZERO
	var least := 1
	if _bump[s] >= tick - 4:
		dir = dir * 0.6 + _round[s]
		var into := dir.dot(_off[s])
		dir = (dir - _off[s] * into if into < 0.0 else dir).normalized()
		least = 2
	var full := 1.0
	var look := dir
	_want[s] = dir * step
	# near its goal one of a group goes round those who are there already; who walks alone still has them step aside
	_far[s] = 1 if dist > 6.0 or (brake == 0.0 and dist > u.r + 1.0 and not u.orders.is_empty() and u.orders[0].t == "move" and u.orders[0].get("room", 0.0) == 0.0) else 0
	if _wait[s] >= tick - 4:
		dir += _lean[s] * 0.4
		full = minf(dir.length(), 1.0)
		dir = dir / full if full > 0.01 else Vector2.ZERO
		least = 2
	elif least == 2:
		look = dir
	var turn := _until_turn(u)
	if far < 0.05 and brake > 0.0: # at the end of a way that does not lead all the way
		u.moving = false
		u.coast = 0
		u.wake = tick + turn
		return false
	if brake > 0.0 and left > 2.0 and turn <= STRIDE: # still far from whom it goes for
		turn = STRIDE * 2 - ((tick + s) & (STRIDE * 2 - 1))
	var ticks := mini(maxi(int(minf(left, far) / step), least), turn)
	step *= full
	u.vel = dir * step
	u.coast = ticks - 1
	u.wake = tick + ticks
	at += dir * minf(step, far)
	if u.flies or _rim[int(at.x) + int(at.y) * size.x] != 0:
		_shift(u, at)
	else:
		u.pos = at
	if far > 0.001:
		u.face = look.angle()
	u.moving = true
	if u.stuck_to.distance_squared_to(dest) > 4.0: # off to somewhere else
		u.stuck = 0
		u.stuck_to = dest
		u.stuck_at = at
		u.stuck_t = tick
		u.stuck_d = dist
		u.hemmed_t = tick
		u.hemmed_d = dist
	elif tick - u.stuck_t >= 10:
		if tick - u.hemmed_t >= TICK * 6: # friends shut it in, holding or not: in the end it goes through them
			if held and dist > u.hemmed_d - 1.0 and _foe[s] < tick - TICK * 6:
				u.thin = tick + TICK * 2
				_layer[s] = 0
			u.hemmed_t = tick
			u.hemmed_d = dist
		var since := mini(tick - u.stuck_t, 20)
		var gone := u.stuck_d - dist if last and dist < 8.0 and u.stuck_d < 12.0 else u.pos.distance_to(u.stuck_at)
		if gone < u.pace * DT * since * 0.25:
			u.stuck += 1
			if u.stuck >= 2 and dist < 3.5 or held and _has_point(u, dest) and at.distance_to(u.orders[0].g) < u.orders[0].room + u.r * 2.0:
				u.stuck = 0
				u.moving = false
				u.coast = 0
				return true
			if u.stuck >= 3:
				u.stuck = 0
				u.path_to = Vector2.INF
				if _has_point(u, dest):
					u.orders[0].erase("mid") # no lane of its own on the next try
				if held and _foe[s] < tick - TICK * 2 and _held[s] < tick - TICK * 2: # friends who cannot let it by: it goes through them
					u.thin = tick + TICK * 3 / 2
					_layer[s] = 0
		else:
			u.stuck = 0
		u.stuck_at = u.pos
		u.stuck_t = tick
		u.stuck_d = dist
		u.stuck_to = dest
	return false


## Friends stand before the one it goes for: the next free place round him, by the shorter side, or INF if there is none.
func _beside(u: Unit, mid: Vector2, reach: float) -> Vector2:
	var t: Unit = by_id.get(u.tgt)
	if t == null or t.pos != mid:
		return mid
	var off := u.pos - mid
	var mine := off.angle()
	if u.ring_t <= tick or u.ring_of != u.tgt:
		u.ring_t = 0
		var who: Array[Unit] = near(mid, reach + u.r, u.team)
		who.append_array(near(mid, reach + u.r, 1 - u.team))
		var spots := PackedVector2Array()
		var wide := PackedFloat32Array()
		for o in who:
			if o == u or o == t or o.structure or o.flies != u.flies:
				continue
			if o.ring_t > tick and o.ring_of == u.tgt: # it is on its way there
				spots.append(mid + Vector2.from_angle(o.ring) * _ring_at(o.ring, t, reach))
			elif not o.moving:
				spots.append(o.pos)
			else:
				continue
			wide.append((u.r + o.r) * (u.r + o.r) * 0.9)
		var far := reach
		var fine := u.r * 0.6 / reach
		var best := INF
		for i in int(PI / fine) * 2:
			var turn := mine + fine * ((i + 1) / 2) * (1 if i & 1 else -1)
			var p := mid + Vector2.from_angle(turn) * _ring_at(turn, t, far)
			if not free_at(p) or t.breach > 0.0 and off.dot(p - mid) < 0.0: # not behind the wall
				continue
			var open := true
			for k in spots.size():
				if p.distance_squared_to(spots[k]) < wide[k]:
					open = false
					break
			if open:
				best = turn
				break
		if best == INF:
			return Vector2.INF if off.length() < reach + u.r * 4.0 else mid
		u.ring = best
		u.ring_of = u.tgt
		u.ring_t = tick + 14
		_bump[u.slot] = -99
	var turn := angle_difference(mine, u.ring)
	if absf(turn) < 0.5:
		return mid + Vector2.from_angle(u.ring) * (_ring_at(u.ring, t, reach) - 0.05)
	return mid + Vector2.from_angle(mine + clampf(turn, -0.6, 0.6)) * maxf(off.length(), reach + u.r * 2.0 + 0.1)


## How far from the middle of `t` one stands who reaches `reach` to it; round a house it is a square with round corners.
func _ring_at(turn: float, t: Unit, reach: float) -> float:
	if not t.structure:
		return reach
	var x := absf(cos(turn))
	var y := absf(sin(turn))
	if t.half.x != t.half.y:
		var far := t.half + Vector2.ONE * (reach - t.r)
		return minf(far.x / maxf(x, 0.001), far.y / maxf(y, 0.001))
	var h := t.r
	if reach * minf(x, y) <= h * maxf(x, y):
		return reach / maxf(x, y)
	var on := h * (x + y)
	return on + sqrt(maxf(on * on - 2.0 * h * h + (reach - h) * (reach - h), 0.0))


## Who comes to where a group was told to go takes the furthest place still free, so that nobody has to get past those who stand.
func _claim(u: Unit, o: Dictionary) -> Vector2:
	var lot: Dictionary = o.lot
	o.erase("lot")
	var way: Vector2 = (o.g - u.pos).normalized()
	var best: int = o.place
	var high := INF if lot.gone[best] == 0 and not o.has("bent") else -INF # who came straight keeps the place it had in the group
	for i: int in lot.at.size() if high < INF else 0:
		if not lot.gone[i]:
			var off: Vector2 = lot.at[i] - u.pos
			var score := off.dot(way) - absf(off.cross(way)) * 0.7
			if score > high:
				high = score
				best = i
	if high > -INF:
		lot.gone[best] = 1
		o.p = lot.at[best] if u.flies else _out(lot.at[best], u.keep)
	return o.p


## Ticks until it is a unit's turn to think: every STRIDE ticks, and half as often if no foe is anywhere near.
func _until_turn(u: Unit) -> int:
	if u.alarmed:
		return STRIDE - ((tick + u.slot) & (STRIDE - 1))
	return STRIDE * 2 - ((tick + u.slot) & (STRIDE * 2 - 1))


## The nearest of the pieces that belong to this one: both leaves of a gate.
func _leaf(u: Unit, bar: Unit) -> int:
	var best := bar
	for o in _bars:
		if o.kind == bar.kind and o.pos.distance_squared_to(bar.pos) < 16.0 and o.pos.distance_squared_to(u.pos) < best.pos.distance_squared_to(u.pos):
			best = o
	return best.id


## At the barrier on its way: it hits it, or waits behind those who do. False if it is gone.
func _break(u: Unit) -> bool:
	var t: Unit = by_id.get(u.sap)
	if t == null or t.hp <= 0.0 or u.sap_laid != walls or u.orders.is_empty() or u.orders[0].get("p", Vector2.INF).distance_squared_to(u.sap_to) > 4.0:
		u.sap = 0
		u.sap_t = 0
		u.path_to = Vector2.INF
		return false
	if tick < u.sap_t:
		u.moving = false
		u.wake = mini(u.sap_t, tick + STRIDE * 2)
		return true
	var held := _halt[u.slot] >= tick - 10
	var off := gap(u, t)
	var arm := u.reach[0] if u.armed else 0.0
	if held and off > 1.5 + arm or off < 6.0 and not hits_houses(u): # the others are before it
		u.sap_n = 0 if off < u.sap_d - 0.7 else mini(u.sap_n + 1, 3) # each time in vain it waits longer
		u.sap_d = minf(off, u.sap_d)
		u.sap_t = tick + TICK * (1 + u.sap_n) + (u.slot & 7)
		u.moving = false
		return true
	if not u.armed: # it comes nearer and waits there
		return false
	u.tgt = t.id
	attack(u, t, true)
	if not u.moving and u.wake > tick + 1 and gap(u, t) > arm + 0.2: # no room at it for now
		u.sap_t = tick + TICK / 2 + (u.slot & 7)
	return true


func attack(_u: Unit, _t: Unit, _follow: bool) -> bool:
	return false


func hits_houses(u: Unit) -> bool:
	return u.w_house >= 0


## Whether it goes to a place of its own in a group.
## Whether it goes to a place of its own in a group.
func _has_point(u: Unit, dest: Vector2) -> bool:
	return not u.orders.is_empty() and u.orders[0].has("room") and u.orders[0].p == dest


## Moves a body as far as walls let it, along them if need be.
func _shift(u: Unit, to: Vector2) -> void:
	to = to.clamp(Vector2(0.3, 0.3), Vector2(size) - Vector2(0.3, 0.3))
	if u.flies:
		u.pos = to
	elif free_at(to):
		u.pos = _out(to, u.keep)
	elif not free_at(u.pos): # a house stands on it: _free leads it out
		if not u in _caught:
			_caught.append(u)
	elif free_at(Vector2(to.x, u.pos.y)):
		u.pos = _out(Vector2(to.x, u.pos.y), u.keep)
	elif free_at(Vector2(u.pos.x, to.y)):
		u.pos = _out(Vector2(u.pos.x, to.y), u.keep)
	else:
		u.path_to = Vector2.INF


## Who was caught under a new house, or shut in by it, slips out on the nearest side.
func _free_caught() -> void:
	for i in range(_caught.size() - 1, -1, -1):
		var u := _caught[i]
		var to := _way_out(u)
		if u.hp <= 0.0 or u.inside != 0 or u.flies or free_at(u.pos) and to == u.pos:
			_caught.remove_at(i)
			if u.hp > 0.0 and u.inside == 0 and not u.flies:
				u.pos = _out(u.pos, u.keep)
				u.home = u.pos
				u.path_to = Vector2.INF
			continue
		u.pos = u.pos.move_toward(to if to != u.pos else _spot(u.girth, _nearest_in(u.girth, -1, u.pos)), 0.3)


## Bodies on one another push apart. A quarter of the bodies look for their neighbours each tick, and half of the pairs are
## dealt with; what comes of it is spread over the ticks between, or they would shake.
func _part() -> void:
	if not _caught.is_empty():
		_free_caught()
	_pair(tick & 3)
	for quarter: int in [tick & 3, (tick + 2) & 3]:
		var pairs := _pairs[quarter]
		var needs := _needs[quarter]
		for k in needs.size():
			var a := pairs[k * 2]
			var b := pairs[k * 2 + 1]
			var need := needs[k]
			var foes := need < 0.0
			if foes:
				need = -need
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
			var stands := gb == Vector2.ZERO
			if ga == Vector2.ZERO and stands and deep < 0.04:
				continue
			away /= d
			var part := _heft[b] / (_heft[a] + _heft[b])
			if stands:
				if ga != Vector2.ZERO:
					if foes:
						part = 1.0
						_foe[a] = tick
					elif _heft[b] > _rad[b] * _rad[b] * 40.0:
						_held[a] = tick
					if ga.dot(away) < 0.0: # b stands in the way of a, who goes round
						if not foes and _far[a] and _heft[b] < _rad[b] * _rad[b] * 0.8:
							_shoo(a, b, ga, away)
						else:
							_halt[a] = tick
							_slip(a, ga, away)
			elif ga == Vector2.ZERO:
				if foes:
					part = 0.0
					_foe[b] = tick
				elif _heft[a] > _rad[a] * _rad[a] * 40.0:
					_held[b] = tick
				if gb.dot(away) > 0.0:
					if not foes and _far[b] and _heft[a] < _rad[a] * _rad[a] * 0.8:
						_shoo(b, a, gb, -away)
					else:
						_halt[b] = tick
						_slip(b, gb, -away)
			else:
				var wa := _want[a]
				var wb := _want[b]
				var ahead := -wa.dot(away) # how much b is in the way of a
				var behind := wb.dot(away)
				if wa.dot(wb) < -0.5 * wa.length() * wb.length(): # they meet, and each steps aside
					if ahead > 0.0:
						_halt[a] = tick
						_aside(a, wa, away)
					if behind > 0.0:
						_halt[b] = tick
						_aside(b, wb, -away)
				else:
					var close := (gb - ga).dot(away) * minf(deep / need * 12.0, 0.3)
					if close <= 0.04:
						pass
					elif ahead > behind: # who has the other before him waits for him
						_yield(a, ga, away * close)
					else:
						_yield(b, gb, away * -close)
			if _push[a] == Vector2.ZERO:
				_shoved.append(a)
			if _push[b] == Vector2.ZERO:
				_shoved.append(b)
			_push[a] += away * (deep * part)
			_push[b] += away * (deep * (part - 1.0))
	var still := PackedInt32Array()
	for s in _shoved:
		var push := _push[s]
		var u := _who[s]
		_push[s] = Vector2.ZERO
		if push == Vector2.ZERO or u == null or u.inside != 0 or u.railed:
			continue
		var now := (push * 0.5).limit_length(0.2)
		if push.length_squared() > 0.001:
			_push[s] = (push - now).limit_length(0.3)
			still.append(s)
		else:
			now = push
		now += u.pos
		if u.flies or _rim[int(now.x) + int(now.y) * size.x] != 0:
			_shift(u, now)
			now = u.pos
		else:
			u.pos = now
		_px[s] = now
	_shoved = still
	for h in _champions:
		if h.inside == 0 and h.hp > 0.0 and not h.flies:
			_stride(h)


## A hero among bodies: he passes friends, small foes are pushed out of his way, and only large ones stop him.
func _stride(h: Unit) -> void:
	for team in 2:
		for o in near(h.pos, h.r, team):
			if o == h or o.structure or o.flies or o.inside != 0 or _layer[o.slot] != 1:
				continue
			var away := o.pos - h.pos
			var d := away.length()
			away = away / d if d > 0.01 else Vector2.from_angle(o.slot * 2.4)
			var deep := h.r + o.r - d
			if o.team == h.team:
				if not h.moving and _heft[o.slot] < o.r * o.r * 0.8: # an idle friend makes room where he stops
					_shift(o, o.pos + away * deep * 0.3)
					_px[o.slot] = o.pos
			elif o.r < SMALL and not o.heavy:
				_shift(o, o.pos + away * minf(deep, 0.45))
				_px[o.slot] = o.pos
			else:
				_shift(h, h.pos - away * minf(deep, 0.3))
				_px[h.slot] = h.pos
				if h.moving and _go[h.slot].dot(away) > 0.0:
					_halt[h.slot] = tick
					_foe[h.slot] = tick
					_slip(h.slot, _go[h.slot], -away)


## An idle friend stands in the way of `s`, who still has far to go: he steps aside, to the side he is on already.
func _shoo(s: int, idle: int, way: Vector2, away: Vector2) -> void:
	var t := way.orthogonal()
	if t.dot(away) > 0.0:
		t = -t
	if _push[idle] == Vector2.ZERO:
		_shoved.append(idle)
	_wait[idle] = tick
	_push[idle] += t * 1.5 + way * 0.5
	_yield(s, way, away * (-0.2 * way.dot(away)))


## Somebody comes towards `s`: it sidesteps without stopping.
func _aside(s: int, way: Vector2, away: Vector2) -> void:
	var t := away.orthogonal()
	var side := way.dot(t)
	if _meet[s] >= tick - 10:
		side = _hand[s]
	elif absf(side) < 0.02:
		side = 1.0 # both to the same hand, so that they pass
	t *= signf(side)
	if not free_at(_px[s] + t * 0.8) and _layer[s] == 1:
		t = Vector2.ZERO
	else:
		_hand[s] = signf(side)
		_meet[s] = tick
	if _push[s] == Vector2.ZERO:
		_shoved.append(s)
	_push[s] += t * way.length()


## Somebody stands in the way of `s`, who comes along `way`: from now on it goes along him, on the side it is on already.
func _slip(s: int, way: Vector2, away: Vector2) -> void:
	var t := away.orthogonal()
	var side := way.dot(t)
	if _bump[s] >= tick - 25: # it keeps to a side it once took, or it would go to and fro before a row of them
		side = _hand[s]
	elif _held[s] == tick and _far[s]:
		side = _short_side(s, way) * signf(way.normalized().orthogonal().dot(t) + 0.0001)
	elif absf(side) < 0.02:
		side = 1.0 if s & 1 else -1.0
	t *= signf(side)
	var u := _who[s]
	_bump[s] = tick
	if u != null:
		if not u.flies and not free_at(_px[s] + t * (u.keep + 0.3)): # not into the rock
			t = -t
			side = -side
		_hand[s] = signf(side)
		_round[s] = t
		_off[s] = away
		u.vel = t * way.length()
		u.wake = mini(u.wake, tick + 4)
		_go[s] = u.vel


## Friends who hold stand in the way of `s`, shoulder to shoulder: 1 or -1, on which side of its way the row of them ends sooner.
func _short_side(s: int, way: Vector2) -> float:
	var u := _who[s]
	var across := way.normalized().orthogonal()
	var left := 0.0
	var right := 0.0
	var seen := {}
	var open: Array[Unit] = near(u.pos + way.normalized() * u.r, u.r + 0.3, u.team)
	while not open.is_empty() and seen.size() < 40:
		var o: Unit = open.pop_back()
		if seen.has(o.id) or o == u or o.moving or o.structure or o.flies != u.flies:
			continue
		seen[o.id] = true
		var off := (o.pos - u.pos).dot(across)
		left = maxf(left, off + o.r)
		right = maxf(right, o.r - off)
		open.append_array(near(o.pos, o.r + u.r * 2.0, u.team)) # it does not fit between these two
	return 1.0 if left < right else -1.0


## Somebody slower goes before `s`, or comes from the side: it slows down and keeps beside him.
func _yield(s: int, way: Vector2, much: Vector2) -> void:
	var u := _who[s]
	if u == null:
		return
	_wait[s] = tick
	_lean[s] = much / maxf(u.pace * DT, 0.01)
	u.vel = way + much
	u.wake = mini(u.wake, tick + 5)
	_go[s] = u.vel


## Who of a quarter of all bodies has whom beside it.
func _pair(quarter: int) -> void:
	var pairs := PackedInt32Array()
	var needs := PackedFloat32Array()
	for a in range(quarter, _who.size(), 4):
		var layer := _layer[a]
		if layer == 0 or layer > 2:
			continue
		var p := _px[a]
		var team := _who[a].team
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
								needs.append(need if side == team else -need)
						b = _next[b]
	_pairs[quarter] = pairs
	_needs[quarter] = needs
