extends SceneTree
## A game of each commander in numbers: godot --headless --path . -s tools/opening.gd [-- me=marshal (or humans, beasts, plants: the base kit alone) kit=larvae,drop_pods seed=1 minutes=12 farm=0 looks=5 map=foundry]
## One plays who looks at his houses every `looks` seconds: first come workers, pumps and further bases, then the next house of
## his list, then the beasts' tiers, then the dearest units he can have, then cheap ones and upgrades. What he cannot pay yet he saves
## for. When the list is done and 600 ore lie about, he puts up one more house that makes dear units.
## early=1: from 2:30 on cheap units go first whenever the army counts less than one for every 9 s played, before he saves for houses.
## The army walks from camp to camp and attacks on the way, no finer play. There is no enemy but the camps.

const World := preload("res://sim/world.gd")
const Camps := preload("res://sim/camps.gd")
const MAKES := {"archer_range": ["sapper", "archer"], "motor_pool": ["thunderer", "howitzer"], "drill_yard": ["cruiser", "ambulance", "skyhawk"],
	"great_den": ["rhino", "sporecap", "quillback", "snapper", "wolf"],
	"bower": ["bramble", "thornblade"], "loom": ["sun_reed", "ironbark"], "ring_dock": ["pollen_mother", "storm_lotus", "dew_lens"], "bloomwood": ["canopy_ark"]}
const LIKE := {"humans": "marshal", "beasts": "shepherd", "plants": "gardener"} # a faction alone builds as its commander does
const MOST := {"ambulance": 4, "sporecap": 4}
const ORDER := {
	"marshal": ["archer_range", "motor_pool", "counting_house", "archer_range", "drill_yard", "motor_pool", "drill_yard"],
	"shepherd": ["bone_altar", "great_den"],
	"gardener": ["bower", "spore_house", "loom", "bower", "ring_dock", "ring_dock"]}
const MORE := {"marshal": ["drill_yard", "motor_pool"], "shepherd": ["great_den"], "gardener": ["ring_dock", "loom"]}
const DEAR := 300 # ore and oil together: from here on a unit counts as dear
var w: World
var built := PackedStringArray()
var next := 0 # of the list of houses
var more := 0 # houses beyond it
var short := 0 # workers he would buy now if he could
var scout := 0 # the worker who goes ahead to where the next hall is to stand
var plans: Array = [] # houses that were ordered: {k, u: the worker, p, t}; one that did not come about is ordered again
var kept := [0.0, 0.0] # what is saved for something better
var o := {"me": "", "seed": "1", "minutes": "12", "farm": "1", "looks": "5", "map": "moor", "early": "0", "kit": ""}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	_run()
	quit()


func _run() -> void:
	for me: String in ORDER.keys() + LIKE.keys():
		if o.me == me or o.me == "" and ORDER.has(me):
			_play(me)


func _ours(f: Callable) -> Array:
	return w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and f.call(u))


func _army() -> Array:
	return _ours(func(u: RefCounted) -> bool: return not u.structure and not u.ghost and not u.worker)


func _reset() -> void:
	built.clear()
	plans.clear()
	next = 0
	short = 0
	scout = 0
	more = 0


## What he does in one second of the game.
func _second(me: String, s: int) -> void:
	_hire(s)
	if s % int(o.looks) == 0:
		kept = [50.0 * short, 0.0]
		var lost := _check_plans()
		for q: Dictionary in plans: # paid when he begins
			_keep(w.Defs.UNITS[q.k].cost)
		if lost != "" and _can(w.Defs.UNITS[lost].cost):
			_build(lost)
		if o.early == "1" and s > 150 and _army().reduce(func(n: float, u: RefCounted) -> float: return n + u.d.supply, 0.0) < s / 9.0:
			_train(false)
		_spread(s)
		var late: bool = next >= ORDER[LIKE.get(me, me)].size()
		var want: String = ORDER[LIKE.get(me, me)][next] if not late else (_one_more(me, more) if w.players[0].ore > 600.0 and w.players[0].supply < w.players[0].supply_max * 0.9 and more < 14 else "")
		if want != "" and w.lacks(0, w.Defs.UNITS[want]) == "":
			if _can(w.Defs.UNITS[want].cost) and _build(want):
				built.append("%s %d:%02d" % [w.name_of(want), s / 60, s % 60])
				next += 0 if late else 1
				more += 1 if late else 0
			elif not late:
				_keep(w.Defs.UNITS[want].cost)
		if s > 60:
			_learn(["hive1", "hive2", "h_heavy", "p_old"], true)
		_grow_up()
		_train(true)
		if s > 120:
			_learn([], false)
		_train(false)
	if s % 3 == 0 and o.farm == "1":
		_farm()


func _play(me: String) -> void:
	w = World.new()
	w.begin({"mission": o.map, "commanders": [me], "kit": Array(o.kit.split(",", false)), "seed": int(o.seed)})
	_reset()
	var full := 0
	var had := 0.0
	var first := {}
	print("== ", me)
	for s in int(o.minutes) * 60:
		_second(me, s)
		for i in 20:
			w.step()
			for e: Dictionary in w.events:
				if e.e in ["trained", "grow"] and w.unit(e.u) != null and w.unit(e.u).owner == 0 and not first.has(w.unit(e.u).kind):
					first[w.unit(e.u).kind] = "%d:%02d" % [s / 60, s % 60]
			for u: RefCounted in w.units if not first.has("moth") and w.tick % 20 == 0 else []:
				if u.owner == 0 and u.kind == "moth":
					first["moth"] = "%d:%02d" % [s / 60, s % 60]
		if full == 0 and w.players[0].supply >= w.players[0].supply_max - 8.0:
			full = s
		if s % 60 == 59 and (s / 60) % 2 == 1:
			var dear := 0.0
			var all := 0.0
			for u: RefCounted in _army():
				all += u.d.supply
				dear += u.d.supply if u.d.cost[0] + u.d.cost[1] >= DEAR else 0.0
			print("  %2d min: %d workers, %d halls, %d a minute, %d ore %d oil lying about, army %d, dear %d%%" % [s / 60 + 1, _workers().size(), _halls().size(), (w.players[0].mined - had) / 2.0, w.players[0].ore, w.players[0].gas, all, 100.0 * dear / maxf(1.0, all)])
			had = w.players[0].mined
	var of := {}
	for u: RefCounted in _army():
		of[u.d.name] = of.get(u.d.name, 0) + 1
	print("  houses: ", ", ".join(built))
	print("  first of a kind: ", ", ".join(first.keys().map(func(k: String) -> String: return "%s %s" % [w.name_of(k), first[k]])))
	print("  full at: ", "never" if full == 0 else "%d:%02d" % [full / 60, full % 60], "   army: ", ", ".join(of.keys().map(func(k: String) -> String: return "%d %s" % [of[k], k])), "   lost ", w.players[0].lost, ", camps ", w.camps.reduce(func(a: int, c: Dictionary) -> int: return a + c.times, 0))


## With oil a house for dear units, without it one for cheap ones.
func _one_more(me: String, more: int) -> String:
	return MORE[LIKE.get(me, me)][more % MORE[LIKE.get(me, me)].size()] if w.players[0].gas > 200.0 else {"marshal": "archer_range", "shepherd": "great_den", "gardener": "bower"}[LIKE.get(me, me)]


func _can(cost: Array) -> bool:
	return w.players[0].ore - kept[0] >= cost[0] and w.players[0].gas - kept[1] >= cost[1] or cost[1] == 0.0 and w.players[0].ore - kept[0] >= cost[0]


func _keep(cost: Array) -> void:
	kept[0] += cost[0]
	kept[1] += cost[1]


func _train(dear: bool) -> void:
	var saves := false # for one dear unit at a time
	for b: RefCounted in _ours(func(u: RefCounted) -> bool: return MAKES.has(u.kind) and u.built >= 1.0):
		for k: String in MAKES[b.kind]:
			var d: Dictionary = w.Defs.UNITS[k]
			var cost: Array = d.cost.map(func(c: float) -> float: return c * 2.0 if d.has("pair") else c)
			if (cost[0] + cost[1] >= DEAR) != dear or w.lacks(0, d) != "" or MOST.has(k) and _army().filter(func(u: RefCounted) -> bool: return u.kind == k).size() >= MOST[k]:
				continue
			if w.grows(b):
				for i in 12:
					if b.warp_t > 0.0 or not _can(cost) or w.command(0, {"c": "warp", "k": k, "p": w.near_free(b.pos + Vector2(0, b.r + 1.0) + Vector2.from_angle(i * 2.4) * sqrt(i))}) == "":
						break
				continue
			var most: int = 9 if w.hatches(b) else w.slots(b) + 1
			while b.queue.size() < most and _can(cost) and w.command(0, {"c": "train", "b": [b.id], "k": k}) == "":
				pass
			if dear and b.queue.is_empty() and w.players[0].supply < w.players[0].supply_max - 8.0 and not d.has("unique"):
				if not saves:
					_keep(cost)
				saves = true
				break


## Two Brood Moths for the Shepherd as soon as he can: a Blightwing each, which becomes one.
func _grow_up() -> void:
	var dens: Array = _ours(func(u: RefCounted) -> bool: return u.d.get("hall", false) and u.d.has("troops") and u.built >= 1.0)
	if not dens.is_empty() and w.players[0].up("hive2") and w.lacks(0, w.Defs.UNITS.blightwing) == "" and not dens.any(func(b: RefCounted) -> bool: return b.queue.any(func(q: Dictionary) -> bool: return q.k == "blightwing")) and _army().filter(func(u: RefCounted) -> bool: return u.kind in ["blightwing", "moth"]).size() < 2:
		if w.command(0, {"c": "train", "b": dens.map(func(b: RefCounted) -> int: return b.id), "k": "blightwing", "n": 2}) != "":
			_keep(w.Defs.UNITS.blightwing.cost)
	for u: RefCounted in _army().filter(func(u: RefCounted) -> bool: return u.kind == "blightwing" and u.channel.is_empty()):
		if _can(w.Defs.ABILITIES.to_moth.cost):
			w.command(0, {"c": "order", "units": [u.id], "o": {"t": "cast", "a": "to_moth"}})
		elif w.players[0].up("hive2"):
			_keep(w.Defs.ABILITIES.to_moth.cost)
			return


func _learn(only: Array, save: bool) -> void:
	for b: RefCounted in _ours(func(u: RefCounted) -> bool: return u.structure and u.built >= 1.0 and not u.d.ups.is_empty() and u.queue.filter(func(q: Dictionary) -> bool: return q.has("up")).is_empty()):
		for k: String in b.d.ups:
			if not only.is_empty() and not k in only or w.research_error(0, k) != "":
				continue
			if _can(w.up_cost(0, k)):
				if w.command(0, {"c": "research", "b": b.id, "k": k}) == "":
					break
			elif save:
				_keep(w.up_cost(0, k))


func _halls() -> Array:
	var home := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	var out := _ours(func(u: RefCounted) -> bool: return u.d.get("hall", false))
	out.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.pos.distance_to(home) < b.pos.distance_to(home))
	return out


func _workers() -> Array:
	return _ours(func(u: RefCounted) -> bool: return u.worker)


## Workers without a pause until every hall has enough; who stands about goes to work; what is too many goes to another base.
func _hire(s: int) -> void:
	var men := _workers()
	var halls := _halls().filter(func(h: RefCounted) -> bool: return h.built >= 1.0)
	var pumps := _ours(func(u: RefCounted) -> bool: return u.d.has("gas") and u.built >= 1.0 and u.tag != "node" and u.left > 0)
	var want: int = halls.reduce(func(n: int, h: RefCounted) -> int: return n + w.hands(h)[1], 0) + pumps.filter(func(b: RefCounted) -> bool: return not w.runs(b)).size() * 3
	if _halls().size() > halls.size() and s < 600:
		want += 8 # for the one that rises
	var coming := 0
	for h: RefCounted in halls:
		coming += h.queue.filter(func(q: Dictionary) -> bool: return q.k == w.players[0].c.worker).size()
	short = clampi(mini(want, 70) - men.size() - coming, 0, halls.size())
	for h: RefCounted in halls:
		if men.size() + coming >= mini(want, 70):
			break
		if h.queue.is_empty() or w.hatches(h) and (men.size() < 24 or s % 2 == 0) or h.queue.size() == 1 and h.queue[0].total - h.queue[0].t < 2.0:
			if w.command(0, {"c": "train", "b": [h.id], "k": w.players[0].c.worker}) == "":
				coming += 1
	if s % 3 != 0:
		return
	for b: RefCounted in pumps:
		var near := men.filter(func(u: RefCounted) -> bool: return (u.orders.is_empty() and u.id != scout or not u.orders.is_empty() and u.orders[0].t == "mine" and not u.orders[0].get("gas", false) and w.unit(u.orders[0].u) != null and not w.unit(u.orders[0].u).d.has("gas")) and u.carry == 0 and u.pos.distance_to(b.pos) < 16.0)
		if not w.runs(b) and w.hands(b)[0] < 3 and not near.is_empty() and men.size() > 14:
			w.command(0, {"c": "order", "units": [near[0].id], "o": {"t": "gather", "u": b.id}})
	var poor: RefCounted = null
	for h: RefCounted in halls:
		var n: Array = w.hands(h)
		if n[0] < n[1] and (poor == null or n[1] - n[0] > w.hands(poor)[1] - w.hands(poor)[0]):
			poor = h
	if poor == null:
		return
	var free: Array = men.filter(func(u: RefCounted) -> bool: return u.orders.is_empty() and u.id != scout)
	for h: RefCounted in halls:
		var n: Array = w.hands(h)
		if h != poor and (n[0] > n[1] or n[0] > w.hands(poor)[0] + 4 and w.hands(poor)[0] < 6):
			free.append_array(men.filter(func(u: RefCounted) -> bool: return not u.orders.is_empty() and u.orders[0].t == "mine" and u.carry == 0 and w.unit(u.orders[0].u) != null and w.unit(u.orders[0].u).d.has("resource") and u.pos.distance_to(h.pos) < 12.0).slice(0, maxi(mini(n[0] - n[1], w.hands(poor)[1] - w.hands(poor)[0]), 4 if w.hands(poor)[0] < 6 else 0)))
	if not free.is_empty():
		w.command(0, {"c": "order", "units": free.slice(0, 8).map(func(u: RefCounted) -> int: return u.id), "o": {"t": "gather", "u": poor.id}})


## Pumps as soon as there is a house that spends oil, a second base after the first house, a third when two are full.
func _spread(s: int) -> void:
	var halls := _halls()
	var men := _workers().size() + _ours(func(u: RefCounted) -> bool: return w.runs(u)).size() * 3 # a pump that runs by itself spares him three
	var houses: int = _ours(func(u: RefCounted) -> bool: return u.structure and not u.d.get("hall", false) and not u.d.has("gas")).size()
	var places: Array = (w.map.starts + w.map.expands).map(func(q: Array) -> Vector2: return Vector2(q[0], q[1]))
	var held := func(p: Vector2) -> bool: return halls.any(func(h: RefCounted) -> bool: return h.pos.distance_to(p) < 6.0)
	var bases: int = places.filter(func(p: Vector2) -> bool: return held.call(p) and w._ore_near(p).size() >= 4).size()
	var coming := plans.filter(func(q: Dictionary) -> bool: return q.k == w.players[0].c.hall).size()
	if houses > 0 and bases + coming < (1 if men < 18 else 2 if men < 40 else 3):
		var at := Vector2.INF
		var home: Vector2 = halls[0].pos if not halls.is_empty() else Vector2(w.map.starts[0][0], w.map.starts[0][1])
		for p: Vector2 in places:
			if not held.call(p) and not plans.any(func(q: Dictionary) -> bool: return q.p.distance_to(p) < 6.0) and not w.near(p, 14.0, 1).any(func(f: RefCounted) -> bool: return not f.tame) and (at == Vector2.INF or p.distance_to(home) < at.distance_to(home)):
				at = p
		if at != Vector2.INF:
			var hall: String = w.players[0].c.hall
			if w.build_error(0, hall, at) == "Not explored": # somebody has to look first
				if w.unit(scout) == null and w.players[0].ore > 200.0:
					var who := _workers().filter(func(u: RefCounted) -> bool: return u.carry == 0)
					if not who.is_empty():
						who.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.pos.distance_to(at) < b.pos.distance_to(at))
						scout = who[0].id
						w.command(0, {"c": "order", "units": [who[0].id], "o": {"t": "move", "p": w.near_free(at + Vector2(0, 5))}})
			elif o.get("why", "0") == "1" and w.build_why(0, hall, at) != "":
				print("   no hall at ", at, ": ", w.build_why(0, hall, at))
			elif _can(w.Defs.UNITS[hall].cost) and _order(hall, at, w.unit(scout)):
				built.append("%s %d:%02d" % [w.name_of(hall), s / 60, s % 60])
				scout = 0
				return
			_keep(w.Defs.UNITS[hall].cost)
	var pumps := _ours(func(u: RefCounted) -> bool: return u.d.has("gas") and u.tag != "node" and (u.left > 0 or u.built < 1.0)).size() + plans.filter(func(q: Dictionary) -> bool: return q.k == w.players[0].c.gas).size()
	if houses > 0 and pumps < (1 if men < 18 else 2 if men < 28 else 3 if men < 36 else 4 if men < 50 else 6):
		var gas: String = w.players[0].c.gas
		for v: RefCounted in w._nodes:
			if v.d.resource == "gas" and v.tag != "node" and v.hp > 0.0 and v.left > 0 and not plans.any(func(q: Dictionary) -> bool: return q.p == v.pos) and halls.any(func(h: RefCounted) -> bool: return h.built >= 1.0 and h.pos.distance_to(v.pos) < 12.0):
				if _can(w.Defs.UNITS[gas].cost) and _order(gas, v.pos):
					break


func _build(k: String) -> bool:
	for hall: RefCounted in _halls():
		if hall.built >= 1.0 and _build_by(hall, k):
			return true
	return false


func _build_by(hall: RefCounted, k: String) -> bool:
	for i in range(30, 900):
		var p: Vector2 = w.on_grid(k, hall.pos + Vector2.from_angle(i * 2.39996) * 0.45 * sqrt(i))
		if w._clear_round(k, p) and not w._nodes.any(func(t: RefCounted) -> bool: return t.pos.distance_to(p) < 5.5) and w.build_why(0, k, p) == "" and not plans.any(func(q: Dictionary) -> bool: return Rect2i(w.plot(q.k, q.p)).grow(1).intersects(w.plot(k, p))) and _order(k, p):
			return true
	return false


## The nearest worker who can be spared goes and begins it, and then back to his ore.
func _order(k: String, p: Vector2, him: RefCounted = null) -> bool:
	if him == null:
		for u: RefCounted in _workers():
			if u.id != scout and u.hidden <= 0.0 and not plans.any(func(q: Dictionary) -> bool: return q.u == u.id) and (him == null or u.pos.distance_to(p) + u.carry < him.pos.distance_to(p) + him.carry):
				him = u
	if him == null or w.command(0, {"c": "build", "k": k, "p": p, "units": [him.id]}) != "":
		return false
	w.command(0, {"c": "order", "units": [him.id], "o": {"t": "gather"}, "q": true})
	plans.append({"k": k, "u": him.id, "p": w.on_grid(k, p)})
	_keep(w.Defs.UNITS[k].cost)
	return true


## Takes off the list what has begun, and gives back one that will not.
func _check_plans() -> String:
	var lost := ""
	for q: Dictionary in plans.duplicate():
		var him: RefCounted = w.unit(q.u)
		if him != null and him.orders.any(func(o: Dictionary) -> bool: return o.t == "build"):
			continue
		plans.erase(q)
		if not w._houses.any(func(b: RefCounted) -> bool: return b.kind == q.k and b.pos.distance_to(q.p) < 1.0) and q.k != w.players[0].c.hall and q.k != w.players[0].c.gas:
			lost = q.k
	return lost


func _farm() -> void:
	var us: Array = _army().filter(func(u: RefCounted) -> bool: return u.d.armed or u.d.has("heal"))
	var idle := us.filter(func(u: RefCounted) -> bool: return u.orders.is_empty() and u.tgt == 0)
	if us.is_empty() or idle.size() < us.size() * 0.6:
		return
	var mid := Vector2.ZERO
	for u: RefCounted in us:
		mid += u.pos / us.size()
	var strong: float = us.reduce(func(n: float, u: RefCounted) -> float: return n + u.d.supply, 0.0)
	var best := {}
	for c: Dictionary in w.camps:
		if c.state != Camps.CLEARED and (c.d.level == 1 and strong >= 8.0 or c.d.level == 2 and strong >= 20.0 or strong >= 40.0) and (best.is_empty() or c.at.distance_to(mid) < best.at.distance_to(mid)):
			best = c
	if not best.is_empty():
		w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": best.at}})
