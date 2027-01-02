extends "res://sim/casts.gd"
## Buildings, drills and pumps, training, research.

const MINES := 13.0 # how far from a hall its ore and vents lie, and drills and pumps work

var _have := [{}, {}, {}] # per owner: kind of building -> how many are finished


func recount() -> void:
	for p: RefCounted in players:
		p.supply = 0.0
		p.supply_max = cap if p.team == 0 else 9999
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
		if u.structure and u.built >= 1.0:
			_have[u.owner][u.kind] = _have[u.owner].get(u.kind, 0) + 1


func has_built(owner: int, kind: String) -> bool:
	return _have[owner].get(kind, 0) > 0


func meets(owner: int, what: String) -> bool:
	return players[owner].up(what) > 0 if Defs.UPGRADES.has(what) else has_built(owner, what)


## The first thing `kind` still needs, or "".
func lacks(owner: int, d: Dictionary) -> String:
	if players[owner].shut.has(d.get("kind", "")):
		return players[owner].shut[d.kind]
	var req: Variant = d.get("req", [])
	for r: String in (req if req is Array else [req]):
		if not meets(owner, r):
			return r
	var large := int(d_of(owner, d.kind).get("grown", 0)) if d.has("kind") else 0
	return "size %d" % large if large > players[owner].hero_level else ""


func can_pay(owner: int, cost: Array) -> String:
	if players[owner].ore < cost[0]:
		return "Not enough ore"
	if players[owner].gas < cost[1]:
		return "Not enough oil"
	return ""


func pay(owner: int, cost: Array, back := 1.0) -> void:
	players[owner].ore -= cost[0] * back
	players[owner].gas -= cost[1] * back


## The houses of a faction's troops (`troops`) are where a commander's kit changes how units are made: out of larvae, all at once ...
func hatches(b: Unit) -> bool:
	return b.d.has("troops") and b.owner < 2 and players[b.owner].kit.has("larvae") and not players[b.owner].kit.has("warp_in")


## ... or grown where one points ...
func grows(b: Unit) -> bool:
	return b.d.has("troops") and b.owner < 2 and players[b.owner].kit.has("warp_in")


## ... or several side by side.
func slots(b: Unit) -> int:
	var n := int(b.d.get("slots", 1))
	return maxi(n, int(players[b.owner].kit.double_shift.slots)) if b.d.has("troops") and players[b.owner].kit.has("double_shift") else n


## How many things in its queue a house works at, units and research.
func at_once(b: Unit) -> int:
	return 99 if hatches(b) else maxi(int(b.d.get("desks", 1)), slots(b))


func _time(b: Unit, d: Dictionary) -> float:
	return float(d.time) * (0.7 if b.d.has("troops") and players[b.owner].up("fast_growth") else 1.0) * players[b.owner].mod("train")


const FULL := "The army is full"
const PLACES := 5 # in the queue of a house


# --- training ---

func train(b: Unit, kind: String) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	if b == null or b.built < 1.0 or not kind in b.d.makes:
		return "Cannot train that"
	if grows(b):
		return "Pick a place in a field"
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
		return FULL
	if d.has("unique"):
		for u in units:
			if u.owner == b.owner and not u.mirage and (u.kind == kind or u.queue.any(func(q: Dictionary) -> bool: return q.k == kind)):
				return "Only one at a time"
	if hatches(b):
		if b.larvae <= 0:
			return "No larvae"
		b.larvae -= 1
	elif b.queue.size() >= PLACES:
		return "Queue is full"
	pay(b.owner, cost)
	b.queue.append({"k": kind, "t": 0.0, "total": _time(b, d), "cost": cost, "supply": supply})
	p.supply += supply
	return ""


## One unit, or up to `n`, each into the house with the shortest queue, and of these the one free soonest. Why not, or "" if at least one went in.
func _tell_train(owner: int, c: Dictionary) -> String:
	var them: Array[Unit] = []
	for id: int in c.b:
		var b := unit(id)
		if b != null and b.owner == owner and b.built >= 1.0 and c.k in b.d.makes:
			them.append(b)
	if them.is_empty():
		return "Cannot train that"
	for i in clampi(int(c.get("n", 1)), 1, PLACES):
		var best := them[0]
		for b in them:
			if _waits(b) < _waits(best) or _waits(b) == _waits(best) and _busy_for(b) < _busy_for(best):
				best = b
		var err := train(best, c.k)
		if err != "":
			return err if i == 0 else ""
	return ""


func _waits(b: Unit) -> int:
	return -b.larvae if hatches(b) else b.queue.size()


## Seconds until a house could begin with one more; one that takes no more comes last.
func _busy_for(b: Unit) -> float:
	if hatches(b):
		return -b.larvae if b.larvae > 0 else 99999.0
	if b.queue.size() >= PLACES:
		return 99999.0
	var left := 0.0
	for q: Dictionary in b.queue:
		left += q.total - q.t
	return left / slots(b) if b.queue.size() >= slots(b) else 0.0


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
	if b.queue.filter(func(q: Dictionary) -> bool: return q.has("up") or not hatches(b)).size() >= PLACES:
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
		pay(b.owner, b.d.cost, -float(Defs.RULES.scrap))
		kill(b, null)
		return ""
	if i < 0:
		i = b.queue.size() - 1
	if i < 0 or i >= b.queue.size():
		return ""
	var q: Dictionary = b.queue[i]
	pay(b.owner, q.cost, -1.0)
	if q.has("up"):
		players[b.owner].busy_ups.erase(q.k)
	elif hatches(b):
		b.larvae += 1
	b.queue.remove_at(i)
	recount()
	return ""


## Plants grow in any field, and near any hall or Bower of the two players.
func in_reach_of_field(owner: int, at: Vector2) -> bool:
	if in_field(at):
		return true
	return _houses.any(func(u: Unit) -> bool: return (u.d.get("hall", false) or grows(u)) and u.built >= 1.0 and u.hp > 0.0 and u.team == players[owner].team and u.pos.distance_to(at) <= float(Defs.KITS.warp_in.near))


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
	if not players[owner].kit.has("warp_in"):
		return "Cannot train that"
	for b in _houses:
		if b.owner == owner and grows(b) and b.built >= 1.0 and kind in b.d.makes and not b.stunned:
			any = true
			if b.warp_t <= 0.0:
				from = b
				break
	if not any:
		return "Needs a " + _troop_house(owner)
	var miss := lacks(owner, d)
	if miss != "":
		return "Needs " + name_of(miss)
	if from == null:
		return "No %s is ready" % _troop_house(owner)
	var err := grow_error(owner, kind, at)
	if err == "":
		err = can_pay(owner, d.cost)
	if err != "":
		return err
	var p: RefCounted = players[owner]
	if p.supply + d.supply > p.supply_max:
		return FULL
	pay(owner, d.cost)
	_grow(from, kind, at)
	return ""


func _troop_house(owner: int) -> String:
	for k: String in Defs.UNITS:
		if Defs.UNITS[k].has("troops") and Defs.UNITS[k].race == players[owner].c.race:
			return Defs.UNITS[k].name
	return ""


func _grow(from: Unit, kind: String, at: Vector2) -> Unit:
	var d: Dictionary = Defs.UNITS[kind]
	var owner := from.owner
	var p: RefCounted = players[owner]
	from.warp_t = _time(from, d)
	var u := spawn(kind, owner, at)
	_put(u)
	add_buff(u, "egg", 3.6)
	add_buff(u, "warping", 3.6, from.id)
	p.supply += float(d.supply)
	emit("grow", at, {"u": u.id})
	_came(u, false)
	return u


func warps_ready(owner: int) -> int:
	var n := 0
	for b in units:
		if b.owner == owner and grows(b) and b.built >= 1.0 and b.warp_t <= 0.0:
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
	else:
		super(u, name, b, early)


## A building's tick.
func _work(b: Unit, dt := DT) -> void:
	if b.built < 1.0:
		var step := dt / float(b.d.time)
		b.built += step
		b.hp = minf(b.hp_max, b.hp + b.hp_max * 0.9 * step)
		if b.shield_max > 0.0:
			b.shield = minf(b.shield_max, b.shield + b.shield_max * step)
		if b.built >= 1.0:
			b.built = 1.0
			emit("built", b.pos, {"u": b.id, "owner": b.owner, "kind": b.kind})
			_renew_grounds()
			recount()
		return
	if b.stunned or b.team == 1:
		return
	if b.hp < b.hp_max and not b.buffs.has("melt") and not b.d.has("cracks") and tick - b.hit_tick > float(Defs.RULES.mend.wait) * TICK:
		b.hp = minf(b.hp_max, b.hp + float(Defs.RULES.mend.houses) * dt)
	if b.warp_t > 0.0:
		b.warp_t -= dt
	if digs(b):
		_dig(b, dt)
	elif b.tag == "node":
		b.digging = true
	if hatches(b):
		var k: Dictionary = players[b.owner].kit.larvae
		if b.larvae < int(k.most):
			b.larva_t += dt
			if b.larva_t >= float(k.every):
				b.larva_t = 0.0
				b.larvae += 1
	var desks := int(b.d.get("desks", 1)) # how many things are studied side by side
	var most := at_once(b)
	var i := 0
	var studies := 0
	while i < mini(most, b.queue.size()):
		var q: Dictionary = b.queue[i]
		if q.has("up"):
			if studies >= desks:
				i += 1
				continue
			studies += 1
		q.t += dt
		if q.t >= q.total:
			b.queue.remove_at(i)
			_done(b, q)
		else:
			i += 1


## What an upgrade changes in numbers, `gives` in the data: leaders.gd.
func _teach(_p: RefCounted, _up: String) -> void:
	pass


func _done(b: Unit, q: Dictionary) -> void:
	var p: RefCounted = players[b.owner]
	if q.has("up"):
		p.ups[q.k] = p.up(q.k) + 1
		p.busy_ups.erase(q.k)
		_teach(p, q.k)
		if q.k in ["long_coats", "puffer_roll"]:
			for u in units:
				if u.owner == b.owner and not u.structure:
					var top := max_hp(u)
					u.hp += maxf(0.0, top - u.hp_max) if u.kind in ["archer", "puffer"] else 0.0
					if u.kind in ["archer", "puffer"]: u.hp_max = top
		emit("known", b.pos, {"k": q.k, "owner": b.owner})
		return
	for i in int(d_of(b.owner, q.k).get("litter", 2)) if Defs.UNITS[q.k].has("pair") else 1:
		var u := deliver(b, q.k)
		emit("trained", u.pos, {"u": u.id, "owner": b.owner, "kind": q.k})
	recount()


## A new unit leaves its house, or drops in, with a kit that has pods.
func deliver(b: Unit, kind: String) -> Unit:
	var post := _post(b, kind)
	var to := b.rally if post == Vector2.INF else post
	var air: bool = Defs.UNITS[kind].air
	var pod: bool = players[b.owner].kit.has("drop_pods") and to != Vector2.INF
	var dir := (to - b.pos).normalized() if to != Vector2.INF else Vector2.DOWN
	var at := to if pod else b.pos + dir * (b.r + 0.8)
	at += Vector2.from_angle(rng.randf() * TAU) * 0.4
	var u := spawn(kind, b.owner, at if air else near_free(at, 20))
	if pod:
		add_buff(u, "stun", 0.7)
		emit("pod", u.pos, {"u": u.id})
	_came(u, pod)
	if post == Vector2.INF:
		_send_to_rally(b, u)
	return u


## Where a commander has new ones come instead of the rally point, and what he makes of them: leaders.gd.
func _post(_b: Unit, _kind: String) -> Vector2:
	return Vector2.INF


func _came(_u: Unit, _by_pod: bool) -> void:
	pass


## Fights its way to the rally point, or to the unit that stands for it, wherever that is by then.
func _send_to_rally(b: Unit, u: Unit) -> void:
	var what := unit(b.rally_u)
	if b.rally == Vector2.INF:
		return
	if b.rally.distance_to(u.pos) < 2.0:
		return
	# room round it, or the last would push for ever to stand where others do
	var o := {"t": "amove" if u.d.armed else "move", "p": b.rally, "g": b.rally, "room": 2.0 + (what.r if what != null else 0.0)}
	if what != null and not what.structure and not what.d.has("resource"):
		o["u"] = what.id
	u.orders = [o]


## A rally point that stands for a unit goes where it goes, and stays where it fell.
func _follow_rally() -> void:
	for b in _houses:
		if b.rally_u == 0:
			continue
		var t := unit(b.rally_u)
		if t == null or t.hp <= 0.0 or t.team != b.team:
			b.rally_u = 0
		elif t.inside == 0:
			b.rally = t.pos


# --- building ---

## The middle of the cells a building would cover.
func on_grid(kind: String, at: Vector2) -> Vector2:
	var rect := plot(kind, at)
	return Vector2(rect.position) + Vector2(rect.size) / 2.0


## Why a building cannot stand here, or "".
func place_error(owner: int, kind: String, center: Vector2, known := true) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	var plot_ := plot(kind, center)
	if d.has("gas"):
		var vent := vent_at(center)
		if vent == null:
			return "Must stand on a vent"
		if known and knows[int(center.x) + int(center.y) * size.x] == 0:
			return "Not explored"
		return "Its guards hold it" if vent.tag == "node" else ""
	if d.has("drill"):
		var t := ore_at(center)
		if t == null:
			return "Must stand on ore"
		if known and knows[int(center.x) + int(center.y) * size.x] == 0:
			return "Not explored"
		return "There is a drill already" if t.tag == "drilled" else ""
	for y in range(plot_.position.y, plot_.end.y):
		for x in range(plot_.position.x, plot_.end.x):
			var c := Vector2i(x, y)
			if not inside_map(c) or blocked[x + y * size.x] != 0 or not land[x + y * size.x] in [LOW, HIGH]:
				return "Cannot build there"
			if known and knows[x + y * size.x] == 0:
				return "Not explored"
	if d.get("hall", false):
		for u in units:
			if u.d.has("resource"):
				var g := Vector2(absf(u.pos.x - center.x) - u.r - 2.5, absf(u.pos.y - center.y) - (0.5 if u.d.resource == "ore" else 1.5) - 2.5)
				if maxf(g.x, g.y) < 2.9:
					return "Too close to ore"
	return ""


## Why a player cannot put up a building there, or "". Halls go wherever one sees; all else near a hall or a pump one holds, Plants
## in any field as well.
func build_error(owner: int, kind: String, center: Vector2, planned := false) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	if d.race != players[owner].c.race or not d.has("structure") or d.cost[0] <= 0 or d.has("shelf"):
		return "Cannot build that"
	var miss := lacks(owner, d)
	if miss != "":
		return "Needs " + name_of(miss)
	var err := place_error(owner, kind, center)
	if err != "":
		return err
	if not planned and players[owner].plans.any(func(q: Dictionary) -> bool: return q.p.distance_to(center) < 0.6):
		return "It waits for ore already"
	if d.get("hall", false):
		return "" if seen_at(center) else "Needs sight there"
	if d.has("drill") or d.has("gas"):
		return "" if hall_of(owner, center) != null else "Too far from your base"
	return "" if near_base(owner, kind, center) else "Too far from your base"


func near_base(owner: int, kind: String, center: Vector2) -> bool:
	for b in _houses:
		if b.owner == owner and b.built >= 1.0 and (b.d.get("hall", false) or b.tag == "node") and b.hp > 0.0:
			if b.pos.distance_to(center) <= float(Defs.RULES.build_near if b.tag != "node" else Defs.RULES.build_near_node):
				return true
	return Defs.UNITS[kind].race == "plants" and in_field(center)


## Why a house cannot be put up there just now, or "": the place first, then the money.
func build_why(owner: int, kind: String, center: Vector2) -> String:
	var err := build_error(owner, kind, center)
	return err if err != "" else can_pay(owner, Defs.UNITS[kind].cost)


func _tell_build(owner: int, c: Dictionary) -> String:
	var p := on_grid(c.k, c.p)
	if Defs.UNITS[c.k].has("drill") and ore_at(c.p) != null:
		p = ore_at(c.p).pos
	if c.get("q", false) and (Defs.UNITS[c.k].has("drill") or Defs.UNITS[c.k].has("gas")):
		var why := build_error(owner, c.k, p)
		if why == "":
			players[owner].plans.append({"k": c.k, "p": p})
			_begin_plans()
		return why
	var err := build_why(owner, c.k, p)
	if err != "":
		return err
	pay(owner, Defs.UNITS[c.k].cost)
	raise(owner, c.k, p)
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
		vent.hp = 0.0
		vent.tag = "taken"
		left = vent.left
	var b := spawn(kind, owner, center)
	b.left = left
	if b.d.has("drill"):
		var t := ore_at(center)
		t.tag = "drilled"
		b.patch = t.id
	b.built = 0.0
	b.hp = b.hp_max * 0.1
	b.shield = 0.0
	var rect := plot(kind, center)
	for t in 2:
		for o in near(center, b.r * 1.5, t):
			if not o.structure and not o.air and rect.has_point(Vector2i(o.pos.floor())):
				o.pos = near_free(o.pos)
				o.path_to = Vector2.INF
	emit("raise", center, {"u": b.id})
	return b


# --- drills and pumps ---

func _ore_near(p: Vector2) -> Array[Unit]:
	return _nodes.filter(func(t: Unit) -> bool: return t.d.get("resource", "") == "ore" and t.hp > 0.0 and t.pos.distance_to(p) < MINES)


func ore_at(p: Vector2) -> Unit:
	var best: Unit = null
	for t in _nodes:
		if t.d.get("resource", "") == "ore" and t.hp > 0.0 and t.pos.distance_to(p) < 1.3 and (best == null or t.pos.distance_squared_to(p) < best.pos.distance_squared_to(p)):
			best = t
	return best


## The finished hall of ours a drill or pump there belongs to, the nearest within reach, or null.
func hall_of(owner: int, p: Vector2) -> Unit:
	var h := nearest_hall(p, owner)
	return h if h != null and h.hp > 0.0 and h.pos.distance_to(p) < MINES else null


func digs(b: Unit) -> bool:
	return b.d.has("drill") or b.d.has("gas") and b.tag != "node"


## What is still in the ground under it.
func left_of(b: Unit) -> int:
	if not b.d.has("drill"):
		return b.left
	var t := unit(b.patch)
	return t.left if t != null and t.hp > 0.0 else 0


## Whether it brings anything: it stands still while no hall is near.
func runs(b: Unit) -> bool:
	return digs(b) and b.built >= 1.0 and not b.stunned and left_of(b) > 0 and hall_of(b.owner, b.pos) != null


## For who looks at a hall: {"drills": [standing, patches], "pumps": [standing, vents]}, or {}.
func stock_of(h: Unit) -> Dictionary:
	if h.built < 1.0 or h.owner > 1 or not h.d.get("hall", false):
		return {}
	var out := {"drills": [0, 0], "pumps": [0, 0]}
	for t in _nodes:
		if t.hp > 0.0 and t.d.has("resource") and t.tag != "node" and t.left > 0 and t.pos.distance_to(h.pos) < MINES and nearest_hall(t.pos, h.owner) == h:
			out["drills" if t.d.resource == "ore" else "pumps"][1] += 1
	for b in _houses:
		if b.owner == h.owner and b.hp > 0.0 and digs(b) and left_of(b) > 0 and b.pos.distance_to(h.pos) < MINES and nearest_hall(b.pos, h.owner) == h:
			var q: Array = out["drills" if b.d.has("drill") else "pumps"]
			q[0] += 1 if b.built >= 1.0 else 0
			q[1] += 0 if b.d.has("drill") else 1
	return out


## Digs, and brings it in loads, as StarCraft II's workers do; `rate` is what comes in a second.
func _dig(b: Unit, dt: float) -> void:
	var drill: bool = b.d.has("drill")
	var load_ := int(Defs.RULES.ore_trip if drill else Defs.RULES.oil_trip)
	b.pump_t += dt
	var wait := load_ / float(Defs.RULES.drill_rate if drill else Defs.RULES.pump_rate)
	if b.pump_t < wait:
		return
	b.digging = runs(b)
	if not b.digging:
		b.pump_t = 0.0
		return
	b.pump_t -= wait
	var from := unit(b.patch) if drill else b
	var n := mini(from.left, load_)
	from.left -= n
	var p: RefCounted = players[b.owner]
	if drill:
		p.ore += n * p.mod("dig")
		emit("dig", b.pos)
	else:
		p.gas += n * p.mod("dig")
	p.mined += n
	if from.left <= 0:
		_dry(from, b.owner)
		if drill:
			gone(b)


## A patch is used up and goes, and the drill on it; a pump stays and gives nothing any more.
func _dry(t: Unit, owner: int) -> void:
	if t.d.has("gas"):
		emit("dry", t.pos, {"owner": owner, "what": "oil"})
		return
	gone(t)
	if _ore_near(t.pos).is_empty():
		emit("dry", t.pos, {"owner": owner, "what": "ore"})


## Drills and pumps that wait for ore, each begun as soon as it can be paid, in the order they were asked for.
func _begin_plans() -> void:
	for p: RefCounted in players:
		while not p.plans.is_empty():
			var q: Dictionary = p.plans[0]
			if build_error(p.id, q.k, q.p, true) != "":
				p.plans.pop_front()
				continue
			if can_pay(p.id, Defs.UNITS[q.k].cost) != "":
				break
			p.plans.pop_front()
			pay(p.id, Defs.UNITS[q.k].cost)
			raise(p.id, q.k, q.p)


## Near a hall, or a pump one holds, units mend when they have not been hit for a while. Every half second.
func _mend_units() -> void:
	var m: Dictionary = Defs.RULES.mend
	for h in _houses:
		if h.team != 0 or h.built < 1.0 or not (h.d.get("hall", false) or h.tag == "node"):
			continue
		for u in near(h.pos, float(m.units_near) if h.tag != "node" else 6.0, 0):
			if not u.structure and u.hp < u.hp_max and not u.mirage and tick - u.hit_tick > float(m.wait) * TICK:
				u.hp = minf(u.hp_max, u.hp + u.hp_max * float(m.units) * 0.5)


func nearest_hall(p: Vector2, owner: int) -> Unit:
	var best: Unit = null
	var low := INF
	for u in _houses:
		if u.structure and u.owner == owner and u.d.get("hall", false) and u.built >= 1.0 and u.pos.distance_squared_to(p) < low:
			low = u.pos.distance_squared_to(p)
			best = u
	return best
