extends RefCounted
## The Blight in a mission: buys waves, escorts and guards with a budget that grows by the clock, sends them, keeps them together,
## and has its casters cast. Nobody gets anything beyond the budget. Mixes and growth: data/missions/armies.json.

const Defs := preload("res://sim/defs.gd")
const Sleepers := preload("res://sim/missions/sleepers.gd")
const TICK := Defs.TICK
const WAVE := 0 # goes for the player's houses
const GUARD := 1 # keeps a place
const ESCORT := 2 # walks beside somebody
const GATHER := 3 # goes to a place and keeps it; whoever comes by on rails it goes along with
const PACE := 2.4 # no wave walks faster, so that one can be home before it
const LEASH := 17.0

var armies: Dictionary
var mix := "" # drawn for the whole game
var groups: Array = [] # {k, ids, at, posts, with, angry, loose, to}; a wave may have `aim`: whom it goes for, or `hunt`: it goes where the army is
var halls := 0 # how many bases it began with
var _born := 1 # the number the next group gets, which the minimap knows it by
var army := Vector2.INF # where most of the player's fighters stand, renewed every second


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


func muster(w: RefCounted, k: int, kinds: Array, at: Vector2, wide := 0.9) -> Dictionary:
	var g := {"k": k, "ids": [], "at": at, "posts": {}, "with": 0, "angry": -1, "loose": false, "to": Vector2.INF, "uid": _born}
	_born += 1
	for i in kinds.size():
		var q := at + Vector2.from_angle(i * 2.39996) * wide * sqrt(i)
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


## Groups on their way, as Mission.attacks gives them.
func marching(w: RefCounted) -> Array:
	var out: Array = []
	var usual := maxf(200.0, budget(w, w.tick / (60.0 * TICK)))
	for g: Dictionary in groups:
		if not g.k in [WAVE, ESCORT, GATHER]:
			continue
		var us: Array = g.ids.map(w.unit).filter(func(u: RefCounted) -> bool: return u != null and u.hp > 0.0)
		if us.is_empty():
			continue
		var worth: float = us.reduce(func(a: float, u: RefCounted) -> float: return a + u.d.cost[0], 0.0)
		var to: Vector2 = g.at if g.k == GATHER else w.unit(g.with).pos if g.k == ESCORT and w.unit(g.with) != null else g.to
		out.append({"id": g.uid, "p": _mid(us), "to": to if to != Vector2.INF else _mid(us), "strength": 1 if worth < usual * 0.4 else 2 if worth < usual * 1.1 else 3, "n": us.size(),
			"when": 0.0, "home": g.k == WAVE and not g.has("aim") and not g.has("hunt")})
	return out


## The fighter with most others round him; of many only some are asked.
func _find_army(w: RefCounted) -> void:
	army = Vector2.INF
	var us: Array = w.units.filter(func(u: RefCounted) -> bool: return u.owner < 2 and not u.structure and u.armed and not u.ghost and u.hp > 0.0)
	var most := 0
	for i in range(0, us.size(), maxi(1, us.size() / 12)):
		var n := 0
		for o: RefCounted in us:
			n += int(o.pos.distance_squared_to(us[i].pos) < 100.0)
		if n > most:
			most = n
			army = us[i].pos


func step(w: RefCounted) -> void:
	if w.tick % TICK == 3:
		_find_army(w)
	for i in groups.size():
		if (w.tick + i) % 10 == 0 and not Sleepers.tend(w, groups[i]):
			_lead(w, groups[i])
	if w.tick % 20 == 7:
		groups = groups.filter(func(g: Dictionary) -> bool: return not g.ids.is_empty() or Sleepers.lies(g))


func _lead(w: RefCounted, g: Dictionary) -> void:
	var us: Array = []
	for id: int in g.ids:
		var u: RefCounted = w.unit(id)
		if u != null and u.hp > 0.0 and u.owner == 2:
			us.append(u)
	g.ids = us.map(func(u: RefCounted) -> int: return u.id)
	if us.is_empty() or g.get("led", false): # the mission leads them itself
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
	var moved: bool = g.has("hunt") and army != Vector2.INF and g.to != Vector2.INF and g.to.distance_to(army) > 12.0 and w.tick / 10 % 6 == 0
	if moved: # they turn to where it is now
		idle = us.filter(func(u: RefCounted) -> bool: return u.tgt == 0)
	if not moved and idle.size() * 2 < us.size() and not (w.tick / 10 % 8 == 0 and not idle.is_empty()) or idle.is_empty():
		return
	var goal := _goal(w, g, _mid(idle))
	if goal == Vector2.INF:
		return
	g.to = goal
	if idle.size() == us.size():
		_bind(g, us)
	w.command(2, {"c": "order", "units": idle.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": goal}})


func _goal(w: RefCounted, g: Dictionary, mid: Vector2) -> Vector2:
	if g.has("aim") and w.unit(g.aim) != null:
		return w.unit(g.aim).pos
	if g.has("hunt") and army != Vector2.INF:
		return army
	var best := Vector2.INF
	for h: RefCounted in w._houses:
		if h.owner < 2 and h.hp > 0.0 and (best == Vector2.INF or h.pos.distance_squared_to(mid) < best.distance_squared_to(mid)):
			best = h.pos
	return best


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
		for f: RefCounted in w.near(g.at, g.get("leash", LEASH), 0):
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
