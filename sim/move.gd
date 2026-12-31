extends "res://sim/state.gd"
## Walking and flying, and making room.

const PATHS := 14 # looked for in one tick at most

var _paths_left := PATHS
var _close: Array = []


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


## Whether one can walk straight from a to b.
func clear_way(a: Vector2, b: Vector2) -> bool:
	var n := ceili(a.distance_to(b) * 2.5)
	var side := (b - a).normalized().orthogonal() * 0.35
	for i in range(1, n + 1):
		var p := a.lerp(b, float(i) / n)
		if not free_at(p + side) or not free_at(p - side):
			return false
	return true


## A step towards `dest`; true once it is within `near_by` of it.
func go(u: Unit, dest: Vector2, near_by := 0.15) -> bool:
	var to := dest - u.pos
	var dist := to.length()
	if dist <= maxf(near_by, 0.1):
		u.moving = false
		return true
	if u.rooted or u.stunned or u.d.speed <= 0.0 or u.d.has("rooted"):
		return false
	var aim := dest
	if not u.air and not u.d.has("cliff"):
		if u.path_to.distance_squared_to(dest) > 1.0 or (u.path_i >= u.path.size() and dist > 1.5 and not clear_way(u.pos, dest)):
			if _paths_left > 0:
				_paths_left -= 1
				_find(u, dest)
		if u.path_i < u.path.size():
			aim = u.path[u.path_i]
			while u.path_i < u.path.size() - 1 and (u.pos.distance_squared_to(aim) < 0.36 or ((tick + u.id) % 6 == 0 and clear_way(u.pos, u.path[u.path_i + 1]))):
				u.path_i += 1
				aim = u.path[u.path_i]
	var step := speed_of(u) * DT
	var dir := (aim - u.pos).normalized()
	var next := u.pos + dir * minf(step, u.pos.distance_to(aim))
	_shift(u, next)
	u.face = dir.angle()
	u.moving = true
	if (tick + u.id) % 10 == 0:
		if u.pos.distance_to(u.stuck_at) < step * 10 * 0.25:
			u.stuck += 1
			if u.stuck >= 2 and dist < 3.5:
				u.stuck = 0
				u.moving = false
				return true
			if u.stuck >= 3:
				u.stuck = 0
				u.path_to = Vector2.INF
		else:
			u.stuck = 0
		u.stuck_at = u.pos
	return false


func _find(u: Unit, dest: Vector2) -> void:
	u.path_to = dest
	u.path_i = 0
	if clear_way(u.pos, dest):
		u.path = PackedVector2Array([dest])
		return
	var a := Vector2i(near_free(u.pos).floor())
	var b := Vector2i(near_free(dest, 20).floor())
	u.path = astar.get_point_path(a, b, true)
	if not u.path.is_empty() and Vector2i(u.path[-1].floor()) == Vector2i(dest.floor()):
		u.path[-1] = dest
	if u.path.size() > 1:
		u.path_i = 1


## Moves a body as far as walls let it, along them if need be.
func _shift(u: Unit, to: Vector2) -> void:
	to = to.clamp(Vector2(0.3, 0.3), Vector2(size) - Vector2(0.3, 0.3))
	if u.air:
		u.pos = to
	elif u.d.has("cliff"):
		u.pos = to
	elif free_at(to) or not free_at(u.pos):
		u.pos = to
	elif free_at(Vector2(to.x, u.pos.y)):
		u.pos.x = to.x
	elif free_at(Vector2(u.pos.x, to.y)):
		u.pos.y = to.y
	else:
		u.path_to = Vector2.INF


## Bodies on one another push apart; who stands in a fight yields least.
func _part() -> void:
	for u in units:
		if u.structure or u.inside != 0 or u.d.has("rail") or u.d.has("ghost") or u.hidden > 0.0 or u.lifted:
			continue
		if not u.moving and (tick + u.id) % 3 != 0:
			continue
		if _soft(u):
			continue
		var push := Vector2.ZERO
		var span := u.r + 1.1
		var x0 := clampi(int(u.pos.x - span) / BUCKET, 0, _bw - 1)
		var x1 := clampi(int(u.pos.x + span) / BUCKET, 0, _bw - 1)
		var y0 := clampi(int(u.pos.y - span) / BUCKET, 0, _bh - 1)
		var y1 := clampi(int(u.pos.y + span) / BUCKET, 0, _bh - 1)
		_close.clear()
		for y in range(y0, y1 + 1):
			for x in range(x0, x1 + 1):
				_close.append_array(_buckets[0][x + y * _bw])
				_close.append_array(_buckets[1][x + y * _bw])
		for o: Unit in _close:
			if o == u or o.air != u.air or o.structure or o.d.has("ghost") or _soft(o):
				continue
			var need := (u.r + o.r) * (0.95 if not u.air else 0.8)
			var away := u.pos - o.pos
			var d2 := away.length_squared()
			if d2 >= need * need:
				continue
			var d := sqrt(d2)
			if d < 0.01:
				away = Vector2.from_angle(u.id * 2.4)
				d = 0.01
			var mine := _weight(u)
			var share := _weight(o) / (mine + _weight(o))
			push += away / maxf(d, 0.01) * (need - d) * share
		if push != Vector2.ZERO:
			_shift(u, u.pos + push.limit_length(0.25))


func _soft(u: Unit) -> bool:
	return u.d.has("worker") and not u.orders.is_empty() and u.orders[0].t in ["gather", "build"]


func _weight(u: Unit) -> float:
	var w := u.r * u.r
	if u.d.has("rooted") or u.d.has("rail"):
		return w * 50.0
	if not u.moving and tick - u.fire_tick < TICK * 2:
		return w * 6.0
	return w * (1.0 if u.moving else 0.7)
