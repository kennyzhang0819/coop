extends "res://tests/kits/bench.gd"


func field(_first := "", _second := "", difficulty := "hard") -> void:
	super("gardener", "marshal", difficulty)


func t_shields() -> void:
	var z := mine("thornblade")
	z.shield = 10.0
	z.hit_tick = w.tick
	run(6.9)
	eq(z.shield, 10.0, "nothing for 7 s after a hit")
	run(2.1)
	eq(z.shield, 15.6, "then 2.8 a second", 0.4)
	z.shield = 5.0
	var f := foe("brute", 9)
	give("p_armor", 0, 2)
	give("p_shield", 0, 1)
	eq(w._through(z, 20.0, 1), 5.0 + (20.0 - 1.0 - 5.0 - 3.0), "shield armor on the shield, body armor on the rest")
	z.shield = 0.0
	eq(w._through(z, 20.0, 1), 17.0, "armor 1 + 2")
	eq(w._through(z, 2.0, 4), 2.0, "at least half a point a hit")
	f.hp = 0.0


func t_thornblade() -> void:
	var z := mine("thornblade")
	var t := foe("brute", 8)
	eq(w.speed_of(z), 3.15, "speed")
	tell(z, {"t": "attack", "u": t.id})
	run(1)
	ok(not z.buff("charging"), "walks")
	give("charge")
	eq(w.speed_of(z), 4.1, "faster with Charge", 0.05)
	run(0.8)
	ok(z.buff("charging"), "charges from 4 away")
	run(1.2)
	ok(t.hp < 275.0, "is there")
	eq(fmod(275.0 - t.hp, 12.0), 0.0, "2 x 8 less 2 armor")


func t_blink() -> void:
	var b := still(mine("bramble"))
	eq(cast(b, "blink", MID), "Needs Blink", "to be researched")
	give("blink")
	eq(cast(b, "blink", MID + Vector2(20, 0)), "", "blinks")
	run(0.1)
	eq(b.pos.x, MID.x + 8.0, "8 far at most", 0.1)
	run(1)
	eq(b.pos.x, MID.x + 8.0, "and stays there", 0.1)
	eq(cast(b, "blink", MID), "Not ready yet", "7 s")
	b.ab_cd.clear()
	w.zones.clear()
	w.sees.fill(0)
	eq(cast(b, "blink", MID), "Needs sight there", "never into the dark")
	var n := still(mine("nightthorn", 0, 5))
	give("dark_blink")
	w.sees.fill(255)
	eq(cast(n, "blink_dark", MID + Vector2(9, 5)), "", "Nightthorn")
	run(0.1)
	eq(n.pos.x, MID.x + 5.0, "5 far", 0.1)


func t_blink_queue() -> void:
	give("blink")
	var b := still(mine("bramble"))
	tell(b, {"t": "move", "p": MID + Vector2(3, 0)})
	eq(cast(b, "blink", MID + Vector2(9, 0), true), "", "queued")
	tell(b, {"t": "move", "p": MID + Vector2(9, 3)}, true)
	run(0.5)
	ok(b.pos.x < MID.x + 3.0, "walks first")
	run(3)
	ok(b.pos.distance_to(MID + Vector2(9, 3)) < 0.5, "blinks and walks on")


func t_ward() -> void:
	var b := still(mine("bulb"))
	var a := mine("archer", 2, 0, 1)
	eq(cast(b, "ward"), "", "wards")
	run(0.2)
	ok(a.buff("ward"), "the other player's too")
	var s := foe("slinger", 9, 9)
	var r := foe("runner", 9, 8)
	w.strike(s, Defs.UNITS.slinger.w[0], a)
	eq(a.hp, 39.0, "2 less from range")
	w.strike(r, Defs.UNITS.runner.w[0], a)
	eq(a.hp, 30.0, "not from claws")
	b.pos.x -= 10
	run(0.5)
	ok(not a.buff("ward"), "moves with it")
	b.pos.x += 10
	run(0.2)
	w.kill(b, null)
	run(0.4)
	ok(not a.buff("ward"), "ends with it")


func t_wall() -> void:
	var b := still(mine("bulb"))
	var r := foe("runner", 12, 0, false)
	still(r)
	eq(cast(b, "wall_in", MID + Vector2(6, 0)), "", "raises")
	r.orders = [{"t": "move", "p": MID + Vector2(6, 0)}]
	run(3)
	ok(r.pos.distance_to(MID + Vector2(6, 0)) > 1.7, "keeps one out")
	var fly := foe("ghoul", 6)
	ok(fly.pos.distance_to(MID + Vector2(6, 0)) < 0.1, "not a flyer")
	var h := foe("hulk", 7)
	run(0.2)
	ok(not w.zones.any(func(z: Dictionary) -> bool: return z.k == "wall"), "a massive one breaks it")
	h.hp = 0.0
	b.energy = 200.0
	cast(b, "wall_in", MID + Vector2(6, 0))
	run(10.8)
	ok(w.zones.any(func(z: Dictionary) -> bool: return z.k == "wall"), "stands")
	run(0.6)
	ok(not w.zones.any(func(z: Dictionary) -> bool: return z.k == "wall"), "for 11 s")


func t_mirage() -> void:
	var b := still(mine("bulb"))
	var a := mine("howitzer", 3, 0, 1)
	var had: float = w.players[0].supply
	eq(cast(b, "mirage", a), "", "copies the ally's")
	run(0.1)
	var c: Array = all("howitzer").filter(func(u: Unit) -> bool: return u.mirage)
	eq(c.size(), 2, "two")
	ok(c.all(func(u: Unit) -> bool: return u.owner == 0), "ours")
	w.recount()
	eq(w.players[0].supply, had + 2.0, "cost no supply")
	var t := foe("brute", 6)
	run(3)
	w.kill(a, null)
	run(0.5) # what it shot still lands
	t.hp = 275.0
	run(2)
	eq(t.hp, 275.0, "do no damage")
	w.hurt(c[0], 20.0, t)
	eq(c[0].hp, 135.0, "take double")
	eq(cast(c[0], "siege"), "Cannot do that now", "cast nothing")
	eq(cast(b, "mirage", c[0]), "Not a target for that", "no copies of copies")
	run(39)
	eq(all("howitzer").size(), 0, "for 43 s")
	eq(w.players[0].lost, 0, "and nobody lost them")


func t_mirage_rules() -> void:
	var fly := mine("blowfly")
	w.recount()
	var had: int = w.players[0].supply_max
	fly.mirage = true
	w.recount()
	eq(w.players[0].supply_max, had - 8, "gives no supply")
	var g := mine("seed_gate_set", 4)
	g.mirage = true
	w._grounds()
	ok(not w.in_field(g.pos), "no field")
	var n := mine("sporecaller", 0, 5)
	var m := mine("sporecaller", 1, 5)
	m.mirage = true
	eq(cast(n, "merge"), "Needs two", "nobody merges with one")
	var c := mine("chopper", 8, 8, 2)
	w.add_buff(c, "cloak", 99)
	var h := mine("hacker", 6, 8)
	h.mirage = true
	run(0.6)
	ok(not c.seen, "detects nothing")
	var p := mine("puffer", 0, -9)
	p.mirage = true
	var t := foe("brute", 1, -9)
	w.kill(p, null)
	eq(t.hp, 275.0, "does not burst")
	var wk := mine("root_mole", 0, 12)
	wk.mirage = true
	rich()
	eq(w.command(0, {"c": "build", "units": [wk.id], "k": "glass_bud", "p": MID + Vector2(0, 14)}), "Needs a worker", "builds nothing")
	var am := mine("ambulance", -12)
	am.mirage = true
	var a := mine("archer", -12, 1)
	a.hp = 10.0
	run(1)
	eq(a.hp, 10.0, "heals nobody")
	eq(w.max_hp(a), 45.0, "")


func t_mirage_of_a_set_one() -> void:
	var b := still(mine("bulb"))
	var a := mine("howitzer_set", 3)
	cast(b, "mirage", a)
	run(0.1)
	eq(all("howitzer").size(), 2, "copies of one dug in can walk")
	eq(cast(b, "mirage", mine("canopy_ark", 2, 2)), "Not a target for that", "not of what there is only one")


func t_shade() -> void:
	var f := still(mine("glaive_fern"))
	eq(cast(f, "shade", MID + Vector2(12, 0)), "", "sends it")
	run(0.1)
	eq(all("fern_shade").size(), 1, "a shade")
	var s: Unit = all("fern_shade")[0]
	w.hurt(s, 50.0, null)
	eq(s.hp, 70.0, "that nothing hurts")
	tell(f, {"t": "move", "p": MID + Vector2(0, 6)})
	run(6.7)
	ok(f.pos.distance_to(MID + Vector2(0, 6)) < 0.5, "walks on itself")
	run(0.5)
	ok(f.pos.distance_to(MID + Vector2(12, 0)) < 0.6, "swaps after 7 s")
	eq(all("fern_shade").size(), 0, "and it is gone")
	run(4)
	eq(cast(f, "shade", MID), "", "again after 11 s")
	run(2)
	eq(cast(f, "shade", MID), "", "called back")
	run(6)
	ok(f.pos.distance_to(MID + Vector2(12, 0)) < 0.6 and all("fern_shade").is_empty(), "stays")
	f.ab_cd.clear()
	cast(f, "shade", MID)
	run(1)
	w.kill(f, null)
	eq(all("fern_shade").size(), 0, "dies with him")


func t_storm() -> void:
	var s := still(mine("sporecaller"))
	eq(cast(s, "storm", MID), "Needs Spore Storm", "to be researched")
	give("storm")
	var t := foe("hulk", 8)
	var fly := foe("ghoul", 8, 1)
	var h := foe("wound", 8, -3)
	var a := mine("archer", 8, 0.5, 1)
	still(a)
	eq(cast(s, "storm", MID + Vector2(8, 0)), "", "storms")
	run(3.2)
	eq(t.hp, 1120.0, "80, armor or not", 0.1)
	eq(fly.hp, 40.0, "flyers too", 0.1)
	eq(h.hp, 1500.0, "no structures")
	eq(a.hp, 45.0, "no friends")
	s.energy = 200.0
	var s2 := still(mine("sporecaller", 0, 2))
	cast(s, "storm", MID + Vector2(8, 0))
	run(0.3)
	cast(s2, "storm", MID + Vector2(8, 0))
	run(3.4)
	ok(t.hp > 1120.0 - 100.0, "two do not add up: %s" % t.hp)
	s.energy = 74.0
	s.ab_cd.clear()
	eq(cast(s, "storm", MID), "Not enough energy", "75 energy")


func t_storm_smart() -> void:
	give("storm")
	var a := still(mine("sporecaller", 0))
	var b := still(mine("sporecaller", 1))
	tell_all([a, b], {"t": "cast", "a": "storm", "p": MID + Vector2(8, 0)})
	tell_all([a, b], {"t": "cast", "a": "storm", "p": MID + Vector2(8, 4)})
	run(0.2)
	eq(w.zones.filter(func(z: Dictionary) -> bool: return z.k == "storm").size(), 2, "one each")
	ok(a.energy < 130.0 and b.energy < 130.0, "from two of them")


func t_storm_queue_dries() -> void:
	give("storm")
	var a := still(mine("sporecaller"))
	a.energy = 100.0
	cast(a, "storm", MID + Vector2(5, 0))
	eq(cast(a, "storm", MID + Vector2(5, 5), true), "", "queued")
	tell(a, {"t": "move", "p": MID + Vector2(0, -4)}, true)
	run(4)
	eq(w.zones.filter(func(z: Dictionary) -> bool: return z.k == "storm").size(), 0, "")
	ok(count("error") == 1 and a.pos.distance_to(MID + Vector2(0, -4)) < 0.5, "says there is no energy and goes on with the next")


func t_backfire() -> void:
	var s := still(mine("sporecaller"))
	var t := foe("warlord", 9)
	t.energy = 120.0
	eq(cast(s, "backfire", foe("brute", 4)), "Not a target for that", "who has no energy")
	eq(cast(s, "backfire", t), "", "burns")
	run(0.1)
	eq(t.shield, 440.0, "half of it as damage", 0.2)
	eq(t.energy, 0.0, "all gone", 0.1)


func t_merge() -> void:
	var a := still(mine("sporecaller"))
	var b := still(mine("nightthorn", 5))
	a.energy = 0.0
	eq(cast(a, "merge"), "", "one looks for a mate, of the other kind too")
	run(3)
	eq(all("elder_bloom").size(), 1, "one Elder Bloom")
	var e: Unit = all("elder_bloom")[0]
	ok(a.hp <= 0.0 and b.hp <= 0.0 and e.stunned, "of both, not ready yet")
	eq(w.players[0].lost, 0, "nobody was lost")
	eq(count("die"), 0, "or died")
	run(9)
	ok(not e.stunned, "after 9 s")
	eq(e.shield, 350.0, "350 shield")


func t_merge_many() -> void:
	var us: Array = []
	for i in 5:
		us.append(still(mine("sporecaller", i * 1.3)))
	var other := still(mine("sporecaller", 0.5, 1, 1))
	eq(tell_all(us, {"t": "cast", "a": "merge"}), "", "merge")
	run(4)
	eq(all("elder_bloom").size(), 2, "five make two")
	eq(all("sporecaller").size(), 2, "and one is left")
	ok(other.hp > 0.0, "never with another player's")


func t_merge_dies() -> void:
	var a := still(mine("sporecaller"))
	var b := still(mine("sporecaller", 6))
	tell_all([a, b], {"t": "cast", "a": "merge"})
	run(0.3)
	w.kill(b, null)
	run(1)
	ok(a.hp > 0.0 and a.orders.is_empty(), "who is left stays himself")


func t_nightthorn() -> void:
	var n := mine("nightthorn")
	var t := foe("slinger", 4, 0, false)
	run(3)
	ok(t.hp <= 0.0 and n.shield == 80.0, "kills unseen")


func t_ironbark() -> void:
	var i := still(mine("ironbark"))
	var t := foe("brute", 9)
	eq(w.damage_of(i, i.d.w[0], t), 50.0, "20 +30")
	w.hurt(i, 60.0, t)
	eq(i.shield, 100.0, "the barrier takes it")
	w.hurt(i, 60.0, t)
	eq(i.shield, 80.0, "100 of it")
	w.hurt(i, 10.0, t)
	eq(i.shield, 70.0, "once")
	i.barrier_t = 0
	w.cover(i, "dewfall", 20, 200.0)
	w.hurt(i, 50.0, t)
	run(2.2)
	eq(i.extra, 200.0, "when it ends it takes nothing of a dewfall")
	run(18)
	eq(i.extra, 0.0, "that ends for itself")


func t_sun_reed() -> void:
	var s := mine("sun_reed")
	var a := foe("shambler", 6)
	var side := foe("shambler", 6, 1.3)
	var deep := foe("shambler", 7.6, 0)
	tell(s, {"t": "attack", "u": a.id})
	run(0.2)
	eq(a.hp, 20.0, "2 x 15 to light")
	eq(side.hp, 20.0, "across")
	eq(deep.hp, 50.0, "not along")
	ok(w.can_hit(mine("skyhawk", 9, 9), s, Defs.UNITS.skyhawk.w[0]), "what hits only flyers hits it")
	give("long_reeds")
	eq(w.reach_of(s, s.d.w[0]), 9.0, "7 +2")


func t_burstpod() -> void:
	var b := mine("burstpod")
	var t := foe("hulk", 9)
	var s := foe("warlord", 9, 2.5)
	var fly := foe("ghoul", 9, 1)
	eq(cast(b, "nova_ball", MID + Vector2(9, 1)), "", "rolls")
	run(1.8)
	eq(t.hp, 1200.0, "2 s")
	run(0.5)
	eq(t.hp, 1055.0, "145")
	eq(s.shield, 300.0, "+55 to shields")
	eq(fly.hp, 120.0, "not in the air")


func t_elder_bloom() -> void:
	var e := mine("elder_bloom")
	var t := foe("brute", 2.5)
	var by := foe("brute", 2.5, 1.6)
	tell(e, {"t": "attack", "u": t.id})
	run(0.4)
	eq(t.hp, 275.0 - 33.0, "25 +10")
	eq(by.hp, 275.0 - 10.0, "12 round it")


func t_watchpod() -> void:
	var o := mine("watchpod")
	run(0.3)
	ok(o.cloaked, "unseen")
	cast(o, "watch")
	run(0.9)
	eq(o.kind, "watchpod_set", "watches")
	run(0.3)
	ok(o.cloaked and not o.seen, "still unseen")
	eq(o.d.detector, 13.75, "+25%")
	cast(o, "unwatch")
	run(0.9)
	eq(o.kind, "watchpod", "back")


func t_seed_gate() -> void:
	rich()
	w.players[0].ore = 5000.0
	var g := mine("seed_gate")
	var z := mine("thornblade", 5)
	eq(cast(g, "load", z), "", "loads")
	run(0.1)
	eq(z.inside, g.id, "from 6 away")
	eq(cast(g, "phase"), "", "roots")
	run(1.6)
	ok(w.in_field(g.pos + Vector2(3, 0)), "a field")
	eq(cast(g, "unload", MID + Vector2(30, 0)), "", "lets out where it is")
	run(0.1)
	ok(z.inside == 0 and z.pos.distance_to(g.pos) < 2.0, "out")
	var b := w.spawn("bower", 0, Vector2(12.5, 12.5))
	w.spawn("glass_bud", 0, Vector2(12, 16))
	w.recount()
	w._grounds()
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": MID + Vector2(0, 3)}), "", "grows one there")
	var n: Unit = all("thornblade")[1]
	run(1)
	cast(g, "unphase")
	run(1.8)
	ok(not w.in_field(MID + Vector2(3, 0)), "no field when it flies")
	eq(all("thornblade").size(), 1, "and what was growing there withers")
	eq(w.players[0].ore, 5000.0, "paid back")
	ok(b.warp_t <= 0.0, "and the Bower is ready")
	ok(n.hp <= 0.0, "")


func t_kite_bloom() -> void:
	var k := still(mine("kite_bloom"))
	var t := foe("runner", 3, 0, false)
	var sky := still(mine("skyhawk", 0, 6))
	still(t)
	t.d["armed"] = false
	eq(cast(k, "lift", foe("hulk", 4, 4)), "Not a target for that", "nobody massive")
	eq(cast(k, "lift", t), "", "lifts")
	run(1)
	ok(t.lifted and t.stunned, "up")
	ok(w.can_hit(sky, t, sky.d.w[0]), "and what hits only flyers hits him")
	run(6.3)
	ok(not t.lifted, "for 7 s")
	t.hp = 80.0
	k.energy = 200.0
	cast(k, "lift", t)
	run(1)
	tell(k, {"t": "move", "p": MID + Vector2(-9, 0)})
	run(0.1)
	ok(not t.lifted, "falls when it flies on")
	k.pos = MID
	cast(k, "lift", t)
	run(1)
	w.kill(k, null)
	run(0.1)
	ok(not t.lifted, "and when it dies")


func t_dew_lens() -> void:
	var d := mine("dew_lens")
	var t := foe("brute", 4)
	eq(w.damage_of(d, d.d.w[0], t), 10.0, "6 +4")
	cast(d, "align")
	run(0.1)
	eq(w.damage_of(d, d.d.w[0], t), 16.0, "+6")
	eq(w.damage_of(d, d.d.w[0], foe("shambler", 9)), 6.0, "to armored only")
	eq(w.speed_of(d), 3.85 * 0.6, "slower")
	run(14.1)
	eq(w.speed_of(d), 3.85, "for 14 s")


func t_snapvine() -> void:
	var s := still(mine("snapvine"))
	var c := mine("chopper", 9, 0, 2)
	still(c)
	w.add_buff(c, "cloak", 99)
	run(0.3)
	ok(not c.seen, "hidden")
	eq(cast(s, "reveal", c.pos), "", "reveals")
	run(0.5)
	ok(c.seen, "shown")
	run(14.9)
	ok(not c.seen, "for 15 s")
	eq(cast(s, "stasis", MID + Vector2(0, 5)), "", "sets a trap")
	run(3.5)
	var a := foe("runner", 0, 6)
	var by := foe("hulk", 3, 6)
	run(0.2)
	ok(a.buff("stasis") and by.buff("stasis"), "holds all near")
	w.hurt(a, 50.0, s)
	eq(a.hp, 80.0, "nothing hurts them")
	ok(not w.may_attack(s, a), "nobody shoots at them")
	run(20.5)
	ok(a.stunned, "21 s")
	run(1)
	ok(not a.stunned, "then free")


func t_storm_lotus() -> void:
	var s := mine("storm_lotus")
	var t := foe("cruiser", 12)
	eq(w.damage_of(s, s.d.w[1], t), 52.0, "30 +22 massive")
	tell(s, {"t": "attack", "u": t.id})
	run(1.5)
	ok(t.hp < 550.0 and s.pos.x < MID.x + 1.0, "from 13 away")


func t_pollen_mother() -> void:
	var p := mine("pollen_mother")
	var t := foe("hulk", 9)
	tell(p, {"t": "attack", "u": t.id})
	run(2)
	tell(p, {"t": "stop"})
	t.pos.x += 3.0
	var h := t.hp
	run(1)
	ok(t.hp < h, "drones stay on their target up to 14")
	t.pos.x += 9.0
	h = t.hp
	run(0.5)
	eq(t.hp, h, "no farther", 3.1)


func t_ark() -> void:
	var c := still(mine("canopy_ark"))
	var a := still(mine("archer", 3, 0, 1))
	cast(c, "canopy")
	run(0.5)
	ok(a.cloaked and not c.cloaked, "hides the others, the ally's too")
	run(20)
	ok(not a.cloaked, "for 20 s")
	var t := foe("runner", 5, 0, false)
	still(t)
	c.energy = 200.0
	eq(cast(c, "timewarp", MID + Vector2(5, 0)), "", "slows")
	run(0.2)
	eq(t.m_speed, 0.5, "half as fast")
	eq(t.m_attack, 0.5, "in attack too")
	eq(a.m_speed, 1.0, "enemies only")
	run(7.2)
	eq(t.m_speed, 1.0, "for 7 s")
	c.energy = 200.0
	var far := still(mine("ironbark", -20, 5))
	var ours := still(mine("archer", -20, 6, 1))
	eq(cast(c, "recall", MID + Vector2(-20, 5)), "", "recalls")
	run(2)
	ok(far.pos.distance_to(c.pos) < 3.0, "to the Ark")
	ok(ours.pos.x < MID.x - 15.0, "only its own")


func t_plant_upgrades() -> void:
	give("fern_glaives")
	var f := mine("glaive_fern")
	run(0.1)
	eq(f.m_attack, 1.45, "Double Glaives")
	give("p_attack", 0, 3)
	eq(w.damage_of(mine("nightthorn", 5), Defs.UNITS.nightthorn.w[0], foe("brute", 9)), 60.0, "+5 a level")
	eq(w.damage_of(f, f.d.w[0], foe("shambler", 9)), 28.0, "+1 and +1 to light")
	eq(w.damage_of(mine("snapvine", 5), Defs.UNITS.snapvine.w[0], foe("brute", 9)), 15.0, "the Snapvine has no weapon upgrades")


func t_dew_still() -> void:
	w.spawn("glass_bud", 0, Vector2(30, 36))
	var b := w.spawn("dew_still", 0, Vector2(34, 36))
	run(0.2)
	var a := mine("ironbark", 0, 1)
	a.shield = 0.0
	a.hit_tick = w.tick
	run(1)
	eq(a.shield, 50.4, "50 a second", 4.0)
	eq(b.energy, 100.0 - 16.0, "1 energy for 3", 2.0)
	w.kill(all("glass_bud")[0], null)
	run(0.3)
	var had := a.shield
	run(0.5)
	eq(a.shield, had, "nothing without a field")
