extends RefCounted
## Plays the hunt twice a second, for tools and checks: think(world). Worse than a person who aims.

var w: RefCounted
var m: RefCounted
var how := "push" # wait: stays at the Maw; alone: without an army
var home := true # whether it goes home when a wave is there
var back := false # on its way to mend
var calls := 0
var casts := 0
var spent := 0.0
var told := "" # what it took just now


func think(world: RefCounted) -> void:
	w = world
	m = w.mission
	told = ""
	var h: RefCounted = m.it(w)
	if not m.offers.is_empty():
		told = m.offers[0][w.tick / 10 % m.offers[0].size()]
		w.command(0, {"c": "boon", "k": told})
	if h != null:
		casts += _skills(h)
		_steer(h)
	if how != "alone":
		var had: float = w.players[0].ore
		calls += _call(h)
		spent += had - w.players[0].ore


func _skills(h: RefCounted) -> int:
	var there: Array = w.near(h.pos, 10.0, 1).filter(func(u: RefCounted) -> bool: return w.may_hit(h, u) and not u.tame)
	if there.is_empty() or back:
		return 0
	var n := 0
	var mid: Vector2 = there.reduce(func(a: Vector2, u: RefCounted) -> Vector2: return a + u.pos, Vector2.ZERO) / there.size()
	var big := there.filter(func(u: RefCounted) -> bool: return not w.firm(u))
	big.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.hp > b.hp)
	if there.size() >= 7:
		n += int(w.command(0, {"c": "skill", "k": "r", "p": mid}) == "")
	if there.size() >= 3:
		n += int(w.command(0, {"c": "skill", "k": "q", "p": mid}) == "")
		n += int(w.command(0, {"c": "skill", "k": "w", "p": mid}) == "")
	if not big.is_empty() and (big[0].hp > 100.0 or h.hp < h.hp_max * 0.7):
		n += int(w.command(0, {"c": "skill", "k": "e", "p": big[0].pos}) == "")
	return n


func _call(h: RefCounted) -> int:
	var n := 0
	var at: Vector2 = h.pos if h != null else m.hall_of(w).pos
	for k: String in ["hunger_horn", "hunger_lurk", "hunger_quill", "hunger_shell", "hunger_pack"]:
		if k == "hunger_pack" and w.players[0].ore < 150.0 and m.army(w).size() > 14: # something better first
			continue
		n += int(w.command(0, {"c": "summon", "k": k, "p": at + Vector2(0, 3)}) == "")
	return n


func _steer(h: RefCounted) -> void:
	if not m.way_home.is_empty() or h.stunned:
		return
	var hall: RefCounted = m.hall_of(w)
	if hall == null:
		return
	var at_home: bool = h.pos.distance_to(hall.pos) < 18.0
	var raid: Array = w.near(hall.pos, 20.0, 1)
	if h.hp < h.hp_max * 0.3 and not at_home and not back:
		back = true
		if w.near(h.pos, 7.0, 1).is_empty():
			w.command(0, {"c": "home"})
		else:
			_go(h, hall.pos + Vector2(6, 6), "move")
		return
	if back:
		if at_home and h.hp > h.hp_max * 0.9:
			back = false
			if m.was_at != Vector2.INF and raid.is_empty():
				w.command(0, {"c": "home"})
			return
		if not at_home and w.near(h.pos, 8.0, 1).is_empty():
			w.command(0, {"c": "home"})
		elif h.orders.is_empty():
			_go(h, hall.pos + Vector2(6, 6), "move")
		return
	if home and raid.size() > 4 and not at_home:
		w.command(0, {"c": "home"})
		return
	if at_home and not raid.is_empty():
		if h.orders.is_empty() and h.tgt == 0:
			_go(h, raid[0].pos, "amove")
		return
	if how == "wait":
		return
	if at_home and m.was_at != Vector2.INF:
		w.command(0, {"c": "home"})
		return
	if m.army(w).size() < 8 and how != "alone" and m.offers.is_empty() and w.near(h.pos, 9.0, 1).is_empty() and w.players[0].ore > 50.0:
		return
	if h.orders.is_empty():
		for q: Dictionary in _order():
			if q.state == "":
				_go(h, q.at, "amove")
				return


func _go(h: RefCounted, p: Vector2, t: String) -> void:
	w.command(0, {"c": "order", "units": [h.id], "o": {"t": t, "p": p}})


## Strongholds and the boss as they lie on the way, the heart last.
func _order() -> Array:
	var open: Array = m.sites.filter(func(q: Dictionary) -> bool: return q.state == "" and q.kind != "heart")
	var at: Vector2 = m.it(w).pos
	open.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.at.distance_squared_to(at) < b.at.distance_squared_to(at))
	return open + [m.heart]
