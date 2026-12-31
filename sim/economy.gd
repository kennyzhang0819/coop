extends "res://sim/casts.gd"
## Gathering, building, training and research.

const ORE_TIME := 2.786
const GAS_TIME := 1.98
const CAP := 200

var _have := [{}, {}, {}] # per owner: kind of building -> how many are finished


func recount() -> void:
	for p: RefCounted in players:
		p.supply = 0.0
		p.supply_max = 0
		_have[p.id] = {}
	for u in _doers:
		if u.hp <= 0.0 or u.owner >= players.size():
			continue
		var p: RefCounted = players[u.owner]
		if not u.mirage and u.dies == 0 and (u.buffs.is_empty() or not u.buff("control")):
			p.supply += float(u.d.supply)
			if not u.channel.is_empty() and spot(u.channel.a).has("grow"):
				p.supply += maxf(0.0, float(Defs.UNITS[spot(u.channel.a).grow].supply) - float(u.d.supply))
		if u.structure:
			for q: Dictionary in u.queue:
				p.supply += float(q.get("supply", 0.0))
		if u.built >= 1.0 and not u.mirage:
			p.supply_max += int(u.d.gives)
			if u.structure:
				_have[u.owner][u.kind] = _have[u.owner].get(u.kind, 0) + 1
	for p: RefCounted in players:
		p.supply_max = mini(p.supply_max, CAP) if p.team == 0 else 9999


func has_built(owner: int, kind: String) -> bool:
	return _have[owner].get(kind, 0) > 0


func meets(owner: int, what: String) -> bool:
	return players[owner].up(what) > 0 if Defs.UPGRADES.has(what) else has_built(owner, what)


## The first thing `kind` still needs, or "".
func lacks(owner: int, d: Dictionary) -> String:
	var req: Variant = d.get("req", [])
	for r: String in (req if req is Array else [req]):
		if not meets(owner, r):
			return r
	return ""


func can_pay(owner: int, cost: Array) -> String:
	if players[owner].ore < cost[0]:
		return "Not enough ore"
	if players[owner].gas < cost[1]:
		return "Not enough oil"
	return ""


func pay(owner: int, cost: Array, back := 1.0) -> void:
	players[owner].ore -= cost[0] * back
	players[owner].gas -= cost[1] * back


# --- training ---

func train(b: Unit, kind: String) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	if b == null or b.built < 1.0 or not kind in b.d.makes:
		return "Cannot train that"
	if b.d.has("warps"):
		return "Pick a place in a field"
	if b.d.has("needs_power") and not in_field(b.pos):
		return "Must stand in a field"
	var miss := lacks(b.owner, d)
	if miss != "":
		return "Needs " + name_of(miss)
	var cost: Array = d.cost.duplicate()
	var supply := float(d.supply)
	if d.has("pair"):
		cost = [cost[0] * 2, cost[1] * 2]
		supply *= 2
	var err := can_pay(b.owner, cost)
	if err != "":
		return err
	var p: RefCounted = players[b.owner]
	if supply > 0 and p.supply + supply > p.supply_max:
		return "Not enough supply" if p.supply_max < CAP else "Supply is full"
	if d.has("unique"):
		for u in units:
			if u.owner == b.owner and not u.mirage and (u.kind == kind or u.queue.any(func(q: Dictionary) -> bool: return q.k == kind)):
				return "Only one at a time"
	if b.d.has("larva"):
		if b.larvae <= 0:
			return "No larvae"
		b.larvae -= 1
	elif b.queue.size() >= 5 * int(b.d.get("slots", 1)):
		return "Queue is full"
	pay(b.owner, cost)
	b.queue.append({"k": kind, "t": 0.0, "total": float(d.time), "cost": cost, "supply": supply})
	p.supply += supply
	return ""


func up_cost(owner: int, what: String) -> Array:
	var d: Dictionary = Defs.UPGRADES[what]
	var n: int = players[owner].up(what)
	return [d.cost[0] + n * (d.step[0] if d.has("step") else 0), d.cost[1] + n * (d.step[1] if d.has("step") else 0)]


func research_error(owner: int, what: String) -> String:
	var d: Dictionary = Defs.UPGRADES[what]
	var p: RefCounted = players[owner]
	if p.up(what) >= int(d.get("levels", 1)):
		return "Already known"
	if p.busy_ups.has(what):
		return "Being researched"
	var miss := lacks(owner, d)
	return "Needs " + name_of(miss) if miss != "" else ""


func research(b: Unit, what: String) -> String:
	if b == null or b.built < 1.0 or not what in b.d.ups:
		return "Cannot research that"
	var err := research_error(b.owner, what)
	var cost := up_cost(b.owner, what)
	if err == "":
		err = can_pay(b.owner, cost)
	if err != "":
		return err
	if b.d.has("needs_power") and not in_field(b.pos):
		return "Must stand in a field"
	if b.queue.filter(func(q: Dictionary) -> bool: return q.has("up")).size() >= 5:
		return "Queue is full"
	pay(b.owner, cost)
	players[b.owner].busy_ups[what] = true
	b.queue.append({"k": what, "up": true, "t": 0.0, "total": float(Defs.UPGRADES[what].time) + players[b.owner].up(what) * float(Defs.UPGRADES[what].get("step_time", 0.0)), "cost": cost})
	return ""


func cancel(b: Unit, i: int) -> String:
	if b == null:
		return ""
	if not b.structure:
		stop_egg(b)
		return ""
	if b.built < 1.0:
		pay(b.owner, b.d.cost, -0.75)
		kill(b, null)
		if b.d.race == "beasts" and b.kind != "tumor": # out comes who went in
			spawn(players[b.owner].c.worker, b.owner, b.pos)
		return ""
	if i < 0:
		i = b.queue.size() - 1
	if i < 0 or i >= b.queue.size():
		return ""
	var q: Dictionary = b.queue[i]
	pay(b.owner, q.cost, -1.0)
	if q.has("up"):
		players[b.owner].busy_ups.erase(q.k)
	elif b.d.has("larva"):
		b.larvae += 1
	b.queue.remove_at(i)
	recount()
	return ""


## Plants grow in any field, and near any hall of the two players.
func in_reach_of_field(owner: int, at: Vector2) -> bool:
	if in_field(at):
		return true
	return units.any(func(u: Unit) -> bool: return u.structure and u.d.get("hall", false) and u.built >= 1.0 and u.hp > 0.0 and u.team == players[owner].team and u.pos.distance_to(at) <= 6.5)


func grow_error(owner: int, kind: String, at: Vector2) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	if not in_reach_of_field(owner, at):
		return "Must be in a field"
	if not free_at(at) or land_at(at) == RAIL:
		return "No room there"
	for t in 2:
		for o in near(at, float(d.r) * 0.5, t):
			if not o.air and not o.d.has("ghost"):
				return "No room there"
	return ""


## Grows a plant in a field at once, from whichever bower is ready.
func warp(owner: int, kind: String, at: Vector2) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	var from: Unit = null
	var any := false
	for b in units:
		if b.owner == owner and b.d.has("warps") and b.built >= 1.0 and kind in b.d.makes and in_field(b.pos) and not b.stunned:
			any = true
			if b.warp_t <= 0.0:
				from = b
				break
	if not any:
		return "Needs a powered Bower"
	var miss := lacks(owner, d)
	if miss != "":
		return "Needs " + name_of(miss)
	if from == null:
		return "No Bower is ready"
	var err := grow_error(owner, kind, at)
	if err == "":
		err = can_pay(owner, d.cost)
	if err != "":
		return err
	var p: RefCounted = players[owner]
	if p.supply + d.supply > p.supply_max:
		return "Not enough supply"
	pay(owner, d.cost)
	from.warp_t = float(d.time) * (0.7 if p.up("fast_growth") else 1.0)
	var u := spawn(kind, owner, at)
	_put(u)
	add_buff(u, "egg", 3.6)
	add_buff(u, "warping", 3.6, from.id)
	p.supply += float(d.supply)
	emit("grow", at, {"u": u.id})
	return ""


func warps_ready(owner: int) -> int:
	var n := 0
	for b in units:
		if b.owner == owner and b.d.has("warps") and b.built >= 1.0 and b.powered and b.warp_t <= 0.0:
			n += 1
	return n


func _holds(u: Unit, name: String, b: Dictionary) -> bool:
	if name == "warping":
		return tick % 5 != 0 or in_reach_of_field(u.owner, u.pos)
	return super(u, name, b)


func _buff_over(u: Unit, name: String, b: Dictionary, early: bool) -> void:
	if name == "warping" and early: # its field is gone, and so is it
		pay(u.owner, u.d.cost, -1.0)
		if unit(b.v) != null:
			unit(b.v).warp_t = 0.0
		gone(u)
	elif name == "inject":
		u.larvae = mini(19, u.larvae + 3)
		if b.v > 1:
			add_buff(u, "inject", 21.0, b.v - 1)
	else:
		super(u, name, b, early)


## A building's tick.
func _work(b: Unit, dt := DT) -> void:
	if b.built < 1.0:
		var goes := true
		if b.d.race == "humans" and b.team == 0:
			goes = false
			for o in near(b.pos, b.r * 1.5 + 1.6, b.team):
				if gap(o, b) <= 1.0 and o.d.has("worker") and not o.stunned and not o.orders.is_empty() and o.orders[0].t == "construct" and o.orders[0].u == b.id:
					goes = true
					break
		if goes:
			var step := dt / float(b.d.time)
			b.built += step
			b.hp = minf(b.hp_max, b.hp + b.hp_max * 0.9 * step)
			if b.shield_max > 0.0:
				b.shield = minf(b.shield_max, b.shield + b.shield_max * step)
			if b.built >= 1.0:
				b.built = 1.0
				b.born = tick # moss spreads from now on
				emit("built", b.pos, {"u": b.id, "owner": b.owner, "kind": b.kind})
				_renew_grounds()
				recount()
		return
	if b.d.has("needs_power"):
		b.powered = in_field(b.pos)
		if not b.powered:
			return
	if b.stunned or b.team == 1:
		return
	if b.owner == 0 and players[0].commander == "marshal" or b.owner == 1 and players[1].commander == "marshal":
		if b.hp < b.hp_max and tick - b.hit_tick > 5 * TICK:
			b.hp = minf(b.hp_max, b.hp + 8.0 * dt)
	var rate := 1.5 if b.buff("quicken") else 1.0
	if b.warp_t > 0.0:
		b.warp_t -= dt * rate
	if b.d.has("larva"):
		var most := 6 if players[b.owner].commander == "shepherd" else 3
		if b.larvae < most:
			b.larva_t += dt * 1.6
			if b.larva_t >= 11.0:
				b.larva_t = 0.0
				b.larvae += 1
	var slots := 99 if b.d.has("larva") else int(b.d.get("slots", 1))
	var i := 0
	var studies := false # one at a time, also where beasts hatch side by side
	while i < mini(slots, b.queue.size()):
		var q: Dictionary = b.queue[i]
		if q.has("up"):
			if studies:
				i += 1
				continue
			studies = true
		q.t += dt * rate
		if q.t >= q.total:
			b.queue.remove_at(i)
			_done(b, q)
		else:
			i += 1


func _done(b: Unit, q: Dictionary) -> void:
	var p: RefCounted = players[b.owner]
	if q.has("up"):
		p.ups[q.k] = p.up(q.k) + 1
		p.busy_ups.erase(q.k)
		if q.k in ["long_coats", "puffer_roll"]:
			for u in units:
				if u.owner == b.owner and not u.structure:
					var top := max_hp(u)
					u.hp += maxf(0.0, top - u.hp_max) if u.kind in ["archer", "puffer"] else 0.0
					if u.kind in ["archer", "puffer"]: u.hp_max = top
		emit("known", b.pos, {"k": q.k, "owner": b.owner})
		return
	for i in 2 if Defs.UNITS[q.k].has("pair") else 1:
		var u := deliver(b, q.k)
		emit("trained", u.pos, {"u": u.id, "owner": b.owner, "kind": q.k})
	recount()


## A new unit leaves its house, or drops in where the Marshal wants it.
func deliver(b: Unit, kind: String) -> Unit:
	var to := b.rally
	var worker: bool = Defs.UNITS[kind].has("worker")
	var air: bool = Defs.UNITS[kind].air
	var pod: bool = players[b.owner].commander == "marshal" and not worker and to != Vector2.INF
	var dir := (to - b.pos).normalized() if to != Vector2.INF else Vector2.DOWN
	var at := to if pod else b.pos + dir * (b.r + 0.8)
	at += Vector2.from_angle(rng.randf() * TAU) * 0.4
	var u := spawn(kind, b.owner, at if air else near_free(at, 20))
	if pod:
		add_buff(u, "stun", 0.7)
		emit("pod", u.pos, {"u": u.id})
	var node := unit(b.rally_u)
	if worker:
		if node == null or not (node.d.has("resource") or node.d.has("gas")):
			node = nearest_ore(u.pos, b.owner)
		if node != null:
			u.orders = [{"t": "gather", "u": node.id, "s": 0}]
	elif to != Vector2.INF and not pod:
		u.orders = [{"t": "amove" if u.d.armed else "move", "p": to}]
	return u


# --- building ---

## The middle of the cells a building would cover.
func on_grid(kind: String, at: Vector2) -> Vector2:
	var rect := plot(kind, at)
	return Vector2(rect.position) + Vector2(rect.size) / 2.0


## What a worker of `owner` can dig: ore, or a finished pump of its own.
func may_dig(owner: int, node: Unit) -> bool:
	if node == null or node.hp <= 0.0 or node.amount <= 0:
		return false
	return node.d.get("resource", "") == "ore" or (node.d.has("gas") and node.owner == owner and node.built >= 1.0)


## Why a building cannot stand here, or "".
func place_error(owner: int, kind: String, center: Vector2, known := true) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	var plot_ := plot(kind, center)
	if d.has("gas"):
		var vent := vent_at(center)
		if vent == null:
			return "Must stand on a vent"
		return ""
	for y in range(plot_.position.y, plot_.end.y):
		for x in range(plot_.position.x, plot_.end.x):
			var c := Vector2i(x, y)
			if not inside_map(c) or blocked[x + y * size.x] != 0 or not land[x + y * size.x] in [LOW, HIGH]:
				return "Cannot build there"
			if known and knows[x + y * size.x] == 0:
				return "Not explored"
			if d.race == "beasts" and not d.get("hall", false) and moss_map[x + y * size.x] == 0:
				return "Must stand on moss"
	if d.has("needs_power") and not in_field(center):
		return "Must stand in a field"
	if d.get("hall", false):
		for u in units:
			if u.d.has("resource"):
				var g := Vector2(absf(u.pos.x - center.x) - u.r - 2.5, absf(u.pos.y - center.y) - (0.5 if u.d.resource == "ore" else 1.5) - 2.5)
				if maxf(g.x, g.y) < 2.9:
					return "Too close to ore"
	return ""


func vent_at(p: Vector2) -> Unit:
	for u in units:
		if u.d.get("resource", "") == "gas" and u.hp > 0.0 and u.pos.distance_to(p) < 1.6:
			return u
	return null


func raise(owner: int, kind: String, center: Vector2) -> Unit:
	var left := 0
	if Defs.UNITS[kind].has("gas"):
		var vent := vent_at(center)
		center = vent.pos
		left = vent.amount
		vent.hp = 0.0
		vent.tag = "taken"
	var b := spawn(kind, owner, center)
	b.built = 0.0
	b.hp = b.hp_max * 0.1
	b.shield = 0.0
	b.amount = left
	var rect := plot(kind, center)
	for t in 2:
		for o in near(center, b.r * 1.5, t):
			if not o.structure and not o.air and rect.has_point(Vector2i(o.pos.floor())):
				o.pos = near_free(o.pos)
				o.path_to = Vector2.INF
	emit("raise", center, {"u": b.id})
	return b


func nearest_ore(p: Vector2, _owner: int, not_this := 0) -> Unit:
	var best: Unit = null
	var low := INF
	for u in _nodes:
		if u.d.get("resource", "") == "ore" and u.id != not_this and u.amount > 0:
			var s := u.pos.distance_squared_to(p) + (30.0 if u.busy > tick else 0.0) + u.stuck * 12.0
			if s < low:
				low = s
				best = u
	return best


func nearest_hall(p: Vector2, owner: int) -> Unit:
	var best: Unit = null
	var low := INF
	for u in _houses:
		if u.structure and u.owner == owner and u.d.get("hall", false) and u.built >= 1.0 and u.pos.distance_squared_to(p) < low:
			low = u.pos.distance_squared_to(p)
			best = u
	return best


## A worker's round; true when the order is over.
func _gather(u: Unit, o: Dictionary) -> bool:
	var node := unit(o.u)
	if o.s < 2 and not may_dig(u.owner, node):
		node = nearest_ore(u.pos, u.owner)
		if node == null or node.pos.distance_to(u.pos) > 16.0:
			return true
		o.u = node.id
		o.s = 0
	if node != null:
		u.last_node = node.id
	match int(o.s):
		0:
			if u.carry > 0:
				o.s = 2
				return false
			if gap(u, node) > 0.45:
				go(u, node.pos, 0.5, node.r + u.r + 0.45)
				if not u.moving and u.path_to != Vector2.INF and not node.d.has("gas"): # no way to it
					var other := nearest_ore(u.pos, u.owner, node.id)
					if other != null and other.pos.distance_to(node.pos) < 16.0:
						o.u = other.id
				return false
			u.moving = false
			if node.busy > tick:
				u.wake = mini(node.busy, tick + 10 - (tick + u.id) % 10)
				if not node.d.has("gas") and (tick + u.id) % 10 == 0:
					var other := nearest_ore(node.pos, u.owner, node.id)
					if other != null and other.busy <= tick and other.pos.distance_to(node.pos) < 9.0:
						o.u = other.id
						u.wake = tick + 1
				return false
			var time := GAS_TIME if node.d.has("gas") else ORE_TIME
			node.busy = tick + Defs.ticks(time)
			o.s = 1
			o["end"] = node.busy
			if node.d.has("gas"):
				u.hidden = time
			u.face = (node.pos - u.pos).angle()
		1:
			if tick % 8 == 0 and not node.d.has("gas"):
				u.fire_tick = tick
				emit("dig", node.pos)
			if tick < o.end:
				u.wake = mini(o.end, (tick / 8 + 1) * 8)
				return false
			u.hidden = 0.0
			u.carry = 4 if node.d.has("gas") else 5
			u.carry_gas = node.d.has("gas")
			if u.tag == "loader":
				u.carry = 7 # two of them bring what docs/units.md says
			u.carry = mini(u.carry, node.amount)
			node.amount -= u.carry
			if node.amount <= 0 and node.d.has("resource"):
				node.hp = 0.0
			o.s = 2
		2:
			var hall := nearest_hall(u.pos, u.owner)
			if hall == null:
				return true
			if gap(u, hall) > 0.5:
				go(u, hall.pos, 0.5, hall.r + u.r + 0.5)
				return false
			var p: RefCounted = players[u.owner]
			if u.carry_gas:
				p.gas += u.carry
			else:
				p.ore += u.carry
			p.mined += u.carry
			u.carry = 0
			o.s = 0
	return false


func _go_build(u: Unit, o: Dictionary) -> bool:
	var b := unit(o.get("u", 0))
	var d: Dictionary = Defs.UNITS[o.k]
	if b == null:
		var rect := plot(o.k, o.p)
		var edge := u.pos.clamp(Vector2(rect.position), Vector2(rect.end))
		if u.pos.distance_to(edge) > 0.9:
			go(u, o.p, 0.5)
			if u.pos.distance_to(edge) > 0.9:
				return false
		var err := place_error(u.owner, o.k, o.p)
		if err == "":
			err = can_pay(u.owner, d.cost)
		if err == "" and lacks(u.owner, d) != "":
			err = "Needs " + name_of(lacks(u.owner, d))
		if err != "":
			emit("error", u.pos, {"text": err, "owner": u.owner})
			return true
		pay(u.owner, d.cost)
		b = raise(u.owner, o.k, o.p)
		if d.race == "beasts":
			gone(u)
			return true
		if d.race == "plants":
			return true
		u.pos = near_free(u.pos)
		o.t = "construct"
		o["u"] = b.id
	return false


func _construct(u: Unit, o: Dictionary) -> bool:
	var b := unit(o.u)
	if b == null or b.hp <= 0.0 or b.built >= 1.0:
		if b != null and b.d.has("gas"):
			u.last_node = b.id
		return true
	if gap(u, b) > 0.9:
		go(u, b.pos, 0.5)
		return false
	u.moving = false
	u.face = (b.pos - u.pos).angle()
	if tick % 10 == 0:
		u.fire_tick = tick
		emit("dig", u.pos + Vector2.from_angle(u.face) * 0.6)
	return false


func _repair(u: Unit, o: Dictionary) -> bool:
	var b := unit(o.u)
	if b == null or b.hp <= 0.0 or b.hp >= b.hp_max or b.inside != 0 or b.team != u.team or b == u or b.built < 1.0 or not (b.structure or b.attr("mech")):
		return true
	if gap(u, b) > 0.7:
		go(u, b.pos, 0.5)
		return false
	u.moving = false
	var share := DT / maxf(5.0, float(b.d.time))
	var ask := [b.d.cost[0] * 0.25 * share, b.d.cost[1] * 0.25 * share]
	if can_pay(u.owner, ask) != "":
		emit("error", u.pos, {"text": can_pay(u.owner, ask), "owner": u.owner})
		return true
	pay(u.owner, ask)
	b.hp = minf(b.hp_max, b.hp + b.hp_max * share)
	u.face = (b.pos - u.pos).angle()
	if tick % 10 == 0:
		u.fire_tick = tick
		emit("dig", u.pos + Vector2.from_angle(u.face) * 0.6)
	return false
