extends "res://tools/opening.gd"
## A mission played by a script, in seconds: godot --headless --path . -s tools/play_mission.gd -- game=freight me=marshal difficulty=normal seed=1 [idle=1] [say=1] [farm=0]
## It builds and trains as tools/opening.gd does, takes camps between the trains, and goes for a train as soon as one is announced.
## brief=1: one line; houses lost are those of the base. quiet: stretches of more than 40 s in which nobody is hit. escorts: how many of a train's guards still stood when its engine
## was first hit, and when it fell.
## dens=1: with an army of 60 and no train for 70 s it goes for the nearer den of the Blight.
## The Old Bell: ring=0: it never rings; feeders=0: it stays at the bell. most=26: minutes after which it stops.
## guard=0.3: that share of the army stays at home and meets what comes there (in the other missions 0).
## push=1: on the layout of tools/maps_push.py.
## cap=150: an army of 150 at most; waves=1.33: a third more foes, in points.
## nodes=all or nodes=m_kit,m_y_dig:12: with those of the commander; without it as at level 1, with the first power only. nodes=powers: all four, and the late units. powers=0: he calls nothing down from the top bar.
## dare=0.8: it goes for a stronghold with four fifths of the army it thinks it needs.
## camps=0: it waits before its base instead of going for the wild camps. idle=1: it does nothing at all. Prints what happened and the worst tick.

const Profile := preload("res://view/profile.gd")
var worst := 0.0
var spent := 0.0


func _defaults() -> void:
	o.merge({"game": "freight", "difficulty": "normal", "idle": "0", "say": "0", "brief": "0", "camps": "1", "dens": "0", "guard": "0.3" if o.get("game", "freight") == "freight" else "0", "nodes": "", "powers": "1", "ring": "1", "feeders": "1", "most": "40", "cap": "200", "waves": "1", "dare": "1", "push": "0"})


func _run() -> void:
	_defaults()
	for me: String in ORDER.keys() + LIKE.keys():
		if o.me == me or o.me == "" and ORDER.has(me):
			_mission(me)


func _mission(me: String) -> void:
	w = World.new()
	var land: String = World.Defs.read("res://data/missions/%s.json" % o.game).map
	w.begin({"game": o.game, "land": land + ("_push" if o.push == "1" else ""), "commanders": [me], "kit": Array(o.kit.split(",", false)), "seed": int(o.seed), "difficulty": o.difficulty, "cap": int(o.cap), "waves": float(o.waves), "nodes": o.nodes if o.nodes == "all" else [] if o.nodes == "powers" else Profile.read(o.nodes)})
	_reset()
	var hall := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	w.players[0].set_meta("home", w.near_free(hall + (Vector2(w.size) / 2.0 - hall).limit_length(17.0) + Vector2(0.1, 0.1)))
	var most := 0
	var quiet := PackedStringArray()
	var hit := 0 # the last second in which somebody was
	var houses := 0
	var low := 999.0 # the smallest army after five minutes
	var guards := {} # engine -> [its group, how many at first, at the first hit, at its fall]
	while w.state == "playing" and w.tick < int(o.most) * 1200:
		if o.idle != "1" and w.tick % 20 == 0:
			_second(me, w.tick / 20)
		var t0 := Time.get_ticks_usec()
		w.step()
		var t := (Time.get_ticks_usec() - t0) / 1000.0
		spent += t
		worst = maxf(worst, t)
		most = maxi(most, w.units.size())
		if w.tick % 20 == 0:
			if w.units.any(func(u: RefCounted) -> bool: return u.hit_tick > w.tick - 20 and u.hit_tick > 0 and u.sore != u.hit_tick):
				if w.tick / 20 - hit > 40:
					quiet.append("%d:%02d %ds" % [hit / 60, hit % 60, w.tick / 20 - hit])
				hit = w.tick / 20
			if w.tick > 6000:
				low = minf(low, w.players[0].supply)
			for g: Dictionary in w.mission.foe.groups:
				if g.with != 0 and not guards.has(g.with):
					guards[g.with] = [g, g.ids.size(), -1, -1]
			for id: int in guards:
				var q: Array = guards[id]
				var e: RefCounted = w.unit(id)
				if q[2] < 0 and e != null and e.hit_tick > 0:
					q[2] = q[0].ids.size()
				if q[3] < 0 and e == null:
					q[3] = q[0].ids.size()
		for e: Dictionary in w.events:
			if e.e == "die" and e.team == 0 and e.structure:
				var wild: bool = w.camps.any(func(c: Dictionary) -> bool: return c.at.distance_to(e.pos) < 8.0)
				houses += 0 if wild else 1 # the pump on a camp's vent falls to the Brothers and is no house of the base
				if o.say == "1":
					print("  %2d:%02d lost %s at %s%s" % [w.tick / 1200, w.tick / 20 % 60, e.kind, e.pos, ", to the Brothers" if wild else ""])
			if e.e == "say" and o.say == "1":
				print("  %2d:%02d %s   army %d, %d drills, %d halls, %d ore, %d oil" % [w.tick / 1200, w.tick / 20 % 60, e.text, _army().reduce(func(n: float, u: RefCounted) -> float: return n + u.d.supply, 0.0), _drills().size(), _halls().size(), w.players[0].ore, w.players[0].gas])
	var m: RefCounted = w.mission
	var escorts: String = ", ".join(guards.values().map(func(q: Array) -> String: return "%d>%s>%s" % [q[1], q[2] if q[2] >= 0 else "-", q[3] if q[3] >= 0 else "-"]))
	if o.brief == "1" and o.game != "freight":
		print("%-7s %-8s %-6s seed %s %-4s %2d:%02d  %s  killed %d lost %d houses lost %d  army low %d end %d  quiet [%s]  %.1f ms worst %.1f" % [o.difficulty, me, m.foe.mix, o.seed, w.state, w.tick / 1200, w.tick / 20 % 60,
			" ".join(m.goals(w)[0].map(func(g: Dictionary) -> String: return g.get("progress", "-"))), w.players[0].kills, w.players[0].lost, houses, low, w.players[0].supply, ", ".join(quiet), spent / w.tick, worst])
		return
	if o.brief == "1":
		print("%-7s %-8s %-6s %-4s %2d:%02d  stopped %d through %d mail %d dens %d  killed %d lost %d houses lost %d  army low %d end %d  quiet [%s]  escorts [%s]" % [o.difficulty, me, m.foe.mix, w.state, w.tick / 1200, w.tick / 20 % 60,
			m.stopped, m.escaped, m.bonus, m.foe.standing(w), w.players[0].kills, w.players[0].lost, houses, low, w.players[0].supply, ", ".join(quiet), escorts])
		return
	print("== %s %s %s seed %s, %s: %s" % [o.game, me, o.difficulty, o.seed, m.foe.mix, w.state.to_upper()])
	print("  ", m.score)
	print("  ", m.goals(w)[0].map(func(g: Dictionary) -> String: return "%s %s" % [g.text, g.get("progress", "")]), "  army %d" % w.players[0].supply)
	print("  %.2f ms a tick, worst %.1f, %d units at most, print %d" % [spent / w.tick, worst, most, w.print_of()])


## Where the army goes in the other missions; INF: to the camps.
func _goal_of(us: Array, mid: Vector2) -> Vector2:
	var m: RefCounted = w.mission
	var home: Vector2 = w.players[0].get_meta("home")
	var army: float = us.reduce(func(a: float, u: RefCounted) -> float: return a + u.d.supply, 0.0)
	for h: RefCounted in w._houses: # the hall is hit, and not by one or two
		if h.owner == 0 and h.d.get("hall", false) and h.hit_tick > w.tick - 100 and h.hit_tick > 0 and w.near(h.pos, 14.0, 1).size() > 4:
			return h.pos
	if o.game == "long_night":
		var left: float = float(m.until) - w.tick / 20.0
		var strong: bool = m.night >= int(m.d.last) or army > minf(130.0, 45.0 * (m.night + 1) + 20.0)
		if not strong and (m.is_night and left > 8.0 or not m.is_night and left < mid.distance_to(home) / 2.6 + 8.0):
			return home
		var best := Vector2.INF
		var least := INF
		for q: Dictionary in m.marks(w):
			var v: Array = m.hamlets.filter(func(x: Dictionary) -> bool: return x.at == q.p)
			var need := 70.0 if v.is_empty() else _needs(v[0].hold) if v[0].has("hold") else float(v[0].d.guard) * float(m.d.guards[w.difficulty]) / 20.0 + 5.0
			if army < need or q.what == "lair" and m.is_night:
				continue
			var far: float = q.p.distance_to(mid) + (0.0 if v.is_empty() or v[0].d.road < 0 else 25.0 * v[0].d.road)
			if far < least:
				least = far
				best = q.p if v.is_empty() else w.unit(v[0].ids[0]).pos
		return best
	if o.game == "two_ways":
		return _next_hold(army, mid, home)
	var b: RefCounted = w.unit(m.bell)
	if b == null:
		return home
	var foes: Array = w.near(b.pos, 15.0, 1).filter(func(u: RefCounted) -> bool: return not u.structure and not u.tame)
	if o.ring == "1": # as somebody would who looks at it now and then
		var crowd: float = foes.reduce(func(a: float, u: RefCounted) -> float: return a + u.d.cost[0], 0.0)
		var hurt_: float = us.filter(func(u: RefCounted) -> bool: return u.pos.distance_to(b.pos) < 16.0).reduce(func(a: float, u: RefCounted) -> float: return a + u.hp_max - u.hp, 0.0)
		var toll := "toll_call" if not foes.is_empty() and mid.distance_to(b.pos) > 45.0 and army > 20.0 else "toll_stone" if crowd > 900.0 else "toll_mend" if hurt_ > 1500.0 else ""
		if toll != "" and b.hp > b.hp_max * 0.35:
			w.command(0, {"c": "order", "units": [b.id], "o": {"t": "cast", "a": toll}})
	if not foes.is_empty():
		return foes[0].pos
	for q: Dictionary in m.sent: # meet them on their way, near the bell
		for g: Dictionary in q.groups:
			var some: Array = g.ids.map(w.unit).filter(func(u: RefCounted) -> bool: return u != null)
			if not some.is_empty():
				return b.pos + (some[0].pos - b.pos).limit_length(9.0)
	var left: float = m.d.assaults[m.next].at - w.tick / 20.0 if m.next < m.d.assaults.size() else 0.0
	if left < mid.distance_to(b.pos) / 2.8 - 20.0:
		return b.pos
	if not m.holds.all.is_empty():
		var hold := _next_hold(army, mid, home) if left > 45.0 and o.feeders == "1" else Vector2.INF
		if hold != Vector2.INF and (hold.distance_to(mid) < 30.0 or left > hold.distance_to(b.pos) / 2.2):
			return hold
	elif o.feeders == "1":
		for i in [0, 2, 1]:
			if m._standing(w, i):
				var f: Dictionary = m.feeders[i]
				var guard: float = f.group.ids.reduce(func(a: float, id: int) -> float: return a + (w.unit(id).d.cost[0] if w.unit(id) != null else 0.0), 0.0)
				if army > guard / 16.0 + 15.0 and (mid.distance_to(f.at) < 25.0 or left > mid.distance_to(f.at) / 3.0):
					return f.at
	if army < 12.0 and left > 60.0:
		return Vector2.INF
	return b.pos


## On the push land it goes only for lines it has a way to: over a bridge, through the works' wall.
func _open_line(y: float) -> bool:
	if not w.mission.d.get("by_road", false) or y > 130.0:
		return true
	var need: Array = ["the eastern bridge", "the middle bridge", "the western bridge"] if y > 80.0 else ["the long ramp", "the cold ramp"]
	return w.mission.holds.all.any(func(h: Dictionary) -> bool: return h.taken and h.name in need)


func _needs(h: Dictionary) -> float:
	return minf((h.most * 1.1 + h.guns.size() * 2.5) * (0.5 + 0.17 * h.tier) * float(o.dare), float(o.cap) * 0.8)


## The strongholds: the nearest it can take, and until then it waits at home. `INF` if it is too weak for any: to the camps.
func _next_hold(army: float, mid: Vector2, _home: Vector2) -> Vector2:
	var best := {}
	var least := INF
	for h: Dictionary in w.mission.holds.all:
		if h.taken:
			continue
		var need := _needs(h)
		if army < (need * 0.5 if h.at.distance_to(mid) < 24.0 else need):
			continue
		var far: float = h.at.distance_to(mid) + h.tier * 12.0
		if far < least:
			least = far
			best = h
	if best.is_empty():
		return Vector2.INF
	var g: Array = (best.guns + best.houses).filter(func(id: int) -> bool: return w.unit(id) != null)
	if best.at.distance_to(mid) > 30.0 or g.is_empty():
		var boss: RefCounted = w.unit(best.boss)
		return boss.pos if g.is_empty() and boss != null else best.at
	var near := INF
	var to: Vector2 = best.at
	for id: int in g: # one gun after the other, from the front
		if w.unit(id).pos.distance_to(mid) < near:
			near = w.unit(id).pos.distance_to(mid)
			to = w.unit(id).pos
	return to


func _march(us: Array, mid: Vector2) -> void:
	var goal := _goal_of(us, mid)
	if goal == Vector2.INF:
		super._farm()
		return
	var far := us.filter(func(u: RefCounted) -> bool: return u.pos.distance_to(mid) > 16.0)
	if far.size() * 3 > us.size() and mid.distance_to(goal) > 20.0 and w.near(mid, 12.0, 1).is_empty(): # wait for those behind
		var ahead: Array = us.filter(func(u: RefCounted) -> bool: return u.pos.distance_to(goal) < mid.distance_to(goal) - 8.0)
		w.command(0, {"c": "order", "units": ahead.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": w.reachable(mid, mid)}})
		us = us.filter(func(u: RefCounted) -> bool: return not u in ahead)
	w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": w.reachable(mid, goal)}})


## A part of the army stays between the bases and goes wherever a house is hit. How many it is.
func _keep_home(us: Array) -> int:
	var all: float = us.reduce(func(n: float, u: RefCounted) -> float: return n + u.d.supply, 0.0)
	if all < 12.0:
		return 0
	var n := 0
	var sum := 0.0
	while n < us.size() and sum < minf(all * float(o.guard), 40.0):
		sum += us[n].d.supply
		n += 1
	var halls := _halls()
	if halls.is_empty() or n == 0:
		return n
	var goal: Vector2 = halls.reduce(func(a: Vector2, h: RefCounted) -> Vector2: return a + h.pos / halls.size(), Vector2.ZERO)
	var mid: Vector2 = us[0].pos
	var best := INF
	for h: RefCounted in w.units:
		if h.owner == 0 and h.structure and h.hit_tick > w.tick - 100 and h.hit_tick > 0 and h.pos.distance_to(mid) < best:
			best = h.pos.distance_to(mid)
			goal = h.pos
	var who := us.slice(0, n).filter(func(u: RefCounted) -> bool: return u.pos.distance_to(goal) > 8.0 and u.tgt == 0)
	if not who.is_empty():
		w.command(0, {"c": "order", "units": who.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": w.reachable(mid, goal)}})
	return n


## Every power as it is ready: where most foes stand near the army; what helps his own goes to the army when it is hit.
func _call(us: Array, mid: Vector2) -> void:
	var p: RefCounted = w.players[0]
	var foes: Array = w.near(mid, 16.0, 1).filter(func(f: RefCounted) -> bool: return not f.tame and w.can_see(0, f))
	if foes.size() < 4:
		return
	var at := Vector2.ZERO
	for f: RefCounted in foes:
		at += f.pos / foes.size()
	at = foes.reduce(func(a: RefCounted, f: RefCounted) -> RefCounted: return f if f.pos.distance_to(at) < a.pos.distance_to(at) else a).pos
	var hurt_: bool = us.any(func(u: RefCounted) -> bool: return u.hit_tick > w.tick - 60)
	for k: String in p.c.powers:
		if w.power_left(0, k) <= 0.0 and (hurt_ or not k in ["p_dewfall", "p_honey"]):
			w.command(0, {"c": "power", "k": k, "p": mid if k in ["p_standard", "p_honey", "p_field"] else at})


## Where the army goes: to a train that rolls or is announced, home if the base is hit, else to a camp.
func _farm() -> void:
	var us: Array = _army().filter(func(u: RefCounted) -> bool: return u.d.armed or u.d.has("heal"))
	us = us.slice(_keep_home(us))
	if us.is_empty():
		return
	var mid := Vector2.ZERO
	for u: RefCounted in us:
		mid += u.pos / us.size()
	if o.game != "freight":
		if o.powers == "1":
			_call(us, mid)
		_march(us, mid)
		return
	var goal := Vector2.INF
	var close := INF # the train that is nearest to getting away comes first, the mail only if there is no other
	for m: Dictionary in w.mission.marks(w):
		if not m.what in ["train", "mail", "gate"] or not _open_line(m.p.y):
			continue
		var at: Vector2 = m.p
		var far := at.x + (0.0 if m.what == "train" else 1000.0)
		if far < close:
			close = far
			goal = Vector2(w.size.x * 0.56 if m.what == "gate" else maxf(8.0, at.x - 20.0) if at.x < mid.x + 20.0 and at.distance_to(mid) > 12.0 else at.x, at.y)
	if close > w.size.x * 0.75 and w.size.x < 200: # there is time to help at home, if it is more than a few
		for h: RefCounted in w.units:
			if h.owner == 0 and h.structure and h.hit_tick > w.tick - 100 and h.hit_tick > 0 and w.near(h.pos, 12.0, 1).size() > 5:
				goal = h.pos
				break
	for h: RefCounted in w._houses: # and always if the hall is about to fall
		if h.owner == 0 and h.d.get("hall", false) and h.hp + h.shield < (h.hp_max + h.shield_max) * 0.6 and h.hit_tick > w.tick - 200 and (close > 60.0 or h == w.nearest_hall(Vector2.ZERO, 0)):
			goal = h.pos
	if o.powers == "1":
		_call(us, mid)
	if goal == Vector2.INF and o.dens == "1" and w.players[0].supply >= 60.0 and w.mission.next < w.mission.d.trains.size() and w.mission.d.trains[w.mission.next].at - w.tick / 20.0 > 70.0:
		for h: RefCounted in w._houses:
			if h.kind == "blight_hall" and h.hp > 0.0 and (goal == Vector2.INF or h.pos.distance_to(mid) < goal.distance_to(mid)):
				goal = h.pos
	if goal == Vector2.INF and w.mission.d.get("by_road", false):
		goal = _next_hold(us.reduce(func(a: float, u: RefCounted) -> float: return a + u.d.supply, 0.0), mid, mid)
	if goal == Vector2.INF:
		if o.camps == "1":
			super()
		elif mid.distance_to(w.players[0].get_meta("home")) > 10.0:
			w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": w.players[0].get_meta("home")}})
		return
	var train: RefCounted = null
	for q: Dictionary in w.mission.rolling:
		var u: RefCounted = w.unit(q.id)
		if u != null and w.can_see(0, u) and u.pos.distance_to(mid) < 14.0:
			train = u
	var ids := us.map(func(u: RefCounted) -> int: return u.id)
	if train != null and w.near(train.pos, 9.0, 1).filter(func(f: RefCounted) -> bool: return f.d.armed).size() < 3:
		w.command(0, {"c": "order", "units": ids, "o": {"t": "attack", "u": train.id}})
	else:
		w.command(0, {"c": "order", "units": ids, "o": {"t": "amove", "p": w.reachable(mid, goal)}})
