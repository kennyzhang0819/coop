extends RefCounted
## Foes with a name. Each has one or two things it does that one can step out of or cut short: data/missions/bosses.json. A mission adds
## them, sends them and says what their death means.

const Defs := preload("res://sim/defs.gd")
const TICK := Defs.TICK

var all: Array = [] # {id, k, d, name, active, next: [tick of each act], held: until when he stands, face, howl: the howl that is about to sound}
var _d := {}


func add(w: RefCounted, u: RefCounted, active := true) -> Dictionary:
	if _d.is_empty():
		_d = Defs.read("res://data/missions/bosses.json")
	var b := {"id": u.id, "k": u.kind, "d": _d[u.kind], "name": u.d.name, "active": active, "next": [], "held": 0, "face": 0.0, "howl": {}}
	for i in b.d.acts.size():
		b.next.append(w.tick + Defs.ticks(3.0 + 2.0 * i))
	all.append(b)
	return b


func step(w: RefCounted) -> void:
	if w.tick % 5 != 0:
		return
	for b: Dictionary in all:
		var u: RefCounted = w.unit(b.id)
		if u == null or u.hp <= 0.0 or not b.active or u.stunned:
			continue
		if w.tick < b.held: # he stands and draws back for the blow
			_stand(u, b)
			continue
		if not u.orders.is_empty() and u.orders[0].t == "none":
			u.orders.pop_front()
			u.wake = 0
		if not b.howl.is_empty():
			_howl(w, u, b.howl)
			b.howl = {}
		if b.d.has("back"):
			_keep_back(w, u, float(b.d.back))
		for i in b.d.acts.size():
			var a: Dictionary = b.d.acts[i]
			if w.tick < b.next[i]:
				continue
			var to := _act(w, u, a)
			if to == Vector2.INF:
				continue
			b.next[i] = w.tick + Defs.ticks(a.every)
			b.face = (to - u.pos).angle() if to != u.pos else u.face
			b.held = w.tick + Defs.ticks(a.wait + (0.0 if a.k == "howl" else 0.4))
			if a.k == "howl":
				b.howl = a
			_stand(u, b)
			w.emit("act", u.pos, {"u": u.id, "i": i, "to": to, "wait": a.wait})
			break


func _stand(u: RefCounted, b: Dictionary) -> void:
	if u.orders.is_empty() or u.orders[0].t != "none":
		u.orders.push_front({"t": "none"})
	u.moving = false
	u.coast = 0
	u.tgt = 0
	u.face = b.face
	u.wake = 0


func _howl(w: RefCounted, u: RefCounted, a: Dictionary) -> void:
	w.emit("ring", u.pos, {"r": a.r, "color": "b46bff"})
	for o: RefCounted in w.near(u.pos, a.r, u.team):
		if o != u and not o.structure and not o.camp:
			w.add_buff(o, "rush", a.time)
			o.wet = true


## Begins an act if there is somebody to meet with it: where to, or INF.
func _act(w: RefCounted, u: RefCounted, a: Dictionary) -> Vector2:
	if a.k == "howl":
		return Vector2.INF if u.tgt == 0 and w.near(u.pos, 20.0, 0).is_empty() else u.pos
	var there: Array = w.near(u.pos, float(a.reach) + u.r, 1 - u.team).filter(func(f: RefCounted) -> bool: return not f.structure and not f.odd and not f.ghost and not (f.air and a.get("ground", false)))
	if there.is_empty():
		return Vector2.INF
	var first := Vector2.INF
	for i in int(a.n):
		var at := Vector2.INF
		if a.n == 1:
			at = _thick(there, a.r)
		else: # one each, under who stands there
			at = there.pop_at(w.rng.randi() % there.size()).pos
		mark(w, u, at, a)
		if first == Vector2.INF:
			first = at
		if there.is_empty():
			break
	return first


## A circle one sees before the blow falls.
func mark(w: RefCounted, u: RefCounted, at: Vector2, a: Dictionary) -> void:
	w._zone("doom", u, at, a, {"until": w.tick + Defs.ticks(a.wait)})


func _thick(there: Array, r: float) -> Vector2:
	var best := Vector2.INF
	var most := 0
	for i in range(0, there.size(), maxi(1, there.size() / 10)):
		var n := there.filter(func(o: RefCounted) -> bool: return o.pos.distance_squared_to(there[i].pos) < r * r).size()
		if n > most:
			most = n
			best = there[i].pos
	return best


## It follows the others and stays so far from who could hurt it.
func _keep_back(w: RefCounted, u: RefCounted, far: float) -> void:
	if w.tick % 20 != 0:
		return
	var near: Array = w.near(u.pos, far, 0)
	if near.is_empty():
		return
	var mid: Vector2 = near.reduce(func(a: Vector2, f: RefCounted) -> Vector2: return a + f.pos, Vector2.ZERO) / near.size()
	if mid.distance_to(u.pos) < far - 4.0 and w.tick / 20 % 3 != 0: # every third second it stands and spits, and can be caught
		u.orders = [{"t": "move", "p": w.reachable(u.pos, u.pos + (u.pos - mid).normalized() * 6.0)}]
		u.tgt = 0
	elif not u.orders.is_empty() and u.orders[0].t == "amove":
		u.orders.clear()
	u.wake = 0


## Called by the mission when one of them has died. Gives back who it was, or {}.
func fell(w: RefCounted, u: RefCounted) -> Dictionary:
	for b: Dictionary in all:
		if b.id == u.id:
			all.erase(b)
			if b.d.has("burst"):
				mark(w, u, u.pos, b.d.burst)
			return b
	return {}


func told(w: RefCounted) -> Array:
	var out: Array = []
	for b: Dictionary in all:
		var u: RefCounted = w.unit(b.id)
		if u != null and u.hp > 0.0:
			out.append({"id": b.id, "name": b.name, "p": u.pos, "kind": "boss", "alive": true, "active": b.active, "life": u.hp / u.hp_max,
				"hp": u.hp, "hp_max": u.hp_max, "fights": w.tick - maxi(u.hit_tick, u.fire_tick) < 6 * TICK})
	return out
