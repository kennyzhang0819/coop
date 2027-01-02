extends RefCounted
## What is meant for the hero himself in Last Stand: elites that come for him, throwers in the swarm, and of every boss one blow. All of it
## is seen first, as a circle one can walk out of (docs/stand.md). Numbers: `danger` in data/missions/stand.json.

const Defs := preload("res://sim/defs.gd")
const TICK := Defs.TICK

var d := {}
var _thrown := 0 # tick of the next throw
var _blow := {} # boss -> tick of its next blow at him


func step(w: RefCounted, me: RefCounted, m: RefCounted) -> void:
	if me == null or w.tick % 5 != 2:
		return
	_blows(w, me, m)
	if w.tick % 10 == 2:
		_throws(w, me, m)
	if w.tick % TICK == 2:
		_hunt(w, me, m)


## Every boss strikes at where he stands, if he is near enough to be worth it.
func _blows(w: RefCounted, me: RefCounted, m: RefCounted) -> void:
	for b: Dictionary in m.bosses.all:
		var a: Dictionary = d.blows.get(b.k, {})
		var u: RefCounted = w.unit(b.id)
		if a.is_empty() or u == null or u.hp <= 0.0 or u.stunned or w.tick < b.held or w.tick < _blow.get(b.id, 0) or u.pos.distance_to(me.pos) > float(a.reach):
			continue
		_blow[b.id] = w.tick + Defs.ticks(a.every)
		b.face = (me.pos - u.pos).angle()
		b.held = w.tick + Defs.ticks(a.wait)
		m.bosses._stand(u, b)
		for i in int(a.get("n", 1)): # one under him, the others round him
			m.bosses.mark(w, u, me.pos + (Vector2.ZERO if i == 0 else Vector2.from_angle(i * TAU / (int(a.n) - 1) + w.rng.randf()) * float(a.r) * 1.9), a)
		w.emit("act", u.pos, {"u": u.id, "i": 0, "to": me.pos, "wait": a.wait})


## Now and then one of the throwers near him lobs at where he stands; more often as the night goes on.
func _throws(w: RefCounted, me: RefCounted, m: RefCounted) -> void:
	var q: Dictionary = d.throws
	var s: float = w.tick / float(TICK)
	if s < float(q.first) or w.tick < _thrown:
		return
	var there: Array = w.near(me.pos, float(q.reach), 1).filter(func(u: RefCounted) -> bool: return u.kind in q.kinds and not u.stunned)
	if there.is_empty():
		return
	var u: RefCounted = there[w.rng.randi() % there.size()]
	_thrown = w.tick + Defs.ticks(lerpf(q.every[0], q.every[1], clampf(s / 1140.0, 0.0, 1.0)) * m.slack(w))
	u.face = (me.pos - u.pos).angle()
	u.fire_tick = w.tick
	m.bosses.mark(w, u, me.pos, q)
	w.emit("lob", u.pos, {"to": me.pos, "time": float(q.wait), "r": float(q.r)})


func _hunt(w: RefCounted, me: RefCounted, m: RefCounted) -> void:
	for e: Dictionary in m.elites.all:
		var u: RefCounted = w.unit(e.id)
		if u == null or u.hp <= 0.0 or not e["trait"] in d.hunt or u.pos.distance_to(me.pos) > float(d.scent):
			continue
		if u.orders.is_empty() or u.orders[0].get("u", 0) != me.id:
			u.orders = [{"t": "attack", "u": me.id}]
			u.tgt = 0
			u.wake = 0
