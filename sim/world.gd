extends "res://sim/powers.gd"
## The whole game state and its tick. No Node, no input, no clock: the same commands on the same ticks give the same game.

const Player := preload("res://sim/player.gd")


func begin(o: Dictionary) -> void:
	Defs.load_all()
	rng.seed = int(o.get("seed", 1))
	difficulty = o.get("difficulty", "normal")
	mutator = o.get("mutator", "none")
	diff = Defs.DIFF[difficulty]
	load_map(o.map if o.has("map") else Defs.read("res://data/maps/%s.json" % o.mission))
	for i in 3:
		var p := Player.new()
		p.id = i
		p.team = 0 if i < 2 else 1
		p.commander = o.commanders[i] if i < 2 else ""
		p.c = Defs.COMMANDERS.get(p.commander, {"powers": [], "race": "blight"})
		p.name = p.c.get("name", "The Blight")
		p.ore = float(o.get("ore", 150)) if i == 0 else 150.0
		p.gas = float(o.get("oil", 0)) if i == 0 else 0.0
		for k: String in p.c.powers:
			p.power_at[k] = Defs.ticks(Defs.POWERS[k].first)
		if p.commander == "shepherd":
			p.hero_back = 45 * TICK
		players.append(p)
	for q: Array in map.ore:
		spawn("ore", 3, Vector2(q[0], q[1]))
	for q: Array in map.vents:
		spawn("vent", 3, Vector2(q[0], q[1]))
	for i in 2 if not map.has("bare") else 0: # tests put up what they need themselves
		_settle(players[i], Vector2(map.starts[i][0], map.starts[i][1]))
	recount()
	_grounds()
	_fill_buckets()
	_look()


func _settle(p: RefCounted, at: Vector2) -> void:
	var hall := spawn(p.c.hall, p.id, at)
	hall.larvae = 3
	hall.born = -30 * TICK
	var node := nearest_ore(at, p.id)
	var dir := (node.pos - at).normalized()
	for i in 12:
		var w := spawn(p.c.worker, p.id, near_free(at + dir.rotated((i - 5.5) * 0.12) * (hall.r + 1.4)))
		w.orders = [{"t": "gather", "u": nearest_ore(w.pos, p.id).id, "s": 0}]
		unit(w.orders[0].u).stuck += 1 # so that they spread
	for u in units:
		if u.d.has("resource"):
			u.stuck = 0
	if p.commander == "shepherd":
		spawn("blowfly", p.id, at + Vector2(3, -3))


func step() -> void:
	events = events.slice(_told)
	_told = 0
	if state != "playing":
		_told = events.size()
		return
	tick += 1
	_paths_left = PATHS
	_fill_buckets()
	if tick % 5 == 0:
		_detect()
	if tick % 6 == 0:
		_look()
	if moss_changed >= tick - 1 or tick % (TICK * 2) == 0:
		_grounds()
	if tick % 10 == 0:
		recount()
	for i in units.size():
		var u := units[i]
		if u.hp > 0.0 and u.team < 2 and not u.d.has("resource"):
			_tick_unit(u)
	_part()
	_fly_shots()
	_zones()
	_heroes()
	_reap()
	_lost_all()
	_told = events.size()


func _tick_unit(u: Unit) -> void:
	u.was = u.pos
	if u.dies != 0 and tick >= u.dies:
		u.guard_t = tick + 9999
		kill(u, null)
		return
	_wane(u)
	if u.hp <= 0.0:
		return
	if u.structure:
		if u.built >= 1.0:
			_live(u)
		_work(u)
		if u.built >= 1.0 and u.powered and not u.stunned:
			for i in u.cds.size():
				u.cds[i] -= DT * u.m_attack
			if not u.orders.is_empty() and u.orders[0].t == "attack": # told whom to shoot
				var t := unit(u.orders[0].u)
				if not may_attack(u, t) or not attack(u, t, false):
					u.orders.pop_front()
			elif u.d.armed:
				engage(u, 0.0)
			if not u.cargo.is_empty() and u.d.has("bunker"):
				for id: int in u.cargo:
					var c := unit(id)
					if c != null:
						c.pos = u.pos
						for i in c.cds.size():
							c.cds[i] -= DT * c.m_attack
						if c.d.armed and c.d.w[0].r >= 2.0:
							strafe(c)
			if not u.orders.is_empty() and u.orders[0].t == "cast":
				var o: Dictionary = u.orders.pop_front()
				run_cast(u, o)
		return
	if u.inside != 0:
		var host := unit(u.inside)
		if host != null:
			u.pos = host.pos
		return
	if u.hidden > 0.0:
		u.hidden -= DT
	for i in u.cds.size():
		if u.cds[i] > -1.0:
			u.cds[i] -= DT * u.m_attack
	_live(u)
	if u.hidden > 0.0 and (u.orders.is_empty() or u.orders[0].t != "gather"):
		return # it comes out first
	if _channel(u) or u.stunned:
		u.moving = false
		return
	_act(u)


## What a unit does with the first of its orders.
func _act(u: Unit) -> void:
	if u.orders.is_empty():
		_idle(u)
		return
	var o: Dictionary = u.orders[0]
	var over := false
	if u.d.has("rooted") and o.t in ["move", "flee", "patrol", "follow", "board", "gather", "repair"]:
		o = {"t": "none"}
		u.orders[0] = o
		over = true
	match o.t:
		"move":
			if u.d.has("move_fire"):
				strafe(u)
			over = go(u, o.p)
		"flee":
			over = go(u, o.p) or tick >= o.until
		"amove":
			if _mind(u):
				pass
			elif not engage(u, minf(float(u.d.sight), 9.0) - 3.0):
				over = go(u, o.p) or u.d.has("rooted")
			elif u.d.has("move_fire") and u.moving:
				strafe(u)
		"attack":
			var t := unit(o.u)
			if not may_attack(u, t) or weapon_for(u, t) < 0:
				over = true
			else:
				u.tgt = t.id
				over = not attack(u, t, true)
		"hold":
			u.moving = false
			engage(u, 0.0)
		"patrol":
			if not engage(u, 5.0) and go(u, o.p):
				var p: Vector2 = o.p
				o.p = o.q
				o["q"] = p
		"board":
			var t := unit(o.u)
			if t == null or not may_board(u, t):
				over = true
			elif gap(u, t) < 0.8:
				board(t, u)
				return
			else:
				go(u, t.pos, 0.4)
		"follow":
			var t := unit(o.u)
			if t == null or t.hp <= 0.0:
				over = true
			elif gap(u, t) > 1.5:
				go(u, t.pos)
			else:
				u.moving = false
		"cast":
			over = run_cast(u, o)
		"gather":
			over = _gather(u, o)
		"build":
			over = _go_build(u, o)
		"construct":
			over = _construct(u, o)
		"repair":
			over = _repair(u, o)
	if over and not u.orders.is_empty() and u.orders[0] == o:
		u.orders.pop_front()
		u.path_to = Vector2.INF
		if u.orders.is_empty():
			u.moving = false
			u.home = u.pos
			u.stray = false
			if u.d.has("worker") and o.t in ["build", "construct"] and unit(u.last_node) != null:
				u.orders = [{"t": "gather", "u": u.last_node, "s": 0}]


## Who has no weapon keeps behind those who have one. True while it has something better to do than walk on.
func _mind(u: Unit) -> bool:
	if u.d.armed:
		return false
	if u.d.has("heal"):
		var t := unit(u.tgt)
		if t != null and t.team == u.team and t.hp < t.hp_max:
			u.moving = false
			return true
	if (tick + u.id) % 5 == 0:
		var foes := near(u.pos, 8.0, 1 - u.team)
		u.heat = 1 if foes.any(func(f: Unit) -> bool: return f.d.armed and may_attack(u, f)) else 0
	if u.heat > 0:
		u.moving = false
		return true
	return false


func _idle(u: Unit) -> void:
	u.moving = false
	if u.d.has("worker") or u.d.has("ghost"):
		if u.d.has("worker") and u.owner < 2 and u.tag == "loader":
			var node := nearest_ore(u.pos, u.owner)
			if node != null:
				u.orders = [{"t": "gather", "u": node.id, "s": 0}]
		elif auto_of(u).get("repair", false) and (tick + u.id) % 10 == 0 and players[u.owner].ore >= 1.0:
			var worst: Unit = null
			for t in near(u.pos, 8.0, u.team):
				if t != u and t.built >= 1.0 and t.hp < t.hp_max and not t.mirage and t.dies == 0 and (t.structure or t.attr("mech")) and (worst == null or gap(u, t) < gap(u, worst)):
					worst = t
			if worst != null:
				u.orders = [{"t": "repair", "u": worst.id}]
		return
	if u.d.armed and not u.d.has("rooted"):
		if u.d.has("suicide") and u.team == 0:
			return
		if engage(u, 5.0, u.home):
			u.stray = u.stray or u.moving
			return
	elif u.d.armed:
		engage(u, 0.0)
		return
	if u.stray:
		if go(u, u.home, 0.6):
			u.stray = false
	elif u.pos.distance_to(u.home) > 0.05:
		u.home = u.home.lerp(u.pos, 0.2) # pushed aside, it stays there


func _reap() -> void:
	var any := false
	for u in units:
		if u.hp <= 0.0:
			any = true
			if u.structure and u.tag != "taken":
				block(plot(u.kind, u.pos), false)
				moss_changed = tick
			by_id.erase(u.id)
	if any:
		var pumps := units.filter(func(u: Unit) -> bool: return u.hp <= 0.0 and u.d.has("gas"))
		units = units.filter(func(u: Unit) -> bool: return u.hp > 0.0)
		for b: Unit in pumps: # the vent is still there
			spawn("vent", 3, b.pos).amount = b.amount


func _lost_all() -> void:
	if tick % TICK != 0 or state != "playing":
		return
	if not units.any(func(u: Unit) -> bool: return u.owner < 2 and u.structure):
		state = "lost"
		emit("over", Vector2.ZERO)


# --- what a player can say ---

## Every command of a player, person or script. Gives back why it cannot be, or "".
func command(owner: int, c: Dictionary) -> String:
	if state != "playing":
		return ""
	match c.c:
		"order":
			return _order(owner, c)
		"train":
			var err := "Cannot train that"
			var best: Unit = null
			for id: int in c.b:
				var b := unit(id)
				if b == null or b.owner != owner or b.built < 1.0 or not c.k in b.d.makes or (b.d.has("larva") and b.larvae <= 0 and best != null):
					continue
				if best == null or b.queue.size() / float(b.d.get("slots", 1)) < best.queue.size() / float(best.d.get("slots", 1)) or (b.d.has("larva") and b.larvae > best.larvae):
					best = b
			if best != null:
				err = train(best, c.k)
			return err
		"research":
			var b := unit(c.b)
			return research(b, c.k) if b != null and b.owner == owner else ""
		"cancel":
			var b := unit(c.b)
			return cancel(b, c.i) if b != null and b.owner == owner else ""
		"warp":
			return warp(owner, c.k, c.p)
		"rally":
			for id: int in c.b:
				var b := unit(id)
				if b != null and b.owner == owner and b.structure:
					b.rally = c.p
					b.rally_u = c.get("u", 0)
			return ""
		"power":
			return power(owner, c.k, c.p)
		"build":
			return _tell_build(owner, c)
		"let_out": # one passenger; the ability unload lets out all
			var b := unit(c.b)
			if b != null and b.owner == owner and c.u in b.cargo:
				if land_at(b.pos) == VOID:
					return "No room there"
				var rest := b.cargo.filter(func(id: int) -> bool: return id != c.u)
				b.cargo = [c.u]
				let_out(b, b.pos)
				b.cargo = rest
			return ""
		"auto":
			for id: int in c.units:
				var u := unit(id)
				if u != null and u.owner == owner and u.d.get("auto", {}).has(c.a):
					u.auto[c.a] = bool(c.on)
			return ""
	return "?"


func _tell_build(owner: int, c: Dictionary) -> String:
	var d: Dictionary = Defs.UNITS[c.k]
	if d.race != players[owner].c.race or not d.has("structure") or c.k == "tumor":
		return "Cannot build that"
	var miss := lacks(owner, d)
	if miss != "":
		return "Needs " + name_of(miss)
	var p := on_grid(c.k, c.p)
	var err := place_error(owner, c.k, p)
	if err == "":
		err = can_pay(owner, d.cost)
	if err != "":
		return err
	var best: Unit = null
	for id: int in c.units:
		var u := unit(id)
		if u == null or u.owner != owner or not u.d.has("worker") or u.dies != 0 or u.mirage or u.inside != 0 or u.buff("control"):
			continue
		if best == null or _busy_building(u) < _busy_building(best) or (_busy_building(u) == _busy_building(best) and u.pos.distance_to(c.p) < best.pos.distance_to(c.p)):
			best = u
	if best == null:
		return "Needs a worker"
	var o := {"t": "build", "k": c.k, "p": p}
	if c.get("q", false) and _busy_building(best) > 0:
		best.orders.append(o)
	else:
		best.orders = [o]
	best.path_to = Vector2.INF
	return ""


func _busy_building(u: Unit) -> int:
	return u.orders.filter(func(o: Dictionary) -> bool: return o.t in ["build", "construct"]).size()


const ORDERS := ["move", "amove", "patrol", "attack", "hold", "stop", "follow", "board", "repair", "construct", "gather", "return", "cast"]


func _order(owner: int, c: Dictionary) -> String:
	if not c.o.t in ORDERS:
		return "?"
	if c.o.t in ["attack", "follow", "board", "repair", "construct", "gather"] and unit(c.o.get("u", 0)) == null:
		return "It is gone"
	var them: Array[Unit] = []
	for id: int in c.units:
		var u := unit(id)
		if u != null and u.owner == owner and u.hp > 0.0 and u.inside == 0 and not u.d.has("rail"):
			them.append(u)
	if them.is_empty():
		return ""
	var o: Dictionary = c.o
	var add: bool = c.get("q", false)
	if o.t == "cast":
		return _tell_cast(them, o, add)
	var slots := {}
	if o.has("p"):
		slots = _slots(them, o.p)
	for u in them:
		if u.structure and o.t != "stop":
			if o.t == "attack" and u.d.armed and may_attack(u, unit(o.u)):
				u.tgt = o.u
				u.orders = [{"t": "attack", "u": o.u}]
			continue
		if o.t == "stop":
			u.orders.clear()
			stop_cast(u)
			u.tgt = 0
			u.home = u.pos
			u.stray = false
			continue
		var mine := o.duplicate()
		match o.t:
			"gather":
				if not u.d.has("worker") or u.mirage or not may_dig(owner, unit(o.u)):
					mine = {"t": "move", "p": unit(o.u).pos}
				else:
					mine["s"] = 2 if u.carry > 0 else 0
			"return":
				if u.carry == 0 or not u.d.has("worker") or u.mirage:
					continue
				mine = {"t": "gather", "u": u.last_node, "s": 2}
			"repair":
				if u.kind != "mechanic" or u.mirage:
					mine = {"t": "follow", "u": o.u}
			"attack":
				var t := unit(o.u)
				if t != null and (weapon_for(u, t) < 0 or t.team == u.team):
					mine = {"t": "move", "p": t.pos}
			"construct":
				if u.kind != "mechanic" or u.mirage or unit(o.u).owner != owner or unit(o.u).built >= 1.0 or unit(o.u).d.race != "humans":
					continue
				mine["k"] = unit(o.u).kind if unit(o.u) != null else ""
			"board":
				if not may_board(u, unit(o.u)):
					continue
		if mine.has("p") and slots.has(u.id):
			mine.p = slots[u.id]
		if mine.t == "patrol":
			mine["q"] = u.pos
		if add and not u.orders.is_empty():
			u.orders.append(mine)
		else:
			u.orders = [mine]
			u.path_to = Vector2.INF
			u.tgt = 0
			stop_cast(u)
			u.stuck = 0
	return ""


## Room for everybody round a point, the nearest first.
func _slots(them: Array[Unit], p: Vector2) -> Dictionary:
	var out := {}
	if them.size() == 1:
		out[them[0].id] = p
		return out
	var order := them.duplicate()
	order.sort_custom(func(a: Unit, b: Unit) -> bool:
		var da := a.pos.distance_squared_to(p)
		var db := b.pos.distance_squared_to(p)
		return da < db if da != db else a.id < b.id)
	var area := 0.0
	for u: Unit in order:
		area += u.r * u.r * 1.5
		var i := out.size()
		var q := p + Vector2.from_angle(i * 2.39996) * sqrt(area)
		if not u.air and (not free_at(q) or not clear_way(near_free(p), q)):
			q = p
		out[u.id] = q
	return out


func _tell_cast(them: Array[Unit], o: Dictionary, add: bool) -> String:
	var a: String = o.a
	var ab := spot(a)
	if a == "merge":
		return _tell_merge(them, add)
	var able: Array[Unit] = []
	var err := "Cannot do that now"
	var aim: String = ab.get("aim", "")
	if (aim == "point" and not o.has("p")) or (not aim in ["", "point"] and unit(o.get("u", 0)) == null):
		return "Not a target for that"
	for u in them:
		if not a in u.d.abilities:
			continue
		var e := cast_error(u, a)
		if e == "" and aim == "point":
			e = point_error(u, a, o.p) if not add else ""
		if e == "" and aim != "" and (u.structure or u.d.has("rooted")) and not ab.has("free") and a != "unload":
			var goal := unit(o.get("u", 0))
			if u.pos.distance_to(o.p if goal == null else goal.pos) > range_of(u, a) + u.r + (goal.r if goal != null else 0.0):
				e = "Out of range"
		if e == "":
			able.append(u)
		else:
			err = e
	if able.is_empty():
		return err
	var t := unit(o.get("u", 0))
	if ab.get("aim", "") not in ["", "point"]:
		able = able.filter(func(u: Unit) -> bool: return good_target(u, a, t))
		if able.is_empty():
			return "Not a target for that"
	if ab.has("toggle") and able.any(func(u: Unit) -> bool: return not u.buff("cloak")): # first all of them on, then all off
		able = able.filter(func(u: Unit) -> bool: return not u.buff("cloak"))
	if a == "drink" or ab.has("aim") and not a in ["blink", "blink_dark", "shade", "burrow", "defend", "unload", "hatch", "bile", "lock_on", "nova_ball", "jump"]:
		# one at a time, whoever is nearest and has most energy
		var at: Vector2 = t.pos if t != null else o.get("p", them[0].pos)
		able.sort_custom(func(x: Unit, y: Unit) -> bool:
			var fx := x.pos.distance_to(at) + _queued(x, a) * 100.0
			var fy := y.pos.distance_to(at) + _queued(y, a) * 100.0
			return fx < fy if fx != fy else x.id < y.id)
		able = [able[0]]
	for u in able:
		var mine := o.duplicate()
		var now: bool = not ab.has("aim") and not ab.has("to") and not ab.has("channel") and not ab.has("grow")
		if now and not add:
			begin_cast(u, a, u.pos, null)
		elif add and not u.orders.is_empty():
			u.orders.append(mine)
		elif u.structure:
			u.orders = [mine]
		else:
			var then: Array = u.orders if ab.has("aim") and not u.orders.is_empty() and u.orders[0].t in ["amove", "gather"] else []
			stop_cast(u)
			u.orders = [mine] + then
			u.path_to = Vector2.INF
	return ""


## Pairs them off, each with the nearest; one alone looks for a mate beside it.
func _tell_merge(them: Array[Unit], add: bool) -> String:
	var left := them.filter(can_merge)
	if left.is_empty():
		return "Cannot do that now"
	if left.size() == 1:
		var one: Unit = left[0]
		for o in near(one.pos, 8.0, one.team):
			if o != one and o.owner == one.owner and can_merge(o) and (left.size() == 1 or o.pos.distance_to(one.pos) < left[1].pos.distance_to(one.pos)):
				left = [one, o]
		if left.size() == 1:
			return "Needs two"
	while left.size() >= 2:
		var one: Unit = left.pop_front()
		var mate: Unit = left[0]
		for o: Unit in left:
			if o.pos.distance_squared_to(one.pos) < mate.pos.distance_squared_to(one.pos):
				mate = o
		left.erase(mate)
		for pair: Array in [[one, mate], [mate, one]]:
			var o := {"t": "cast", "a": "merge", "u": pair[1].id}
			if add:
				pair[0].orders.append(o)
			else:
				stop_cast(pair[0])
				pair[0].orders = [o]
				pair[0].path_to = Vector2.INF
	return ""


func _queued(u: Unit, a: String) -> int:
	return u.orders.filter(func(o: Dictionary) -> bool: return o.t == "cast" and o.a == a).size()


## All that decides how the game goes on, as one number: two machines that agree on it are in step.
func print_of() -> int:
	var all: Array = [tick, rng.state, units.size()]
	for p: RefCounted in players:
		all.append_array([p.ore, p.gas, p.supply])
	for u in units:
		all.append_array([u.id, u.pos, u.hp])
	return hash(all)
