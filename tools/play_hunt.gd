extends SceneTree
## Plays the hunt by itself: godot --headless --path . -s tools/play_hunt.gd [-- seed=1 difficulty=normal how=push|wait|alone home=1 minutes=20 say=1 boons=b_ring,b_pool]
## push: from stronghold to stronghold, home when a wave is at the Maw; wait: stays at the Maw; alone: the monster without an army. It
## looks at the game twice a second, casts what it can at who is near, and calls whoever it can pay. Worse than a person who aims.

const World := preload("res://sim/world.gd")
var o := {"seed": "1", "difficulty": "normal", "how": "push", "home": "1", "minutes": "20", "say": "1", "boons": ""}
var w: World
var m: RefCounted
var back := false # on its way to mend


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	w = World.new()
	w.begin({"game": "hunt", "commanders": ["hunger"], "seed": int(o.seed), "difficulty": o.difficulty})
	m = w.mission
	for k: String in o.boons.split(",", false):
		m.offers.push_front([k])
		w.command(0, {"c": "boon", "k": k})
	var calls := 0
	var casts := 0
	var falls := 0
	var dry := 0 # seconds in which nobody could be called, for want of ore
	var spent := 0.0
	var line := ""
	while w.state == "playing" and w.tick < int(o.minutes) * 1200:
		if w.tick % 10 == 0:
			var h: RefCounted = m.it(w)
			if not m.offers.is_empty():
				var k: String = m.offers[0][w.tick / 10 % m.offers[0].size()]
				w.command(0, {"c": "boon", "k": k})
				_told("takes " + m.BOONS[k].name)
			if h != null:
				casts += _skills(h)
				_steer(h)
			if o.how != "alone":
				var had: float = w.players[0].ore
				calls += _call(h)
				spent += had - w.players[0].ore
			if w.tick % 20 == 0 and m.d.troops.all(func(t: Dictionary) -> bool: return m.summon_error(w, t) != "") and m.d.troops.any(func(t: Dictionary) -> bool: return m.summon_error(w, t) == "Not enough ore"):
				dry += 1
		w.step()
		for e: Dictionary in w.events:
			if e.e == "say":
				_told(e.text)
				if e.text == "The Hunger has fallen":
					falls += 1
		if w.tick % 1200 == 0:
			line = "  %2d min: size %d, %d health, army %d (%d bodies), %d ore, earned %d, hall %d%%, foes %d" % [w.tick / 1200, w.players[0].hero_level, m.it(w).hp if m.it(w) != null else 0.0, m.counted(w), m.army(w).size(), w.players[0].ore, m.earned, 100.0 * m.hall_of(w).hp / m.hall_of(w).hp_max if m.hall_of(w) != null else 0.0, w._doers.filter(func(u: RefCounted) -> bool: return u.team == 1 and not u.structure).size()]
			if o.say == "1":
				print(line)
	print("%s %s seed %s: %s at %d:%02d, size %d, taken %d of 5, called %d, cast %d, it fell %d times, lost %d, killed %d, spent %d, %d s without ore, boons: %s" % [o.how, o.difficulty, o.seed, w.state, w.tick / 1200, w.tick / 20 % 60, w.players[0].hero_level,
		m.holds.filter(func(q: Dictionary) -> bool: return q.state == "taken").size(), calls, casts, falls, w.players[0].lost, w.players[0].kills, spent, dry, ", ".join(m.taken)])
	quit()


func _told(t: String) -> void:
	if o.say == "1":
		print("    %d:%02d  %s" % [w.tick / 1200, w.tick / 20 % 60, t])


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
	if o.home == "1" and raid.size() > 4 and not at_home:
		w.command(0, {"c": "home"})
		return
	if at_home and not raid.is_empty():
		if h.orders.is_empty() and h.tgt == 0:
			_go(h, raid[0].pos, "amove")
		return
	if o.how == "wait":
		return
	if at_home and m.was_at != Vector2.INF:
		w.command(0, {"c": "home"})
		return
	if m.army(w).size() < 8 and o.how != "alone" and m.offers.is_empty() and w.near(h.pos, 9.0, 1).is_empty() and w.players[0].ore > 50.0:
		return
	if h.orders.is_empty():
		for q: Dictionary in [m.holds[0], m.holds[1], m.holds[3], m.holds[2], m.holds[4]]:
			if q.state == "":
				_go(h, q.at, "amove")
				return


func _go(h: RefCounted, p: Vector2, t: String) -> void:
	w.command(0, {"c": "order", "units": [h.id], "o": {"t": t, "p": p}})
