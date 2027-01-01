extends "res://sim/casts.gd"
## Miners, buildings, training, research. Nobody orders a miner: each hall sends one to every patch near it and puts pumps on its vents.

const ORE_TIME := 2.786
const GAS_TIME := 1.98
const MINES := 13.0 # how far from a hall its ore and vents lie

var crews := {} # hall -> {patch or pump: miner}; each place has one, each miner one place
var _manned := {} # where a patch or pump is that had its first miner; the next one is bought

var _have := [{}, {}, {}] # per owner: kind of building -> how many are finished


func recount() -> void:
	for p: RefCounted in players:
		p.supply = 0.0
		p.supply_max = int(Defs.RULES.army_cap) if p.team == 0 else 9999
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


const FULL := "The army is full"
const PLACES := 5 # in the queue of a house


# --- training ---

func train(b: Unit, kind: String) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	if b == null or b.built < 1.0 or not kind in b.d.makes:
		return "Cannot train that"
	if b.d.has("warps"):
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
	if d.has("worker"):
		var on_way := 0
		for h in _houses:
			if h.owner == b.owner:
				on_way += h.queue.filter(func(q: Dictionary) -> bool: return Defs.UNITS.has(q.k) and Defs.UNITS[q.k].has("worker")).size()
		for u in _doers: # those without a place take the next one that is free
			if u.worker and u.owner == b.owner and u.hp > 0.0 and not u.mirage and _place_of(u).is_empty():
				on_way += 1
		if _free_places(b.owner).size() <= on_way:
			return "Every patch has its miner"
	if b.d.has("larva"):
		if b.larvae <= 0:
			return "No larvae"
		b.larvae -= 1
	elif b.queue.size() >= PLACES:
		return "Queue is full"
	pay(b.owner, cost)
	b.queue.append({"k": kind, "t": 0.0, "total": float(d.time), "cost": cost, "supply": supply})
	p.supply += supply
	return ""


## One unit, or up to `n`, each into the house that is free soonest. Why not, or "" if at least one went in.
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
			if _busy_for(b) < _busy_for(best):
				best = b
		var err := train(best, c.k)
		if err != "":
			return err if i == 0 else ""
	return ""


## Seconds until a house could begin with one more; one that takes no more comes last.
func _busy_for(b: Unit) -> float:
	if b.d.has("larva"):
		return -b.larvae if b.larvae > 0 else 99999.0
	if b.queue.size() >= PLACES:
		return 99999.0
	var left := 0.0
	for q: Dictionary in b.queue:
		left += q.total - q.t
	var slots := int(b.d.get("slots", 1))
	return left / slots if b.queue.size() >= slots else 0.0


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
	if b.queue.filter(func(q: Dictionary) -> bool: return q.has("up") or not b.d.has("larva")).size() >= PLACES:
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
		pay(b.owner, b.d.cost, -1.0)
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
	elif b.d.has("larva"):
		b.larvae += 1
	b.queue.remove_at(i)
	recount()
	return ""


## Plants grow in any field, and near any hall or Bower of the two players.
func in_reach_of_field(owner: int, at: Vector2) -> bool:
	if in_field(at):
		return true
	return _houses.any(func(u: Unit) -> bool: return (u.d.get("hall", false) or u.d.has("warps")) and u.built >= 1.0 and u.hp > 0.0 and u.team == players[owner].team and u.pos.distance_to(at) <= 6.5)


func grow_error(owner: int, kind: String, at: Vector2) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	if not in_reach_of_field(owner, at):
		return "Must be in a field"
	if not free_at(at) or land_at(at) == RAIL:
		return "No room there"
	for t in 2:
		for o in near(at, float(d.r) * 0.5, t):
			if not o.air and not o.d.has("ghost") and not _soft(o):
				return "No room there"
	return ""


## Grows a plant in a field at once, from whichever bower is ready.
func warp(owner: int, kind: String, at: Vector2) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	var from: Unit = null
	var any := false
	for b in units:
		if b.owner == owner and b.d.has("warps") and b.built >= 1.0 and kind in b.d.makes and not b.stunned:
			any = true
			if b.warp_t <= 0.0:
				from = b
				break
	if not any:
		return "Needs a Bower"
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
		return FULL
	pay(owner, d.cost)
	_grow(from, kind, at)
	return ""


func _grow(from: Unit, kind: String, at: Vector2) -> Unit:
	var d: Dictionary = Defs.UNITS[kind]
	var owner := from.owner
	var p: RefCounted = players[owner]
	from.warp_t = float(d.time) * (0.7 if p.up("fast_growth") else 1.0)
	var u := spawn(kind, owner, at)
	_put(u)
	add_buff(u, "egg", 3.6)
	add_buff(u, "warping", 3.6, from.id)
	p.supply += float(d.supply)
	emit("grow", at, {"u": u.id})
	return u


func warps_ready(owner: int) -> int:
	var n := 0
	for b in units:
		if b.owner == owner and b.d.has("warps") and b.built >= 1.0 and b.warp_t <= 0.0:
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
			b.born = tick # moss spreads from now on
			emit("built", b.pos, {"u": b.id, "owner": b.owner, "kind": b.kind})
			_renew_grounds()
			recount()
		return
	if b.stunned or b.team == 1:
		return
	if b.hp < b.hp_max and not b.buffs.has("melt") and not b.d.has("cracks") and tick - b.hit_tick > float(Defs.RULES.mend.wait) * TICK:
		b.hp = minf(b.hp_max, b.hp + float(Defs.RULES.mend.houses) * (2.0 if players[b.owner].commander == "marshal" else 1.0) * dt)
	if b.warp_t > 0.0:
		b.warp_t -= dt
	if b.d.has("larva"):
		var most := 6 if players[b.owner].commander == "shepherd" else 3
		if b.larvae < most:
			b.larva_t += dt * 2.2
			if b.larva_t >= 11.0:
				b.larva_t = 0.0
				b.larvae += 1
	var desks := int(b.d.get("desks", 1)) # how many things are studied side by side
	var slots := 99 if b.d.has("larva") else maxi(desks, int(b.d.get("slots", 1)))
	var i := 0
	var studies := 0
	while i < mini(slots, b.queue.size()):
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
	var air: bool = Defs.UNITS[kind].air
	var pod: bool = players[b.owner].commander == "marshal" and to != Vector2.INF
	var dir := (to - b.pos).normalized() if to != Vector2.INF else Vector2.DOWN
	var at := to if pod else b.pos + dir * (b.r + 0.8)
	at += Vector2.from_angle(rng.randf() * TAU) * 0.4
	var u := spawn(kind, b.owner, at if air else near_free(at, 20))
	if pod:
		add_buff(u, "stun", 0.7)
		emit("pod", u.pos, {"u": u.id})
	_send_to_rally(b, u)
	return u


## Fights its way to the rally point, or to the unit that stands for it, wherever that is by then.
func _send_to_rally(b: Unit, u: Unit) -> void:
	var what := unit(b.rally_u)
	if b.rally == Vector2.INF:
		return
	u.away = u.worker # told where to stand, unless it is work that is there
	if b.rally.distance_to(u.pos) < 2.0 and not (u.worker and what != null):
		return
	# room round it, or the last would push for ever to stand where others do
	var o := {"t": "amove" if u.d.armed else "move", "p": b.rally, "g": b.rally, "room": 2.0 + (what.r if what != null else 0.0)}
	if what != null and not what.structure and not what.d.has("resource"):
		o["u"] = what.id
	elif what != null and u.worker and _tell_gather([u] as Array[Unit], {"u": what.id}, false) == "":
		return
	u.orders = [o]


## A rally point that stands for a unit goes where it goes, and stays where it fell. A vent becomes the pump on it, and the other way round.
func _follow_rally() -> void:
	for b in _houses:
		if b.rally_u == 0:
			continue
		var t := unit(b.rally_u)
		if t == null or t.hp <= 0.0 or t.team != b.team and not t.d.has("resource"):
			b.rally_u = 0
			for o: Unit in _nodes + _houses:
				if o.hp > 0.0 and o.pos.distance_to(b.rally) < 0.1 and (o.d.has("gas") and o.team == b.team or o.d.get("resource", "") == "gas"):
					b.rally_u = o.id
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
		return ""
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


## Why a player cannot put up a building there, or "". Halls go wherever one sees; all else near a hall or a pump one holds, Beasts
## also wherever there is moss, Plants in any field.
func build_error(owner: int, kind: String, center: Vector2) -> String:
	var d: Dictionary = Defs.UNITS[kind]
	if d.race != players[owner].c.race or not d.has("structure") or d.cost[0] <= 0 or d.has("shelf"):
		return "Cannot build that"
	var miss := lacks(owner, d)
	if miss != "":
		return "Needs " + name_of(miss)
	var err := place_error(owner, kind, center)
	if err != "":
		return err
	if d.get("hall", false):
		return "" if seen_at(center) else "Needs sight there"
	return "" if near_base(owner, kind, center) else "Too far from your base"


func near_base(owner: int, kind: String, center: Vector2) -> bool:
	for b in _houses:
		if b.owner == owner and b.built >= 1.0 and (b.d.get("hall", false) or b.tag == "node") and b.hp > 0.0:
			if b.pos.distance_to(center) <= float(Defs.RULES.build_near if b.tag != "node" else Defs.RULES.build_near_node):
				return true
	match Defs.UNITS[kind].race:
		"beasts":
			var r := plot(kind, center)
			return on_moss(Vector2(r.position) + Vector2(0.5, 0.5)) and on_moss(Vector2(r.end) - Vector2(0.5, 0.5))
		"plants":
			return in_field(center)
	return false


## Why a house cannot be put up there just now, or "": the place first, then the money.
func build_why(owner: int, kind: String, center: Vector2) -> String:
	var err := build_error(owner, kind, center)
	return err if err != "" else can_pay(owner, Defs.UNITS[kind].cost)


func _tell_build(owner: int, c: Dictionary) -> String:
	var p := on_grid(c.k, c.p)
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
	if Defs.UNITS[kind].has("gas"):
		var vent := vent_at(center)
		center = vent.pos
		vent.hp = 0.0
		vent.tag = "taken"
	var b := spawn(kind, owner, center)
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


# --- miners ---

## Once a second: pumps rise on vents, a place that never had a miner gets one, and whoever has nothing to do goes to work.
func _crew_up(now := false) -> void:
	_strike_off()
	for h in _houses.duplicate():
		if h.owner >= 2 or not h.d.get("hall", false) or h.built < 1.0 or h.hp <= 0.0:
			continue
		var crew: Dictionary = crews.get_or_add(h.id, {})
		var c := _folk(h)
		for v in _nodes:
			if v.d.get("resource", "") == "gas" and v.hp > 0.0 and v.pos.distance_to(h.pos) < MINES and v.tag != "node" and _nearest_any_hall(v.pos) == h and not near(v.pos, 10.0, 1).any(func(f: Unit) -> bool: return f.armed and not f.tame): # not into the middle of a fight
				var b := raise(h.owner, c.gas, v.pos)
				if now:
					b.built = 1.0
					b.hp = b.hp_max
					b.shield = b.shield_max
		for t in _places_by(h):
			if crew.has(t.id):
				continue
			var m := _spare(c.worker, h.owner, t.pos)
			if m == null and not _manned.has(t.pos):
				m = spawn(c.worker, h.owner, near_free(h.pos + (t.pos - h.pos).normalized() * (h.r + 0.6)))
			if m != null:
				_manned[t.pos] = true
				crew[t.id] = m.id
		for t: int in crew:
			var m := unit(crew[t])
			if m.orders.is_empty() and not m.away and m.owner == h.owner and m.inside == 0 and m.channel.is_empty():
				_to_work(m, h.id, t)


## The patches and pumps a hall mines: what lies near it and nearer to no other.
func _places_by(h: Unit) -> Array[Unit]:
	return (_nodes + _houses).filter(func(t: Unit) -> bool:
		return (t.d.get("resource", "") == "ore" or t.owner == h.owner and t.d.has("gas") and t.tag != "node") and t.hp > 0.0 and t.built >= 1.0 and t.pos.distance_to(h.pos) < MINES and _nearest_any_hall(t.pos) == h)


## [hall, patch or pump] of all that wait for a miner.
func _free_places(owner: int) -> Array:
	var out: Array = []
	for h in _houses:
		if h.owner == owner and h.d.get("hall", false) and h.built >= 1.0 and h.hp > 0.0:
			for t in _places_by(h):
				if unit(crews.get(h.id, {}).get(t.id, 0)) == null:
					out.append([h.id, t.id])
	return out


## Takes out of the lists who is dead, and which places are gone.
func _strike_off() -> void:
	for id: int in crews.keys():
		for t: int in crews[id].keys():
			if unit(crews[id][t]) == null:
				crews[id].erase(t)
			elif unit(id) == null or unit(t) == null:
				crews[id].erase(t)
		if unit(id) == null:
			crews.erase(id)


## The nearest miner who stands about because his patch, pump or hall is gone.
func _spare(kind: String, owner: int, p: Vector2) -> Unit:
	var best: Unit = null
	for u in _doers:
		if u.worker and u.kind == kind and u.owner == owner and u.hp > 0.0 and not u.mirage and not u.away and u.inside == 0 and _place_of(u).is_empty() and (best == null or u.pos.distance_squared_to(p) < best.pos.distance_squared_to(p)):
			best = u
	return best


## [hall, patch or pump] of a miner, or nothing.
func _place_of(u: Unit) -> Array:
	for h: int in crews:
		for t: int in crews[h]:
			if crews[h][t] == u.id:
				return [h, t]
	return []


func _to_work(u: Unit, hall: int, place: int, add := false) -> void:
	var o := {"t": "mine", "u": place, "h": hall, "s": 2 if u.carry > 0 else 0}
	if add and not u.orders.is_empty() and u.orders[0].t != "mine":
		u.orders.append(o)
		return
	u.away = false
	u.orders = [o]
	u.path_to = Vector2.INF
	u.hidden = 0.0
	u.holds = false
	u.wake = 0


## Miners go back to work: each to the place that is his, the nearest of them to `o.u` if that is named. Whoever had that one
## takes his in exchange, so that no patch has two and none is left.
func _tell_gather(them: Array[Unit], o: Dictionary, add: bool) -> String:
	var men := them.filter(func(u: Unit) -> bool: return u.worker and not u.mirage)
	if men.is_empty():
		return "Only workers mine"
	_strike_off()
	var goal := unit(o.get("u", 0))
	var open := _free_places(men[0].owner)
	if goal != null and open.any(func(q: Array) -> bool: return q[1] == goal.id):
		var first: Unit = men.reduce(func(a: Unit, u: Unit) -> Unit: return u if u.pos.distance_squared_to(goal.pos) < a.pos.distance_squared_to(goal.pos) else a)
		var had := _place_of(first)
		if not had.is_empty():
			crews[had[0]].erase(had[1])
		var q: Array = open.filter(func(x: Array) -> bool: return x[1] == goal.id)[0]
		crews.get_or_add(q[0], {})[q[1]] = first.id
		_manned[goal.pos] = true
	elif goal != null and not goal.d.get("hall", false):
		var at := 0
		for h: int in crews:
			if crews[h].has(goal.id) and unit(h) != null and unit(h).owner == men[0].owner:
				at = h
		if at == 0:
			return "None of your bases mines there"
		var first: Unit = men[0]
		for u: Unit in men:
			if u.pos.distance_squared_to(goal.pos) < first.pos.distance_squared_to(goal.pos):
				first = u
		var was := _place_of(first)
		var other := unit(crews[at][goal.id])
		if other != first and (not was.is_empty() or other.away):
			crews[at][goal.id] = first.id
			if not was.is_empty():
				crews[was[0]][was[1]] = other.id
				if not other in men and not other.orders.is_empty() and other.orders[0].t == "mine":
					_to_work(other, was[0], was[1])
	var err := "Every patch has its miner"
	for u: Unit in men:
		var place := _place_of(u)
		if place.is_empty():
			open = _free_places(u.owner)
			if not open.is_empty():
				open.sort_custom(func(a: Array, b: Array) -> bool: return unit(a[1]).pos.distance_squared_to(u.pos) < unit(b[1]).pos.distance_squared_to(u.pos))
				place = open[0]
				crews.get_or_add(place[0], {})[place[1]] = u.id
				_manned[unit(place[1]).pos] = true
		if place.is_empty():
			u.away = false # the next place that is free is his
			continue
		err = ""
		if not add:
			stop_cast(u)
			u.tgt = 0
		_to_work(u, place[0], place[1], add)
	return err


## Whose pumps and miners belong to a hall.
func _folk(h: Unit) -> Dictionary:
	for c: Dictionary in Defs.COMMANDERS.values():
		if c.hall == h.kind:
			return c
	return players[h.owner].c


func nearest_ore(p: Vector2) -> Unit:
	var best: Unit = null
	for t in _nodes:
		if t.d.get("resource", "") == "ore" and (best == null or t.pos.distance_squared_to(p) < best.pos.distance_squared_to(p)):
			best = t
	return best


## Two halls never mine the same patch.
func _nearest_any_hall(p: Vector2) -> Unit:
	var best: Unit = null
	for h in _houses:
		if h.owner < 2 and h.d.get("hall", false) and h.built >= 1.0 and h.hp > 0.0 and (best == null or h.pos.distance_squared_to(p) < best.pos.distance_squared_to(p)):
			best = h
	return best


## Ore and oil never run out. True when it is over: the place is gone, or something else waits in the queue.
func _mine(u: Unit, o: Dictionary) -> bool:
	var node := unit(o.u)
	var hall := unit(o.h)
	if node == null or hall == null or hall.owner != u.owner:
		u.hidden = 0.0
		return true
	if int(o.s) == 0 and u.orders.size() > 1:
		return true
	if u.orders.size() == 1:
		u.away = false
	var gas: bool = node.d.has("gas")
	match int(o.s):
		0:
			if gap(u, node) > 0.45:
				go(u, node.pos, 0.5, node.r + u.r + 0.45)
				return false
			u.moving = false
			o.s = 1
			o["end"] = tick + Defs.ticks(GAS_TIME if gas else ORE_TIME)
			if gas:
				u.hidden = GAS_TIME
			u.face = (node.pos - u.pos).angle()
		1:
			if tick % 8 == 0 and not gas:
				u.fire_tick = tick
				emit("dig", node.pos)
			if tick < o.end:
				u.wake = mini(o.end, (tick / 8 + 1) * 8)
				return false
			u.hidden = 0.0
			u.carry = int(Defs.RULES.oil_trip if gas else Defs.RULES.ore_trip)
			u.carry_gas = gas
			o.s = 2
		2:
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
