extends "res://tests/kits/bench.gd"


func settle(kind: String, owner := 0) -> Unit:
	var h := w.spawn(kind, owner, MID + Vector2(0.5, 0.5))
	h.born = -2000
	w._renew_grounds()
	w.recount()
	run(0.1)
	return h


func t_train() -> void:
	var b := w.spawn("archer_range", 0, Vector2(32.5, 32.5))
	w.recount()
	w.players[0].ore = 150.0
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "", "trains")
	eq(w.players[0].ore, 100.0, "pays")
	eq(w.players[0].supply, 1.0, "holds supply")
	eq(w.command(1, {"c": "train", "b": [b.id], "k": "archer"}), "Cannot train that", "not for the other player")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "buggy"}), "Cannot train that", "not what it does not make")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "marksman"}), "Needs War College", "needs its house")
	w.command(0, {"c": "train", "b": [b.id], "k": "archer"})
	run(17.5)
	eq(all("archer").size(), 0, "18 s")
	run(0.7)
	eq(all("archer").size(), 2, "two at a time")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "", "")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "Not enough ore", "pays before")
	w.command(0, {"c": "cancel", "b": b.id, "i": -1})
	eq(w.players[0].ore, 50.0, "all back")
	eq(w.players[0].supply, 2.0, "supply too")


func t_place_rules() -> void:
	rich()
	w.spawn("ore", 3, MID + Vector2(7, 0))
	ok(w.place_error(0, "citadel", MID + Vector2(2.5, 0.5)) == "Too close to ore", "halls keep away from ore")
	eq(w.place_error(0, "cellar", Vector2(3, 3)), "Cannot build there", "not on another")
	eq(w.place_error(0, "cellar", Vector2(0, 0)), "Cannot build there", "not off the map")
	eq(w.place_error(0, "oil_pump", MID), "Must stand on a vent", "pumps on vents")


func t_research() -> void:
	rich()
	w.spawn("archer_range", 0, Vector2(12, 20))
	var b := w.spawn("counting_house", 0, Vector2(20, 20))
	var c := w.spawn("counting_house", 0, Vector2(26, 20))
	w.recount()
	eq(w.command(0, {"c": "research", "b": b.id, "k": "h_attack"}), "", "begins")
	eq(w.command(0, {"c": "research", "b": c.id, "k": "h_attack"}), "Being researched", "not twice")
	eq(w.command(0, {"c": "research", "b": c.id, "k": "b_attack"}), "Cannot research that", "not here")
	w.command(0, {"c": "cancel", "b": b.id, "i": 0})
	eq(w.players[0].ore, 5000.0, "all back")
	w.command(0, {"c": "research", "b": b.id, "k": "h_attack"})
	w.kill(b, null)
	run(0.1)
	eq(w.command(0, {"c": "research", "b": c.id, "k": "h_attack"}), "", "a lost house does not take it along")
	run(114.2)
	eq(w.players[0].up("h_attack"), 1, "known")
	eq(w.up_cost(0, "h_attack"), [150.0, 150.0], "the next costs more")
	w.command(0, {"c": "research", "b": c.id, "k": "h_attack"})
	eq(c.queue[0].total, 135.5, "and takes longer")
	give("h_attack", 0, 3)
	eq(w.research_error(0, "h_attack"), "Already known", "three levels")
	eq(w.players[1].up("h_attack"), 0, "nothing for the other player")


func t_larvae() -> void:
	field("shepherd")
	rich()
	var d := settle("great_den")
	w.spawn("bone_altar", 0, Vector2(20, 20))
	w.recount()
	eq(w.command(0, {"c": "train", "b": [d.id], "k": "wolf"}), "No larvae", "each needs a larva")
	run(7.1)
	eq(d.larvae, 1, "one in 5 s")
	run(50)
	eq(d.larvae, 6, "six at most")
	var had: float = w.players[0].supply
	for i in 6:
		eq(w.command(0, {"c": "train", "b": [d.id], "k": "wolf"}), "", "hatch side by side")
	eq(w.players[0].ore, 5000.0 - 300.0, "50 a pair")
	eq(w.players[0].supply, had + 6.0, "half a supply each")
	eq(w.command(0, {"c": "research", "b": d.id, "k": "fly_speed"}), "Cannot research that", "what beasts learn they learn at the altar")
	eq(w.command(0, {"c": "research", "b": d.id, "k": "hive1"}), "", "a full nest does not keep it from growing")
	w.command(0, {"c": "cancel", "b": d.id, "i": 5})
	eq(d.larvae, 1, "called off, the larva is back")
	run(17.2)
	eq(all("wolf").size(), 10, "two of each")
	ok(d.queue.size() == 1 and d.queue[0].t > 17.0, "the den grows meanwhile")


func t_warp() -> void:
	field("gardener")
	rich()
	w.spawn("glass_bud", 0, Vector2(20, 24))
	var b := w.spawn("bower", 0, Vector2(20.5, 20.5))
	w.recount()
	w._grounds()
	run(0.2)
	var at := Vector2(24, 25)
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "thornblade"}), "Pick a place in a field", "grown, not trained")
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": Vector2(50, 50)}), "Must be in a field", "in a field")
	eq(w.command(0, {"c": "warp", "k": "sporecaller", "p": at}), "Needs Spore House", "in order")
	eq(w.command(0, {"c": "warp", "k": "ironbark", "p": at}), "Needs a Bower", "not what a Bower does not grow")
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": at}), "", "grows")
	eq(w.players[0].ore, 4900.0, "pays")
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": at + Vector2(1, 1)}), "No Bower is ready", "one each")
	run(3)
	var z: Unit = all("thornblade")[0]
	ok(z.stunned, "3.6 s")
	run(0.8)
	ok(not z.stunned, "ready")
	run(16.5)
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": at}), "No room there" if z.pos.distance_to(at) < 0.7 else "", "not on another")
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": at + Vector2(0, 1.5)}), "", "ready after 20 s")
	w.kill(b, null)
	run(4)
	eq(all("thornblade").filter(func(u: Unit) -> bool: return not u.stunned).size(), 2, "one that grows needs its Bower no more")
	var h := w.spawn("citadel", 1, Vector2(48.5, 48.5))
	h.hp = h.hp_max
	w.spawn("bower", 0, Vector2(20.5, 28.5))
	w.recount()
	run(0.2)
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": Vector2(48, 53)}), "", "also near the ally's hall")
	run(4)
	eq(all("thornblade").size(), 3, "and it lives")


func t_warp_loses_field() -> void:
	field("gardener")
	rich()
	var g := w.spawn("glass_bud", 0, Vector2(20, 24))
	var far := w.spawn("glass_bud", 0, Vector2(44, 44))
	w.spawn("bower", 0, Vector2(20.5, 20.5))
	w.recount()
	run(0.2)
	w.command(0, {"c": "warp", "k": "thornblade", "p": Vector2(46, 46)})
	run(1)
	w.kill(far, null)
	run(0.5)
	eq(all("thornblade").size(), 0, "withers with its field")
	eq(w.players[0].ore, 5000.0, "paid back")


func t_only_one_ark() -> void:
	field("gardener")
	rich()
	var h := settle("bloomwood")
	eq(w.command(0, {"c": "train", "b": [h.id], "k": "canopy_ark"}), "Needs Old Growth", "late")
	give("p_old")
	w.recount()
	eq(w.command(0, {"c": "train", "b": [h.id], "k": "canopy_ark"}), "", "an Ark")
	eq(w.command(0, {"c": "train", "b": [h.id], "k": "canopy_ark"}), "Only one at a time", "not two")


func t_safehouse() -> void:
	var b := w.spawn("safehouse", 0, MID + Vector2(0.5, 0.5))
	var a: Array = [mine("archer", 3), mine("archer", 3, 1), mine("sapper", 3, -1)]
	for u: Unit in a:
		eq(tell(u, {"t": "board", "u": b.id}), "", "goes in")
	run(2)
	eq(b.cargo.size(), 3, "all in")
	eq(tell(mine("raider", 4), {"t": "board", "u": b.id}), "", "")
	run(2)
	eq(b.cargo.size(), 3, "4 places: 1 + 1 + 2")
	ok(not w.may_board(mine("buggy", 5), b), "no machines")
	var t := foe("brute", 7)
	run(1)
	ok(t.hp < 275.0, "fire out, 1 farther")
	eq(w.reach_of(a[0], a[0].d.w[0]) - b.r + a[0].r, 6.0, "6 from the wall")
	eq(cast(b, "unload", b.pos + Vector2(9, 0)), "", "out")
	run(0.1)
	ok(b.cargo.is_empty() and a[0].inside == 0, "beside it")
	for u: Unit in a:
		tell(u, {"t": "board", "u": b.id})
	run(2)
	w.kill(b, null)
	run(0.1)
	ok(a.all(func(u: Unit) -> bool: return u.hp > 0.0 and u.inside == 0), "who is in a house that falls gets out alive")


func t_queue_of_orders() -> void:
	var a := mine("archer")
	tell(a, {"t": "move", "p": MID + Vector2(3, 0)})
	tell(a, {"t": "move", "p": MID + Vector2(3, 3)}, true)
	tell(a, {"t": "patrol", "p": MID + Vector2(0, 3)}, true)
	run(2.5)
	ok(a.orders.size() == 1 and a.orders[0].t == "patrol", "one after the other")
	tell(a, {"t": "stop"})
	ok(a.orders.is_empty(), "stop")
	eq(tell(a, {"t": "fly"}), "?", "not what there is not")
	eq(tell(a, {"t": "attack", "u": 99999}), "It is gone", "nor whom")
	eq(tell(a, {"t": "flee", "p": MID, "until": 9}), "?", "nor what only the sim gives")
	var f := foe("slinger", 5)
	eq(w.command(0, {"c": "order", "units": [f.id], "o": {"t": "stop"}}), "", "")
	eq(tell(a, {"t": "board", "u": f.id}), "", "boarding an enemy")
	run(1)
	eq(a.inside, 0, "does nothing")


func t_marshal() -> void:
	rich()
	var b := w.spawn("archer_range", 0, Vector2(32.5, 32.5))
	w.command(0, {"c": "rally", "b": [b.id], "p": Vector2(50, 40), "u": 0})
	w.recount()
	w.command(0, {"c": "train", "b": [b.id], "k": "archer"})
	run(18.2)
	ok(all("archer")[0].pos.distance_to(Vector2(50, 40)) < 1.0, "drops in at the rally point")
	b.hp = 100.0
	b.hit_tick = w.tick
	run(4.9)
	eq(b.hp, 100.0, "not in combat")
	run(1.1)
	eq(b.hp, 106.0, "6 a second, as anybody's", 1.0)


func t_neutral() -> void:
	var bell := w.spawn("old_bell", 3, MID + Vector2(5.5, 0.5))
	var a := mine("archer")
	var f := foe("slinger", 8, 5, false)
	run(3)
	eq(bell.hp, 5000.0, "nobody shoots at what is nobody's")
	ok(not w.may_attack(a, bell), "by himself")
	ok(w.may_hit(a, bell), "but he can be told to")


func t_army_cap() -> void:
	rich()
	var b := w.spawn("motor_pool", 0, Vector2(32.5, 32.5))
	w.recount()
	var cap: int = Defs.RULES.army_cap
	eq(w.players[0].supply_max, cap, "one cap from the start, whatever stands")
	for i in cap - 1:
		mine("archer", i % 40 - 20, 8 + i / 40)
	w.recount()
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "howitzer"}), "The army is full", "no more than that")
	settle("citadel", 0)
	eq(w.players[0].supply_max, cap, "a hall gives no room either")


func works(u: Unit) -> bool:
	return not u.orders.is_empty() and u.orders[0].t == "mine"


## A hall with patches, and workers who have just come.
func mines(patches := 4, men := 4) -> Array[Unit]:
	w.players[0].ore = 0.0
	w.players[0].gas = 0.0
	w.spawn("vent", 3, MID + Vector2(0.5, 9.5))
	for i in patches:
		w.spawn("ore", 3, MID + Vector2(7 + i % 2, i - 3.5))
	w.man(settle("citadel"), men)
	return all("mechanic")


func at_each() -> Array:
	var n := w.sent()
	return all("ore").map(func(t: Unit) -> int: return n.get(t.id, 0))


## Told to all workers: one of them goes.
func build(k: String, p: Vector2, more := {}) -> String:
	var c := {"c": "build", "k": k, "p": p, "units": w.units.filter(func(u: Unit) -> bool: return u.worker and u.owner == 0).map(func(u: Unit) -> int: return u.id)}
	c.merge(more, true)
	return w.command(0, c)


func t_workers() -> void:
	field("humans") # the Marshal's pumps want nobody
	var us := mines(4, 4)
	eq(at_each(), [1, 1, 1, 1], "they spread, one a patch")
	run(30)
	ok(w.players[0].ore >= 100.0 and w.players[0].ore < 200.0 and int(w.players[0].ore) % 5 == 0, "five a trip: %s" % w.players[0].ore)
	eq(us.size(), all("mechanic").size(), "nobody comes by himself")
	eq(all("oil_pump").size(), 0, "nor a pump")
	eq(w.hands(all("citadel")[0]), [4, 8], "four of eight")
	rich()
	eq(build("oil_pump", MID + Vector2(0.5, 9.5)), "", "a pump is built on the vent")
	run(5)
	eq(tell(us[0], {"t": "gather", "u": all("oil_pump")[0].id}), "Not a pump of yours", "not before it stands")
	run(22)
	eq(w.hands(all("oil_pump")[0]), [0, 3], "it waits for three")
	w.players[0].gas = 0.0
	for u: Unit in us.slice(0, 3):
		eq(tell(u, {"t": "gather", "u": all("oil_pump")[0].id}), "", "sent there")
	run(20)
	eq(w.hands(all("oil_pump")[0]), [3, 3], "three")
	ok(w.players[0].gas >= 16.0 and int(w.players[0].gas) % 4 == 0, "four a trip: %s" % w.players[0].gas)


## Two a patch are worth twice one, a third a little, more nothing.
func t_too_many_workers() -> void:
	var got: Array = []
	for n: int in [4, 8, 12, 20]:
		field()
		mines(4, n)
		run(20)
		w.players[0].ore = 0.0
		run(60)
		got.append(w.players[0].ore)
	ok(got[1] > got[0] * 1.6, "eight at four patches: %s" % [got])
	ok(got[2] > got[1] * 1.03 and got[2] < got[1] * 1.35, "twelve bring a little more")
	ok(got[3] < got[2] * 1.06, "twenty no more")
	eq(w.hands(all("citadel")[0]), [20, 8], "which one sees")


func t_workers_are_trained() -> void:
	mines(4, 2)
	rich()
	var h: Unit = all("citadel")[0]
	var army: float = w.players[0].supply
	eq(w.command(0, {"c": "train", "b": [h.id], "k": "mechanic", "n": 5}), "", "as many as one likes")
	eq(h.queue.size(), 5, "five in the queue")
	run(12.5)
	eq(all("mechanic").size(), 3, "one after the other, twelve seconds each")
	ok(works(all("mechanic")[2]), "and goes to work by himself")
	run(50)
	eq(w.players[0].supply - army, 5.0, "each counts one")
	eq(at_each().max(), 2, "they spread: %s" % [at_each()])
	w.command(0, {"c": "rally", "b": [h.id], "p": MID + Vector2(-12, 0), "u": 0})
	w.command(0, {"c": "train", "b": [h.id], "k": "mechanic"})
	run(20)
	var far: Array = all("mechanic").filter(func(u: Unit) -> bool: return not works(u))
	ok(far.size() == 1 and far[0].pos.distance_to(MID + Vector2(-12, 0)) < 1.5, "or stands where the rally point is")
	w.spawn("ore", 3, MID + Vector2(-25, 0))
	w.command(0, {"c": "rally", "b": [h.id], "p": MID + Vector2(-25, 0), "u": all("ore")[-1].id})
	w.command(0, {"c": "train", "b": [h.id], "k": "mechanic"})
	run(20)
	eq(at_each()[-1], 1, "or digs at the ore it lies on, however far")


func t_workers_are_sent() -> void:
	var us := mines(4, 4)
	var m := us[0]
	eq(tell(m, {"t": "move", "p": MID + Vector2(-12, 0)}), "", "one is sent away")
	run(15)
	ok(m.pos.distance_to(MID + Vector2(-12, 0)) < 1.0 and m.orders.is_empty(), "goes there and stays")
	for o: Dictionary in [{"t": "hold"}, {"t": "patrol", "p": MID + Vector2(-12, 5)}, {"t": "stop"}]:
		eq(tell(m, o), "", "takes " + o.t)
		run(0.5)
		eq(m.orders.is_empty(), o.t == "stop", "and does it")
	eq(tell(m, {"t": "gather"}), "", "back to work")
	run(10)
	ok(works(m), "he digs")
	eq(at_each(), [1, 1, 1, 1], "where there is room")
	ok(tell(mine("archer", -3, 0), {"t": "gather"}) != "", "not an Archer")
	eq(tell(m, {"t": "gather", "u": all("vent")[0].id}), "Needs a pump", "nor on a bare vent")
	# queued: he brings home what he digs, walks, and comes back
	w.command(0, {"c": "order", "units": [m.id], "o": {"t": "move", "p": MID + Vector2(-8, 0)}, "q": true})
	w.command(0, {"c": "order", "units": [m.id], "o": {"t": "gather"}, "q": true})
	run(20)
	ok(works(m) and m.orders.size() == 1, "there and back")
	# to the next base
	for i in 4:
		w.spawn("ore", 3, MID + Vector2(-22 - i % 2, 12 + i))
	var b := w.spawn("citadel", 0, MID + Vector2(-15.5, 13.5))
	run(1)
	eq(w.hands(b), [0, 8], "a new hall has nobody")
	w.command(0, {"c": "order", "units": us.map(func(u: Unit) -> int: return u.id), "o": {"t": "gather", "u": all("ore")[4].id}})
	eq(w.hands(b), [4, 8], "all are sent there")
	eq(at_each(), [0, 0, 0, 0, 1, 1, 1, 1], "and spread")
	run(25)
	ok(us.all(func(u: Unit) -> bool: return u.pos.distance_to(b.pos) < 9.0), "and bring it to the hall beside it")
	w.kill(b, null)
	w.kill(all("citadel")[0], null)
	run(12)
	ok(not us.any(works), "without any hall they stand about")


func t_mined_out() -> void:
	field("humans")
	var us := mines(2, 4)
	var patch := all("ore")
	patch[0].left = 10
	patch[1].left = 1800
	run(25)
	eq(all("ore").size(), 1, "the small patch is used up and gone")
	ok(us.all(works), "who dug there goes to the other")
	eq(at_each(), [4], "all four")
	patch[1].left = 5
	run(15)
	ok(all("ore").is_empty() and not us.any(works), "with the last one gone they stand about")
	eq(count("dry"), 1, "and one is told")
	eq(w.hands(all("citadel")[0]), [0, 0], "no work there")
	rich()
	build("oil_pump", MID + Vector2(0.5, 9.5))
	run(27)
	var b: Unit = all("oil_pump")[0]
	eq(b.left, 2250, "a full vent")
	b.left = 6
	w.players[0].gas = 0.0
	tell(us[0], {"t": "gather", "u": b.id})
	run(25)
	eq(w.players[0].gas, 6.0, "to the last drop")
	ok(not works(us[0]) and count("dry") == 2, "then it is dry")
	w.kill(b, null)
	run(0.5)
	eq(all("vent")[0].left, 0, "and the vent is no fuller without the pump")


func t_every_hall_makes_workers() -> void:
	for q: Array in [["marshal", "citadel", "mechanic"], ["shepherd", "great_den", "ore_beetle"], ["gardener", "bloomwood", "root_mole"]]:
		field(q[0])
		rich()
		w.spawn("ore", 3, MID + Vector2(7.5, 0))
		var h := settle(q[1])
		h.larvae = 3
		eq(w.command(0, {"c": "train", "b": [h.id], "k": q[2]}), "", q[2])
		run(13.5)
		ok(all(q[2]).size() == 1 and works(all(q[2])[0]), "is there and works")


func t_miners_come_after_fighters() -> void:
	var m := still(mine("mechanic", 2, 0))
	var a := still(mine("archer", 4, 0))
	var b := foe("slinger", -1, 0, false)
	run(0.6)
	eq(b.tgt, a.id, "the Archer first, though he is farther off")
	w.gone(a)
	run(1)
	eq(b.tgt, m.id, "then the worker")


func t_build() -> void:
	settle("citadel")
	w.players[0].ore = 200.0
	w.players[0].gas = 0.0
	var at := MID + Vector2(-8, 0)
	eq(w.command(0, {"c": "build", "k": "archer_range", "p": at}), "Needs a worker", "nobody is told")
	eq(build("archer_range", at, {"units": [mine("archer", 0, 9).id]}), "Needs a worker", "nor an Archer")
	var m := mine("mechanic", -18, 0)
	var far := mine("mechanic", 20, 0)
	eq(build("bower", at), "Cannot build that", "nothing of others")
	eq(build("cellar", at), "Cannot build that", "no supply houses")
	eq(build("motor_pool", at), "Needs Archery Hall", "in order")
	eq(build("archer_range", MID), "Cannot build there", "not on the hall")
	eq(build("archer_range", at), "", "there")
	eq([m.orders.size(), far.orders.size()], [1, 0], "the nearest goes")
	eq(w.players[0].ore, 200.0, "not paid yet")
	ok(all("archer_range").is_empty(), "and nothing stands")
	run(4)
	eq(w.players[0].ore, 50.0, "paid when he begins")
	var b: Unit = all("archer_range")[0]
	ok(m.orders.is_empty() and w.gap(m, b) < 1.5 and w.free_at(m.pos), "he is free at once, beside it")
	eq(build("archer_range", MID + Vector2(-8, 6)), "Not enough ore", "no second one")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "Cannot train that", "does nothing yet")
	run(20)
	w.command(0, {"c": "cancel", "b": b.id, "i": -1})
	eq(w.players[0].ore, 50.0 + 112.5, "called off, three quarters come back")
	run(0.1)
	ok(all("archer_range").is_empty() and w.free_at(b.pos), "gone")
	build("archer_range", at)
	run(48)
	ok(w.has_built(0, "archer_range"), "rises by itself")
	b = all("archer_range")[0]
	b.hp = 500.0
	run(10)
	ok(b.hp > 540.0, "and mends itself when nobody hits it")
	rich()
	eq(build("archer_range", MID + Vector2(24, 20)), "", "far from the hall as well")


func t_build_several() -> void:
	settle("citadel")
	rich()
	w.spawn("ore", 3, MID + Vector2(7.5, 0))
	var m := mine("mechanic", -4, 0)
	tell(m, {"t": "gather"})
	eq(build("archer_range", MID + Vector2(-9, 0), {"q": true}), "", "the first")
	eq(m.orders[0].t, "build", "he leaves his ore at once")
	eq(build("counting_house", MID + Vector2(-9, 6), {"q": true}), "", "the second")
	w.command(0, {"c": "order", "units": [m.id], "o": {"t": "gather"}, "q": true})
	eq(m.orders.map(func(o: Dictionary) -> String: return o.t), ["build", "build", "mine"], "one after the other, then to work")
	run(8)
	eq([all("archer_range").size(), all("counting_house").size()], [1, 1], "both are begun")
	ok(works(m), "and he digs")
	var two := mine("mechanic", -4, 1)
	tell(m, {"t": "stop"})
	build("archer_range", MID + Vector2(-9, -6), {"q": true})
	build("archer_range", MID + Vector2(-9, -12), {"q": true})
	eq([m.orders.size(), two.orders.size()], [1, 1], "two workers share them")
	tell(m, {"t": "stop"})
	tell(two, {"t": "stop"})
	run(5)
	eq(all("archer_range").size(), 1, "told to stop, nobody builds")


func t_build_hindered() -> void:
	settle("citadel")
	rich()
	var at := MID + Vector2(-12, 0)
	var ore: float = w.players[0].ore
	var m := mine("mechanic", -3, 4)
	build("archer_range", at)
	w.kill(m, null)
	run(6)
	ok(all("archer_range").is_empty() and w.players[0].ore == ore, "he dies on the way: nothing is built or paid")
	m = mine("mechanic", -3, 4)
	build("archer_range", at)
	w.spawn("counting_house", 0, at + Vector2(1, 0))
	run(6)
	ok(all("archer_range").is_empty() and w.players[0].ore == ore and m.orders.is_empty(), "something else stands there by then")
	eq(heard.filter(func(e: Dictionary) -> bool: return e.e == "refused").map(func(e: Dictionary) -> String: return e.why), ["Cannot build there"], "and he says so")
	at = MID + Vector2(-12, -9)
	build("archer_range", at)
	w.players[0].ore = 0.0
	run(6)
	eq(heard.filter(func(e: Dictionary) -> bool: return e.e == "refused").size(), 2, "nor without ore")
	rich()
	var us: Array = range(5).map(func(i: int) -> Unit: return mine("archer", -13 + i * 0.5, -9))
	var f := foe("brute", -12, -8)
	eq(build("archer_range", at), "Somebody stands there", "a foe does not step aside")
	w.gone(f)
	eq(build("archer_range", at), "", "our own do")
	run(7)
	ok(all("archer_range").size() == 1 and us.all(func(u: Unit) -> bool: return w.free_at(u.pos) and w.gap(u, all("archer_range")[0]) < 4.0), "and stand round it")
	w.spawn("howitzer_set", 0, MID + Vector2(9, 9))
	eq(build("archer_range", MID + Vector2(9, 9)), "Somebody stands there", "who is dug in does not")


func t_build_of_the_others() -> void:
	for q: Array in [["shepherd", "great_den", "ore_beetle", "bone_altar"], ["gardener", "bloomwood", "root_mole", "bower"]]:
		field(q[0])
		settle(q[1])
		rich()
		var m := mine(q[2], -4, 0)
		eq(build(q[3], MID + Vector2(-20, 4)), "", q[3] + ": one rule for all")
		run(8)
		ok(all(q[3]).size() == 1 and m.hp > 0.0 and m.orders.is_empty(), "begun, and he is still there")


func t_basic_and_advanced() -> void:
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		if d.has("structure") and d.cost[0] > 0 and not d.has("shelf") and d.race in ["humans", "beasts", "plants"]:
			eq(d.has("late"), not d.req.is_empty(), k + " is on the page where it belongs")


func t_queue() -> void:
	w.players[0].ore = 5000.0
	var b := w.spawn("motor_pool", 0, Vector2(32.5, 32.5))
	w.spawn("archer_range", 0, Vector2(20, 20))
	w.recount()
	for i in 5:
		eq(w.command(0, {"c": "train", "b": [b.id], "k": "buggy"}), "", "five places")
	eq(w.players[0].ore, 4500.0, "paid as they are queued")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "buggy"}), "Queue is full", "no sixth")
	w.command(0, {"c": "cancel", "b": b.id, "i": 2})
	eq(w.players[0].ore, 4600.0, "taken out of the middle, all comes back")
	run(4.0 * 21 + 0.5)
	eq(all("buggy").size(), 4, "one after the other")
	run(30)
	eq(all("buggy").size(), 4, "and nothing goes on by itself")


func t_queue_shared_out() -> void:
	w.players[0].ore = 5000.0
	var a := w.spawn("archer_range", 0, Vector2(20.5, 32.5))
	var b := w.spawn("archer_range", 0, Vector2(28.5, 32.5))
	var c := w.spawn("archer_range", 0, Vector2(36.5, 32.5))
	w.recount()
	var them := [a.id, b.id, c.id]
	eq(w.command(0, {"c": "train", "b": them, "k": "archer", "n": 5}), "", "five at a press")
	eq(a.queue.size() + b.queue.size() + c.queue.size(), 5, "")
	ok([a, b, c].all(func(u: Unit) -> bool: return u.queue.size() in [1, 2]), "shared out")
	run(10)
	w.command(0, {"c": "cancel", "b": c.id, "i": -1})
	for u: Unit in [a, b]:
		while u.queue.size() < 2:
			w.command(0, {"c": "train", "b": [u.id], "k": "archer"})
	var had := c.queue.size()
	w.command(0, {"c": "train", "b": them, "k": "archer"})
	eq(c.queue.size(), had + 1, "the next goes where the queue is shortest")
	w.players[0].kit["double_shift"] = {"slots": 2}
	for u: Unit in [a, b, c]:
		while not u.queue.is_empty():
			w.command(0, {"c": "cancel", "b": u.id, "i": -1})
	w.players[0].ore = 5000.0
	for i in 3:
		w.command(0, {"c": "train", "b": them, "k": "archer"})
	eq([a, b, c].map(func(u: Unit) -> int: return u.queue.size()), [1, 1, 1], "one each, also where two are trained at once")
	w.players[0].kit.erase("double_shift")
	for u: Unit in [a, b, c]:
		w.command(0, {"c": "cancel", "b": u.id, "i": -1})
	w.players[0].ore = 120.0
	eq(w.command(0, {"c": "train", "b": them, "k": "archer", "n": 5}), "", "what one cannot pay is left out")
	eq(w.players[0].ore, 20.0, "two of five")
	eq(w.command(0, {"c": "train", "b": them, "k": "archer", "n": 5}), "Not enough ore", "none of five says why")


func t_rally_follows() -> void:
	field("shepherd")
	rich()
	var d := settle("great_den")
	w.recount()
	var lead := mine("snapper", 6)
	d.larvae = 3
	eq(w.command(0, {"c": "rally", "b": [d.id], "p": lead.pos, "u": lead.id}), "", "to one of us")
	w.command(0, {"c": "train", "b": [d.id], "k": "wolf"})
	tell(lead, {"t": "move", "p": MID + Vector2(20, 12)})
	run(17.3)
	tell(lead, {"t": "move", "p": MID + Vector2(-20, 12)})
	run(22)
	ok(all("wolf").size() == 2 and all("wolf")[0].pos.distance_to(lead.pos) < 5.0, "they find him where he is by then")
	w.kill(lead, null)
	run(0.5)
	eq(d.rally_u, 0, "if he falls")
	ok(d.rally.distance_to(lead.pos) < 2.0, "it is where he fell")
	w.command(0, {"c": "rally", "b": [d.id], "p": MID + Vector2(0, 9), "u": foe("brute", 20).id})
	eq(d.rally_u, 0, "never an enemy")


func t_rally_onto_things() -> void:
	rich()
	var h := settle("citadel")
	var patch := w.spawn("ore", 3, MID + Vector2(7.5, 0.5))
	var b := w.spawn("archer_range", 0, MID + Vector2(-9.5, 0.5))
	b.born = -2000
	for q: Array in [[patch, "ore"], [h, "a house"]]:
		var t: Unit = q[0]
		eq(w.command(0, {"c": "rally", "b": [b.id], "p": t.pos + Vector2(0.4, 0.3), "u": t.id}), "", "onto " + q[1])
		run(0.5)
		ok(b.rally_u == t.id and b.rally == t.pos, "the point is the thing itself")
		var before := all("archer")
		w.command(0, {"c": "train", "b": [b.id], "k": "archer", "n": 4})
		run(50)
		var new := all("archer").filter(func(u: Unit) -> bool: return not u in before)
		ok(new.size() == 4 and new.all(func(u: Unit) -> bool: return not u.moving and u.orders.is_empty() and w.gap(u, t) < 4.0), "they stand beside %s and have stopped: %s" % [q[1], new.map(func(u: Unit) -> String: return "%.1f %s" % [w.gap(u, t), u.orders])])
	var vent := w.spawn("vent", 3, MID + Vector2(0.5, 9.5))
	w.command(0, {"c": "rally", "b": [b.id], "p": vent.pos, "u": vent.id})
	mine("mechanic", 0.5, 13)
	build("oil_pump", vent.pos)
	run(3)
	eq(w.unit(b.rally_u).kind, "oil_pump", "a vent that got its pump")
	w.kill(w.unit(b.rally_u), null)
	run(1)
	ok(w.unit(b.rally_u) != null and b.rally == vent.pos, "and lost it again: the point stays")
	w.command(0, {"c": "rally", "b": [b.id], "p": b.pos, "u": b.id})
	ok(b.rally == Vector2.INF and b.rally_u == 0, "onto the house itself: none any more")


## Houses close together leave gaps and yards a big body cannot get out of.
func t_nobody_shut_in() -> void:
	rich()
	for i in 4:
		w.spawn("archer_range", 0, MID + [Vector2(-2.5, 0.5), Vector2(3.5, 0.5), Vector2(0.5, -2.5), Vector2(0.5, 3.5)][i])
	for q: Array in [["thunderer", Vector2(0.5, 0.5)], ["ironbark", Vector2(0.5, 0.5)], ["archer", Vector2(0.5, 1.5)]]:
		var u := w.spawn(q[0], 0, MID + q[1])
		tell(u, {"t": "move", "p": MID + Vector2(16, 3)})
		run(18)
		ok(u.pos.distance_to(MID + Vector2(16, 3)) < 4.0, "%s made in a yard gets out: %s" % [q[0], u.pos - MID])
	var t := w.spawn("thunderer", 0, MID + Vector2(0.5, 14.5))
	for v: Vector2 in [Vector2(-2.5, 14.5), Vector2(3.5, 14.5), Vector2(0.5, 11.5), Vector2(0.5, 17.5)]:
		w.spawn("archer_range", 0, MID + v)
	run(3)
	tell(t, {"t": "move", "p": MID + Vector2(16, 3)})
	run(18)
	ok(t.pos.distance_to(MID + Vector2(16, 3)) < 4.0, "walled in by houses put up round it, it gets out: %s" % (t.pos - MID))


func t_mend_near_home() -> void:
	settle("citadel")
	var near_by := mine("howitzer", 9)
	var far := mine("howitzer", 28)
	near_by.hp = 50.0
	far.hp = 50.0
	near_by.hit_tick = w.tick
	run(4)
	eq(near_by.hp, 50.0, "not at once")
	run(11)
	ok(near_by.hp > 100.0, "near the hall they mend: %s" % near_by.hp)
	eq(far.hp, 50.0, "out there not")


func t_build_says_why() -> void:
	settle("citadel")
	var p := MID + Vector2(-8, 0)
	w.players[0].ore = 200.0
	w.players[0].gas = 0.0
	eq(w.build_why(0, "archer_range", p), "", "it fits, and there is ore")
	eq(w.build_why(0, "archer_range", MID), "Cannot build there", "the place first")
	w.players[0].ore = 20.0
	eq(w.build_why(0, "archer_range", MID), "Cannot build there", "also for who has no ore")
	eq(w.build_why(0, "archer_range", p), "Not enough ore", "then the money")
	w.players[0].ore = 200.0
	w.spawn("archer_range", 0, MID + Vector2(0, 9))
	w.recount()
	eq(w.build_why(0, "motor_pool", p), "Not enough oil", "ore and oil apart")


func t_one_house_of_learning() -> void:
	for q: Array in [["marshal", "citadel", "counting_house", 5], ["shepherd", "great_den", "bone_altar", 2], ["gardener", "bloomwood", "spore_house", 5]]:
		field(q[0])
		rich()
		settle(q[1])
		var can: Array = Defs.UNITS.keys().filter(func(k: String) -> bool: return w.build_error(0, k, MID + Vector2(-9, 0)) != "Cannot build that")
		eq(can.filter(func(k: String) -> bool: return not Defs.UNITS[k].get("hall", false)).size(), q[3], q[0] + ": so few houses besides the hall: %s" % [can])
		ok(not can.any(func(k: String) -> bool: return Defs.UNITS[k].armed or Defs.UNITS[k].has("bunker")), "none of them for defence")
		var b := w.spawn(q[2], 0, MID + Vector2(-9.5, 0.5))
		b.born = -2000
		w.recount()
		var race: String = Defs.UNITS[q[1]].race
		var taught: Array = b.d.ups + Defs.UNITS[q[1]].ups
		for k: String in Defs.UNITS:
			if Defs.UNITS[k].race == race and not Defs.UNITS[k].has("shelf"):
				for r: String in Defs.UNITS[k].req:
					ok(r in taught or Defs.UNITS.has(r) and not Defs.UNITS[r].has("shelf"), "%s needs %s, which one can have" % [k, r])
		for x: String in b.d.ups:
			give(x, 0, 0)
		for i in 5:
			w.players[0].busy_ups.clear()
			b.queue.append({"k": b.d.ups[i], "up": true, "t": 0.0, "total": 30.0, "cost": [0, 0]})
		run(10)
		eq(b.queue.filter(func(x: Dictionary) -> bool: return x.t > 9.0).size(), 3, "three things are learned side by side")
	field("marshal")
	rich()
	settle("citadel")
	eq(build("guard_tower", MID + Vector2(-9, 0)), "Cannot build that", "no towers for now")


func t_great_units_come_late() -> void:
	for q: Array in [["marshal", "drill_yard", "cruiser", "h_heavy"], ["marshal", "motor_pool", "thunderer", "h_heavy"], ["shepherd", "great_den", "rhino", "hive2"], ["gardener", "ring_dock", "pollen_mother", "p_old"]]:
		field(q[0])
		rich()
		var b := settle(q[1])
		b.larvae = 3
		ok("Needs" in w.command(0, {"c": "train", "b": [b.id], "k": q[2]}), q[2] + " not at once")
		give(q[3])
		eq(w.command(0, {"c": "train", "b": [b.id], "k": q[2]}), "", "but when it is learned")


func t_every_house_says_what_it_is_for() -> void:
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		if d.has("structure") and d.cost[0] > 0 and not d.has("shelf"):
			ok(d.text != "", k)
