extends "res://tests/kits/bench.gd"
## Where two rules meet.


func t_target_dies_on_the_way() -> void:
	var m := mine("mosquito")
	var t := foe("brute", 20)
	cast(m, "abduct", t)
	tell(m, {"t": "move", "p": MID + Vector2(0, 5)}, true)
	run(1)
	w.kill(t, null)
	run(0.1)
	eq(m.energy, 200.0, "costs nothing")
	run(4)
	ok(m.pos.distance_to(MID + Vector2(0, 5)) < 0.5, "and it does the next thing")


func t_target_hides_on_the_way() -> void:
	var h := mine("hacker")
	var t := foe("howitzer", 18)
	cast(h, "jam", t)
	run(0.5)
	w.zones.clear()
	run(0.4)
	eq(h.energy, 200.0, "out of sight, nothing is cast")
	ok(h.orders.is_empty(), "the order is over")


func t_target_gets_in() -> void:
	var m := still(mine("marksman"))
	var t := foe("brute", 6)
	var host := foe("ambulance", 6, 1)
	cast(m, "snipe", t)
	run(0.7)
	w.board(host, t)
	run(1.5)
	eq(t.hp, 275.0, "safe inside")
	ok(m.channel.is_empty(), "")


func t_shot_at_one_who_gets_in() -> void:
	var a := mine("howitzer")
	var t := foe("brute", 7)
	var host := foe("ambulance", 7, 1)
	tell(a, {"t": "attack", "u": t.id})
	for i in 40:
		run(0.05)
		if not w.shots.is_empty():
			break
	w.board(host, t)
	run(1)
	eq(t.hp, 275.0, "a shot does not follow inside")


func t_abduct_the_dug_in() -> void:
	var m := mine("mosquito")
	var t := foe("howitzer_set", 8, 0, false)
	cast(m, "abduct", t)
	run(0.2)
	ok(t.pos.distance_to(m.pos) < 3.0, "comes")
	eq(t.kind, "howitzer_set", "as it is")


func t_mirage_ends_inside() -> void:
	var m := mine("ambulance")
	var a := mine("archer", 1)
	a.mirage = true
	a.dies = w.tick + 40
	eq(cast(m, "load", a), "", "loads")
	run(3)
	ok(m.cargo.is_empty(), "leaves its place when it ends")


func t_egg_and_stasis() -> void:
	rich()
	give("hive1")
	var q := mine("quillback")
	eq(cast(q, "to_croc"), "", "begins")
	run(1)
	w.add_buff(q, "stasis", 3)
	run(2)
	w.hurt(q, 500.0, null)
	eq(q.hp, q.hp_max, "nothing hurts it")
	run(15.5)
	eq(q.kind, "croc", "and it still hatches")


func t_control_of_one_changing() -> void:
	var s := mine("sporecap")
	var t := foe("howitzer", 5, 0, false)
	cast(t, "siege")
	run(0.5)
	cast(s, "dominate", t)
	run(0.2)
	eq(t.owner, 0, "ours")
	eq(cast(t, "siege"), "", "can use what it has")
	run(3)
	eq(t.kind, "howitzer_set", "sieges for us")
	tell(s, {"t": "stop"})
	run(0.1)
	eq(t.owner, 2, "and for them again")


func t_control_and_kills() -> void:
	var s := mine("sporecap")
	var t := foe("hulk", 5, 0, false)
	var f := foe("shambler", 7)
	cast(s, "dominate", t)
	run(3)
	ok(f.hp <= 0.0, "fights for us")
	eq(w.players[0].kills, 1, "our kill")
	w.kill(t, null)
	eq(w.players[0].lost, 0, "not our loss")


func t_stun_does_not_shorten() -> void:
	var a := mine("archer")
	w.add_buff(a, "stun", 5.0)
	run(0.5)
	w.add_buff(a, "stun", 0.2)
	run(1)
	ok(a.stunned, "a short one on top of a long one")


func t_cancel_a_pump() -> void:
	rich()
	var v := w.spawn("vent", 3, MID + Vector2(0.5, 0.5))
	var b := w.raise(0, "oil_pump", v.pos)
	run(0.2)
	eq(all("vent").size(), 0, "under it")
	w.command(0, {"c": "cancel", "b": b.id, "i": -1})
	run(0.1)
	eq(all("vent").size(), 1, "back")
	ok(not w.free_at(v.pos), "and in the way")


func t_enemy_casts() -> void:
	var e := mine("warlord", 0, 0, 2)
	calm_down(e)
	var a := still(mine("archer", 8))
	var b := still(mine("archer", 8, 1, 1))
	eq(w.command(2, {"c": "order", "units": [e.id], "o": {"t": "cast", "a": "storm_hex", "p": a.pos}}), "", "by the same command")
	run(1)
	ok(a.hp < 45.0 and b.hp < 45.0, "hurts both of us")


func t_orders_after_a_cast() -> void:
	var m := mine("marksman")
	tell(m, {"t": "amove", "p": MID + Vector2(0, 12)})
	cast(m, "blackout", MID + Vector2(5, 0))
	run(5)
	ok(m.pos.distance_to(MID + Vector2(0, 12)) < 1.0, "an attack walk goes on after it")
	var g := mine("archer", -5)
	give("stim")
	tell(g, {"t": "move", "p": MID + Vector2(-5, 6)})
	cast(g, "stim")
	run(2)
	ok(g.pos.distance_to(MID + Vector2(-5, 6)) < 0.5, "a stim stops nobody")


func t_hold_picks_who_is_near() -> void:
	var z := mine("thornblade")
	var far := foe("brute", 2.4)
	tell(z, {"t": "hold"})
	z.tgt = far.id
	run(0.3)
	var near := foe("shambler", 0.9)
	run(1)
	ok(near.hp < 50.0, "not whom it cannot reach")
	ok(z.pos.distance_to(MID) < 0.3, "without a step")


func t_murk_on_a_safehouse() -> void:
	var b := w.spawn("safehouse", 0, MID + Vector2(0.5, 0.5))
	var a := mine("archer", 3)
	w.board(b, a)
	w.add_buff(b, "murk", 3)
	eq(w.reach_of(a, a.d.w[0]) - b.r + a.r, 1.0, "blinds who is inside")


func t_dies_while_it_learns_and_trains() -> void:
	field("shepherd")
	rich()
	var d := w.spawn("great_den", 0, MID + Vector2(0.5, 0.5))
	w.spawn("bone_altar", 0, Vector2(20, 20))
	w.recount()
	d.larvae = 3
	var had: float = w.players[0].supply
	w.command(0, {"c": "train", "b": [d.id], "k": "wolf"})
	w.command(0, {"c": "research", "b": d.id, "k": "hive1"})
	w.kill(d, null)
	run(0.6)
	eq(w.players[0].supply, had, "supply is free")
	eq(w.research_error(0, "hive1"), "", "and it can be learned elsewhere")


func t_puffers_go_off_in_a_row() -> void:
	var them: Array = []
	for i in 30:
		them.append(mine("bloater", i * 0.4, 0, 2))
	var a := mine("cruiser", 0, 9)
	still(a)
	w.kill(them[0], a)
	run(0.2)
	eq(them.filter(func(u: Unit) -> bool: return u.hp > 0.0).size(), 29, "do not hurt their own")


func t_tower_can_be_told() -> void:
	var t := w.spawn("whip_worm", 0, MID)
	var a := foe("hulk", 4)
	var b := foe("hulk", 0, 5)
	run(1)
	var first: Unit = a if a.hp < b.hp else b
	var other: Unit = b if first == a else a
	other.hp = 1200.0
	tell(t, {"t": "attack", "u": other.id})
	run(2)
	ok(other.hp < 1200.0, "shoots whom it is told")


func t_recall_from_a_field_of_eggs() -> void:
	field("gardener")
	var c := still(mine("canopy_ark"))
	var a := still(mine("ironbark", -20))
	var in_gate := still(mine("archer", -20, 1))
	var g := mine("seed_gate", -20, 1)
	w.board(g, in_gate)
	cast(c, "recall", MID + Vector2(-20, 0))
	run(0.3)
	ok(g.pos.distance_to(c.pos) < 4.0 and in_gate.inside == g.id, "carriers come with their load")
	run(0.6) # until nobody is pushed aside any more
	ok(in_gate.pos == g.pos and a.pos.distance_to(c.pos) < 4.0, "")


func t_ping() -> void:
	var before: int = w.print_of()
	var from: int = w.events.size()
	eq(w.command(0, {"c": "ping", "k": "danger", "p": MID}), "", "said")
	eq(w.command(1, {"c": "ping", "k": "coming", "p": MID}), "", "the other can speak at the same time")
	var said: Array = w.events.slice(from).filter(func(e: Dictionary) -> bool: return e.e == "ping")
	ok(said.size() == 2 and said[0].k == "danger" and said[0].owner == 0 and said[1].owner == 1 and said[0].pos == MID, "both are heard")
	ok(w.command(0, {"c": "ping", "k": "look", "p": MID}) != "", "not twice at once")
	eq(w.print_of(), before, "nothing changes in the game")
	run(0.6)
	ok(w.command(0, {"c": "ping", "k": "insult", "p": MID}) != "" and w.command(0, {"c": "ping", "k": "look", "p": Vector2(-3, 5)}) != "", "no other words, no place off the land")
	eq(w.command(0, {"c": "ping", "k": "look", "p": MID}), "", "and after half a second again")
