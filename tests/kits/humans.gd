extends "res://tests/kits/bench.gd"


func t_stim() -> void:
	var a := mine("archer")
	eq(cast(a, "stim"), "Needs Stim", "not before it is researched")
	give("stim")
	eq(cast(a, "stim"), "", "stims")
	eq(a.hp, 35.0, "costs 10")
	eq(cast(a, "stim"), "Not ready yet", "not twice at once")
	run(0.1)
	eq(w.speed_of(a), 3.15 * 1.5, "faster")
	eq(a.m_attack, 1.5, "shoots faster")
	run(9)
	eq(cast(a, "stim"), "", "again before it ends")
	eq(w.speed_of(a), 3.15 * 1.5, "does not add up")
	run(10.5)
	ok(a.buff("stim"), "and lasts anew")
	run(0.7)
	eq(a.m_attack, 1.0, "over after 11 s")
	a.hp = 10.0
	eq(cast(a, "stim"), "Not enough health", "never kills")
	var s := mine("sapper", 2)
	cast(s, "stim_heavy")
	eq(s.hp, 105.0, "the sapper pays 20")
	a.hp = 45.0
	eq(tell_all([a, s], {"t": "cast", "a": "stim"}), "", "a mixed group stims whoever can")


func t_long_coats() -> void:
	rich()
	var a := mine("archer")
	a.hp = 20.0
	var b := w.spawn("gun_locker", 0, Vector2(20, 20))
	w.spawn("archer_range", 0, Vector2(12, 20))
	w.recount()
	eq(w.command(0, {"c": "research", "b": b.id, "k": "long_coats"}), "", "is researched")
	run(79.3)
	eq(a.hp_max, 55.0, "+10 health for those who are there")
	eq(a.hp, 30.0, "at once")
	eq(mine("archer", 3).hp, 55.0, "and for the next")


func t_tar_shells() -> void:
	var s := mine("sapper")
	var t := foe("brute", 4)
	var big := foe("hulk", 0, 5)
	tell(s, {"t": "attack", "u": t.id})
	run(1)
	ok(not t.buff("slow"), "not before it is researched")
	give("concussive")
	run(1.2)
	eq(t.m_speed, 0.5, "slows by half")
	tell(s, {"t": "attack", "u": big.id})
	run(1.5)
	ok(not big.buff("slow"), "massive ones are not slowed")
	tell(s, {"t": "stop"})
	s.d = s.d.duplicate()
	s.d["armed"] = false
	run(1.3)
	eq(t.m_speed, 1.0, "wears off")


func t_raider() -> void:
	var r := mine("raider")
	var small := foe("shambler", 4)
	var big := foe("hulk", 4, 2.5)
	var friend := mine("archer", 4, 1, 1)
	friend.d = friend.d.duplicate()
	friend.d["armed"] = false
	r.d = r.d.duplicate()
	r.d["armed"] = false
	eq(cast(r, "blast_charge", MID + Vector2(4.4, 0)), "", "throws")
	run(1.8)
	eq(small.hp, 50.0, "not yet")
	var x := big.pos
	run(0.4)
	eq(small.hp, 45.0, "5 damage")
	ok(small.pos.x < MID.x + 3.0, "thrown back 2")
	eq(friend.hp, 45.0, "allies are spared")
	ok(big.pos.distance_to(x) < 0.1, "massive ones stay")
	eq(cast(r, "blast_charge", MID), "Not ready yet", "once in 14 s")
	r.hp = 20.0
	r.hit_tick = w.tick
	run(6.9)
	eq(r.hp, 20.0, "no healing in combat")
	run(2.1)
	ok(r.hp > 24.0 and r.hp < 27.0, "2.8 a second after 7 s: %s" % r.hp)


func t_cloak() -> void:
	var m := mine("marksman")
	eq(cast(m, "cloak"), "Needs Veil", "needs the veil")
	give("veil")
	m.energy = 24.0
	eq(cast(m, "cloak"), "Not enough energy", "25 energy")
	m.energy = 75.0
	eq(cast(m, "cloak"), "", "hides")
	eq(m.energy, 50.0, "costs 25")
	run(10)
	ok(m.cloaked and not m.seen, "nobody sees")
	eq(m.energy, 50.0 - 12.6, "drains 1.26 a second and nothing comes back", 0.15)
	var f := foe("slinger", 3, 0, false)
	ok(not w.may_attack(f, m), "cannot be attacked")
	var two := mine("marksman", 1, 4)
	tell_all([m, two], {"t": "cast", "a": "cloak"})
	ok(m.buff("cloak") and two.buff("cloak"), "a group: who is not hidden hides, the others stay so")
	tell_all([m, two], {"t": "cast", "a": "cloak"})
	ok(not m.buff("cloak") and not two.buff("cloak"), "again: all come out")
	m.energy = 26.0
	cast(m, "cloak")
	run(1.5)
	ok(not m.buff("cloak"), "ends with the energy")
	eq(cast(mine("chopper", 5), "cloak_ship"), "", "Gunships hide without research")


func t_detection() -> void:
	var c := mine("chopper", 0, 0)
	c.d = c.d.duplicate()
	c.d["armed"] = false
	cast(c, "cloak_ship")
	run(0.6)
	ok(not c.seen, "hidden")
	var h := mine("hacker", 9, 0, 2)
	run(0.5)
	ok(c.seen, "a detector sees 11 far")
	w.add_buff(h, "jam", 3)
	run(0.6)
	ok(not c.seen, "a jammed one sees nothing")
	run(3)
	ok(c.seen, "then again")
	h.pos.x += 20
	run(0.6)
	ok(not c.seen, "nor one far away")


func t_snipe() -> void:
	var m := mine("marksman")
	m.d = m.d.duplicate()
	m.d["armed"] = false
	var t := foe("brute", 9)
	eq(cast(m, "snipe", t), "", "aims")
	run(1.3)
	eq(t.hp, 275.0, "takes 1.43 s")
	run(0.3)
	eq(t.hp, 145.0, "130, armor or not")
	eq(m.energy, 200.0 - 50.0 + 1.6 * 0.7875, "50 energy", 0.2)
	var psi := foe("hulk", 8, 3)
	cast(m, "snipe", psi)
	run(1.6)
	eq(psi.hp, 1200.0 - 170.0, "+40 to psionic")
	eq(cast(m, "snipe", foe("tank_train", 4, 4)), "Not a target for that", "only bodies")
	eq(cast(m, "snipe", mine("archer", 1, 1)), "", "a friend, if one means it")
	tell(m, {"t": "stop"})
	var e := m.energy
	cast(m, "snipe", t)
	run(0.5)
	t.pos.x += 12
	run(0.2)
	ok(m.channel.is_empty(), "breaks off when it gets away")
	ok(m.energy >= e, "and costs nothing")
	t.pos = MID + Vector2(5, 0)
	cast(m, "snipe", t)
	run(0.5)
	w.kill(t, null)
	run(0.2)
	ok(m.channel.is_empty() and m.energy >= e, "the same if it dies first")
	cast(m, "snipe", psi)
	run(0.5)
	w.add_buff(m, "stun", 0.5)
	run(1.5)
	eq(psi.hp, 1030.0, "a stunned one does not shoot")
	cast(m, "snipe", psi)
	run(0.5)
	tell(m, {"t": "move", "p": MID})
	run(1.5)
	eq(psi.hp, 1030.0, "a new order breaks it off")


func t_blackout() -> void:
	var m := mine("marksman")
	m.d = m.d.duplicate()
	m.d["armed"] = false
	var s := foe("warlord", 6)
	s.cloaked = true
	var ally := still(mine("bulb", 6, 1.5, 1))
	eq(cast(m, "blackout", s.pos), "", "goes off")
	run(0.1)
	eq(s.shield, 400.0, "100 shields", 0.5)
	eq(s.energy, 0.0, "no energy left", 0.1)
	ok(s.buff("shown"), "cannot hide")
	eq(s.hp, 900.0, "no wound")
	eq(ally.shield, 40.0, "allies are spared")


func t_nuke() -> void:
	w.players[0].ore = 100.0
	w.players[0].gas = 100.0
	var m := mine("marksman")
	m.d = m.d.duplicate()
	m.d["armed"] = false
	var t := foe("hulk", 11)
	var side := foe("brute", 11, 6)
	var house := foe("wound", 11, -3)
	eq(cast(m, "nuke", t.pos), "", "calls")
	run(0.05)
	eq(w.players[0].ore + w.players[0].gas, 0.0, "costs 100 and 100")
	run(9.8)
	eq(t.hp, 1200.0, "falls after 10 s")
	run(0.4)
	eq(t.hp, 900.0, "300 damage")
	eq(side.hp, 275.0 - 180.0, "less at the edge")
	eq(house.hp, 1000.0, "+200 to structures")
	w.players[0].ore = 100.0
	w.players[0].gas = 100.0
	eq(cast(m, "nuke", t.pos), "Not ready yet", "once in two minutes")
	m.ab_cd.clear()
	cast(m, "nuke", t.pos)
	run(3)
	w.kill(m, null)
	run(8)
	eq(t.hp, 900.0, "never falls if the caller dies")
	ok(not w.zones.any(func(z: Dictionary) -> bool: return z.k == "nuke"), "nor stays marked")


func t_buggy() -> void:
	var b := mine("buggy")
	var a := foe("shambler", 3)
	var c := foe("shambler", 4.8)
	var off := foe("shambler", 3, 1.5)
	tell(b, {"t": "attack", "u": a.id})
	run(0.2)
	eq(a.hp, 36.0, "14 to light")
	eq(c.hp, 36.0, "the whole line")
	eq(off.hp, 50.0, "but not beside it")
	give("blue_flame")
	run(1.8)
	eq(a.hp, 36.0 - 19.0, "blue flame +5")
	eq(cast(b, "to_flamer"), "Needs Smelter", "needs a smelter")
	w.spawn("smelter", 0, Vector2(10, 10))
	w.recount()
	b.hp = 45.0
	eq(cast(b, "to_flamer"), "", "changes")
	run(2.7)
	eq(b.kind, "buggy", "in 2.9 s")
	run(0.4)
	eq(b.kind, "flamer", "stands")
	eq(b.hp, 67.5, "keeps its share of health")
	eq(b.d.w[0].r, 2, "short cone")
	cast(b, "to_buggy")
	run(3)
	eq(b.kind, "buggy", "and back")


func t_flamer() -> void:
	var f := mine("flamer")
	var a := foe("shambler", 1.6)
	var b := foe("shambler", 1.4, 0.9)
	var back := foe("shambler", -1.6)
	var big := foe("brute", 1.9, -0.9)
	tell(f, {"t": "attack", "u": a.id})
	run(0.2)
	eq(a.hp, 32.0, "18")
	eq(b.hp, 32.0, "the cone")
	eq(back.hp, 50.0, "not behind")
	eq(big.hp, 275.0 - 16.0, "armor counts")
	give("blue_flame")
	run(1.4)
	eq(a.hp, 2.0, "+12 to light")
	eq(big.hp, 275.0 - 32.0, "nothing to others")


func t_snapmine() -> void:
	var s := mine("snapmine")
	var t := foe("hulk", 4)
	var near := foe("shambler", 4, 2.2)
	var w1 := foe("warlord", 4, -2.8)
	eq(cast(s, "burrow_mine"), "", "digs in")
	run(1.9)
	eq(s.kind, "snapmine", "2.1 s")
	run(0.4)
	eq(s.kind, "snapmine_set", "is in")
	run(0.5)
	ok(t.hp < 1200.0 or near.hp <= 0 or w1.shield < 500, "fires by itself")
	eq(t.hp + near.hp + w1.hp + w1.shield, 1200.0 + 50.0 + 1400.0 - _mine_damage(t, near, w1), "125 and 40 round it", 0.1)
	ok(not s.cloaked, "seen while it reloads")
	give("quick_mines")
	run(0.1)
	ok(s.cloaked, "with Quick Claws it is not")
	eq(cast(s, "unburrow_mine"), "", "comes out")
	run(0.9)
	eq(s.kind, "snapmine", "in 0.7 s")
	cast(s, "burrow_mine")
	run(0.8)
	eq(s.kind, "snapmine_set", "three times as fast with Quick Claws")
	ok(s.cds[0] > 20.0, "digging in anew does not reload it")
	give("h_attack", 0, 3)
	var x := w.damage_of(s, s.d.w[0], t)
	eq(x, 125.0, "weapon upgrades do nothing for it")
	ok(not w.can_hit(s, foe("wound", 3, 6), s.d.w[0]), "not for structures")


func _mine_damage(t: Unit, near: Unit, w1: Unit) -> float:
	if t.hp < 1080.0: # the middle one was hit
		return 121.0 + (40.0 if near.hp < 50.0 else 0.0) + (65.0 if w1.shield < 500.0 else 0.0)
	if w1.shield < 400.0:
		return 160.0 + (36.0 if t.hp < 1200.0 else 0.0)
	return 50.0 + (36.0 if t.hp < 1200.0 else 0.0)


func t_howitzer() -> void:
	var h := mine("howitzer")
	eq(cast(h, "siege"), "", "sieges")
	run(2.9)
	eq(h.kind, "howitzer_set", "in 2.7 s")
	var t := foe("brute", 12)
	var close := foe("shambler", 12, 1.1)
	var edge := foe("shambler", 12, 2.0)
	var hug := foe("shambler", 1.5, 0)
	var friend := mine("archer", 12.8, 0, 1)
	friend.d = friend.d.duplicate()
	friend.d["armed"] = false
	tell(h, {"t": "attack", "u": t.id})
	run(0.2)
	eq(t.hp, 275.0 - 68.0, "70 to armored")
	eq(close.hp, 30.0, "half at 0.78")
	eq(edge.hp, 50.0, "none past 1.25", 0.01)
	eq(friend.hp, 45.0, "never friends")
	eq(hug.hp, 50.0, "nothing within 2")
	tell(h, {"t": "move", "p": MID + Vector2(-8, 0)})
	run(3)
	ok(h.pos.distance_to(MID) < 0.2, "does not move")
	ok(t.hp < 200.0, "and a walking order does not silence it")
	cast(h, "unsiege")
	tell(h, {"t": "move", "p": MID + Vector2(-3, 0)}, true)
	run(5)
	ok(h.kind == "howitzer" and h.pos.distance_to(MID + Vector2(-3, 0)) < 0.5, "drives on after it packs up")
	eq(w.damage_of(h, h.d.w[0], t), 25.0, "15 +10 armored")
	give("servos")
	cast(h, "siege")
	run(1.5)
	eq(h.kind, "howitzer_set", "Servos: twice as fast")


func t_siege_stunned() -> void:
	var h := mine("howitzer")
	cast(h, "siege")
	run(1)
	w.add_buff(h, "stun", 1.0)
	run(1.9)
	eq(h.kind, "howitzer", "a stun holds it up")
	run(1.2)
	eq(h.kind, "howitzer_set", "and then it goes on")


func t_lock_on() -> void:
	var r := mine("rover")
	var t := foe("hulk", 5)
	w.command(0, {"c": "auto", "units": [r.id], "a": "lock_on", "on": false})
	eq(cast(r, "lock_on", t), "", "locks")
	run(0.05)
	tell(r, {"t": "move", "p": MID + Vector2(-5, 0)})
	run(7)
	ok(t.hp < 1010.0 and t.hp > 985.0, "half of it after 7 s, also on the move, and nothing besides: %s" % t.hp)
	run(7.5)
	eq(t.hp, 800.0, "400 in 14 s", 12.0)
	run(5)
	t.hp = 1200.0
	r.pos = MID
	tell(r, {"t": "stop"})
	r.ab_cd.clear()
	eq(r.buff("locking"), false, "over")
	cast(r, "lock_on", t)
	run(1)
	t.pos.x += 14
	run(0.2)
	ok(not r.buff("locking"), "breaks past 14")


func t_lock_on_by_itself() -> void:
	var r := mine("rover")
	var t := foe("hulk", 5)
	run(2)
	ok(r.buff("locking"), "locks by itself")
	r.buffs.clear()
	r.ab_cd.clear()
	eq(w.command(0, {"c": "auto", "units": [r.id], "a": "lock_on", "on": false}), "", "can be told not to")
	eq(w.auto_of(r), {"lock_on": false}, "and says so")
	run(2)
	ok(not r.buff("locking") and t.hp < 1200.0, "then it only shoots")
	w.command(2, {"c": "auto", "units": [r.id], "a": "lock_on", "on": true})
	eq(w.auto_of(r).lock_on, false, "others cannot tell it")


func t_barrage() -> void:
	var u := mine("thunderer")
	u.d = u.d.duplicate()
	u.d["armed"] = false
	var t := foe("hulk", 6)
	cast(u, "barrage", t)
	run(2)
	ok(t.stunned, "stuns")
	run(2.5)
	eq(t.hp, 700.0, "500 damage", 0.5)
	run(0.5)
	ok(not t.stunned, "then lets go")
	eq(cast(u, "barrage", t), "Not ready yet", "once in 50 s")
	eq(cast(u, "barrage", mine("archer", 2, 2)), "Not ready yet", "no")
	u.ab_cd.clear()
	cast(u, "barrage", t)
	run(1)
	w.kill(t, null)
	run(0.2)
	ok(u.channel.is_empty(), "ends with the target")


func t_thunderer_weapons() -> void:
	var u := mine("thunderer")
	var a := foe("ghoul", 8)
	var b := foe("ghoul", 8, 0.9)
	tell(u, {"t": "attack", "u": a.id})
	run(1.2)
	eq(a.hp, 120.0 - 48.0, "4 rockets, 12 to light")
	eq(b.hp, 114.0, "6 round it")


func t_skyhawk() -> void:
	var s := mine("skyhawk")
	var g := foe("brute", 4)
	tell(s, {"t": "attack", "u": g.id})
	run(2)
	eq(g.hp, 275.0, "in the air it cannot hit the ground")
	tell(s, {"t": "stop"})
	s.pos = MID
	eq(cast(s, "land"), "", "lands")
	run(1.8)
	ok(s.kind == "skyhawk_set" and not s.air, "stands")
	tell(s, {"t": "attack", "u": g.id})
	run(1)
	ok(g.hp < 275.0, "and fights the ground")
	cast(s, "lift_off")
	run(1.8)
	ok(s.air, "up again")
	var f := foe("ghoul", 8.5)
	tell(s, {"t": "attack", "u": f.id})
	run(0.9)
	eq(f.hp, 100.0, "2 x 10 from 9 away")


func t_ambulance_heals() -> void:
	var m := mine("ambulance")
	var a := mine("sapper", 2)
	var other := mine("wolf", -2, 0, 1)
	var car := mine("buggy", 0, 2)
	a.hp = 50.0
	car.hp = 50.0
	run(3)
	eq(a.hp, 50.0 + 12.6 * 2.9, "12.6 a second", 5.0)
	ok(m.energy < 196.0 and m.energy > 185.0, "1 energy for 3 health")
	eq(car.hp, 50.0, "not machines")
	other.hp = 10.0
	a.hp = 125.0
	run(2)
	ok(other.hp > 25.0, "the other player's too")
	a.hp = 50.0
	other.hp = 35.0
	var two := mine("ambulance", 1, 1)
	run(2)
	ok(a.hp < 50.0 + 12.6 * 2.1, "two do not heal one at a time")
	w.command(0, {"c": "auto", "units": [m.id, two.id], "a": "heal", "on": false})
	a.hp = 50.0
	run(1)
	eq(a.hp, 50.0, "not if told not to")
	w.command(0, {"c": "auto", "units": [m.id, two.id], "a": "heal", "on": true})
	w.add_buff(m, "jam", 5)
	w.add_buff(two, "jam", 5)
	run(1)
	eq(a.hp, 50.0, "nor when jammed")


func t_transport() -> void:
	var m := mine("ambulance")
	var tank := mine("howitzer", 1)
	var others: Array = [mine("archer", 2), mine("archer", 2, 1), mine("sapper", 2, 2)]
	eq(cast(m, "load", tank), "", "takes a howitzer in")
	run(2)
	eq(tank.inside, m.id, "inside")
	for o: Unit in others:
		eq(tell(o, {"t": "board", "u": m.id}), "", "boards")
	run(4)
	eq(m.cargo.size(), 4, "4 + 1 + 1 + 2 fill it")
	eq(cast(m, "load", mine("archer", 1)), "Not a target for that", "full")
	eq(cast(m, "load", mine("archer", 1, 1, 1)), "Not a target for that", "nobody of another player")
	var f := foe("slinger", 3, 0, false)
	ok(not tank in w.near(m.pos, 1.0, 0) and not w.may_attack(f, tank), "who is inside is not there")
	w.kill(f, null)
	eq(tell(tank, {"t": "move", "p": MID}), "", "who is inside takes no orders")
	ok(tank.orders.is_empty(), "none")
	eq(cast(m, "unload", MID + Vector2(8, 0)), "", "carries them off")
	run(6)
	ok(m.cargo.is_empty() and tank.inside == 0 and tank.pos.distance_to(MID + Vector2(8, 0)) < 3.0, "and lets them out there")
	eq(cast(m, "unload", MID), "Nobody inside", "empty")
	cast(tank, "siege")
	run(3)
	eq(cast(m, "load", tank), "Not a target for that", "nobody dug in")
	cast(m, "load", others[0])
	run(3)
	eq(others[0].inside, m.id, "one more")
	w.kill(m, null)
	run(0.1)
	ok(others[0].hp <= 0.0, "who falls with it dies")


func t_let_out() -> void:
	var m := mine("ambulance")
	var us := [mine("archer", 1), mine("archer", 2), mine("sapper", 3)]
	for u: Unit in us:
		w.board(m, u)
	eq(w.command(0, {"c": "let_out", "b": m.id, "u": us[1].id}), "", "one is let out")
	ok(us[1].inside == 0 and us[1].pos.distance_to(m.pos) < 2.0, "and stands under it")
	eq(m.cargo, [us[0].id, us[2].id], "the others stay in")
	w.command(0, {"c": "let_out", "b": m.id, "u": us[1].id})
	w.command(1, {"c": "let_out", "b": m.id, "u": us[0].id})
	eq(m.cargo.size(), 2, "not one who is out, nor by another player")


func t_boost() -> void:
	var m := mine("ambulance")
	eq(cast(m, "boost"), "", "goes")
	run(0.1)
	eq(w.speed_of(m), 3.5 * 1.7, "+70%")
	run(3.1)
	eq(w.speed_of(m), 3.5, "for 3 s")
	eq(cast(m, "boost"), "Not ready yet", "once in 14 s")
	run(11)
	eq(cast(m, "boost"), "", "again")


func t_bomber() -> void:
	var b := mine("bomber")
	var far := foe("hulk", 14.5)
	var near := foe("hulk", 3)
	var house := foe("wound", 10, 3)
	var fly := foe("ghoul", 9)
	eq(cast(b, "defend", MID + Vector2(12, 0)), "", "is set")
	run(5)
	eq(b.kind, "bomber_set", "stands")
	ok(b.pos.x > MID.x + 0.7 and b.pos.x < MID.x + 1.8, "went only as near as 10: %s" % (b.pos.x - MID.x))
	run(2)
	ok(far.hp < 1200.0, "hits in the circle")
	eq(1200.0 - far.hp - 71.0 * roundf((1200.0 - far.hp) / 71.0), 0.0, "75 each, less armor", 0.1)
	eq(near.hp, 1200.0, "nobody outside")
	eq(house.hp, 1500.0, "no structures")
	eq(fly.hp, 120.0, "no flyers")
	cast(b, "undefend")
	run(1.4)
	eq(b.kind, "bomber", "free again")
	run(3)
	ok(fly.hp < 120.0, "hits flyers")
	eq(w.range_of(b, "defend"), 10.0, "10")
	give("big_guns")
	eq(w.range_of(b, "defend"), 12.0, "Long Barrels: +2")


func t_hacker() -> void:
	var h := mine("hacker")
	var t := foe("tank_train", 20)
	t.d["speed"] = 0.0
	eq(cast(h, "autogun", MID + Vector2(4, 0)), "", "drops a gun")
	run(2)
	var g: Unit = all("autogun")[0]
	ok(g.pos.distance_to(MID + Vector2(4, 0)) < 0.2, "there")
	give("h_attack", 0, 3)
	eq(w.damage_of(g, g.d.w[0], t), 18.0, "18, whatever the upgrades")
	run(9)
	ok(all("autogun").is_empty(), "for 10 s")
	var robot := mine("howitzer", 6, 0, 2)
	h.pos = MID
	eq(cast(h, "jam", robot), "", "jams")
	run(0.1)
	ok(robot.stunned, "cannot act")
	run(7.7)
	ok(robot.stunned, "8 s")
	run(0.4)
	ok(not robot.stunned, "then again")
	eq(cast(h, "jam", foe("brute", 3)), "Not a target for that", "no beasts")
	h.energy = 200.0
	eq(cast(h, "corrode", robot.pos), "", "corrodes")
	run(0.1)
	eq(w.armor_of(robot), 1.0 - 2.0, "-2 armor")
	var s := foe("warlord", 5, 5)
	w.add_buff(s, "corrode", 5)
	run(0.1)
	eq(w._through(s, 10.0, 1), 12.0, "shields too")
	run(21)
	eq(w.armor_of(robot), 1.0, "for 21 s")


func t_cruiser() -> void:
	var c := mine("cruiser")
	var t := foe("hulk", 5)
	tell(c, {"t": "move", "p": MID + Vector2(4, 4)})
	run(1)
	ok(t.hp < 1200.0 and c.moving, "fires while it moves")
	c.d = c.d.duplicate()
	c.d["armed"] = false
	t.hp = 1200.0
	cast(c, "yamato", t)
	run(1.9)
	eq(t.hp, 1200.0, "takes 2.1 s")
	run(0.4)
	eq(t.hp, 960.0, "240")
	eq(cast(c, "yamato", t), "Not ready yet", "once in 71 s")
	c.ab_cd.clear()
	cast(c, "yamato", t)
	run(1)
	w.kill(t, null)
	run(0.1)
	eq(w.cast_error(c, "yamato"), "", "a shot that never left is not lost")
	eq(cast(c, "jump", Vector2(90, 5)), "Not on the map", "not off the map")
	eq(cast(c, "jump", Vector2(8, 40)), "", "jumps")
	run(3.2)
	ok(c.pos.distance_to(Vector2(8, 40)) < 0.5, "is there after 3 s")
	run(3)
	ok(c.pos.distance_to(Vector2(8, 40)) < 0.5, "and stays")
	w.add_buff(c, "fungus_hold", 3, 0.0)
	c.ab_cd.clear()
	run(0.1)
	eq(cast(c, "jump", MID), "Cannot move now", "not when held")


func t_upgrades_count() -> void:
	var a := mine("archer")
	var s := mine("sapper")
	var h := mine("howitzer", 0, 3)
	var t := foe("brute", 4)
	give("h_attack", 0, 2)
	eq(w.damage_of(a, a.d.w[0], t), 8.0, "Archer +1 a level")
	eq(w.damage_of(s, s.d.w[0], t), 24.0, "Sapper +1, and +1 more to armored")
	eq(w.damage_of(h, h.d.w[0], t), 31.0, "Howitzer +2 and +1")
	eq(w.damage_of(mine("mechanic", 5, 5), Defs.UNITS.mechanic.w[0], t), 5.0, "Mechanics get nothing")
	give("h_armor", 0, 3)
	eq(w.armor_of(s), 4.0, "+1 armor a level")
	eq(w.damage_of(mine("archer", 9, 9, 1), a.d.w[0], t), 6.0, "the ally has his own")
