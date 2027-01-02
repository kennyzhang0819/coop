extends "res://sim/missions/heroes.gd"
## Last Stand (docs/stand.md): a fortress held by allies who fight by themselves, three roads on which the enemy comes, and time. All of
## the fortress is owner 1; the hero and his own are owner 0 and not made here.

const Elites := preload("res://sim/missions/elites.gd")
const RINGS: Array[String] = ["", "outer", "inner", "keep"]
const ROADS: Array[String] = ["north", "west", "east"]

var keep := 0
var sides := {} # name -> {out, at, inner, state: 0 outer ring holds, 1 inner, 2 none, told}
var walls: Array = [] # {id, ring, side, gate, told}
var posts: Array = [] # {id, kind, side, ring, at}: who stands where; a post whose unit is dead can be filled again
var elites := Elites.new()
var stats := {"elites": 0, "bosses": 0, "most": 0}
var told: Array = [] # [second, what fell], for tools and the last page
var _order: Array = [] # of the roads, drawn by the seed
var _way := {} # enemy -> side
var _column := {} # side -> the group of this half minute: one dot on the minimap
var _owed := 0.0
var _turn := 0
var _elite := 0
var _boss := 0
var _wave := 0


func _begin(w: RefCounted) -> void:
	elites.d = d.traits
	_order = ROADS.duplicate()
	for i in 2:
		var j: int = i + w.rng.randi() % (3 - i)
		var q: Variant = _order[i]
		_order[i] = _order[j]
		_order[j] = q
	var mid := _middle(w)
	var k: RefCounted = w.spawn(d.keep.kind, 1, mid)
	k.hp_max = float(d.keep.hp)
	k.hp = k.hp_max
	k.tag = "keep"
	k.born = -30 * TICK
	keep = k.id
	for q: Dictionary in w.map.walls:
		var u: RefCounted = w.spawn(q.kind, 1, Vector2(q.at[0], q.at[1]))
		u.hp_max = float(d.walls[q.ring]["gate" if q.get("gate", false) else "wall"])
		u.hp = u.hp_max
		u.born = -30 * TICK
		walls.append({"id": u.id, "ring": RINGS.find(q.ring), "side": q.side, "gate": q.get("gate", false), "told": 0})
	for s: String in ROADS:
		var p := _gate(w, s, 1)
		sides[s] = {"at": p, "inner": _gate(w, s, 2), "out": _axis(p - mid), "state": 0, "told": {}}
		for ring: int in [1, 2]:
			for q: Array in d.posts[RINGS[ring]]:
				_post(w, q[0], s, ring, _spot(s, ring, q[1], q[2]))
	for q: Array in d.court:
		_post(w, q[0], "", 3, mid + Vector2(q[1], q[2]))
	super(w)
	say(w, "%s: the enemy is on the road" % d.name, "start", mid)


func rise_at(w: RefCounted) -> Vector2:
	return _middle(w) + Vector2(0, 6.5)


## Where the three roads end.
static func _middle(w: RefCounted) -> Vector2:
	for q: Dictionary in w.map.places:
		if q.kind == "keep":
			return Vector2(q.at[0], q.at[1])
	return Vector2(w.size) / 2.0


static func _gate(w: RefCounted, side: String, ring: int) -> Vector2:
	for q: Dictionary in w.map.gates:
		if q.side == side and int(q.ring) == ring:
			return Vector2(q.at[0], q.at[1])
	return Vector2.ZERO


static func _axis(v: Vector2) -> Vector2:
	return Vector2(signf(v.x), 0) if absf(v.x) > absf(v.y) else Vector2(0, signf(v.y))


## Beside a gate: so far along the wall, so far in (negative: outside).
func _spot(side: String, ring: int, along: float, back: float) -> Vector2:
	var s: Dictionary = sides[side]
	return (s.at if ring == 1 else s.inner) - s.out * back + s.out.orthogonal() * along


func _post(w: RefCounted, kind: String, side: String, ring: int, p: Vector2) -> void:
	var q := {"id": 0, "kind": kind, "side": side, "ring": ring, "at": p}
	posts.append(q)
	_man(w, q, p)


func _man(w: RefCounted, q: Dictionary, from: Vector2) -> void:
	var house: bool = Defs.UNITS[q.kind].has("structure")
	var u: RefCounted = w.spawn(q.kind, 1, w.on_grid(q.kind, q.at) if house else w.near_free(from))
	u.born = -30 * TICK if from == q.at else w.tick
	q.id = u.id
	if q.side != "":
		u.face = sides[q.side].out.angle()
	if from != q.at:
		u.orders = [{"t": "amove", "p": q.at}]
	u.home = q.at


func alive(w: RefCounted, id: int) -> bool:
	return id != 0 and w.unit(id) != null and w.unit(id).hp > 0.0


# --- what comes ---

func _step(w: RefCounted) -> void:
	super(w)
	for q: Array in elites.step(w):
		_send(w, q[1], _way.get(q[0].id, _order[0]))
	if w.tick % 10 == 4:
		_lead(w)


func _now(w: RefCounted) -> Array:
	var s: float = w.tick / float(TICK)
	var now: Array = d.swarm[0]
	for q: Array in d.swarm:
		if float(q[0]) <= s:
			now = q
	return now


## Bodies a minute, from one line of `swarm` to the next; less in the quiet before some bosses, in waves of `beat` seconds.
func rate(w: RefCounted) -> float:
	var s: float = w.tick / float(TICK)
	var a: Array = d.swarm[0]
	var b: Array = d.swarm[-1]
	for q: Array in d.swarm:
		if float(q[0]) <= s:
			a = q
	for q: Array in d.swarm:
		if float(q[0]) > s:
			b = q
			break
	var n: float = a[1] if b[0] <= a[0] else lerpf(a[1], b[1], (s - a[0]) / float(b[0] - a[0]))
	for q: Array in d.quiet:
		if s >= float(q[0]) and s < float(q[1]):
			n *= float(q[2])
	return n * float(d.rate[w.difficulty]) * w.waves * (1.6 if fmod(s, d.beat) < float(d.beat) * 0.5 else 0.4)


func _second(w: RefCounted) -> void:
	super(w)
	var s: int = w.tick / TICK
	var them: int = w.units.reduce(func(n: int, u: RefCounted) -> int: return n + int(u.owner == 2), 0)
	stats.most = maxi(stats.most, them)
	var now := _now(w)
	if s % int(d.beat) == 1:
		_wave += 1
		_column.clear()
		w.emit("wave", Vector2.ZERO, {"n": _wave, "roads": _order.slice(0, int(now[2]))})
	_owed += rate(w) / 60.0
	if _owed >= 4.0:
		var side: String = _order[_turn % int(now[2])]
		_turn += 1
		while _owed >= 1.0:
			_owed -= 1.0
			if them < int(d.most):
				_send(w, _come(w, _pick(w, now[3]), side), side)
				them += 1
	if s >= int(d.elites.first) and s >= _elite and not _still_quiet(s):
		_elite = s + int(lerpf(d.elites.every[0], d.elites.every[1], clampf(s / 1140.0, 0.0, 1.0)))
		var side: String = _order[w.rng.randi() % int(now[2])]
		for i in 1 if s < int(d.elites.packs) else 3:
			var names: Array = d.traits.keys().filter(func(k: String) -> bool: return d.traits[k] is Dictionary)
			var t: String = names[w.rng.randi() % names.size()]
			var u := _come(w, _pick(w, d.traits[t]["of"]), side)
			elites.add(w, u, t)
			_send(w, u, side)
	if _boss < d.bosses.size():
		var b: Dictionary = d.bosses[_boss]
		if s == int(b.at) - int(d.warn):
			say(w, "%s comes in %d seconds, on the %s road. %s" % [Defs.UNITS[b.k].name, int(d.warn), _road(b), b.says], "boss", _gate_in(w, _road(b)), true)
			w.emit("goals", Vector2.ZERO)
		if s >= int(b.at):
			_boss += 1
			var u := _come(w, b.k, _road(b))
			u.hp_max = float(b.hp) * float(d.boss_hp[w.difficulty])
			u.hp = u.hp_max
			u.tag = "boss"
			bosses.add(w, u)["goal"] = b.goal
			_send(w, u, _road(b))
			w.emit("boss", u.pos, {"u": u.id, "name": u.d.name})
			w.emit("goals", Vector2.ZERO)
	_drive(w)
	_hold(w, s)


func _road(b: Dictionary) -> String:
	return _order[int(b.road)]


func _still_quiet(s: int) -> bool:
	return d.quiet.any(func(q: Array) -> bool: return s >= int(q[0]) and s < int(q[1]))


func _pick(w: RefCounted, of: Dictionary) -> String:
	var sum := 0.0
	for k: String in of:
		sum += of[k]
	var x: float = w.rng.randf() * sum
	for k: String in of:
		x -= of[k]
		if x <= 0.0:
			return k
	return of.keys()[0]


func _gate_in(w: RefCounted, side: String) -> Vector2:
	for q: Dictionary in w.map.roads:
		if side in q.name:
			return Vector2(q.line[0][0], q.line[0][1])
	return Vector2.ZERO


func _come(w: RefCounted, kind: String, side: String) -> RefCounted:
	var p := _gate_in(w, side) + Vector2.from_angle(w.rng.randf() * TAU) * 5.0 * sqrt(w.rng.randf())
	return w.spawn(kind, 2, w.near_free(p))


func _send(w: RefCounted, u: RefCounted, side: String) -> void:
	_way[u.id] = side
	if u.tag != "boss":
		if not _column.has(side):
			_column[side] = {"k": Foe.WAVE, "ids": [], "at": u.pos, "posts": {}, "with": 0, "angry": -1, "loose": true, "to": _middle(w), "uid": 10000 + _wave * 4 + ROADS.find(side), "led": true}
			foe.groups.append(_column[side])
		_column[side].ids.append(u.id)
	_tell(w, u)


# --- where they go ---

## Twice a second a quarter of those who have nothing to do.
func _lead(w: RefCounted) -> void:
	var part: int = w.tick / 10 % 4
	for u: RefCounted in w.units:
		if u.owner == 2 and u.tag != "boss" and u.id % 4 == part and u.tgt == 0 and u.hp > 0.0 and (u.orders.is_empty() or not u.moving) and u.armed:
			_tell(w, u)


## The gate of its road, then the inner one, then the keep. Who stands before a closed gate hits it.
func _tell(w: RefCounted, u: RefCounted) -> void:
	if not _way.has(u.id):
		_way[u.id] = _nearest_side(u.pos)
	var s: Dictionary = sides[_way[u.id]]
	var to: RefCounted = null
	if s.state < 2:
		to = _piece(w, _way[u.id], s.state + 1, u.pos)
	if to == null:
		to = w.unit(keep)
	if to == null:
		return
	var near: bool = w.gap(u, to) < 7.0
	u.orders = [{"t": "attack", "u": to.id} if near and u.w_house >= 0 else {"t": "amove", "p": to.pos}]
	u.wake = 0


## A boss lets nobody lead him off: he goes for what he came for, and when that is gone for what the others go for.
func _drive(w: RefCounted) -> void:
	for b: Dictionary in bosses.all.duplicate():
		var u: RefCounted = w.unit(b.id)
		if u == null or u.hp <= 0.0 or w.tick < b.held:
			continue
		var side: Dictionary = sides[_way[u.id]]
		var to: RefCounted = null
		if b.goal == "mortars":
			for q: Dictionary in posts:
				if q.kind in d.mortars and alive(w, q.id) and (to == null or w.unit(q.id).pos.distance_to(u.pos) < to.pos.distance_to(u.pos)):
					to = w.unit(q.id)
		if to == null and side.state < 2:
			to = _piece(w, _way[u.id], side.state + 1, u.pos)
		if to == null:
			to = w.unit(keep)
		if to == null or b.d.has("back") and w.gap(u, to) < float(b.d.back): # who stays behind the others does so here too
			continue
		if b.d.has("burst") and to.id != keep and w.gap(u, to) < 1.0:
			_burst(w, u, to)
		elif u.orders.is_empty() or u.orders[0].get("u", 0) != to.id:
			u.tgt = 0
			u.orders = [{"t": "attack", "u": to.id}] if not b.d.has("back") else [{"t": "amove", "p": to.pos}]
			u.wake = 0


## He has come to the gate, and goes off there.
func _burst(w: RefCounted, u: RefCounted, gate: RefCounted) -> void:
	w.emit("boom", u.pos, {"r": 4.5, "tone": "leaf"})
	w.hurt(gate, float(d.ram), u)
	w.kill(u, null)


func _nearest_side(p: Vector2) -> String:
	var best: String = ROADS[0]
	for s: String in ROADS:
		if p.distance_to(sides[s].at) < p.distance_to(sides[best].at):
			best = s
	return best


func _piece(w: RefCounted, side: String, ring: int, p: Vector2) -> RefCounted:
	var best: RefCounted = null
	for q: Dictionary in walls:
		if q.gate and q.ring == ring and q.side == side and alive(w, q.id) and (best == null or w.unit(q.id).pos.distance_to(p) < best.pos.distance_to(p)):
			best = w.unit(q.id)
	return best


# --- the fortress ---

func life(w: RefCounted, side: String, ring: int) -> float:
	var us: Array = walls.filter(func(q: Dictionary) -> bool: return q.gate and q.ring == ring and q.side == side)
	var all := 0.0
	for q: Dictionary in us:
		if not alive(w, q.id):
			return 0.0 # one wing open is a gate open
		all += w.unit(q.id).hp / w.unit(q.id).hp_max
	return all / maxf(1.0, us.size())


func _hold(w: RefCounted, s: int) -> void:
	for q: Dictionary in walls:
		var u: RefCounted = w.unit(q.id)
		if u != null and u.hp > 0.0 and u.hp < u.hp_max and w.tick - u.hit_tick > Defs.ticks(d.mend.rest):
			u.hp = minf(u.hp_max, u.hp + u.hp_max * float(d.mend.share))
	for name: String in ROADS:
		var side: Dictionary = sides[name]
		if side.state > 1:
			continue
		var ring: int = side.state + 1
		var left := life(w, name, ring)
		var at_: Vector2 = side.at if ring == 1 else side.inner
		if left <= 0.0:
			side.state += 1
			_fell(w, s, name, ring, at_)
		elif left < 0.5 and not side.told.has(ring):
			side.told[ring] = true
			w.emit("cracks", at_, {"id": name, "ring": ring})
			say(w, "%s is cracking" % _named(name, ring), "gate", at_, true)
	if s % 2 == 0:
		_fall_back(w)


func _named(side: String, ring: int) -> String:
	return "The %s%s gate" % ["inner " if ring == 2 else "", side]


func _fell(w: RefCounted, s: int, side: String, ring: int, p: Vector2) -> void:
	for q: Dictionary in walls: # the other wing goes with it
		if q.gate and q.ring == ring and q.side == side and alive(w, q.id):
			w.kill(w.unit(q.id), null)
	told.append([s, _named(side, ring).to_lower()])
	w.emit("breaks", p, {"id": side, "ring": ring})
	say(w, "%s is broken" % _named(side, ring), "gate", p, true)
	for id: int in _way: # on, to the next
		if _way[id] == side and alive(w, id) and not w.unit(id).orders.is_empty():
			w.unit(id).orders.clear()
			w.unit(id).wake = 0
	var n: int = ROADS.filter(func(r: String) -> bool: return sides[r].state >= ring).size()
	if n == 3:
		told.append([s, "the %s ring" % RINGS[ring]])
		w.emit("ring_lost", p, {"ring": ring})
		later(w, 3.0, "The %s ring is lost. %s" % [RINGS[ring], "The allies fall back to the inner wall" if ring == 1 else "Only the keep is left"], "ring", _middle(w), true)
	w.emit("goals", Vector2.ZERO)


## Of a side whose gate is broken, those who are left fight on for a while and then go to the next ring.
func _fall_back(w: RefCounted) -> void:
	for name: String in ROADS:
		var side: Dictionary = sides[name]
		for ring: int in [1, 2]:
			if side.state < ring or side.told.has(-ring):
				continue
			var ours: Array = posts.filter(func(q: Dictionary) -> bool: return q.side == name and q.ring == ring and not Defs.UNITS[q.kind].has("structure"))
			var left: Array = ours.filter(func(q: Dictionary) -> bool: return alive(w, q.id))
			if left.size() > ours.size() * float(d.flee):
				continue
			side.told[-ring] = true
			var i := 0
			for q: Dictionary in left:
				var u: RefCounted = w.unit(q.id)
				q.ring = ring + 1
				q.at = _spot(name, 2, -5.0 + i % 6 * 2.0, 3.0 + i / 6 * 1.5) if ring == 1 else _middle(w) + side.out * 5.0 + side.out.orthogonal() * (i % 6 - 2.5) * 1.3
				i += 1
				u.home = q.at
				u.tgt = 0
				u.orders = [{"t": "move", "p": q.at}]
				u.wake = 0


## Some come after each boss, and take the places of the dead, where a ring still holds.
func _relief(w: RefCounted, n: int) -> void:
	var from := _middle(w) + Vector2(0, 6)
	var empty: Array = posts.filter(func(q: Dictionary) -> bool: return not alive(w, q.id) and not Defs.UNITS[q.kind].has("structure") and not Defs.UNITS[q.kind].has("rooted") and (q.side == "" or sides[q.side].state == q.ring - 1))
	var came := mini(n, empty.size())
	for i in came:
		_man(w, empty.pop_at(w.rng.randi() % empty.size()), from)
	for q: Dictionary in walls:
		if alive(w, q.id):
			w.unit(q.id).hp = minf(w.unit(q.id).hp_max, w.unit(q.id).hp + w.unit(q.id).hp_max * float(d.mend.boss))
	if came > 0:
		later(w, 2.0, "%d allies have come, and the walls are repaired" % came, "relief", from)


# --- what it says ---

func fell(w: RefCounted, u: RefCounted, tag: String) -> void:
	super(w, u, tag)
	_way.erase(u.id)
	match tag:
		"elite":
			stats.elites += 1
			elites.fell(w, u)
		"boss":
			bosses.fell(w, u)
			stats.bosses += 1
			say(w, "%s is dead" % u.d.name, "boss", u.pos)
			if u.kind == d.bosses[-1].k and alive(w, keep): # the last one decides
				finish(w, "won")
			else:
				_relief(w, int(d.relief))
			w.emit("goals", Vector2.ZERO)
		"keep":
			told.append([w.tick / TICK, "the keep"])
			w.emit("breaks", u.pos, {"id": "keep", "ring": 3})
			say(w, "The keep has fallen", "hall", u.pos, true)
			finish(w, "lost")


func finish(w: RefCounted, how: String) -> void:
	super(w, how)
	score.merge(stats, true)
	score["fell"] = told
	score["stood"] = defences(w).filter(func(q: Dictionary) -> bool: return q.life > 0.0).map(func(q: Dictionary) -> String: return q.name)
	score["allies"] = posts.filter(func(q: Dictionary) -> bool: return alive(w, q.id)).size()
	score["allies_of"] = posts.size()


## What holds, for the bars at the top: north, west, east, the keep. Once the outer gate of a side is broken it is the inner one.
func defences(w: RefCounted) -> Array:
	var out: Array = []
	for s: String in ROADS:
		var q: Dictionary = sides[s]
		var ring: int = mini(q.state + 1, 2)
		var left: float = life(w, s, ring) if q.state < 2 else 0.0
		out.append({"id": s, "name": _named(s, ring), "kind": "gate", "ring": ring, "p": q.at if ring == 1 else q.inner, "life": left, "state": _looks(left)})
	var k: float = w.unit(keep).hp / w.unit(keep).hp_max if alive(w, keep) else 0.0
	out.append({"id": "keep", "name": "The keep", "kind": "keep", "ring": 3, "p": _middle(w), "life": k, "state": _looks(k)})
	return out


static func _looks(left: float) -> String:
	return "broken" if left <= 0.0 else "cracked" if left < 0.5 else "whole"


## The line of the run: {t, end, marks: [{t, kind: "boss" | "elite" | "quiet", name, done}], next: {name, seconds, kind}}.
func clock(w: RefCounted) -> Dictionary:
	var s: float = w.tick / float(TICK)
	var marks_: Array = [{"t": float(d.elites.first), "kind": "elite", "name": "The first elite", "done": s >= float(d.elites.first)}]
	for q: Array in d.quiet:
		if float(q[1]) - float(q[0]) >= 30.0:
			marks_.append({"t": float(q[0]), "kind": "quiet", "name": "Quiet", "done": s >= float(q[1])})
	for i in d.bosses.size():
		marks_.append({"t": float(d.bosses[i].at), "kind": "boss", "name": Defs.UNITS[d.bosses[i].k].name, "done": i < _boss})
	marks_.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.t < b.t)
	var next := {}
	for m: Dictionary in marks_:
		if m.t > s:
			next = {"name": m.name, "seconds": m.t - s, "kind": m.kind}
			break
	return {"t": s, "end": float(d.end), "marks": marks_, "next": next}


func goals(w: RefCounted) -> Array:
	var clocks: Array = []
	if _boss < d.bosses.size():
		clocks.append({"text": Defs.UNITS[d.bosses[_boss].k].name, "seconds": float(d.bosses[_boss].at) - w.tick / float(TICK), "bad": true})
	return [[
		{"text": "Kill the five bosses", "progress": "%d/%d" % [stats.bosses, d.bosses.size()], "state": "done" if w.state == "won" else "open"},
		{"text": "Do not let the keep fall", "progress": "%d%%" % roundi(defences(w)[3].life * 100.0), "state": {"won": "done", "lost": "failed"}.get(w.state, "open")}], clocks]


func print_of() -> Array:
	return super() + [sides, stats, _owed, _turn, _way.size()]
