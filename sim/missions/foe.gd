extends RefCounted
## The Blight in a mission: buys waves, escorts and guards with a budget that grows by the clock, sends them, keeps them together,
## and has its casters cast. Nobody gets anything beyond the budget. Mixes and growth: data/missions/armies.json.

const Defs := preload("res://sim/defs.gd")
const TICK := Defs.TICK
const WAVE := 0 # goes for the player's houses
const GUARD := 1 # keeps a place
const ESCORT := 2 # walks beside somebody
const GATHER := 3 # goes to a place and keeps it; whoever comes by on rails it goes along with
const PACE := 2.4 # no wave walks faster, so that one can be home before it
const LEASH := 17.0

var armies: Dictionary
var mix := "" # drawn for the whole game
var groups: Array = [] # {k, ids, at, posts, with, angry, pace}
var halls := 0 # how many bases it began with


func _init(w: RefCounted) -> void:
	armies = Defs.read("res://data/missions/armies.json")
	var names: Array = armies.mixes.keys()
	mix = names[w.rng.randi() % names.size()]


## What a wave is worth now, in ore. A base that fell takes its share of it along.
func budget(w: RefCounted, minute: float) -> float:
	var g: Array = w.mission.d.get("grow", armies.grow) if w.mission != null else armies.grow
	var left := 1.0 if halls == 0 else 1.0 - float(armies.halls) * (1.0 - float(standing(w)) / halls)
	return (g[0] + g[1] * minute + g[2] * minute * minute) * float(w.diff.budget) * left


func standing(w: RefCounted) -> int:
	return w._houses.filter(func(u: RefCounted) -> bool: return u.kind == "blight_hall" and u.hp > 0.0).size()


## Kinds for that much: a share of it at a time, for kinds that are about by that minute. Harder games have them sooner.
func buy(w: RefCounted, points: float, minute: float) -> Array:
	var able: Array = armies.mixes[mix].units.filter(func(q: Array) -> bool: return q[2] <= minute * float(w.diff.tier))
	var out: Array = []
	while points >= 25.0 and out.size() < int(armies.most):
		var fit := able.filter(func(q: Array) -> bool: return Defs.UNITS[q[0]].cost[0] <= points)
		if fit.is_empty():
			break
		var sum: float = fit.reduce(func(a: float, q: Array) -> float: return a + q[1], 0.0)
		var at: float = w.rng.randf() * sum
		for q: Array in fit:
			at -= q[1]
			if at <= 0.0 or q == fit[-1]:
				var cost: float = Defs.UNITS[q[0]].cost[0]
				var share := float(armies.bite)
				while share > 0.0 and points >= cost and out.size() < int(armies.most):
					out.append(q[0])
					points -= cost
					share -= cost
				break
	return out


func muster(w: RefCounted, k: int, kinds: Array, at: Vector2) -> Dictionary:
	var g := {"k": k, "ids": [], "at": at, "posts": {}, "with": 0, "angry": -1, "loose": false}
	for i in kinds.size():
		var q := at + Vector2.from_angle(i * 2.39996) * 0.9 * sqrt(i)
		q = q.clamp(Vector2(3, 3), Vector2(w.size) - Vector2(3, 3))
		var u: RefCounted = w.spawn(kinds[i], 2, q if Defs.UNITS[kinds[i]].air else w.near_free(q))
		g.ids.append(u.id)
		g.posts[u.id] = u.pos
	groups.append(g)
	return g


func wave(w: RefCounted, points: float, minute: float, from: Vector2) -> Dictionary:
	return muster(w, WAVE, buy(w, points, minute), from)


func escort(w: RefCounted, points: float, minute: float, whom: RefCounted, at: Vector2) -> Dictionary:
	var g := muster(w, ESCORT, buy(w, points, minute), at)
	g.with = whom.id
	return g


func guard(w: RefCounted, points: float, minute: float, at: Vector2) -> Dictionary:
	return muster(w, GUARD, buy(w, points, minute), at)


func step(w: RefCounted) -> void:
	for i in groups.size():
		if (w.tick + i) % 10 == 0:
			_lead(w, groups[i])
	if w.tick % 20 == 7:
		groups = groups.filter(func(g: Dictionary) -> bool: return not g.ids.is_empty())


func _lead(w: RefCounted, g: Dictionary) -> void:
	var us: Array = []
	for id: int in g.ids:
		var u: RefCounted = w.unit(id)
		if u != null and u.hp > 0.0 and u.owner == 2:
			us.append(u)
	g.ids = us.map(func(u: RefCounted) -> int: return u.id)
	if us.is_empty():
		return
	for u: RefCounted in us:
		if not u.d.abilities.is_empty():
			_cast(w, u)
	match int(g.k):
		WAVE: _march(w, g, us)
		GUARD: _watch(w, g, us)
		ESCORT: _beside(w, g, us)
		GATHER: _gather(w, g, us)


func _mid(us: Array) -> Vector2:
	return us.reduce(func(a: Vector2, u: RefCounted) -> Vector2: return a + u.pos, Vector2.ZERO) / us.size()


## All at the pace of the slowest, until they meet somebody.
func _march(w: RefCounted, g: Dictionary, us: Array) -> void:
	if not g.loose and us.any(func(u: RefCounted) -> bool: return u.tgt != 0 or w.tick - u.hit_tick < TICK):
		_free(g, us)
	var idle := us.filter(func(u: RefCounted) -> bool: return u.orders.is_empty() and u.tgt == 0)
	if idle.size() * 2 < us.size() and not (w.tick / 10 % 8 == 0 and not idle.is_empty()):
		return
	var mid := _mid(idle)
	var goal: RefCounted = null
	for h: RefCounted in w._houses:
		if h.owner < 2 and h.hp > 0.0 and (goal == null or h.pos.distance_squared_to(mid) < goal.pos.distance_squared_to(mid)):
			goal = h
	if goal == null:
		return
	if idle.size() == us.size():
		_bind(g, us)
	w.command(2, {"c": "order", "units": idle.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": goal.pos}})


func _bind(g: Dictionary, us: Array) -> void:
	var slow: float = us.reduce(func(a: float, u: RefCounted) -> float: return minf(a, u.d.speed), PACE)
	g.loose = false
	for u: RefCounted in us:
		u.in_step = slow
		u.wet = true


func _free(g: Dictionary, us: Array) -> void:
	g.loose = true
	for u: RefCounted in us:
		u.in_step = 0.0
		u.wet = true


## Guards answer all together, and go home when nobody is left near their place. There they mend, as the wild ones do.
func _watch(w: RefCounted, g: Dictionary, us: Array) -> void:
	var hit := us.any(func(u: RefCounted) -> bool: return u.tgt != 0 or w.tick - u.hit_tick < TICK)
	var foe: RefCounted = null
	if hit or g.angry >= 0:
		for f: RefCounted in w.near(g.at, LEASH, 0):
			if not f.odd and not f.ghost and (foe == null or f.pos.distance_squared_to(g.at) < foe.pos.distance_squared_to(g.at)):
				foe = f
	if foe != null:
		g.angry = w.tick
		var idle := us.filter(func(u: RefCounted) -> bool: return u.tgt == 0 and (u.orders.is_empty() or u.orders[0].t == "move"))
		if not idle.is_empty():
			w.command(2, {"c": "order", "units": idle.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": foe.pos}})
	elif g.angry >= 0 and w.tick - g.angry > 3 * TICK:
		g.angry = -1
		for u: RefCounted in us:
			u.tgt = 0
			u.orders = [{"t": "move", "p": g.posts[u.id]}]
			u.wake = 0
	elif g.angry < 0 and w.tick % 20 < 10:
		for u: RefCounted in us:
			if u.orders.is_empty() and w.tick - u.hit_tick > 5 * TICK:
				u.hp = minf(u.hp_max, u.hp + u.hp_max * 0.01)


## To its place; there it is a guard, until a train comes by.
func _gather(w: RefCounted, g: Dictionary, us: Array) -> void:
	if not g.loose and us.any(func(u: RefCounted) -> bool: return u.tgt != 0 or w.tick - u.hit_tick < TICK):
		_free(g, us)
	var idle := us.filter(func(u: RefCounted) -> bool: return u.orders.is_empty() and u.tgt == 0)
	if idle.size() * 2 < us.size():
		return
	if _mid(us).distance_to(g.at) > 6.0:
		if idle.size() == us.size():
			_bind(g, us)
		w.command(2, {"c": "order", "units": idle.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": g.at}})
		return
	_free(g, us)
	g.k = GUARD
	for u: RefCounted in us:
		g.posts[u.id] = u.pos


## Those who wait beside a track go along with whoever rolls by.
func join(w: RefCounted, lead: RefCounted) -> void:
	for g: Dictionary in groups:
		if g.get("waits", false) and g.k == GUARD and g.angry < 0 and lead.pos.distance_to(g.at) < 12.0:
			g.k = ESCORT
			g.with = lead.id
			g.erase("waits")


## Beside somebody until he falls; then for the houses.
func _beside(w: RefCounted, g: Dictionary, us: Array) -> void:
	var lead: RefCounted = w.unit(g.with)
	if lead == null or lead.hp <= 0.0:
		g.k = WAVE
		return
	for u: RefCounted in us:
		if u.orders.is_empty() and u.pos.distance_to(lead.pos) > 3.5:
			u.orders = [{"t": "amove", "p": lead.pos, "u": lead.id}]
			u.wake = 0


## Casters cast where most stand together, at the least three of them or a hero.
func _cast(w: RefCounted, u: RefCounted) -> void:
	if not "storm_hex" in u.d.abilities or w.cast_error(u, "storm_hex") != "":
		return
	var best := Vector2.INF
	var most := 2
	var there: Array = w.near(u.pos, w.range_of(u, "storm_hex") + 1.0, 0).filter(func(f: RefCounted) -> bool: return not f.structure and not f.odd and not f.ghost)
	for f: RefCounted in there:
		var n := there.filter(func(o: RefCounted) -> bool: return o.pos.distance_squared_to(f.pos) < 4.0).size()
		if n > most:
			most = n
			best = f.pos
	if best != Vector2.INF:
		u.orders.push_front({"t": "cast", "a": "storm_hex", "p": best})
		u.wake = 0
