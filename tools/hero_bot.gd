extends RefCounted
## Plays one hero twice a second, for tools and checks: Bot.new().think(w). It goes where most enemies press, keeps the distance its hero
## likes, casts at crowds, buys the cheapest step it can, and walks out of a boss's circle. A person aims better.

const KEEPS := {"hunger": 0.5, "regard": 7.0, "underneath": 2.5} # how far from the crowd it stands
const ORDER := {"hunger": ["q1", "w1", "h1", "h2", "w2", "e1", "q2", "h3", "w3a", "h4", "r1", "e2", "q3b", "r2", "h5a", "e3b", "r3b"],
	"regard": ["q1", "h1", "q2", "h2", "h3", "q3b", "e1", "h4", "r1", "e2", "r2", "h5a", "w1", "r3b", "e3b", "w2", "w3a"],
	"underneath": ["q1", "h1", "e1", "h2", "h3", "e2", "h4", "q2", "r1", "q3b", "r2", "h5b", "e3a", "w1", "r3a", "w2", "w3b"]}
var w: RefCounted
var m: RefCounted
var still := false # does nothing at all
var bought := PackedStringArray()
var casts := 0
var low := {} # minute -> the least part of its health it had
var backs := 0 # how often it fled to the keep
var careful := 0.3 # below this part of its health it goes back; 0: never
var poor := false # plays as somebody does for the first time: late, one skill at a time, at whoever is next, buys when he thinks of it
var _at := 0


func think(world: RefCounted) -> void:
	w = world
	m = w.mission
	if still or m.who == "":
		return
	if poor:
		_poorly()
		return
	_buy()
	var h: RefCounted = m.it(w)
	if h == null or _dodge(h):
		return
	var min_: int = w.tick / 1200
	low[min_] = minf(low.get(min_, 1.0), h.hp / h.hp_max)
	_cast(h)
	if w.tick % 10 == 0:
		_walk(h)


## Out of a red circle, half a second after it is there.
func _dodge(h: RefCounted) -> bool:
	for z: Dictionary in w.zones:
		if z.k == "doom" and w.tick - z.from >= 10 and z.pos.distance_to(h.pos) < z.r + 0.4:
			var out: Vector2 = h.pos - z.pos if h.pos != z.pos else Vector2.DOWN
			_go(z.pos + out.normalized() * (z.r + 1.2))
			return true
	return false


func _poorly() -> void:
	if w.tick < _at:
		return
	_at = w.tick + 30
	var h: RefCounted = m.it(w)
	if w.tick % 300 < 30:
		for n: Dictionary in m.tree(w):
			if n.state == "can":
				w.command(0, {"c": "node", "k": n.id})
				bought.append("%s %d:%02d" % [n.id, w.tick / 1200, w.tick / 20 % 60])
				break
	if h == null:
		return
	var min_: int = w.tick / 1200
	low[min_] = minf(low.get(min_, 1.0), h.hp / h.hp_max)
	var next: RefCounted = null
	for o: RefCounted in w.near(h.pos, 30.0, 1):
		if next == null or o.pos.distance_squared_to(h.pos) < next.pos.distance_squared_to(h.pos):
			next = o
	if next == null:
		_go(_worst(h))
		return
	w.command(0, {"c": "order", "units": [h.id], "o": {"t": "attack", "u": next.id}})
	if w.tick % 120 < 30:
		for s: Dictionary in m.skills(w):
			if s.err == "" and next.pos.distance_to(h.pos) < maxf(s.range, s.r):
				casts += int(w.command(0, {"c": "skill", "k": s.k, "p": next.pos}) == "")
				return


func _buy() -> void:
	for id: String in ORDER[m.who]:
		if m.has(id):
			continue
		if w.command(0, {"c": "node", "k": id}) == "":
			bought.append("%s %d:%02d" % [id, w.tick / 1200, w.tick / 20 % 60])
		return # it saves for the next on its list


func _crowd(at: Vector2, r: float) -> int:
	return w.near(at, r, 1).size()


## The middle of the thickest heap within reach, or INF.
func _heap(h: RefCounted, far: float, r: float) -> Vector2:
	var best := Vector2.INF
	var most := 0
	var there: Array = w.near(h.pos, far, 1)
	for i in range(0, there.size(), maxi(1, there.size() / 12)):
		var n := _crowd(there[i].pos, r)
		if n > most:
			most = n
			best = there[i].pos
	return best


func _cast(h: RefCounted) -> void:
	for s: Dictionary in m.skills(w):
		if s.err != "":
			continue
		var far: float = s.range if s.range > 0.0 else s.r
		var heap := _heap(h, far + 1.0, maxf(2.5, s.r))
		if heap == Vector2.INF:
			continue
		var n := _crowd(heap, maxf(2.5, s.r))
		var p := heap
		if s.shape == "unit":
			var large: Array = w.near(h.pos, far, 1).filter(func(o: RefCounted) -> bool: return o.tag in ["boss", "elite"] or o.hp > 250.0)
			if large.is_empty() and h.hp > h.hp_max * 0.7:
				continue
			p = large[0].pos if not large.is_empty() else heap
		elif s.shape == "blink":
			if h.hp > h.hp_max * 0.5 or _crowd(h.pos, 4.0) < 3:
				continue
			p = h.pos + (h.pos - heap).normalized() * s.range
		elif n < (12 if s.k == "r" else 3) and not w.near(h.pos, far, 1).any(func(o: RefCounted) -> bool: return o.tag == "boss"):
			continue
		casts += int(w.command(0, {"c": "skill", "k": s.k, "p": p}) == "")
	if not m._light.is_empty():
		var on := _heap(h, 16.0, 3.0)
		if on != Vector2.INF:
			w.command(0, {"c": "lead", "p": on})


## Where it is worst: enemies near what is ours, the keep before the gates; else the gate under attack.
func _worst(h: RefCounted) -> Vector2:
	for o: RefCounted in w._doers: # a boss first: the run is won by their deaths
		if o.tag == "boss" and o.team == 1 and o.hp > 0.0 and (o.pos.distance_to(h.pos) < 20.0 or o.pos.distance_to(m.rise_at(w)) < 45.0 and o.pos.distance_to(h.pos) < 60.0):
			return o.pos
	var best := Vector2.INF
	var most := 0.0
	if m.has_method("defences"):
		for q: Dictionary in m.defences(w):
			if q.life <= 0.0:
				continue
			var n: float = float(_crowd(q.p, 13.0)) * (2.0 if q.kind == "keep" else 1.0) + (1.0 - q.life) * 8.0
			n *= 1.0 if q.p.distance_to(h.pos) < 15.0 else 0.75 # or it would only run
			if n > most:
				most = n
				best = q.p
	if best == Vector2.INF:
		for o: RefCounted in w._doers:
			if o.team == 1 and o.hp > 0.0 and (best == Vector2.INF or o.pos.distance_squared_to(h.pos) < best.distance_squared_to(h.pos)):
				best = o.pos
	return best


func _walk(h: RefCounted) -> void:
	if h.hp < h.hp_max * careful and _crowd(h.pos, 5.0) > 2: # back to the keep for a breath
		backs += 1
		_go(m.rise_at(w))
		return
	if h.hp < h.hp_max * 0.6 and h.pos.distance_to(m.rise_at(w)) < 6.0 and _crowd(h.pos, 9.0) == 0:
		return
	var heap := _heap(h, 14.0, 3.5)
	var worst := _worst(h)
	if heap == Vector2.INF or worst != Vector2.INF and worst.distance_to(h.pos) > 22.0 and _crowd(worst, 12.0) > _crowd(h.pos, 12.0) * 2:
		if worst != Vector2.INF:
			_go(worst.move_toward(m.rise_at(w), KEEPS[m.who]))
		return
	var keep: float = KEEPS[m.who]
	for o: RefCounted in w.near(h.pos, 16.0, 1):
		if o.tag == "boss":
			heap = o.pos
			keep = maxf(keep, o.r + 1.0)
	_go(heap + (h.pos - heap).normalized() * keep)


func _go(p: Vector2) -> void:
	w.command(0, {"c": "order", "units": [w.players[0].hero], "o": {"t": "move", "p": w.near_free(p)}})
