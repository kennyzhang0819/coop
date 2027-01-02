extends RefCounted
## Strongholds of the Blight: a hedge, guns behind it, a crowd in squads, mortars that outrange, and a grub hole that sends a new body for
## each that fell. What is broken stays broken, what was taken stays taken. Numbers: data/missions/holds.json, docs/strongholds.md.

const Defs := preload("res://sim/defs.gd")
const Foe := preload("res://sim/missions/foe.gd")
const Sleepers := preload("res://sim/missions/sleepers.gd")
const TICK := Defs.TICK

var d: Dictionary
var all: Array = [] # {id, name, size, tier, at, r, face, guns, houses, hedge, squads: [{g, fell: kinds to come again, kinds: id -> kind, slept}], boss: his id or 0, most, again, seen, taken, hot}
var guns: Array = [] # [id of a mortar, tick it is ready again]


func _init() -> void:
	d = Defs.read("res://data/missions/holds.json")


## Puts one up. `face`: where its front looks, or INF: along the way to the player's start.
func add(w: RefCounted, name: String, size: String, tier: int, at: Vector2, face := INF) -> Dictionary:
	var s: Dictionary = d.sizes[size]
	if face == INF:
		face = _front(w, at)
	var h := {"id": 0, "name": name, "size": size, "tier": tier, "at": at, "r": float(s.r), "face": face, "guns": [], "houses": [], "hedge": [], "squads": [], "road": "", "boss": 0, "most": 0, "again": 0, "seen": false, "taken": false, "hot": -999}
	_clear_camps(w, at, h.r + 5.0)
	for q: Array in s.houses + w.mission.d.get("hold_houses", {}).get(size, []):
		_put(w, h.houses, q, h)
	var share: float = d.guns[w.difficulty]
	for i: int in s.guns.size():
		if share >= 1.0 or floorf((i + 1) * share) > floorf(i * share):
			var u := _put(w, h.guns, s.guns[i], h)
			if u != null and u.d.has("siege"):
				guns.append([u.id, w.tick + 20 + w.rng.randi() % 80])
	for q: Array in s.hedge:
		_wall(w, h, place(h, q[0], q[1]))
	if not h.hedge.is_empty() and not _passes(w, at): # it may narrow the way, never shut it
		for id: int in h.hedge:
			w.gone(w.unit(id))
			w.block(w.plot("blight_hedge", w.unit(id).pos), false)
		h.hedge.clear()
	var kinds := crowd(w, size, tier)
	h.most = kinds.size()
	h.again = int(h.most * float(d.again.share))
	var i := 0
	for q: Array in s.squads:
		var n: int = mini(kinds.size() - i, ceili(h.most * float(q[2])))
		var g: Dictionary = w.mission.foe.muster(w, Foe.GUARD, kinds.slice(i, i + n), w.near_free(place(h, q[0], q[1])), 1.25)
		g["leash"] = float(d.leash)
		g["sleeps"] = true
		i += n
		var of := {}
		for id: int in g.ids:
			w.unit(id).face = face
			of[id] = w.unit(id).kind
		h.squads.append({"g": g, "fell": [], "kinds": of, "slept": false})
	h.id = (h.houses + h.guns)[0]
	all.append(h)
	return h


## Somebody with a name lives in it; it is not taken before he is dead.
func give_boss(w: RefCounted, h: Dictionary, kind: String, hp := 1.0) -> RefCounted:
	var u: RefCounted = w.spawn(kind, 2, w.near_free(place(h, 2.0, 0.0)))
	u.hp_max *= hp
	u.hp = u.hp_max
	u.face = h.face
	u.tag = "boss"
	h.boss = u.id
	w.mission.bosses.add(w, u, false)
	w.mission.foe.groups.append({"k": Foe.GUARD, "ids": [u.id], "at": h.at, "posts": {u.id: u.pos}, "with": 0, "angry": -1, "loose": false, "to": Vector2.INF, "uid": -u.id, "leash": h.r + 4.0})
	return u


static func place(h: Dictionary, x: float, y: float) -> Vector2:
	return h.at + Vector2(x, y).rotated(h.face)


## Kinds of the crowd: small ones first, the captains last, so that they stand behind.
func crowd(w: RefCounted, size: String, tier: int) -> Array:
	var n: int = roundi(float(d.sizes[size].bodies) * float(d.bodies[w.difficulty]) * float(w.mission.d.get("hold_bodies", 1.0)) * w.waves)
	var of: Array = d.tiers[clampi(tier, 1, 5) - 1][w.mission.foe.mix]
	var sum: float = of.reduce(func(a: float, q: Array) -> float: return a + q[1], 0.0)
	var out: Array = []
	for q: Array in of:
		for i in roundi(n * float(q[1]) / sum):
			out.append(q[0])
	out.append_array(d.captains.get(size, {}).get(str(tier), []))
	return out


## Toward the player, by the way one walks.
func _front(w: RefCounted, at: Vector2) -> float:
	var home := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	var p: PackedVector2Array = w.astar.get_point_path(Vector2i(w.near_free(at).floor()), Vector2i(w.near_free(home + Vector2(0, 5)).floor()))
	var q := p[mini(p.size() - 1, 16)] if p.size() > 1 else home
	return (q - at).angle()


func _put(w: RefCounted, into: Array, q: Array, h: Dictionary) -> RefCounted:
	var u: RefCounted = w.mission.stand(w, q[0], place(h, q[1], q[2]))
	if u != null:
		u.face = h.face
		into.append(u.id)
	return u


func _wall(w: RefCounted, h: Dictionary, at: Vector2) -> void:
	var p: Vector2 = w.on_grid("blight_hedge", at)
	var r: Rect2i = w.plot("blight_hedge", p)
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			if not w.inside_map(Vector2i(x, y)) or w.blocked[x + y * w.size.x] != 0 or not w.land[x + y * w.size.x] in [1, 2]:
				return
	var u: RefCounted = w.spawn("blight_hedge", 2, p)
	u.face = h.face
	h.hedge.append(u.id)


## Whether the largest bodies still get from the player's start to there.
func _passes(w: RefCounted, at: Vector2) -> bool:
	var home := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	return w.reachable(w.near_free(home + Vector2(0, 5)), at, 2).distance_to(at) < 5.0


## The wild ones do not live where the Blight has dug in.
func _clear_camps(w: RefCounted, at: Vector2, r: float) -> void:
	for c: Dictionary in w.camps.duplicate():
		if c.at.distance_to(at) < r:
			for id: int in c.ids:
				if w.unit(id) != null:
					w.gone(w.unit(id))
			w.camps.erase(c)


func step(w: RefCounted) -> void:
	for q: Array in guns:
		if w.tick >= q[1]:
			_shell(w, q)
	if w.tick % TICK == 11:
		guns = guns.filter(func(q: Array) -> bool: return w.unit(q[0]) != null)
		for h: Dictionary in all:
			if not h.taken:
				_keep(w, h)


## A mortar marks where it will fall, as the bosses do.
func _shell(w: RefCounted, q: Array) -> void:
	var u: RefCounted = w.unit(q[0])
	if u == null or u.hp <= 0.0:
		return
	q[1] = w.tick + 10
	if u.stunned or not w._warned(1, u.pos): # nobody anywhere near
		return
	var a: Dictionary = u.d.siege
	var there: Array = w.near(u.pos, float(a.reach), 0).filter(func(f: RefCounted) -> bool: return not f.air and not f.odd and not f.ghost and f.pos.distance_to(u.pos) > float(a.least))
	if there.is_empty():
		return
	var to: Vector2 = w.mission.bosses._thick(there, a.r)
	w.mission.bosses.mark(w, u, to, a)
	u.face = (to - u.pos).angle()
	u.fire_tick = w.tick
	w.emit("act", u.pos, {"u": u.id, "i": 0, "to": to, "wait": a.wait})
	q[1] = w.tick + Defs.ticks(a.every) + w.rng.randi() % 20


func _keep(w: RefCounted, h: Dictionary) -> void:
	var stands := func(id: int) -> bool: return w.unit(id) != null and w.unit(id).hp > 0.0
	h.guns = h.guns.filter(stands)
	h.houses = h.houses.filter(stands)
	h.hedge = h.hedge.filter(stands)
	var holes: Array = h.houses.map(w.unit).filter(func(u: RefCounted) -> bool: return u.kind == "grub_hole")
	var alive := 0
	for s: Dictionary in h.squads:
		if Sleepers.lies(s.g):
			s.slept = true
			alive += Sleepers.count(s.g)
			continue
		if s.slept: # they woke with new numbers
			s.slept = false
			s.kinds = {}
			for id: int in s.g.ids:
				if w.unit(id) != null:
					s.kinds[id] = w.unit(id).kind
		for id: int in s.kinds.keys():
			if not stands.call(id):
				s.fell.append(s.kinds[id])
				s.kinds.erase(id)
		alive += s.kinds.size()
		if s.g.angry >= 0:
			h.hot = w.tick
	if (h.guns + h.houses).any(func(id: int) -> bool: return w.unit(id).hit_tick > 0 and w.tick - w.unit(id).hit_tick < 6 * TICK):
		h.hot = w.tick
	if not h.seen and (w.seen_at(h.at) or w.tick - h.hot < TICK * 2):
		h.seen = true
	var boss: RefCounted = w.unit(h.boss)
	if boss != null:
		if w.tick - boss.hit_tick < 6 * TICK and boss.hit_tick > 0:
			h.hot = w.tick
		for b: Dictionary in w.mission.bosses.all:
			if b.id == h.boss:
				b.active = w.tick - h.hot < 6 * TICK
	if boss == null and h.guns.is_empty() and h.houses.is_empty() and alive <= h.most * float(d.left):
		_take(w, h)
	elif not holes.is_empty() and h.again > 0 and w.tick / TICK % int(d.again.every) == 0:
		_replace(w, h, holes[0])


## One of each squad comes again, out of the hole.
func _replace(w: RefCounted, h: Dictionary, hole: RefCounted) -> void:
	for s: Dictionary in h.squads:
		if s.fell.is_empty() or h.again <= 0 or s.slept:
			continue
		var kind: String = s.fell.pop_front()
		if Defs.UNITS[kind].cost[0] > 300: # a captain falls once
			continue
		var u: RefCounted = w.spawn(kind, 2, w.near_free(hole.pos + Vector2(2.0, 0).rotated(h.face)))
		h.again -= 1
		var g: Dictionary = s.g
		if not w.mission.foe.groups.any(func(q: Dictionary) -> bool: return is_same(q, g)): # all of them had fallen
			g.ids = []
			g.angry = -1
			w.mission.foe.groups.append(g)
		g.ids.append(u.id)
		g.posts[u.id] = w.near_free(g.at + Vector2.from_angle(u.id * 2.39996) * (1.0 + u.id % 3))
		u.orders = [{"t": "move", "p": g.posts[u.id]}]
		s.kinds[u.id] = kind


func _take(w: RefCounted, h: Dictionary) -> void:
	if h.taken:
		return
	h.taken = true
	h.seen = true
	for id: int in h.hedge:
		if w.unit(id) != null:
			w.kill(w.unit(id), null)
	var pays: Array = w.mission.d.get("hold_pays", {}).get(h.size, d.sizes[h.size].pays)
	w.mission.pay(w, pays)
	w.mission.say(w, "%s: taken, +%d ore, +%d oil" % [_titled(h), pays[0], pays[1]], "nest", h.at)
	w.emit("held", h.at, {"id": h.id, "name": h.name, "size": h.size, "n": taken()})
	w.mission.held(w, h)


static func _titled(h: Dictionary) -> String:
	return h.name.left(1).to_upper() + h.name.substr(1)


## How much of a wave still comes by a road: each stronghold taken on it makes it weaker, at most by half.
func road_left(road: String) -> float:
	var on: Array = all.filter(func(h: Dictionary) -> bool: return h.road == road and road != "")
	if on.is_empty():
		return 1.0
	return 1.0 - 0.5 * on.filter(func(h: Dictionary) -> bool: return h.taken).size() / float(on.size())


func taken() -> int:
	return all.filter(func(h: Dictionary) -> bool: return h.taken).size()


func told(w: RefCounted) -> Array:
	var out: Array = []
	for h: Dictionary in all:
		if h.seen:
			var n: int = h.squads.reduce(func(a: int, s: Dictionary) -> int: return a + (Sleepers.count(s.g) if s.slept else s.kinds.size()), 0)
			var s: Dictionary = d.sizes[h.size]
			out.append({"id": h.id, "name": _titled(h), "p": h.at, "kind": "place", "size": h.size, "alive": not h.taken, "active": not h.taken and w.tick - h.hot < 6 * TICK,
				"life": 0.0 if h.taken else clampf((h.guns.size() + h.houses.size() + n * 0.5) / (s.guns.size() + s.houses.size() + h.most * 0.5), 0.02, 1.0)})
	return out


func print_of() -> Array:
	return [all.map(func(h: Dictionary) -> Array: return [h.taken, h.again, h.guns.size()]), guns]
