extends "res://sim/missions/heroes.gd"
## Last Stand (docs/stand.md): a fortress held by allies who fight by themselves, three roads on which the enemy comes, and time. All of
## the fortress is owner 1; the hero and his own are owner 0 and not made here.

const Fort := preload("res://sim/fort.gd")
const Elites := preload("res://sim/missions/elites.gd")
const Danger := preload("res://sim/missions/danger.gd")
const RINGS: Array[String] = ["", "outer", "inner", "keep"]
const ROADS: Array[String] = ["north", "west", "east"]

var keep := 0
var fort: Fort
var sides := {} # name -> {ring: whose gate one meets on that road, 1, 2, or 3: none, told}
var guns: Array = [] # ids of what stands fixed: {id, side, kind}
var allies: Array = [] # ids of all who ever came
var elites := Elites.new()
var danger := Danger.new()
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
var _alone := 0 # seconds the hero has had no one near
var _burnt := {} # the houses outside the walls the enemy has come by
var _ring := 1 # the last one that was told to hold


func _begin(w: RefCounted) -> void:
	elites.d = d.traits
	danger.d = d.danger
	bite = float(d.danger.bite) / slack(w)
	for kind: String in d.thin: # the many are weaker than their kind is elsewhere
		var n: Dictionary = w._own(w.players[2], kind)
		n.hp = float(n.hp) * float(d.thin[kind][0])
		n.w[0].d = float(n.w[0].d) * float(d.thin[kind][1])
	_order = ROADS.duplicate()
	for i in 2:
		var j: int = i + w.rng.randi() % (3 - i)
		var q: Variant = _order[i]
		_order[i] = _order[j]
		_order[j] = q
	fort = Fort.lay(w, 1, d.health)
	fort.garrison.flooded = d.flooded
	keep = fort.keep.id
	fort.keep.tag = "keep"
	for s: String in ROADS:
		sides[s] = {"ring": 1, "told": {}}
		for ring: int in [1, 2]:
			for q: Array in d.garrison[RINGS[ring]]:
				_came(fort.garrison.muster(w, q[0], int(q[1]), s, ring, q[2]))
	for q: Array in d.court:
		_came(fort.garrison.muster(w, q[0], int(q[1]), ROADS[allies.size() % 3], 3, ""))
	for q: Array in d.guns:
		var out := _out(q[1])
		_gun(w, q[0], q[1], int(q[2]), (gate_at(w, q[1], int(q[2])) if int(q[2]) < 3 else fort.keep.pos) - out * float(q[4]) + out.orthogonal() * float(q[3]))
	super(w)
	say(w, "%s: the enemy is on the road" % d.name, "start", fort.keep.pos)


func rise_at(_w: RefCounted) -> Vector2:
	return fort.keep.pos + Vector2(0, 8.5)


## Which way a road lies, seen from the keep.
static func _out(side: String) -> Vector2:
	return {"north": Vector2.UP, "west": Vector2.LEFT, "east": Vector2.RIGHT, "south": Vector2.DOWN}[side]


static func gate_at(w: RefCounted, side: String, ring: int) -> Vector2:
	for q: Dictionary in w.map.gates:
		if q.side == side and int(q.ring) == ring:
			return Vector2(q.at[0], q.at[1])
	return Vector2(w.size) / 2.0


func _came(us: Array) -> void:
	for u: RefCounted in us:
		allies.append(u.id)
		u.born = -30 * TICK


## A gun or a mortar: it stands where it is put, and nobody brings it back.
func _gun(w: RefCounted, kind: String, side: String, ring: int, p: Vector2) -> void:
	var u: RefCounted = w.spawn(kind, 1, w.on_grid(kind, p) if Defs.UNITS[kind].has("structure") else w.near_free(p))
	u.born = -30 * TICK
	u.face = _out(side).angle()
	u.aim = u.face
	u.home = u.pos
	guns.append({"id": u.id, "kind": kind, "side": side, "ring": ring})


func alive(w: RefCounted, id: int) -> bool:
	return id != 0 and w.unit(id) != null and w.unit(id).hp > 0.0


# --- what comes ---

func _step(w: RefCounted) -> void:
	super(w)
	for q: Array in elites.step(w):
		_send(w, q[1], _way.get(q[0].id, _order[0]))
	danger.step(w, it(w), self)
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
	return n * float(d.rate[w.difficulty]) * w.waves * (1.2 if fmod(s, d.beat) < float(d.beat) * 0.5 else 0.8)


## How much longer between two dangers, on easier games.
func slack(w: RefCounted) -> float:
	return float(d.danger.slack[w.difficulty])


## So many there are around him at the least: who mows fast has the next ones in sight. Without a hero there are always more than that.
func least(w: RefCounted) -> float:
	var s: float = w.tick / float(TICK)
	var a: Array = d.least[0]
	for b: Array in d.least:
		if float(b[0]) > s:
			return lerpf(a[1], b[1], (s - a[0]) / float(b[0] - a[0])) * (0.4 if _still_quiet(int(s)) else 1.0) * float(d.rate[w.difficulty])
		a = b
	return float(a[1]) * float(d.rate[w.difficulty])


## Counted are those around him and on the road he is at; most who are missing come there, fast ones among them, the others where he is not.
func _refill(w: RefCounted, them: int) -> void:
	var me := it(w)
	if me == null or them >= int(d.most):
		return
	var here := _nearest_side(w, me.pos)
	for i in mini(int(least(w)) - w.near(me.pos, float(d.around), 1).size(), int(d.refill)):
		var side := _open(w, here if i % 4 < 3 else _order[w.rng.randi() % 3])
		_send(w, _come(w, _pick(w, d.more), side), side)


## Where he finds no one for a while, the dead come out of the ground near him: in the yards too, on his way from gate to gate.
func _dig_up(w: RefCounted, s: int) -> void:
	var me := it(w)
	if me == null or s < int(d.dig.first) or _still_quiet(s) or not w.near(me.pos, float(d.dig.r), 1).is_empty():
		_alone = 0
		return
	_alone += 1
	if _alone < int(d.dig.after):
		return
	_alone = 0
	var way: float = me.face + (w.rng.randf() - 0.5)
	var p: Vector2 = w.near_free(me.pos + Vector2.from_angle(way) * float(d.dig.far))
	for i in int(lerpf(d.dig.n[0], d.dig.n[1], clampf(s / 1140.0, 0.0, 1.0))):
		var u: RefCounted = w.spawn(_pick(w, d.more), 2, w.near_free(p + Vector2.from_angle(i * 2.4) * 1.1 * sqrt(i)))
		w.add_buff(u, "stun", float(d.dig.wait))
		u.face = (me.pos - u.pos).angle()
		_send(w, u, _nearest_side(w, u.pos))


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
		var side := _open(w, _order[_turn % int(now[2])])
		_turn += 1
		while _owed >= 1.0:
			_owed -= 1.0
			if them < int(d.most):
				_send(w, _come(w, _pick(w, now[3]), side), side)
				them += 1
	_refill(w, them)
	_dig_up(w, s)
	if s >= int(d.elites.first) and s >= _elite and not _still_quiet(s):
		_elite = s + int(lerpf(d.elites.every[0], d.elites.every[1], clampf(s / 1140.0, 0.0, 1.0)))
		var side := _open(w, _order[w.rng.randi() % int(now[2])])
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
	_overrun(w)
	_hold(w, s)


## The houses outside have no one to hold them: they burn as soon as a few of the enemy are there. For the eye only.
func _overrun(w: RefCounted) -> void:
	for q: Dictionary in w.map.scenery:
		if q.kind != "ruin" or _burnt.has(q.name):
			continue
		var box := Rect2(q.box[0], q.box[1], q.box[2] - q.box[0], q.box[3] - q.box[1])
		if within_walls(w, box.get_center()):
			continue
		if w.near(box.get_center(), box.size.length() / 2.0 + 2.0, 1).size() >= 3:
			_burnt[q.name] = true
			w.emit("burns", box.get_center(), {"name": q.name, "box": q.box})
			say(w, "%s burns" % _first(q.name) if not q.name.ends_with("s") else "%s burn" % _first(q.name), "gate", box.get_center(), true)


static func _first(s: String) -> String:
	return s[0].to_upper() + s.substr(1)


func within_walls(w: RefCounted, p: Vector2) -> bool:
	return p.x > gate_at(w, "west", 1).x and p.x < gate_at(w, "east", 1).x and p.y > gate_at(w, "north", 1).y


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


## The road they come by, or another if the hero waits at its mouth: the fight is at the walls.
func _open(w: RefCounted, side: String) -> String:
	var me := it(w)
	if me != null:
		for i in 3:
			var other: String = _order[(_order.find(side) + i) % 3]
			if _gate_in(w, other).distance_to(me.pos) > float(d.shy):
				return other
	return side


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
			_column[side] = {"k": Foe.WAVE, "ids": [], "at": u.pos, "posts": {}, "with": 0, "angry": -1, "loose": true, "to": fort.keep.pos, "uid": 10000 + _wave * 4 + ROADS.find(side), "led": true}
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


## To the keep: fort.gd has him break the gate on his road, or go through a breach near by.
func _tell(w: RefCounted, u: RefCounted) -> void:
	if not _way.has(u.id):
		_way[u.id] = _nearest_side(w, u.pos)
	u.orders = [{"t": "amove", "p": fort.keep.pos}]
	u.wake = 0


## The gate that still bars that road, or null.
func gate(w: RefCounted, side: String) -> RefCounted:
	for g: RefCounted in fort.gates:
		if g.hp > 0.0 and fort.side_of(g) == side and fort.ring_of(g) == sides[side].ring:
			return g
	return null


## A boss lets nobody lead him off: he goes for what he came for, and when that is gone for what the others go for.
func _drive(w: RefCounted) -> void:
	for b: Dictionary in bosses.all.duplicate():
		var u: RefCounted = w.unit(b.id)
		if u == null or u.hp <= 0.0 or w.tick < b.held:
			continue
		var to: RefCounted = null
		if b.goal == "mortars":
			for q: Dictionary in guns:
				if q.kind in d.mortars and alive(w, q.id) and (to == null or w.unit(q.id).pos.distance_to(u.pos) < to.pos.distance_to(u.pos)):
					to = w.unit(q.id)
		if to == null:
			to = gate(w, _way[u.id])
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
	u.tag = "burst_boss"
	w.kill(u, null)


func _nearest_side(w: RefCounted, p: Vector2) -> String:
	var best: String = ROADS[0]
	for s: String in ROADS:
		if p.distance_to(gate_at(w, s, 1)) < p.distance_to(gate_at(w, best, 1)):
			best = s
	return best


# --- the fortress ---

func _hold(w: RefCounted, s: int) -> void:
	for name: String in ROADS:
		var side: Dictionary = sides[name]
		if side.ring > 2:
			continue
		var g := gate(w, name)
		var p := gate_at(w, name, side.ring)
		if g == null:
			told.append([s, _named(name, side.ring).to_lower()])
			w.emit("breaks", p, {"id": name, "ring": side.ring})
			say(w, "%s is broken" % _named(name, side.ring), "gate", p, true)
			side.ring += 1
			for id: int in _way: # on, to the next
				if _way[id] == name and alive(w, id) and w.unit(id).tag != "boss":
					w.unit(id).orders.clear()
					w.unit(id).wake = 0
			w.emit("goals", Vector2.ZERO)
		elif g.hp < g.hp_max * 0.5 and not side.told.has(side.ring):
			side.told[side.ring] = true
			w.emit("cracks", p, {"id": name, "ring": side.ring})
			say(w, "%s is cracking" % _named(name, side.ring), "gate", p, true)
	if fort.garrison.ring > _ring:
		told.append([s, "the %s ring" % RINGS[_ring]])
		later(w, 3.0, "The %s ring is lost. %s" % [RINGS[_ring], "The allies fall back to the inner wall" if _ring == 1 else "Only the keep is left"], "ring", fort.keep.pos, true)
		_ring = fort.garrison.ring


func _named(side: String, ring: int) -> String:
	return "The %s%s gate" % ["inner " if ring == 2 else "", side]


## Some come after each boss, to the sides that have the fewest; and what still stands is repaired.
func _relief(w: RefCounted) -> void:
	var from: Vector2 = fort.keep.pos + Vector2(0, 7)
	var n := 0
	for q: Array in d.relief:
		for i in int(q[1]):
			var side := _weakest(w)
			var u: RefCounted = w.spawn(q[0], 1, w.near_free(from + Vector2.from_angle(n * 2.4) * 0.7 * sqrt(n)))
			allies.append(u.id)
			fort.garrison.post(w, u, side)
			n += 1
	for u: RefCounted in fort.pieces:
		if u.hp > 0.0:
			u.hp = minf(u.hp_max, u.hp + u.hp_max * float(d.repaired))
	later(w, 2.0, "%d allies have come, and the walls are repaired" % n, "relief", from)


func _weakest(w: RefCounted) -> String:
	var n := {"north": 0, "west": 0, "east": 0}
	for id: int in fort.garrison.men:
		var m: Dictionary = fort.garrison.men[id]
		if n.has(m.side) and m.ring == fort.garrison.ring_for(m.side) and alive(w, id):
			n[m.side] += 1
	var best: String = ROADS[0]
	for s: String in ROADS:
		if n[s] < n[best]:
			best = s
	return best


# --- what it says ---


func fell(w: RefCounted, u: RefCounted, tag: String) -> void:
	super(w, u, tag)
	_way.erase(u.id)
	match tag:
		"elite":
			stats.elites += 1
			elites.fell(w, u)
		"burst_boss": # no boss killed, nobody comes for it
			bosses.fell(w, u)
			say(w, "%s has burst at the gate" % u.d.name, "gate", u.pos, true)
			w.emit("goals", Vector2.ZERO)
		"boss":
			bosses.fell(w, u)
			stats.bosses += 1
			say(w, "%s is dead" % u.d.name, "boss", u.pos)
			if u.kind == d.bosses[-1].k and alive(w, keep): # the last one decides
				finish(w, "won")
			else:
				fort.garrison.cheer(w)
				_relief(w)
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
	score["allies"] = allies.filter(func(id: int) -> bool: return alive(w, id)).size()
	score["allies_of"] = allies.size()


## What holds, for the bars at the top: north, west, east, the keep. Once the outer gate of a side is broken it is the inner one.
func defences(w: RefCounted) -> Array:
	var out: Array = []
	for s: String in ROADS:
		var ring: int = mini(sides[s].ring, 2)
		var g := gate(w, s)
		var left: float = g.hp / g.hp_max if g != null else 0.0
		out.append({"id": s, "name": _named(s, ring), "kind": "gate", "ring": ring, "p": gate_at(w, s, ring), "life": left, "state": _looks(left)})
	var k: float = w.unit(keep).hp / w.unit(keep).hp_max if alive(w, keep) else 0.0
	out.append({"id": "keep", "name": "The keep", "kind": "keep", "ring": 3, "p": fort.keep.pos, "life": k, "state": _looks(k)})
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
