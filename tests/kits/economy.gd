extends "res://tests/kits/bench.gd"


func settle(kind: String, owner := 0) -> Unit:
	var h := w.spawn(kind, owner, MID + Vector2(0.5, 0.5))
	h.born = -2000
	w._renew_grounds()
	w.recount()
	run(0.1)
	return h


func near_done(b: Unit) -> void:
	b.built = 0.999


func t_train() -> void:
	var b := w.spawn("archer_range", 0, Vector2(32.5, 32.5))
	w.recount()
	w.players[0].ore = 150.0
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "", "trains")
	eq(w.players[0].ore, 100.0, "pays")
	eq(w.players[0].supply, 1.0, "holds supply")
	eq(w.command(1, {"c": "train", "b": [b.id], "k": "archer"}), "Cannot train that", "not for the other player")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "buggy"}), "Cannot train that", "not what it does not make")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "marksman"}), "Needs Gun Locker", "needs its house")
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


func t_supply() -> void:
	w.players[0].ore = 5000.0
	var b := w.spawn("archer_range", 0, Vector2(32.5, 32.5))
	w.recount()
	for i in 8:
		eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "", "8 fit")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "Not enough supply", "no ninth")
	w.spawn("cellar", 0, Vector2(10, 10))
	w.recount()
	for i in 2:
		w.command(0, {"c": "train", "b": [b.id], "k": "archer"})
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "Queue is full", "ten in two rows")
	w.kill(b, null)
	run(0.1)
	w.recount()
	eq(w.players[0].supply, 0.0, "a lost house frees it")


func t_called_ones_cost_no_supply() -> void:
	var h := settle("citadel")
	var had: float = w.players[0].supply
	eq(cast(h, "mule"), "", "Loaders")
	w._call(0, "rhino", 2, MID + Vector2(9, 9), 20.0, false)
	w.recount()
	eq(w.players[0].supply, had, "take no supply")
	run(65)
	eq(all("mechanic").size() + all("rhino").size(), 0, "and go")
	eq(w.players[0].lost, 0, "nobody lost them")


func t_gather() -> void:
	var h := settle("citadel")
	var o := w.spawn("ore", 3, MID + Vector2(7, 0))
	var m := mine("mechanic", 4)
	w.players[0].ore = 0.0
	eq(tell(m, {"t": "gather", "u": o.id}), "", "digs")
	run(12)
	ok(w.players[0].ore >= 5.0, "brings 5")
	eq(fmod(w.players[0].ore, 5.0), 0.0, "each time")
	ok(o.amount < 1800, "from the ore")
	o.amount = 3
	var had: float = w.players[0].ore
	run(12)
	ok(m.orders.is_empty(), "stops when there is none")
	eq(fmod(w.players[0].ore - had, 5.0), 3.0, "never more than there was")
	eq(cast(h, "mule"), "", "Loaders with nothing to dig")
	run(1)
	eq(all("mechanic").size(), 3, "just stand there")


func t_loaders() -> void:
	var h := settle("citadel")
	var o := w.spawn("ore", 3, MID + Vector2(7, 0))
	w.spawn("ore", 3, MID + Vector2(7, 2))
	w.players[0].ore = 0.0
	cast(h, "mule")
	run(64)
	ok(w.players[0].ore > 150.0 and w.players[0].ore < 300.0, "about 225: %s" % w.players[0].ore)
	ok(o.amount < 1800, "dig")


func t_gas() -> void:
	rich()
	settle("citadel")
	var v := w.spawn("vent", 3, MID + Vector2(8.5, 0.5))
	var m := mine("mechanic", 5)
	tell(m, {"t": "gather", "u": v.id})
	run(4)
	eq(m.carry, 0, "nothing from a bare vent")
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "oil_pump", "p": v.pos + Vector2(0.4, 0.3)}), "", "a pump on it")
	run(3)
	var b: Unit = all("oil_pump")[0]
	eq(b.pos, v.pos, "exactly")
	ok(w.blocked[int(b.pos.x) + int(b.pos.y) * 64] == 2, "in the way of who walks")
	run(22)
	ok(b.built >= 1.0, "21 s")
	run(12)
	ok(w.players[0].gas > 5000.0, "digs there by itself")
	var ally := mine("mechanic", 6, 3, 1)
	tell(ally, {"t": "gather", "u": b.id})
	run(4)
	eq(ally.carry, 0, "not for the other player")
	var left := b.amount
	w.kill(b, null)
	run(0.2)
	eq(all("vent").size(), 1, "the vent is there again")
	eq(all("vent")[0].amount, left, "with what was left")
	eq(w.place_error(0, "oil_pump", b.pos), "", "for another")


func t_build_humans() -> void:
	w.players[0].ore = 150.0
	settle("citadel")
	var m := mine("mechanic", -6)
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "archer_range", "p": MID + Vector2(-9, 0)}), "", "ordered")
	eq(w.players[0].ore, 150.0, "paid when it is begun")
	run(3)
	eq(w.players[0].ore, 0.0, "then")
	var b: Unit = all("archer_range")[0]
	var hp := b.hp
	run(10)
	ok(b.hp > hp + 100.0, "grows")
	tell(m, {"t": "move", "p": MID + Vector2(-20, 9)})
	run(1)
	var done := b.built
	run(5)
	eq(b.built, done, "stands still without a Mechanic")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "Cannot train that", "does nothing yet")
	eq(tell(m, {"t": "construct", "u": b.id}), "", "goes on")
	run(8)
	ok(b.built > done, "")
	w.command(0, {"c": "cancel", "b": b.id, "i": -1})
	eq(w.players[0].ore, 112.5, "75% back")
	run(0.1)
	ok(all("archer_range").is_empty() and w.free_at(b.pos), "gone")


func t_build_corner() -> void: # a worker at the corner of a big one still counts
	w.players[0].ore = 5000.0
	var b := w.raise(0, "citadel", MID + Vector2(0.5, 0.5))
	var m := mine("mechanic", 3.6, 3.6)
	tell(m, {"t": "construct", "u": b.id})
	run(1)
	var done := b.built
	run(2)
	ok(b.built > done, "it goes on")


func t_build_beasts() -> void:
	field("shepherd")
	rich()
	settle("great_den")
	var m := mine("ore_beetle", -4)
	w.recount()
	var had: float = w.players[0].supply
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "brood_pit", "p": MID + Vector2(-20, 0)}), "Must stand on moss", "only on moss")
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "brood_pit", "p": MID + Vector2(-7, 0)}), "", "ordered")
	run(3)
	ok(m.hp <= 0.0, "the beetle is the house now")
	w.recount()
	eq(w.players[0].supply, had - 1.0, "and frees supply")
	eq(w.players[0].lost, 0, "nobody was lost")
	eq(count("gone"), 1, "gone, not dead")
	var b: Unit = all("brood_pit")[0]
	run(5)
	ok(b.built > 0.1, "grows alone")
	w.command(0, {"c": "cancel", "b": b.id, "i": -1})
	run(0.1)
	eq(all("ore_beetle").size(), 1, "called off, the beetle is back")
	eq(w.players[0].ore, 5000.0 - 50.0, "and 75%")


func t_build_plants() -> void:
	field("gardener")
	rich()
	var m := mine("root_mole", -4)
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "bower", "p": MID}), "Needs Glass Bud", "in order")
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "glass_bud", "p": MID}), "", "ordered")
	run(3)
	ok(m.orders.is_empty() and m.hp > 0.0, "the mole is free at once")
	run(18)
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "bower", "p": MID + Vector2(12, 0)}), "Must stand in a field", "in a field")
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "bower", "p": MID + Vector2(4, 0)}), "", "in it")
	eq(w.command(0, {"c": "build", "units": [m.id], "k": "archer_range", "p": MID + Vector2(4, 0)}), "Cannot build that", "nothing of others")
	run(5)
	eq(all("bower").size(), 1, "grows")


func t_build_fails_late() -> void:
	w.players[0].ore = 150.0
	w.players[0].hero_back = 1 << 40
	settle("citadel")
	var m := mine("mechanic", -6)
	w.command(0, {"c": "build", "units": [m.id], "k": "archer_range", "p": MID + Vector2(-9, 0)})
	w.players[0].ore = 20.0
	run(3)
	eq(count("error"), 1, "says so if the ore is gone when it arrives")
	eq(all("archer_range").size(), 0, "nothing for nothing")


func t_place_rules() -> void:
	rich()
	w.spawn("ore", 3, MID + Vector2(7, 0))
	ok(w.place_error(0, "citadel", MID + Vector2(2.5, 0.5)) == "Too close to ore", "halls keep away from ore")
	eq(w.place_error(0, "cellar", Vector2(3, 3)), "Cannot build there", "not on another")
	eq(w.place_error(0, "cellar", Vector2(0, 0)), "Cannot build there", "not off the map")
	eq(w.place_error(0, "oil_pump", MID), "Must stand on a vent", "pumps on vents")


func t_repair() -> void:
	settle("citadel")
	var m := mine("mechanic", -5)
	var t := mine("howitzer", -6)
	w.players[0].ore = 100.0
	w.players[0].gas = 100.0
	t.hp = 87.5
	eq(tell(m, {"t": "repair", "u": t.id}), "", "repairs")
	run(17)
	eq(t.hp, 175.0, "half in half the time it takes to build")
	eq(100.0 - w.players[0].ore, 150.0 * 0.125, "for a quarter of its price", 0.6)
	eq(100.0 - w.players[0].gas, 125.0 * 0.125, "oil too", 0.6)
	var other := still(mine("bramble", -7, 1, 1))
	other.hp = 40.0
	w.players[0].ore = 100.0
	tell(m, {"t": "repair", "u": other.id})
	run(6)
	ok(other.hp > 50.0, "the ally's machines")
	w.players[0].ore = 0.0
	other.hp = 40.0
	run(0.2)
	tell(m, {"t": "repair", "u": other.id})
	run(2)
	eq(other.hp, 40.0, "not for nothing", 0.6)
	var f := foe("cruiser", -5, 4)
	f.hp = 100.0
	w.players[0].ore = 100.0
	tell(m, {"t": "repair", "u": f.id})
	run(2)
	eq(f.hp, 100.0, "never the enemy's")


func t_repair_by_itself() -> void:
	settle("citadel")
	var m := mine("mechanic", -5)
	var t := mine("howitzer", -8)
	w.players[0].ore = 500.0
	w.players[0].gas = 500.0
	t.hp = 100.0
	run(3)
	eq(t.hp, 100.0, "not unless told to")
	w.command(0, {"c": "auto", "units": [m.id], "a": "repair", "on": true})
	run(5)
	ok(t.hp > 105.0, "then by itself")


func t_research() -> void:
	rich()
	w.spawn("archer_range", 0, Vector2(12, 20))
	var b := w.spawn("counting_house", 0, Vector2(20, 20))
	var c := w.spawn("counting_house", 0, Vector2(26, 20))
	w.recount()
	eq(w.command(0, {"c": "research", "b": b.id, "k": "h_attack"}), "", "begins")
	eq(w.command(0, {"c": "research", "b": c.id, "k": "h_attack"}), "Being researched", "not twice")
	eq(w.command(0, {"c": "research", "b": c.id, "k": "stim"}), "Cannot research that", "not here")
	w.command(0, {"c": "cancel", "b": b.id, "i": 0})
	eq(w.players[0].ore, 5000.0, "all back")
	w.command(0, {"c": "research", "b": b.id, "k": "h_attack"})
	w.kill(b, null)
	run(0.1)
	eq(w.command(0, {"c": "research", "b": c.id, "k": "h_attack"}), "", "a lost house does not take it along")
	run(114.2)
	eq(w.players[0].up("h_attack"), 1, "known")
	eq(w.up_cost(0, "h_attack"), [175.0, 175.0], "the next costs more")
	w.command(0, {"c": "research", "b": c.id, "k": "h_attack"})
	eq(c.queue[0].total, 135.5, "and takes longer")
	give("h_attack", 0, 3)
	eq(w.research_error(0, "h_attack"), "Already known", "three levels")
	eq(w.players[1].up("h_attack"), 0, "nothing for the other player")


func t_larvae() -> void:
	field("shepherd")
	rich()
	var d := settle("great_den")
	w.spawn("brood_pit", 0, Vector2(20, 20))
	w.recount()
	eq(w.command(0, {"c": "train", "b": [d.id], "k": "wolf"}), "No larvae", "each needs a larva")
	run(7.1)
	eq(d.larvae, 1, "one in 7 s")
	run(50)
	eq(d.larvae, 6, "six at most")
	var had: float = w.players[0].supply
	for i in 6:
		eq(w.command(0, {"c": "train", "b": [d.id], "k": "wolf"}), "", "hatch side by side")
	eq(w.players[0].ore, 5000.0 - 300.0, "50 a pair")
	eq(w.players[0].supply, had + 6.0, "half a supply each")
	eq(w.command(0, {"c": "research", "b": d.id, "k": "fly_speed"}), "", "a full nest does not keep it from learning")
	eq(w.command(0, {"c": "research", "b": d.id, "k": "hive1"}), "", "")
	w.command(0, {"c": "cancel", "b": d.id, "i": 5})
	eq(d.larvae, 1, "called off, the larva is back")
	run(17.2)
	eq(all("wolf").size(), 10, "two of each")
	eq(d.queue[1].t, 0.0, "one thing learned at a time")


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
	eq(w.command(0, {"c": "warp", "k": "bramble", "p": at}), "Needs Lattice", "in order")
	eq(w.command(0, {"c": "warp", "k": "ironbark", "p": at}), "Needs a powered Bower", "not what a Bower does not grow")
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
	w.kill(g, null)
	run(0.2)
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": Vector2(20, 26)}), "Needs a powered Bower", "a Bower without a field does nothing")


func t_quicken() -> void:
	field("gardener")
	rich()
	var h := settle("bloomwood")
	eq(cast(h, "quicken", h), "Not a target for that" if false else "", "quickens itself")
	run(0.05)
	w.command(0, {"c": "train", "b": [h.id], "k": "root_mole"})
	run(8.2)
	eq(all("root_mole").size(), 1, "12 s of work in 8")


func t_only_one_ark() -> void:
	field("gardener")
	rich()
	var h := settle("bloomwood")
	w.spawn("first_light", 0, Vector2(10, 10))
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
	eq(b.hp, 108.0, "8 a second", 1.0)


func t_neutral() -> void:
	var bell := w.spawn("old_bell", 3, MID + Vector2(5.5, 0.5))
	var a := mine("archer")
	var f := foe("slinger", 8, 5, false)
	run(3)
	eq(bell.hp, 5000.0, "nobody shoots at what is nobody's")
	w.hurt(bell, 50.0, f)
	eq(bell.hp, 5000.0, "or hurts it")
	ok(not w.may_attack(a, bell), "")
