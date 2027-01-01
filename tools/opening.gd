extends SceneTree
## A game of each commander in numbers: godot --headless --path . -s tools/opening.gd [-- me=marshal seed=1 minutes=12 farm=0 looks=5 map=foundry]
## One plays who looks at his houses every `looks` seconds: first comes the next house of
## his list, then the beasts' tiers, then the dearest units he can have, then cheap ones and upgrades. What he cannot pay yet he saves
## for. When the list is done and 600 ore lie about, he puts up one more house that makes dear units.
## The army walks from camp to camp and attacks on the way, no finer play. There is no enemy but the camps.

const World := preload("res://sim/world.gd")
const Camps := preload("res://sim/camps.gd")
const MAKES := {"archer_range": ["sapper", "archer"], "motor_pool": ["thunderer", "howitzer"], "drill_yard": ["cruiser", "ambulance", "skyhawk"],
	"great_den": ["rhino", "sporecap", "quillback", "snapper", "wolf"],
	"bower": ["bramble", "thornblade"], "loom": ["sun_reed", "ironbark"], "ring_dock": ["pollen_mother", "storm_lotus", "dew_lens"], "bloomwood": ["canopy_ark"]}
const MOST := {"ambulance": 4, "sporecap": 4}
const ORDER := {
	"marshal": ["counting_house", "drill_yard", "motor_pool", "drill_yard"],
	"shepherd": ["great_den", "great_den"],
	"gardener": ["loom", "ring_dock", "ring_dock"]}
const MORE := {"marshal": ["drill_yard", "motor_pool"], "shepherd": ["great_den"], "gardener": ["ring_dock", "loom"]}
const DEAR := 300 # ore and oil together: from here on a unit counts as dear
var w: World
var built := PackedStringArray()
var next := 0 # of the list of houses
var more := 0 # houses beyond it
var kept := [0.0, 0.0] # what is saved for something better
var o := {"me": "", "seed": "1", "minutes": "12", "farm": "1", "looks": "5", "map": "moor"}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	_run()
	quit()


func _run() -> void:
	for me: String in ORDER:
		if o.me in ["", me]:
			_play(me)


func _ours(f: Callable) -> Array:
	return w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and f.call(u))


func _army() -> Array:
	return _ours(func(u: RefCounted) -> bool: return not u.structure and not u.ghost and not u.worker)


func _reset() -> void:
	built.clear()
	next = 0
	more = 0


## What he does in one second of the game.
func _second(me: String, s: int) -> void:
	if s % 5 == 0: # whoever mined and fell
		for h: RefCounted in _ours(func(u: RefCounted) -> bool: return u.d.get("hall", false) and u.built >= 1.0):
			w.command(0, {"c": "train", "b": [h.id], "k": w.players[0].c.worker})
	if s % int(o.looks) == 0:
		kept = [0.0, 0.0]
		var late: bool = next >= ORDER[me].size()
		var want: String = ORDER[me][next] if not late else (_one_more(me, more) if w.players[0].ore > 600.0 and w.players[0].supply < w.players[0].supply_max * 0.9 and more < 8 else "")
		if want != "" and w.lacks(0, w.Defs.UNITS[want]) == "":
			if _can(w.Defs.UNITS[want].cost) and _build(want):
				built.append("%s %d:%02d" % [w.name_of(want), s / 60, s % 60])
				next += 0 if late else 1
				more += 1 if late else 0
			elif not late and s > 40:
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
	w.begin({"mission": o.map, "commanders": [me, "marshal"], "seed": int(o.seed)})
	_reset()
	var full := 0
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
			print("  %2d min: %d ore %d oil lying about, %d a minute so far, army %d, dear %d%%" % [s / 60 + 1, w.players[0].ore, w.players[0].gas, w.players[0].mined / (s / 60.0), w.players[0].supply, 100.0 * dear / maxf(1.0, all)])
	var of := {}
	for u: RefCounted in _army():
		of[u.d.name] = of.get(u.d.name, 0) + 1
	print("  houses: ", ", ".join(built))
	print("  first of a kind: ", ", ".join(first.keys().map(func(k: String) -> String: return "%s %s" % [w.name_of(k), first[k]])))
	print("  full at: ", "never" if full == 0 else "%d:%02d" % [full / 60, full % 60], "   army: ", ", ".join(of.keys().map(func(k: String) -> String: return "%d %s" % [of[k], k])), "   lost ", w.players[0].lost, ", camps ", w.camps.reduce(func(a: int, c: Dictionary) -> int: return a + c.times, 0))


## With oil a house for dear units, without it one for cheap ones.
func _one_more(me: String, more: int) -> String:
	return MORE[me][more % MORE[me].size()] if w.players[0].gas > 200.0 else {"marshal": "archer_range", "shepherd": "great_den", "gardener": "bower"}[me]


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
			if b.d.has("warps"):
				for i in 12:
					if b.warp_t > 0.0 or not _can(cost) or w.command(0, {"c": "warp", "k": k, "p": w.near_free(b.pos + Vector2(0, b.r + 1.0) + Vector2.from_angle(i * 2.4) * sqrt(i))}) == "":
						break
				continue
			var most := 9 if b.d.has("larva") else int(b.d.get("slots", 1)) + 1
			while b.queue.size() < most and _can(cost) and w.command(0, {"c": "train", "b": [b.id], "k": k}) == "":
				pass
			if dear and b.queue.is_empty() and w.players[0].supply < w.players[0].supply_max - 8.0 and not d.has("unique"):
				if not saves:
					_keep(cost)
				saves = true
				break


## Two Brood Moths for the Shepherd as soon as he can: a Blightwing each, which becomes one.
func _grow_up() -> void:
	var dens: Array = _ours(func(u: RefCounted) -> bool: return u.d.has("larva") and u.built >= 1.0)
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


func _build(k: String) -> bool:
	var hall: RefCounted = w.nearest_hall(Vector2(w.map.starts[0][0], w.map.starts[0][1]), 0)
	if hall == null:
		return false
	for i in range(30, 900):
		var p: Vector2 = w.on_grid(k, hall.pos + Vector2.from_angle(i * 2.39996) * 0.45 * sqrt(i))
		if w._clear_round(k, p) and w.command(0, {"c": "build", "k": k, "p": p}) == "":
			return true
	return false


func _farm() -> void:
	var us: Array = _army().filter(func(u: RefCounted) -> bool: return u.d.armed or u.d.has("heal"))
	var idle := us.filter(func(u: RefCounted) -> bool: return u.orders.is_empty() and u.tgt == 0)
	if us.is_empty() or idle.size() < us.size() * 0.6:
		return
	var mid := Vector2.ZERO
	for u: RefCounted in us:
		mid += u.pos / us.size()
	var best := {}
	for c: Dictionary in w.camps:
		if c.state != Camps.CLEARED and (c.d.level == 1 or c.d.level == 2 and w.players[0].supply >= 16.0 or w.players[0].supply >= 35.0) and (best.is_empty() or c.at.distance_to(mid) < best.at.distance_to(mid)):
			best = c
	if not best.is_empty():
		w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": best.at}})
