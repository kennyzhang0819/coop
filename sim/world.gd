extends "res://sim/powers.gd"
## The whole game state and its tick. No Node, no input, no clock: the same commands on the same ticks give the same game.

const Player := preload("res://sim/player.gd")

const HEAL_LOOK := 9.0

var probe := Callable() # told after each part of a tick, by tools/sim_bench.gd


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
	for u in _doers: # they have their orders now
		_enlist(u)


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
	var probing := probe.is_valid()
	_effort = EFFORT
	_fill_buckets()
	if probing: probe.call("buckets")
	if tick % 5 == 0:
		_detect()
	if probing: probe.call("detect")
	if tick % 6 == 0:
		_show_sight()
	if probing: probe.call("sight")
	if moss_changed >= tick - 1 or tick % (TICK * 2) == 0:
		_grounds()
	if probing: probe.call("grounds")
	if tick % 10 == 0:
		recount()
	if probing: probe.call("count")
	var w := size.x
	for i in _doers.size(): # those born now start next tick
		var u := _doers[i]
		if tick < u.wake and (tick + u.slot) & 3 != 1 and u.buffs.is_empty() and not u.each_tick:
			if u.coast > 0: # goes on as it goes
				u.coast -= 1
				var to := u.pos + u.vel
				var rim := _rim[int(to.x) + int(to.y) * w]
				if u.flies or rim == 255:
					_shift(u, to)
					to = u.pos
				else:
					if rim != 0:
						to = _out(to, u.keep)
					u.pos = to
				_px[u.slot] = to
		else:
			_tick_unit(u)
	if probing: probe.call("units")
	_part()
	if probing: probe.call("part")
	_fly_shots()
	if probing: probe.call("shots")
	_zones()
	if probing: probe.call("zones")
	_heroes()
	_reap()
	_lost_all()
	_told = events.size()
	if probing: probe.call("rest")


## A unit's whole tick: whenever it is to think, has buffs or is a building, and else every fourth tick.
func _tick_unit(u: Unit) -> void:
	if u.hp <= 0.0:
		return
	var s := u.slot
	if u.dies != 0 and tick >= u.dies:
		u.guard_t = tick + 9999
		kill(u, null)
		return
	var buffed := not u.buffs.is_empty()
	if buffed or u.wet or (tick + s) & 31 == 1:
		u.wet = buffed
		_wane(u)
		if u.hp <= 0.0:
			return
		if u.stunned or u.rooted:
			u.coast = 0
			u.wake = 0
	var fourth := (tick + s) & 3 == 1
	if fourth:
		if u.looked != _window and u.team == 0:
			_peek(u)
		u.alarmed = _warned(u.team, u.pos)
		if buffed or (tick + s) & 7 == 1 or (u.team == 1 and u.alarmed):
			_enlist(u)
		if u.hidden > 0.0:
			u.hidden -= DT * 4.0
	if u.structure:
		_tick_house(u, buffed, fourth)
		return
	if u.inside != 0:
		var host := unit(u.inside)
		if host != null:
			u.pos = host.pos
		u.wake = tick + 1
		return
	if buffed or u.each_tick:
		_live(u)
	elif fourth and (u.lively or u.shield < u.shield_max):
		_live(u, DT * 4.0)
	if tick < u.wake:
		if u.coast > 0:
			u.coast -= 1
			_shift(u, u.pos + u.vel)
			_px[s] = u.pos
		return
	_think(u)
	_px[s] = u.pos
	_go[s] = u.vel if u.moving else Vector2.ZERO


func _think(u: Unit) -> void:
	var since := tick - u.last
	for i in u.cds.size():
		if u.cds[i] > -1.0:
			u.cds[i] -= DT * u.m_attack * since
	u.coast = 0
	u.wake = tick + 1
	if u.hidden > 0.0 and (u.orders.is_empty() or u.orders[0].t != "gather"):
		u.last = tick
		return # it comes out first
	if (not u.channel.is_empty() and _channel(u)) or u.stunned:
		u.moving = false
	else:
		_act(u)
	if u.aim_to != INF and u.tgt == 0 and u.channel.is_empty() and not u.buff("locking"):
		swing(u, Vector2.INF)
	u.last = tick
	if u.dies != 0 and u.wake > u.dies:
		u.wake = u.dies


func _tick_house(u: Unit, buffed: bool, fourth: bool) -> void:
	var up := u.built >= 1.0
	if up:
		if buffed or u.helps:
			_live(u)
		elif fourth and (u.lively or u.shield < u.shield_max):
			_live(u, DT * 4.0)
	if not up or buffed or not u.queue.is_empty() or fourth:
		_work(u, DT * mini(tick - u.last, 4))
		u.last = tick
	if u.built < 1.0 or not u.powered or u.stunned:
		return
	if u.armed:
		for i in u.cds.size():
			u.cds[i] -= DT * u.m_attack
		if not u.orders.is_empty() and u.orders[0].t == "attack": # told whom to shoot
			var t := unit(u.orders[0].u)
			if not may_hit(u, t) or not attack(u, t, false):
				u.orders.pop_front()
				u.tgt = 0
		elif tick >= u.wake:
			_rest(u)
			if not engage(u, 0.0) and u.turret > 0.0 and u.aim_to != INF:
				u.aim = aim_of(u) # it stays as it stood
				u.face = u.aim
				swing(u, Vector2.INF)
	if not u.cargo.is_empty() and u.d.has("bunker"):
		var goal: Unit = unit(u.orders[0].u) if not u.orders.is_empty() and u.orders[0].t == "attack" else null
		if goal != null and not may_hit(u, goal):
			goal = null
		if goal == null and not u.orders.is_empty() and u.orders[0].t == "attack":
			u.orders.pop_front()
		for id: int in u.cargo:
			var c := unit(id)
			if c != null:
				c.pos = u.pos
				for i in c.cds.size():
					c.cds[i] -= DT * c.m_attack
				if c.armed and c.d.w[0].r >= 2.0 and not (goal != null and _shoot_told(c, goal)):
					strafe(c)
		if goal != null and not u.cargo.any(func(id: int) -> bool: return unit(id) != null and weapon_for(unit(id), goal) >= 0 and _can_now(unit(id), goal)):
			u.orders.pop_front()
	if not u.orders.is_empty() and u.orders[0].t == "cast":
		var o: Dictionary = u.orders.pop_front()
		run_cast(u, o)


## One in a safehouse shoots at whom the house was told to; false if it cannot.
func _shoot_told(c: Unit, t: Unit) -> bool:
	var wi := weapon_for(c, t)
	if wi < 0 or not _can_now(c, t):
		return false
	c.tgt = t.id
	if c.cds[wi] <= 0.0 and not c.stunned and not c.disarmed:
		fire(c, wi, t)
	return true


## What a unit does with the first of its orders.
func _act(u: Unit) -> void:
	if u.orders.is_empty():
		_idle(u)
		return
	var o: Dictionary = u.orders[0]
	var over := false
	if u.planted and o.t in ["move", "flee", "patrol", "follow", "board", "gather", "repair"]:
		o = {"t": "none"}
		u.orders[0] = o
		over = true
	match o.t:
		"move":
			if u.strafes:
				strafe(u)
			over = go(u, o.p)
		"flee":
			over = go(u, o.p) or tick >= o.until
		"amove":
			if _mind(u):
				pass
			elif not engage(u, minf(u.sight, 9.0) - 3.0):
				over = go(u, o.p) or u.planted
			elif u.strafes and u.moving:
				strafe(u)
		"attack":
			var t := unit(o.u)
			if not may_hit(u, t) or weapon_for(u, t) < 0:
				# only out of sight: to where it was last seen, and on if it shows again
				over = not o.has("seen") or t == null or t.hp <= 0.0 or can_see(u.team, t) or not (t.seen or not t.cloaked) or u.stays or go(u, o.seen, 0.5)
			else:
				if u.team == 0 and t.team != 0:
					o["seen"] = t.pos
				u.tgt = t.id
				over = not attack(u, t, true)
			if over:
				u.tgt = 0
		"hold":
			u.moving = false
			_rest(u)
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
			elif gap(u, t) > (0.8 if u.moving and t.moving else 1.5): # or it would stop and start behind who walks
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
	if u.armed:
		return false
	if u.d.has("heal"):
		var t := unit(u.tgt)
		if t != null and t.team == u.team and t.hp < t.hp_max:
			u.moving = false
			return true
		t = _hurt_near(u)
		if t != null:
			go(u, t.pos, 0.1, float(u.d.heal.r) * 0.8 + t.r + u.r)
			return true
	if _each(u, 5):
		var foes := near(u.pos, 8.0, 1 - u.team)
		u.heat = 1 if foes.any(func(f: Unit) -> bool: return f.d.armed and may_attack(u, f)) else 0
	if u.heat > 0:
		u.moving = false
		return true
	return false


## Whom a healer that has nobody in reach flies to: the worst off of those it can heal, or null.
func _hurt_near(u: Unit) -> Unit:
	if u.energy < 1.0 or u.mirage or not auto_of(u).get("heal", true):
		return null
	if _each(u, 10):
		u.shun = 0
		var low := INF
		for o in near(u.pos, HEAL_LOOK, u.team):
			if o != u and not o.structure and o.hp < o.hp_max and o.attr(u.d.heal.attr) and _mine_to_heal(u, o) and o.pos.distance_to(u.home) < HEAL_LOOK * 1.5:
				var s: float = o.hp / o.hp_max + (1.0 if o.worker else 0.0)
				if s < low:
					low = s
					u.shun = o.id
	var t := unit(u.shun)
	return t if t != null and t.hp > 0.0 and t.hp < t.hp_max and t.inside == 0 else null


func _idle(u: Unit) -> void:
	if u.mends:
		var t := unit(u.tgt) if unit(u.tgt) != null else _hurt_near(u)
		if t != null and gap(u, t) <= float(u.d.heal.r) * 0.9: # in its reach
			u.moving = false
			_rest(u, 0.3)
			return
		if t != null:
			u.stray = true
			go(u, t.pos, 0.1, float(u.d.heal.r) * 0.8 + t.r + u.r)
			return
	u.moving = false
	_rest(u)
	if u.d.has("worker") or u.d.has("ghost"):
		if u.d.has("worker") and u.owner < 2 and u.tag == "loader":
			var node := nearest_ore(u.pos, u.owner)
			if node != null:
				u.orders = [{"t": "gather", "u": node.id, "s": 0}]
		elif auto_of(u).get("repair", false) and _each(u, 10) and players[u.owner].ore >= 1.0:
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
			u.home = u.pos
	elif u.pos.distance_squared_to(u.home) > 0.0025:
		if _wait[u.slot] < tick - TICK * 8: # pushed aside, it stays there
			u.home = u.home.lerp(u.pos, 0.2)
		elif _wait[u.slot] < tick - TICK and u.pos.distance_squared_to(u.home) > 1.0: # it stepped far aside for somebody, and comes back
			u.stray = true


func _reap() -> void:
	var fallen: Array[Unit] = []
	for u in _nodes:
		if u.hp <= 0.0:
			fallen.append(u)
	for u in _doers:
		if u.hp <= 0.0:
			fallen.append(u)
	for u in fallen:
		if u.structure and u.tag != "taken":
			block(plot(u.kind, u.pos), false)
			moss_changed = tick
		_houses.erase(u)
		by_id.erase(u.id)
		units.erase(u)
		if u.slot < 0:
			_nodes.erase(u)
		else:
			_doers.erase(u)
			_leave(u)
	for u in fallen:
		if u.d.has("gas"): # the vent is still there
			spawn("vent", 3, u.pos).amount = u.amount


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
	if o.t == "attack":
		var err := ""
		var goal := unit(o.u)
		for u in them:
			err = attack_error(u, goal, not add)
			if err == "":
				break
		if err != "":
			return err
	var slots := {}
	var mid := Vector2.ZERO
	for u in them:
		mid += u.pos / them.size()
	if o.has("p"):
		slots = _slots(them, o.p)
	for u in them:
		if u.structure and o.t != "stop":
			if o.t == "attack" and attack_error(u, unit(o.u), not add) == "":
				if not add:
					u.orders.clear()
					u.tgt = o.u if u.armed else 0
				u.orders.append({"t": "attack", "u": o.u})
			continue
		u.wake = 0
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
				if attack_error(u, t, not add) != "":
					if t.team != 1 - u.team or u.stays: # nobody walks up to a friend that others are to kill
						continue
					mine = {"t": "move", "p": t.pos}
				elif u.team == 0 and t.team != 0:
					mine["seen"] = t.pos
			"construct":
				if u.kind != "mechanic" or u.mirage or unit(o.u).owner != owner or unit(o.u).built >= 1.0 or unit(o.u).d.race != "humans":
					continue
				mine["k"] = unit(o.u).kind if unit(o.u) != null else ""
			"board":
				if not may_board(u, unit(o.u)):
					continue
		if mine.has("p") and slots.has(u.id):
			mine["g"] = slots[u.id][2]
			mine["room"] = slots[u.id][1]
			if not slots[u.id][3].is_empty():
				mine["lot"] = slots[u.id][3]
				mine["place"] = slots[u.id][4]
			mine["mid"] = mid if not add or u.orders.is_empty() else u.orders[-1].get("g", mid)
			mine.p = slots[u.id][0]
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


## Room for everybody round a point, or round the nearest to it they can walk to: id -> [place, radius of the whole, its middle,
## the lot they choose from when they come, their number in it]. Who is in front stays in front, who is on the left
## stays on the left, so that they do not cross. Flyers have places of their own.
func _slots(them: Array[Unit], p: Vector2) -> Dictionary:
	var out := {}
	for air: bool in [false, true]:
		var some: Array[Unit] = []
		var area := 0.0
		var mid := Vector2.ZERO
		for u in them:
			if u.air == air and not u.structure:
				some.append(u)
				area += u.r * u.r
				mid += u.pos
		var n := some.size()
		if n == 0:
			continue
		mid /= n
		var core := p if air else reachable(some[0].pos if n == 1 else mid, p, some[0].girth if n == 1 else 0)
		if n == 1:
			out[some[0].id] = [core if air or some[0].flies else _out(core, some[0].keep), 0.0, core, {}, 0]
			continue
		area *= 1.7 / n
		var spots := PackedVector2Array()
		var fits := {} # two by two cells -> whether one walks there from the middle
		var i := 0
		while spots.size() < n and i < n * 3:
			var q := core + Vector2.from_angle(i * 2.39996) * sqrt(area * (i + 0.3))
			i += 1
			if not air:
				if not free_at(q):
					continue
				var c := Vector2i(q * 0.5)
				if not fits.has(c):
					fits[c] = clear_way(core, q)
				if not fits[c]:
					continue
			spots.append(q)
		var wide := sqrt(area * i)
		while spots.size() < n:
			spots.append(core)
		var way := (core - mid).normalized() if core.distance_to(mid) > 1.0 else Vector2.RIGHT
		var bodies := PackedVector2Array()
		for u in some:
			bodies.append(u.pos)
		var a := _ranks(bodies, way)
		var b := _ranks(spots, way)
		var lot := {}
		if core.distance_to(mid) > wide * 2.0 + 4.0:
			var gone := PackedByteArray()
			gone.resize(n)
			lot = {"at": spots, "gone": gone}
		for k in n:
			var u := some[a[k]]
			out[u.id] = [spots[b[k]] if u.flies else _out(spots[b[k]], u.keep), wide, core, lot, b[k]]
	return out


## Numbers of points row by row from the front, in each row from one side to the other.
static func _ranks(points: PackedVector2Array, way: Vector2) -> PackedInt32Array:
	var n := points.size()
	var row := ceili(sqrt(n))
	var side := way.orthogonal()
	var deep := PackedVector2Array()
	for i in n:
		deep.append(Vector2(-points[i].dot(way), i))
	deep.sort()
	var out := PackedInt32Array()
	for k in range(0, n, row):
		var line := PackedVector2Array()
		for j in range(k, mini(k + row, n)):
			var i := int(deep[j].y)
			line.append(Vector2(points[i].dot(side), i))
		line.sort()
		for v in line:
			out.append(int(v.y))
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
		u.wake = 0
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
	return u.orders.filter(func(o: Dictionary) -> bool: return o.t == "cast" and o.a == a).size() + (0 if u.channel.is_empty() else 1)


## All that decides how the game goes on, as one number: two machines that agree on it are in step.
func print_of() -> int:
	var all: Array = [tick, rng.state, units.size()]
	for p: RefCounted in players:
		all.append_array([p.ore, p.gas, p.supply])
	for u in units:
		all.append_array([u.id, u.pos, u.hp])
	return hash(all)
