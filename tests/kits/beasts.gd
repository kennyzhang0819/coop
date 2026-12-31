extends "res://tests/kits/bench.gd"


func field(_first := "", _second := "", difficulty := "hard") -> void:
	super("shepherd", "gardener", difficulty)


func still(u: Unit) -> Unit:
	u.d = u.d.duplicate()
	u.d["armed"] = false
	return u


func den(x := -8.0, y := 0.0, owner := 0) -> Unit:
	var b := w.spawn("great_den", owner, (MID + Vector2(x, y)).floor() + Vector2(0.5, 0.5))
	b.born = -100 * 20
	w._renew_grounds()
	w.recount()
	run(0.1)
	return b


func t_regeneration() -> void:
	var a := mine("wolf")
	a.hp = 10.0
	run(5)
	eq(a.hp, 11.9, "0.38 a second", 0.05)


func t_wolf() -> void:
	var a := mine("wolf")
	eq(w.speed_of(a), 4.13, "speed")
	give("wolf_speed")
	eq(w.speed_of(a), 6.61, "Long Legs", 0.02)
	give("wolf_rage")
	run(0.1)
	eq(a.m_attack, 1.4, "Rage")
	var x := w.speed_of(a)
	den(-2)
	eq(w.speed_of(a) / x, 1.3, "30% faster on moss")


func t_to_gazer() -> void:
	var b := mine("blowfly")
	eq(cast(b, "to_gazer"), "Needs Deep Den", "needs the second tier")
	give("hive1")
	w.players[0].ore = 40.0
	eq(cast(b, "to_gazer"), "Not enough ore", "50 ore")
	rich()
	var had: int = w.players[0].supply_max
	b.hp = 100.0
	eq(cast(b, "to_gazer"), "", "begins")
	run(0.05)
	eq(w.players[0].ore, 4950.0, "pays")
	run(11.8)
	eq(b.kind, "blowfly", "12 s in the egg")
	run(0.5)
	eq(b.kind, "gazer", "is one")
	eq(b.hp, 100.0, "as hurt as before", 5.0)
	ok(b.energy >= 50.0 and b.energy_max == 200.0, "and has energy: %s of %s" % [b.energy, b.energy_max])
	w.recount()
	eq(w.players[0].supply_max, had, "still gives its supply")
	eq(w.speed_of(b), 2.62, "speed")
	give("fly_speed")
	eq(w.speed_of(b), 4.72, "Bigger Wings", 0.01)
	eq(w.speed_of(mine("blowfly")), 2.63, "for both", 0.01)


func t_egg() -> void:
	rich()
	w.spawn("puffer_pit", 0, Vector2(10, 10))
	w.spawn("warren", 0, Vector2(15, 10))
	w.recount()
	var a := mine("wolf")
	cast(a, "to_puffer")
	run(0.05)
	eq(tell(a, {"t": "move", "p": MID + Vector2(3, 0)}), "", "takes an order for later")
	run(1)
	ok(a.pos.distance_to(MID) < 0.1, "cannot walk")
	eq(w.command(0, {"c": "cancel", "b": a.id, "i": -1}), "", "can be called off")
	eq(w.players[0].ore, 5000.0 - 25.0 * 0.25, "75% back")
	run(0.1)
	ok(not a.stunned, "is free")
	run(15)
	eq(a.kind, "wolf", "and stays a wolf")
	cast(a, "to_puffer")
	run(2)
	w.kill(a, null)
	run(15)
	ok(all("puffer").is_empty(), "nothing comes of a broken egg")
	w.players[0].supply = 0.0
	var s := mine("snapper")
	w.recount()
	w.players[0].supply_max = int(w.players[0].supply)
	eq(cast(s, "to_toad"), "Not enough supply", "a toad takes one more")
	w.recount()
	var had: float = w.players[0].supply
	cast(s, "to_toad")
	run(0.05)
	w.recount()
	eq(w.players[0].supply, had + 1.0, "counted at once")
	run(12.5)
	eq(s.kind, "toad", "a toad")
	w.recount()
	eq(w.players[0].supply, had + 1.0, "and once")


func t_other_eggs() -> void:
	rich()
	give("hive1")
	give("hive2")
	var q := still(mine("quillback"))
	var b := still(mine("blightwing", 3))
	eq(cast(q, "to_croc"), "", "Quillback")
	eq(cast(b, "to_moth"), "", "Blightwing")
	run(25)
	eq(q.kind, "croc", "becomes a Burrower")
	eq(b.kind, "moth", "becomes a Brood Moth")
	eq(w.players[0].ore, 5000.0 - 200.0, "for 50 and 150")


func t_puffer() -> void:
	var p := mine("puffer")
	var a := foe("shambler", 2)
	var b := foe("brute", 2, 2)
	var far := foe("shambler", 2, 4)
	tell(p, {"t": "attack", "u": a.id})
	run(1)
	ok(p.hp <= 0.0 and a.hp == 15.0, "35 to light: %s" % a.hp)
	eq(b.hp, 275.0 - 14.0, "16 to others")
	eq(far.hp, 50.0, "2.2 far")
	var q := mine("puffer", 2, 1)
	w.kill(q, null)
	eq(b.hp, 275.0 - 28.0, "goes off when it is killed, too")
	for x: Unit in [a, b, far]:
		w.kill(x, null)
	run(0.05)
	var idle := mine("puffer", -4)
	var h := foe("wound", -8, 0)
	tell(idle, {"t": "amove", "p": h.pos})
	run(3)
	ok(idle.hp > 0.0, "does not waste itself on a house unasked")
	tell(idle, {"t": "attack", "u": h.id})
	run(3)
	eq(h.hp, 1500.0 - 78.0, "80 to structures")
	eq(mine("puffer", 9).hp, 30.0, "30 health")
	give("puffer_roll")
	eq(mine("puffer", 9).hp, 35.0, "Rolling: 35")
	eq(w.speed_of(mine("puffer", 9)), 4.13, "and faster", 0.01)


func t_snapper() -> void:
	var s := mine("snapper")
	s.hp = 50.0
	eq(cast(s, "burrow_snapper"), "", "digs in")
	run(1)
	eq(s.kind, "snapper_set", "in 0.8 s")
	run(0.4)
	ok(s.cloaked and not s.seen, "unseen")
	var h := s.hp
	run(5)
	eq(s.hp, h + 35.0, "7 a second", 0.5)
	mine("hacker", 4, 0, 2)
	run(0.5)
	ok(s.seen, "a detector finds it")
	cast(s, "unburrow_snapper")
	run(0.6)
	eq(s.kind, "snapper", "out")
	give("snapper_speed")
	eq(w.speed_of(s), 4.2, "Wet Shells", 0.02)


func t_bile() -> void:
	var t := still(mine("toad"))
	var a := foe("brute", 8)
	var fly := foe("ghoul", 9, 0.8)
	w.zones.append({"k": "wall", "pos": a.pos, "r": 1.7, "until": 1 << 40, "from": w.tick, "team": 1, "owner": 2, "src": 0, "ab": {}})
	a.pos.x += 1.9
	eq(cast(t, "bile", MID + Vector2(9, 0)), "", "lobs")
	run(2.3)
	eq(fly.hp, 120.0, "in the air for 2.5 s")
	run(0.4)
	eq(fly.hp, 60.0, "60, flyers too")
	ok(not w.zones.any(func(z: Dictionary) -> bool: return z.k == "wall"), "breaks a wall")
	eq(cast(t, "bile", MID), "Not ready yet", "7 s")


func t_quillback() -> void:
	var q := mine("quillback")
	eq(w.reach_of(q, q.d.w[0]), 5.0, "range 5")
	give("quill_range")
	eq(w.reach_of(q, q.d.w[0]), 6.0, "6")
	give("quill_speed")
	eq(w.speed_of(q), 3.94, "faster", 0.01)


func t_croc() -> void:
	var c := mine("croc")
	var a := foe("brute", 4)
	var b := foe("shambler", 7.5, 0.3)
	run(1)
	eq(a.hp, 275.0, "harmless above the ground")
	cast(c, "burrow_croc")
	run(2.2)
	eq(c.kind, "croc_set", "digs in in 2 s")
	run(0.3)
	eq(a.hp, 275.0 - 28.0, "30 to armored")
	eq(b.hp, 30.0, "all along the line")
	eq(w.reach_of(c, c.d.w[0]), 8.0, "range 8")
	give("croc_range")
	eq(w.reach_of(c, c.d.w[0]), 10.0, "10 with Long Spines")


func t_inject() -> void:
	var d := den()
	var n := still(mine("nurse", -4))
	d.larvae = 6
	eq(cast(n, "inject", d), "", "feeds")
	run(1)
	eq(n.energy, 176.0, "25 energy", 1.5)
	cast(n, "inject", d)
	run(1)
	eq(d.buffs.inject.v, 2, "a second one waits")
	run(19.3)
	eq(d.larvae, 9, "3 larvae after 21 s")
	run(21)
	eq(d.larvae, 12, "3 more after 21 s more")
	eq(cast(n, "inject", w.spawn("brood_pit", 0, Vector2(20, 20))), "Not a target for that", "only dens")
	d.larvae = 18
	cast(n, "inject", d)
	run(23)
	eq(d.larvae, 19, "19 at most")


func t_moss() -> void:
	den(-8)
	var n := still(mine("nurse", -4))
	n.energy = 100.0
	eq(cast(n, "tumor", MID + Vector2(12, 0)), "Must stand on moss", "only on moss")
	eq(n.energy, 100.0, "and costs nothing then")
	eq(cast(n, "tumor", MID + Vector2(1, 0)), "", "plants")
	run(3)
	var t: Unit = all("tumor")[0]
	ok(t.cloaked, "unseen")
	eq(cast(t, "tumor_spread", t.pos + Vector2(3, 0)), "Not ready yet", "not at once")
	run(14)
	ok(w.on_moss(t.pos + Vector2(5, 0)), "moss has grown")
	eq(cast(t, "tumor_spread", t.pos + Vector2(20, 0)), "Must stand on moss", "not off it")
	eq(cast(t, "tumor_spread", t.pos + Vector2(-10, 5)), "Out of range", "10 far at most")
	eq(cast(t, "tumor_spread", t.pos + Vector2(5, 0)), "", "spreads")
	run(0.2)
	eq(all("tumor").size(), 2, "one more")
	run(15)
	eq(cast(t, "tumor_spread", t.pos + Vector2(0, 5)), "Already used", "each only once")
	eq(w.speed_of(n), 1.31 * 2.67, "the Nurse hurries on it", 0.01)
	n.pos = Vector2(60, 60)
	eq(w.speed_of(n), 1.31, "and crawls off it")
	for x: Unit in all("tumor") + all("great_den"):
		w.kill(x, null)
	run(0.3)
	ok(not w.on_moss(t.pos), "gone with those who made it")


func t_transfuse() -> void:
	var n := still(mine("nurse"))
	var a := still(mine("rhino", 4))
	a.d["regen"] = 0.0
	a.hp = 100.0
	eq(cast(n, "transfuse", a), "", "heals")
	run(0.05)
	eq(a.hp, 175.0, "75 at once", 0.5)
	run(7.2)
	eq(a.hp, 225.0, "50 over 7 s", 1.0)
	eq(cast(n, "transfuse", n), "Not a target for that", "not itself")
	eq(cast(n, "transfuse", mine("bramble", 2, 0, 1)), "Not a target for that", "no machines")
	eq(cast(n, "transfuse", mine("thornblade", 2, 0, 1)), "", "the ally's bodies")
	eq(cast(n, "transfuse", w.spawn("brood_pit", 0, Vector2(38, 32))), "", "beasts' houses")


func t_fungus() -> void:
	var s := mine("sporecap")
	var a := foe("runner", 6, 0, false)
	var fly := foe("ghoul", 6, 1, false)
	still(a)
	still(fly)
	var friend := still(mine("wolf", 6, -1, 1))
	a.orders = [{"t": "move", "p": MID}]
	eq(cast(s, "fungus", MID + Vector2(6, 0)), "", "grows")
	run(1.45)
	eq(a.hp, 65.0, "15 by half time", 1.0)
	ok(a.pos.distance_to(MID + Vector2(6, 0)) < 0.5, "held")
	cast(s, "fungus", MID + Vector2(6, 0))
	run(2.9)
	eq(a.hp, 80.0 - 45.0, "a second one starts anew, it does not add up", 1.6)
	eq(fly.hp, 120.0 - 45.0, "flyers too", 1.6)
	eq(friend.hp, 35.0, "friends are spared")
	run(0.5)
	ok(not a.rooted, "free after")
	var b := still(mine("bramble", 0, 8, 1))
	w.players[1].ups["blink"] = 1
	w.add_buff(b, "fungus_hold", 3, 1.0)
	run(0.1)
	eq(cast(b, "blink", MID), "Cannot move now", "nobody blinks out of it")


func t_dominate() -> void:
	var s := mine("sporecap")
	var t := foe("hulk", 5, 0, false)
	still(t)
	var had: float = w.players[0].supply
	eq(cast(s, "dominate", foe("wound", 0, 9)), "Not a target for that", "no houses")
	eq(cast(s, "dominate", t), "", "takes a mind")
	run(0.1)
	ok(t.owner == 0 and t.team == 0, "ours")
	w.recount()
	eq(w.players[0].supply, had + 2.0, "costs no supply", 0.01)
	eq(tell(t, {"t": "move", "p": MID + Vector2(5, 4)}), "", "obeys")
	run(1)
	ok(not t.orders.is_empty(), "does as told")
	run(10.2)
	ok(t.owner == 2 and t.team == 1 and t.orders.is_empty(), "free after 11 s")
	s.energy = 200.0
	cast(s, "dominate", t)
	run(2)
	tell(s, {"t": "move", "p": MID})
	run(0.1)
	eq(t.owner, 2, "free when the Sporecap turns away")
	s.energy = 200.0
	cast(s, "dominate", t)
	run(2)
	w.kill(s, null)
	run(0.1)
	eq(t.owner, 2, "free when it dies")


func t_dominated_inside() -> void:
	var s := mine("sporecap")
	var t := foe("runner", 5, 0, false)
	still(t)
	cast(s, "dominate", t)
	run(0.1)
	var g := mine("gazer", 5, 2)
	eq(cast(g, "load", t), "", "is taken in")
	run(2)
	eq(t.inside, g.id, "inside")
	run(10)
	ok(t.inside == 0 and t.owner == 2 and g.cargo.is_empty(), "thrown out when it wakes")


func t_sprout_and_hatch() -> void:
	var s := mine("sporecap")
	eq(cast(s, "sprout", MID + Vector2(4, 0)), "", "sprouts")
	run(0.1)
	eq(all("sporeling").size(), 1, "a shooter")
	run(21)
	eq(all("sporeling").size(), 0, "for 21 s")
	var n := mine("nest", 0, 5)
	eq(cast(n, "hatch", MID + Vector2(20, 5)), "", "hatches")
	run(0.1)
	eq(all("locust").size(), 2, "two")
	ok(n.pos.distance_to(MID + Vector2(0, 5)) < 0.3, "without a step towards the place")
	run(5)
	ok(all("locust")[0].pos.x > MID.x + 5.0, "they go there")
	run(13.2)
	eq(all("locust").size(), 0, "for 18 s")
	eq(cast(n, "hatch", MID), "Not ready yet", "43 s")


func t_rhino() -> void:
	var r := mine("rhino")
	var a := foe("shambler", 1.6)
	var b := foe("hulk", 3.4, 0.6)
	tell(r, {"t": "attack", "u": a.id})
	run(0.4)
	eq(a.hp, 15.0, "35")
	eq(b.hp, 1200.0 - (35.0 * 0.33 - 4.0), "a third round it")
	eq(w.armor_of(r), 2.0, "armor 2")
	give("plating")
	eq(w.armor_of(r), 4.0, "4")
	give("b_attack", 0, 3)
	eq(w.damage_of(r, r.d.w[0], a), 44.0, "+3 a level")


func t_bat() -> void:
	var b := mine("bat")
	var t: Array = [foe("brute", 2.5), foe("brute", 4.5), foe("brute", 6.5), foe("brute", 8.5)]
	for x: Unit in t:
		x.d["armor"] = 0
	tell(b, {"t": "attack", "u": t[0].id})
	run(0.9)
	eq(t[0].hp, 266.0, "9")
	eq(t[1].hp, 275.0 - 2.97, "3")
	eq(t[2].hp, 275.0 - 0.98, "1", 0.03)
	eq(t[3].hp, 275.0, "and no more")
	give("bat_speed")
	run(1.1)
	eq(275.0 - t[1].hp, 2.97 + 5.4, "Sharp Glaives: more", 0.05)


func t_blightwing() -> void:
	var b := mine("blightwing")
	var h := foe("wound", 5)
	eq(cast(b, "caustic", h), "", "sprays")
	run(4)
	eq(1500.0 - h.hp, 100.0, "25 a second", 4.0)
	tell(b, {"t": "move", "p": MID})
	run(1)
	ok(1500.0 - h.hp < 106.0, "till it leaves")
	eq(cast(b, "caustic", foe("brute", 2)), "Not ready yet", "32 s")
	b.ab_cd.clear()
	eq(cast(b, "caustic", foe("brute", 2)), "Not a target for that", "only structures")


func t_moth() -> void:
	var m := mine("moth")
	var t := foe("hulk", 9)
	tell(m, {"t": "attack", "u": t.id})
	run(1.5)
	eq(all("mothling").size(), 1, "a young one with each hit")
	run(12)
	ok(all("mothling").size() <= 3, "that live 5 s: %d" % all("mothling").size())


func t_mosquito() -> void:
	var m := mine("mosquito")
	var t := foe("hulk", 8)
	eq(cast(m, "abduct", t), "", "yanks")
	run(0.1)
	ok(t.pos.distance_to(m.pos) < 3.0, "is here")
	eq(cast(m, "abduct", mine("wolf", 5, 5, 1)), "Not a target for that", "not the other player's")
	eq(cast(m, "abduct", foe("tank_train", 6, 6)), "Not a target for that", "no trains")
	var g := foe("slinger", 6, -6, false)
	var tower := foe("blight_spine", 9, -6, false)
	m.energy = 200.0
	eq(cast(m, "murk", MID + Vector2(7, -6)), "", "blinds")
	run(3)
	eq(w.reach_of(g, g.d.w[0]), 1.0, "range 1")
	eq(w.reach_of(tower, tower.d.w[0]), 1.0, "towers too")
	run(6)
	eq(w.reach_of(g, g.d.w[0]), 5.0, "for 6 s")


func t_plague() -> void:
	var m := mine("mosquito")
	var a := foe("ghoul", 6)
	var b := foe("ghoul", 6, 2)
	var g := foe("brute", 6, 1)
	a.hp = 40.0
	b.hp_max = 500.0
	b.hp = 500.0
	eq(cast(m, "plague", g), "Not a target for that", "only flyers")
	eq(cast(m, "plague", a), "", "infects")
	run(4)
	ok(a.hp <= 0.0, "who has it dies")
	run(3.5)
	eq(b.hp, 380.0, "and it goes on round where he was: 120", 3.0)
	eq(g.hp, 275.0, "nobody on the ground")


func t_plague_follows() -> void:
	var m := mine("mosquito")
	var a := foe("ghoul", 6)
	var b := foe("ghoul", 6, 2)
	a.hp = 500.0
	b.hp = 500.0
	cast(m, "plague", a)
	run(3)
	a.pos.x += 10
	run(4.5)
	eq(a.hp, 380.0, "it stays with him", 3.0)
	eq(b.hp, 500.0 - 51.0, "and off the others", 5.0)
	m.energy = 200.0
	a.hp = 500.0
	b.pos = a.pos
	m.pos = a.pos + Vector2(-5, 0)
	cast(m, "plague", a)
	mine("mosquito", 0, 0)
	run(7.5)
	eq(a.hp, 380.0, "again", 3.0)


func t_drink() -> void:
	var m := mine("mosquito")
	m.energy = 20.0
	var h := w.spawn("bone_altar", 0, Vector2(37.5, 32.5))
	eq(cast(m, "drink", w.spawn("glass_bud", 1, Vector2(40, 40))), "Not a target for that", "only its own houses")
	eq(cast(m, "drink", h), "", "drinks")
	run(14.5)
	eq(h.hp, 550.0, "200 health", 2.0)
	eq(m.energy, 20.0 + 50.0 + 14.5 * 0.7875, "50 energy", 1.0)
	h.hp = 60.0
	m.ab_cd.clear()
	cast(m, "drink", h)
	run(6)
	ok(h.hp >= 1.0, "never the end of a house")
	tell(m, {"t": "move", "p": MID})
	var e := m.energy
	run(2)
	eq(m.energy, e + 1.6, "ends when it leaves", 0.3)


func t_gazer() -> void:
	var g := mine("gazer")
	eq(cast(g, "impostor", MID + Vector2(1, 1)), "", "sends a spy")
	run(0.1)
	var s: Unit = all("changeling")[0]
	var f := foe("slinger", 3, 1, false)
	run(3)
	eq(s.hp, 5.0, "nobody shoots it")
	w.kill(f, null)
	var t := w.spawn("blight_spine", 2, MID + Vector2(8, 0))
	eq(cast(g, "gum", t), "", "gums a tower")
	run(1)
	ok(t.stunned, "cannot work")
	run(21.5)
	ok(not t.stunned, "for 21 s")
	g.energy = 200.0
	eq(cast(g, "gum", foe("tank_train", 3, 3)), "Not a target for that", "not a train")


func t_hero() -> void:
	var h := still(mine("pack_alpha"))
	w.players[0].hero = h.id
	var a := foe("shambler", 6)
	var big := foe("hulk", 7, 1)
	var train := foe("tank_train", 6, -1)
	eq(cast(h, "leap", MID + Vector2(6, 0)), "", "leaps")
	run(0.1)
	ok(h.pos.distance_to(MID + Vector2(6, 0)) < 0.6, "is there")
	ok(a.hp <= 0.0, "60 damage")
	eq(big.hp, 1140.0, "to all", 0.1)
	ok(not big.stunned and not train.stunned, "neither the massive nor a train are stunned")
	var r := foe("runner", 8, 0, false)
	still(r)
	eq(cast(h, "roar"), "", "roars")
	run(1)
	ok(r.pos.x > MID.x + 10.0, "they flee")
	ok(train.orders.is_empty(), "trains do not")
	r.pos = h.pos + Vector2(1.5, 0)
	h.hp = 300.0
	eq(cast(h, "devour", r), "", "eats")
	run(0.1)
	ok(r.hp <= 0.0 and h.hp >= 500.0, "and heals 200")
	h.ab_cd.clear()
	h.energy = 200.0
	big.hp = 1140.0
	cast(h, "devour", big)
	run(1)
	eq(big.hp, 740.0, "400 to a massive one")


func t_hero_grows() -> void:
	var h := mine("pack_alpha")
	w.players[0].hero = h.id
	w.players[0].hero_back = 0
	for i in 12:
		w.kill(foe("slinger", 9, 9), h)
	eq(w.players[0].hero_level, 2, "a level for 12 supply killed")
	eq(h.hp_max, 715.0, "+10% health")
	den()
	w.kill(h, null)
	run(44)
	ok(all("pack_alpha").is_empty(), "gone for 45 s")
	run(1.5)
	eq(all("pack_alpha").size(), 1, "back at the den")
	eq(all("pack_alpha")[0].hp, 715.0, "as grown as he was")


func t_hero_mirage_kills() -> void:
	var h := mine("pack_alpha")
	w.players[0].hero = h.id
	var c := foe("hulk", 5)
	c.mirage = true
	w.kill(c, h)
	eq(w.players[0].hero_kills, 0, "nothing for mirages")
