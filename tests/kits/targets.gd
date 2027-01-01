extends "res://tests/kits/bench.gd"
## Whom a unit shoots at: docs/sim.md, the table of that name. First what a player may tell his units to do to his own side.


func attack(u: Unit, t: Unit, queued := false) -> String:
	return tell(u, {"t": "attack", "u": t.id}, queued)


## Whom a unit has fired at since `from`, in turn, each once in a row.
func shot_at(u: Unit, from := 0) -> Array:
	var out: Array = []
	for e: Dictionary in heard.slice(from):
		if e.e == "fire" and e.u == u.id and (out.is_empty() or out[-1] != e.t):
			out.append(e.t)
	return out


## Stands there and does nothing, but is as dangerous as it was.
func meek(u: Unit) -> Unit:
	w.add_buff(u, "stun", 9999.0)
	return u


# --- one's own side, when told to ---

func t_kills_its_own() -> void:
	for owner in [0, 1]:
		var a := mine("archer", 0, owner * 8)
		var t := mine("thornblade", 7, owner * 8, owner)
		eq(attack(a, t), "", "can be told to")
		run(1.5)
		ok(t.hp + t.shield < 150.0, "walks up and shoots")
		tell(t, {"t": "move", "p": t.pos + Vector2(9, 0)})
		run(4)
		ok(a.pos.x > MID.x + 5.0, "goes after him")
		run(22)
		ok(t.hp <= 0.0 and w.unit(t.id) == null, "until he is dead")
		ok(a.orders.is_empty() and a.tgt == 0, "and stops")
		ok(t.tgt == 0 and count("die") == owner + 1, "he never shot back")
		ok(shot_at(t).is_empty(), "nor ran")
	eq(w.players[0].kills, 0, "no kills counted")
	eq(w.players[0].lost, 1, "but a loss")
	eq(w.players[1].lost, 1, "the ally's too")


func t_own_then_the_queue() -> void:
	var a := mine("archer")
	var b := still(mine("wolf", 4))
	var c := still(mine("wolf", 0, 4))
	attack(a, b)
	attack(a, c, true)
	tell(a, {"t": "move", "p": MID + Vector2(-5, 0)}, true)
	run(12)
	ok(b.hp <= 0.0 and c.hp <= 0.0, "one after the other")
	eq(shot_at(a), [b.id, c.id], "in turn")
	ok(a.pos.distance_to(MID + Vector2(-5, 0)) < 0.5, "then on with the queue")


func t_own_numbers() -> void:
	var s := mine("sapper")
	var h := still(mine("howitzer", 4))
	attack(s, h)
	run(0.8)
	eq(h.hp, 175.0 - 19.0, "bonus and armor count")
	tell(s, {"t": "stop"})
	var i := still(mine("ironbark", 0, 5, 1))
	attack(s, i)
	run(0.8)
	eq(i.extra, 80.0, "its barrier too")
	w.hurt(i, 80.0, s)
	w.hurt(i, 300.0, s)
	run(0.1)
	eq(w.unit(i.id), i, "the Gardener's guard as well")
	w.hurt(i, 300.0, s)
	run(0.1)
	eq(w.unit(i.id), null, "once")


func t_own_every_weapon() -> void:
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		for i in d.w.size():
			if d.has("rail") or d.has("needs_power") or d.w[i].has("units") and d.has("structure"):
				continue
			var air: bool = not "g" in d.w[i].t
			var u := mine(k)
			var t := still(mine("cruiser" if air else "thunderer", 0, 2.6, 1))
			var by := still(mine("cruiser" if air else "thunderer", 0.3, 3.6, 1))
			if d.w[i].min > 0.0:
				t.pos.y += 2
			if d.w[i].has("zone"):
				u.zone = t.pos
			u.home = u.pos
			w._facts(u)
			w._wane(u)
			eq(attack(u, t), "", "%s takes the order" % k)
			run(3)
			ok(t.hp < t.hp_max, "%s hurts who is meant" % k)
			eq(by.hp, by.hp_max, "%s spares who stands beside him" % k)
			for x: Unit in w.units.duplicate():
				if x.pos.distance_to(MID) < 20.0:
					w.gone(x)
			w.shots.clear()
			run(0.05)


func t_own_splash_hits_foes() -> void:
	var a := mine("howitzer_set")
	var t := still(mine("brute", 6, 0, 1))
	var f := foe("brute", 6, 0.3)
	attack(a, t)
	run(0.5)
	ok(t.hp < t.hp_max and f.hp < f.hp_max, "by its own rule")


func t_own_brood_turns_on_foes() -> void:
	var m := mine("moth")
	var t := still(mine("hulk", 8, 0, 1))
	attack(m, t)
	run(5)
	ok(t.hp < 1200.0 and not all("mothling").is_empty(), "")
	ok(all("mothling").all(func(b: Unit) -> bool: return b.tgt == 0 and b.orders.is_empty()), "what the shot leaves behind spares him")


func t_nobody_by_himself() -> void:
	var us: Array = []
	for k: String in ["archer", "howitzer", "bat", "cruiser", "rhino", "rover", "bulb", "elder_bloom"]:
		for owner in 2:
			us.append(mine(k, (us.size() % 4) * 2 - 4, us.size() / 4 * 2, owner))
	for k: String in ["guard_tower", "whip_worm", "pitcher_pit"]:
		us.append(w.spawn(k, 1, MID + Vector2(us.size() - 14, -4)))
	w.spawn("autogun", 0, MID + Vector2(0, -7))
	var bell := w.spawn("old_bell", 3, MID + Vector2(8.5, 0.5))
	run(1)
	var from := heard.size()
	for o: Dictionary in [{"t": "stop"}, {"t": "amove", "p": MID + Vector2(3, 3)}, {"t": "patrol", "p": MID}, {"t": "hold"}]:
		for u: Unit in us:
			tell(u, o)
		run(3)
	for u: Unit in us: # shot by their own, and by one who is ours for a while
		w.hurt(u, 1.0, us[0])
		w.hurt(u, 1.0, us[1])
	run(3)
	eq(heard.slice(from).filter(func(e: Dictionary) -> bool: return e.e == "fire").size(), 0, "not idle, not on the way, not when hit")
	eq(bell.hp, 5000.0, "nor what is nobody's")


func t_own_after_the_order() -> void:
	var a := mine("archer")
	var t := still(mine("howitzer", 3))
	attack(a, t)
	run(1)
	for o: Dictionary in [{"t": "stop"}, {"t": "hold"}, {"t": "amove", "p": MID + Vector2(1, 1)}]:
		tell(a, o)
		run(0.5)
		var hp := t.hp
		run(2)
		eq(t.hp, hp, "another order ends it: " + o.t)


func t_own_house() -> void:
	rich()
	var b := w.spawn("archer_range", 0, MID + Vector2(0.5, 0.5))
	w.recount()
	var had: float = w.players[0].supply
	var ore: float = w.players[0].ore
	ok(w.has_built(0, "archer_range"), "stands")
	for i in 3:
		eq(w.command(0, {"c": "train", "b": [b.id], "k": "archer"}), "", "trains")
	eq(w.players[0].ore, ore - 150.0, "paid")
	var us: Array = []
	for i in 10:
		us.append(mine("thunderer", -6 + i * 1.2, 7))
	eq(tell_all(us, {"t": "attack", "u": b.id}), "", "")
	run(12)
	ok(w.unit(b.id) == null and w.free_at(MID), "gone, and the ground is free")
	ok(not w.has_built(0, "archer_range"), "what needs it is locked")
	eq(w.players[0].ore, ore, "what was in the queue is paid back")
	eq(w.players[0].supply, had + 60.0, "its supply is free")


func t_own_pump_and_hall() -> void:
	field("marshal")
	var hall := w.spawn("citadel", 0, MID + Vector2(0.5, 0.5))
	var ore := w.spawn("ore", 3, MID + Vector2(8, 0.5))
	var man := mine("mechanic", 5)
	tell(man, {"t": "gather", "u": ore.id})
	run(6)
	var us: Array = []
	for i in 12:
		us.append(mine("thunderer", -7 + i * 1.2, 7))
	tell_all(us, {"t": "attack", "u": hall.id})
	run(15)
	eq(w.unit(hall.id), null, "the last hall falls")
	eq(w.state, "playing", "the game goes on while anything stands")
	ok(man.hp > 0.0 and man.orders.is_empty(), "who carried ore home stands idle")
	for c: Unit in all("cellar"):
		w.kill(c, us[0])
	run(1.1)
	eq(w.state, "lost", "with the last building it is lost, whoever did it")


func t_neutral_when_told() -> void:
	var bell := w.spawn("old_bell", 3, MID + Vector2(6.5, 0.5))
	var a := mine("howitzer")
	eq(attack(a, bell), "", "has health, can be shot")
	run(2)
	ok(bell.hp < 5000.0, "")
	bell.hp = 1.0
	run(2)
	eq(w.unit(bell.id), null, "and falls")
	ok(w.free_at(bell.pos), "")
	eq(attack(a, w.spawn("ore", 3, MID + Vector2(0, 6))), "Nothing to shoot at", "ore is no target")


func t_why_not() -> void:
	var a := mine("sapper")
	eq(attack(a, a), "Cannot attack itself", "")
	eq(attack(a, mine("bat", 2)), "Cannot hit flyers", "")
	eq(attack(mine("skyhawk"), mine("wolf", 2, 2)), "Only hits flyers", "")
	eq(attack(mine("burstpod"), mine("wolf", 2, 3)), "Has no weapon", "")
	eq(attack(mine("bomber_set"), w.spawn("cellar", 0, MID + Vector2(4, 4))), "Cannot hit structures", "")
	eq(attack(mine("howitzer_set"), mine("wolf", 1.5, 1)), "Too close", "")
	eq(attack(mine("howitzer_set"), mine("wolf", 25, 1)), "Out of range", "")
	eq(attack(w.spawn("whip_worm", 0, MID + Vector2(-8, 0)), mine("wolf", 20, 1)), "Out of range", "")
	var t := foe("brute", 4)
	w.add_buff(t, "stasis", 5.0)
	eq(attack(a, t), "Nothing can hurt it now", "")
	var h := foe("nightthorn", 5)
	run(0.5)
	eq(attack(a, h), "Cannot be seen", "")
	eq(a.orders, [], "and nothing is ordered")


func t_group_with_one_who_cannot() -> void:
	var a := mine("archer")
	var s := mine("sapper", -1)
	var fly := still(mine("bat", 6))
	eq(tell_all([a, s, fly], {"t": "attack", "u": fly.id}), "", "those who can do")
	run(1)
	ok(fly.hp < 120.0, "")
	ok(s.orders.is_empty() and s.pos.distance_to(MID + Vector2(-1, 0)) < 0.3 and fly.orders.is_empty(), "the others, and he himself, do nothing")


func t_casts_on_friends() -> void:
	var c := mine("cruiser")
	var t := still(mine("thunderer", 6, 0, 1))
	eq(cast(c, "yamato", t), "", "the Great Cannon")
	run(2.5)
	eq(t.hp, 160.0, "hits")
	var s := mine("sporecaller", 0, 4)
	eq(cast(s, "backfire", mine("marksman", 5, 4, 1)), "", "Backfire")
	var x := mine("sporecap", 0, 8)
	eq(cast(x, "dominate", t), "Not a target for that", "nobody takes over a friend")
	var r := mine("rover", 0, -4)
	eq(cast(r, "lock_on", t), "", "Lock On")
	run(3)
	ok(r.buff("locking") and t.hp < 160.0, "holds on")
	tell(r, {"t": "stop"})
	r.buffs.erase("locking")
	r.ab_cd.clear()
	attack(r, still(mine("hulk", 3, -6, 1)))
	run(2)
	ok(not r.buff("locking"), "but never by itself")


func t_from_a_safehouse() -> void:
	var b := w.spawn("safehouse", 0, MID + Vector2(0.5, 0.5))
	var t := still(mine("brute", 5, 0, 1))
	eq(attack(b, t), "Nobody inside to shoot", "")
	for i in 3:
		w.board(b, mine("archer", -3, i))
	run(0.2)
	eq(attack(b, t), "", "a Safehouse can be told")
	run(2)
	ok(t.hp < 275.0, "all inside shoot")
	tell(b, {"t": "stop"})
	run(0.2)
	var hp := t.hp
	run(1.5)
	eq(t.hp, hp, "until it is told to stop")


# --- whom a unit takes by itself ---

## Kinds of targets in the order in which one who stands there shoots at them.
func falls(u: Unit, seconds: float) -> Array:
	var out: Array = []
	for i in roundi(seconds * 20):
		run(0.05)
		for e: Dictionary in w.events:
			if e.e == "die":
				out.append(e.kind)
	return out


func tough(u: Unit, hp := 1e6) -> Unit:
	u.hp_max = hp
	u.hp = hp
	return u


func soft(u: Unit) -> Unit:
	u.hp = 1.0
	u.shield = 0.0
	u.shield_max = 0.0
	return u


func wall(from: Vector2, to: Vector2) -> void:
	w.block(Rect2i(Vector2i((MID + from).floor()), Vector2i((to - from).ceil())), true)


func t_who_comes_first() -> void:
	var a := mine("archer")
	tell(a, {"t": "hold"})
	soft(w.spawn("blight_hut", 2, MID + Vector2(-2.5, 0)))
	soft(meek(foe("blowfly", 2, 2, false)))
	soft(meek(foe("mechanic", 2, -1, false)))
	soft(meek(foe("blightwing", 3, 1, false)))
	soft(meek(foe("slinger", 5, 0, false)))
	soft(meek(foe("slinger", 4.5, -2, false)))
	eq(falls(a, 7), ["slinger", "slinger", "blightwing", "mechanic", "blowfly", "blight_hut"], "who can hurt it, who can hurt others, who can hurt nobody, houses; the nearest first")


func t_workers_that_fight() -> void:
	for what: Dictionary in [{"t": "hold"}, {"t": "amove", "p": MID + Vector2(3, 0)}]:
		var a := mine("archer")
		tell(a, {"t": "hold"})
		var m := foe("mechanic", 3, 0, false)
		tell(m, what)
		meek(m)
		w._enlist(m)
		var s := soft(meek(foe("slinger", 4.5, 0, false)))
		soft(m)
		eq(falls(a, 2), ["mechanic", "slinger"], "as soldiers: " + what.t)
		w.gone(a)
	var tank := tough(meek(foe("howitzer", 4.5, 2, false)))
	var r := soft(foe("mechanic", 3, 0, false))
	w.players[2].ore = 1000.0
	w.players[2].gas = 1000.0
	tell(r, {"t": "repair", "u": tank.id})
	tank.hp *= 0.5
	run(1)
	var b := mine("archer")
	tell(b, {"t": "hold"})
	run(1)
	ok(r.hp <= 0.0, "who mends counts like whom he mends")


func t_casters_and_healers() -> void:
	for k: String in ["sporecap", "hacker", "ambulance", "burstpod", "nest", "croc"]:
		var a := mine("archer")
		tell(a, {"t": "hold"})
		soft(meek(foe("slinger", 5, 0, false)))
		soft(meek(foe(k, 3, 0, false)))
		eq(falls(a, 1.5), [k, "slinger"], "as dangerous as who shoots: " + k)
		w.gone(a)


func t_towers_like_units() -> void:
	var a := tough(mine("archer"))
	tell(a, {"t": "hold"})
	soft(w.spawn("blight_spine", 2, MID + Vector2(4, 0)))
	soft(meek(foe("slinger", 5.5, 0, false)))
	soft(w.spawn("blight_hut", 2, MID + Vector2(0, 3)))
	eq(falls(a, 2.5), ["blight_spine", "slinger", "blight_hut"], "a tower that hits it is no house")
	var t := w.spawn("blight_spine", 2, MID + Vector2(3, 0))
	t.built = 0.5
	t.d = t.d.duplicate()
	t.d["time"] = 1e9
	soft(t)
	soft(meek(foe("blowfly", 5, 0, false)))
	eq(falls(a, 1.5), ["blowfly", "blight_spine"], "one that is not done is")


func t_safehouse_with_people() -> void:
	var a := tough(mine("archer"))
	tell(a, {"t": "hold"})
	var b := tough(w.spawn("safehouse", 2, MID + Vector2(3, 0)))
	var s := soft(meek(foe("blowfly", 5, 0, false)))
	run(1)
	eq(w.unit(s.id), null, "an empty one is a house")
	w.board(b, foe("archer", 4, 3, false))
	soft(meek(foe("slinger", 5.5, 0, false)))
	run(2)
	eq(a.tgt, b.id, "one with people in it is not")


func t_keeps_whom_it_shoots() -> void:
	for k: String in ["archer", "wolf", "howitzer", "cruiser"]:
		var u := mine(k)
		var t := tough(meek(foe("brute", 1.5 if k == "wolf" else 4.5, 0, false)))
		run(1)
		eq(u.tgt, t.id, k + " takes it")
		var from := heard.size()
		var nearer := tough(meek(foe("brute", -1.3 if k == "wolf" else 0, 0 if k == "wolf" else 2.2, false)))
		run(3)
		eq(shot_at(u, from), [t.id], k + " does not turn to who comes nearer")
		t.hp = 0.01
		run(2)
		eq(u.tgt, nearer.id, "but when it is dead")
		w.gone(nearer)
		w.gone(u)
		run(0.1)


func t_turns_to_danger() -> void:
	var u := tough(mine("archer"))
	var h := tough(w.spawn("blight_hut", 2, MID + Vector2(4, 0)))
	tell(u, {"t": "amove", "p": MID + Vector2(4, 3)})
	run(1.5)
	eq(u.tgt, h.id, "shoots at a house")
	var s := tough(meek(foe("slinger", -7, 0, false)))
	run(1.5)
	eq(u.tgt, s.id, "until somebody dangerous is near")


func t_takes_the_nearer_on_the_way() -> void:
	var u := mine("wolf")
	var far := tough(meek(foe("brute", 5, 0, false)))
	run(0.9)
	eq(u.tgt, far.id, "goes for one")
	var near := tough(meek(foe("brute", u.pos.x - MID.x, 1.6, false)))
	run(0.9)
	eq(u.tgt, near.id, "and takes who is nearer before it is there")


func t_idle_leash() -> void:
	var u := mine("archer")
	var out := tough(meek(foe("brute", 12.5, 0, false)))
	run(2)
	ok(u.pos.distance_to(MID) < 0.1, "stays when nobody is near")
	w.gone(out)
	var t := tough(foe("wolf", 9, 0, false)) # runs off, as fast as it can
	t.d = t.d.duplicate()
	t.d["speed"] = 3.15
	t.d["w"] = []
	t.d["armed"] = false
	tell(t, {"t": "move", "p": MID + Vector2(31, 0)})
	var most := 0.0
	for i in 200:
		run(0.05)
		most = maxf(most, u.pos.distance_to(MID))
	ok(most > 2.0 and most < 15.0, "follows a while (%.1f)" % most)
	ok(u.pos.distance_to(MID) < 1.0, "and comes back (%.1f)" % u.pos.distance_to(MID))


func t_leash_to_one_who_waits() -> void:
	var u := mine("archer")
	var t := tough(meek(foe("brute", 9, 0, false)))
	run(1)
	t.pos.x = MID.x + 16.5 # beyond the leash, but within its look from where it is by then
	u.pos.x = MID.x + 9.0
	u.stray = true
	run(4)
	ok(u.pos.distance_to(MID) < 1.0, "goes home and does not turn round on the way")


func t_walking_does_not_shoot() -> void:
	var a := mine("archer")
	var c := mine("rover", 0, -2)
	c.auto["lock_on"] = false
	var t := tough(meek(foe("brute", 4, 1, false)))
	tell_all([a, c], {"t": "move", "p": MID + Vector2(9, 0)})
	run(1.5)
	ok(shot_at(a).is_empty(), "a walk is a walk")
	eq(shot_at(c), [t.id], "but for who shoots on the move")
	run(3)
	ok(c.pos.x > MID.x + 7.0, "without stopping")


func t_attack_walk() -> void:
	var a := mine("archer")
	var t := soft(meek(foe("slinger", 6, 3, false)))
	tell(a, {"t": "amove", "p": MID + Vector2(12, 0)})
	run(8)
	ok(t.hp <= 0.0 and a.pos.distance_to(MID + Vector2(12, 0)) < 0.5, "kills who is near, then goes on")
	var f := tough(foe("runner", 17, 0, false))
	f.d = f.d.duplicate()
	f.d["w"] = []
	f.d["armed"] = false
	tell(a, {"t": "amove", "p": MID + Vector2(12, 12)})
	tell(f, {"t": "move", "p": MID + Vector2(30, -28)})
	run(13)
	ok(a.pos.distance_to(MID + Vector2(12, 12)) < 0.5, "lets go of who runs off")


func t_hold_and_two_weapons() -> void:
	var t := mine("thunderer")
	tell(t, {"t": "hold"})
	var g := tough(meek(foe("brute", 9.5, 0, false)))
	var f := tough(meek(foe("ghoul", 0, 10.5, false)))
	run(2)
	eq(shot_at(t), [f.id], "what the other gun reaches, though somebody is nearer")
	ok(t.pos == MID, "without a step")
	g.pos.x -= 2.0
	f.pos.y += 2.0
	run(2)
	eq(t.tgt, g.id, "and turns when it can")


func t_patrol_fights() -> void:
	var a := mine("archer")
	tell(a, {"t": "patrol", "p": MID + Vector2(6, 0)})
	var t := soft(meek(foe("slinger", 6, 6, false)))
	run(5)
	ok(t.hp <= 0.0, "who is near its way")
	run(5)
	ok(a.orders[0].t == "patrol" and absf(a.pos.y - MID.y) < 1.5, "and goes on")


func t_answers_fire() -> void:
	var a := tough(mine("archer"))
	var t := tough(foe("howitzer_set", 13, 0, false))
	t.orders = [{"t": "attack", "u": a.id}]
	run(5)
	eq(a.tgt, t.id, "goes for who shoots from afar")
	var z := mine("wolf", 0, 20)
	w.hurt(z, 1.0, foe("ghoul", 2, 20))
	run(0.3)
	eq(z.tgt, 0, "not for whom it cannot bite")


func t_reach() -> void:
	# both bodies count, and a house to its edge, at the corner too
	var a := mine("archer")
	tell(a, {"t": "hold"})
	var near := tough(meek(foe("hulk", 5.0 + 0.375 + 1.5, 0, false)))
	run(1)
	eq(a.tgt, near.id, "5 from skin to skin")
	w.gone(near)
	var far := tough(meek(foe("hulk", 5.1 + 0.375 + 1.5, 0, false)))
	run(0.5)
	eq(a.tgt, 0, "no further")
	w.gone(far)
	var h := tough(w.spawn("blight_hall", 2, MID + Vector2(1, 1) * (2.5 + 3.7)))
	a.pos = h.pos - Vector2(1, 1) * (2.5 + 3.7)
	run(0.5)
	eq(a.tgt, h.id, "a great house over its corner")


func t_set_forms() -> void:
	var h := mine("howitzer_set")
	var close := tough(meek(foe("brute", 2.5, 0, false)))
	run(1)
	eq(h.tgt, 0, "nobody under its barrel")
	var t := tough(meek(foe("brute", 12, 0, false)))
	run(1)
	eq(h.tgt, t.id, "somebody further off")
	t.pos = MID + Vector2(0, 2.0)
	run(3)
	eq(shot_at(h), [t.id], "not when he comes too near")
	w.gone(h)
	var b := mine("bomber_set", -14)
	b.zone = MID + Vector2(-20, 0)
	var out := tough(meek(foe("brute", -14, 4, false)))
	run(1)
	eq(b.tgt, 0, "one in its circle only")
	var into := tough(meek(foe("brute", -22, 0, false)))
	run(1)
	eq(b.tgt, into.id, "")
	ok(out.hp == out.hp_max, "")


func t_ground_and_air() -> void:
	var s := mine("sapper")
	var k := mine("skyhawk", 0, 3)
	var g := tough(meek(foe("brute", 5, 0, false)))
	var f := tough(meek(foe("ghoul", 3, 1, false)))
	run(3)
	eq(shot_at(s), [g.id], "the one")
	eq(shot_at(k), [f.id], "the other")
	w.gone(f)
	w.add_buff(g, "lift", 9.0, 1.0, 0)
	g.buffs["lift"]["by"] = 0
	g.lifted = true
	ok(w.weapon_for(s, g) < 0 and w.weapon_for(k, g) >= 0, "who is lifted is a flyer")


func t_who_is_no_target() -> void:
	var a := mine("archer")
	tell(a, {"t": "hold"})
	var cloaked := foe("nightthorn", 3, 0, false)
	meek(cloaked)
	meek(foe("snapper_set", 3, 2, false))
	meek(foe("changeling", 2, 0, false))
	w.add_buff(foe("slinger", 3, -2), "stasis", 99.0)
	var host := foe("ambulance", 20)
	w.board(host, foe("slinger", 2, 2))
	run(2)
	eq(a.tgt, 0, "the cloaked, the dug in, spies, whom nothing hurts, who is inside")
	w.add_buff(cloaked, "shown", 1.5)
	run(1)
	eq(a.tgt, cloaked.id, "seen, he is one")
	run(1.5)
	eq(a.tgt, 0, "and hidden again no more")
	eq(tell(a, {"t": "attack", "u": cloaked.id}), "Cannot be seen", "")


func t_copies_are_taken_for_real() -> void:
	var a := mine("archer")
	tell(a, {"t": "hold"})
	var real := tough(meek(foe("slinger", 3, 0, false)))
	var copy := tough(meek(foe("slinger", 3.3, 1, false)))
	copy.mirage = true
	run(1)
	eq(a.tgt, real.id, "the nearer one")


func t_the_dying() -> void:
	var us: Array = []
	for i in 6:
		us.append(mine("archer", 0, i * 0.8 - 2))
		tell(us[i], {"t": "hold"})
	var a := tough(meek(foe("slinger", 3, 0, false)), 30.0)
	var b := tough(meek(foe("slinger", 4.2, 0, false)))
	run(2)
	ok(a.hp <= 0.0 and b.hp < b.hp_max, "")
	ok(us.all(func(u: Unit) -> bool: return u.tgt == b.id), "all go on to the next at once")
	var n := heard.filter(func(e: Dictionary) -> bool: return e.e == "fire" and e.t == a.id).size()
	ok(n <= 12, "few shots are lost (%d)" % n)


func t_told_wins() -> void:
	var a := tough(mine("archer"))
	var h := tough(w.spawn("blight_hut", 2, MID + Vector2(5, 0)))
	meek(foe("slinger", 2, 2, false))
	tell(a, {"t": "attack", "u": h.id})
	w.hurt(a, 1.0, foe("slinger", 3, -3))
	run(3)
	eq(shot_at(a), [h.id], "whom it is told, whoever else is there")


func t_told_and_out_of_sight() -> void:
	w.zones.clear() # the eye over the field
	var a := mine("archer")
	var t := foe("slinger", 7, 0)
	run(0.5)
	tell(a, {"t": "attack", "u": t.id})
	tell(a, {"t": "move", "p": MID + Vector2(0, 5)}, true)
	run(0.2)
	t.pos = MID + Vector2(28, 0)
	run(2)
	ok(a.pos.x > MID.x + 4.0, "goes where he was last seen")
	run(8)
	ok(a.pos.distance_to(MID + Vector2(0, 5)) < 0.5, "and then on with the queue")


func t_melee_that_cannot_reach() -> void:
	# one foe stands in a ring of ours; the wolf outside takes another
	var t := tough(meek(foe("slinger", 0, 0, false)))
	for i in 7:
		var b := still(mine("howitzer_set"))
		b.pos = MID + Vector2.from_angle(TAU * i / 7) * 2.05
		b.home = b.pos
		tell(b, {"t": "hold"})
	var z := mine("wolf", 4)
	var other := tough(meek(foe("slinger", 5.0, 4.0, false)))
	tell(z, {"t": "amove", "p": MID})
	run(6)
	ok(other.hp < other.hp_max, "goes for somebody it can get at")


func t_no_way_to_it() -> void:
	wall(Vector2(6, -3), Vector2(12, -2))
	wall(Vector2(6, 2), Vector2(12, 3))
	wall(Vector2(6, -3), Vector2(7, 3))
	wall(Vector2(11, -3), Vector2(12, 3))
	tough(meek(foe("slinger", 9, 0, false)))
	var z := mine("wolf")
	tell(z, {"t": "amove", "p": MID + Vector2(0, 12)})
	run(14)
	ok(z.pos.distance_to(MID + Vector2(0, 12)) < 1.0, "does not stand before the wall for ever")
	var i := mine("wolf", 3)
	run(6)
	ok(i.pos.distance_to(MID + Vector2(3, 0)) < 3.6, "")


func t_puffers() -> void:
	var p := mine("puffer")
	var h := w.spawn("blight_hut", 2, MID + Vector2(3.5, 0.5))
	run(1)
	ok(p.hp > 0.0 and p.pos == MID, "idle, it waits")
	tell(p, {"t": "amove", "p": MID + Vector2(0, 8)})
	run(4)
	ok(p.hp > 0.0 and h.hp == h.hp_max, "on the way it spares houses")
	tell(p, {"t": "attack", "u": h.id})
	run(5)
	ok(p.hp <= 0.0 and h.hp < h.hp_max, "but when told")


func t_healer_goes_to_the_hurt() -> void:
	var m := mine("ambulance")
	var a := still(mine("archer", 8))
	a.hp = 20.0
	var tank := mine("howitzer", 2)
	tank.hp = 20.0
	run(6)
	eq(a.hp, 45.0, "flies over and mends him")
	eq(tank.hp, 20.0, "no machines")
	run(4)
	ok(m.pos.distance_to(MID) < 1.0, "and back")
	m.auto["heal"] = false
	a.hp = 20.0
	run(3)
	ok(m.pos.distance_to(MID) < 1.0 and a.hp == 20.0, "not if told not to")


func t_claws_reach_houses() -> void:
	var never: Array = []
	for kind: String in ["cellar", "blight_hut", "blight_hall"]:
		for i in 12:
			var h := w.spawn(kind, 2, w.on_grid(kind, MID))
			var us: Array = []
			for k: String in ["wolf", "mechanic", "puffer"]:
				var u := mine(k)
				u.pos = h.pos + Vector2.from_angle(TAU * i / 12 + us.size() * 0.2) * 6.0
				us.append(u)
				tell(u, {"t": "attack", "u": h.id})
			var from := heard.size()
			run(3)
			for u: Unit in us:
				if shot_at(u, from).is_empty():
					never.append([kind, u.kind, i])
				w.gone(u)
			w.kill(h, null)
			run(0.1)
	eq(never, [], "from every side")


func t_high_ground() -> void:
	w.zones.clear()
	for y in 64: # the east is high, with a ramp up to it
		for x in range(36, 64):
			w.land[x + y * 64] = w.RAMP if x < 39 and y > 50 else w.HIGH
	w._heights()
	var a := mine("archer", 1)
	tell(a, {"t": "hold"})
	var t := tough(meek(foe("slinger", 5.5, 0, false)))
	run(1)
	eq(a.tgt, 0, "nobody sees up")
	eq(tell(a, {"t": "attack", "u": t.id}), "Cannot be seen", "")
	ok(w.seen_at(MID + Vector2(3, 0)) and not w.seen_at(MID + Vector2(7, 0)), "but on one's own level")
	var eye := mine("watchpod", 0, 3)
	run(1)
	eq(a.tgt, t.id, "with a flyer near they shoot")
	w.gone(eye)
	run(1)
	eq(a.tgt, 0, "and not when it is gone")
	w.gone(a)
	var top := mine("archer", 9)
	tell(top, {"t": "hold"})
	w.gone(t)
	var low := tough(meek(foe("slinger", 3.5, 0, false)))
	run(1)
	eq(top.tgt, low.id, "from above one sees down")
	w.gone(top)
	w.gone(low)
	var r := mine("archer", 5.5, 22)
	low = tough(meek(foe("slinger", 9.5, 22, false)))
	tell(r, {"t": "hold"})
	run(1)
	eq(r.tgt, low.id, "and up from a ramp")
	w.gone(low)
	w.gone(r)
	var v := tough(mine("archer", 1))
	tell(v, {"t": "hold"})
	var h := tough(foe("slinger", 5.5, 0, false))
	run(2)
	ok(h.hp < h.hp_max, "who fires from above shows himself")


# --- help, and stepping away ---

func t_call_for_help() -> void:
	var hit := still(mine("brute")) # cannot answer itself
	hit.d["speed"] = 0.0
	var helper := mine("archer", -4)
	var ally := mine("archer", -4, 2, 1)
	var far := mine("archer", -9.5)
	var holds := mine("archer", -3, -2)
	tell(holds, {"t": "hold"})
	var man := mine("mechanic", -3, 3)
	var bites_ground := mine("sapper", -3, 1)
	var bat := tough(foe("storm_lotus", 9.9, 0, false)) # shoots from beyond their look
	bat.orders = [{"t": "attack", "u": hit.id}]
	run(4.5)
	eq(helper.tgt, bat.id, "an idle friend goes for him")
	eq(ally.tgt, bat.id, "the ally's too")
	ok(far.pos.distance_to(MID + Vector2(-9.5, 0)) < 0.1, "not one out of earshot")
	ok(holds.pos.distance_to(MID + Vector2(-3, -2)) < 0.1, "nor one that holds")
	ok(man.pos.distance_to(MID + Vector2(-3, 3)) < 0.1, "nor a worker")
	ok(bites_ground.tgt == 0 and bites_ground.pos.distance_to(MID + Vector2(-3, 1)) < 0.6, "nor who cannot hurt him")
	w.gone(bat)
	run(8)
	ok(helper.pos.distance_to(MID + Vector2(-4, 0)) < 1.2, "and comes home (%.1f)" % helper.pos.distance_to(MID + Vector2(-4, 0)))


func t_no_help_against_friends() -> void:
	var hit := still(mine("hulk"))
	var us := [mine("archer", -2, 2), mine("archer", -2, 3, 1)]
	var bad := mine("archer", 4)
	attack(bad, hit)
	run(3)
	ok(hit.hp < hit.hp_max and us.all(func(u: Unit) -> bool: return u.tgt == 0 and shot_at(u).is_empty()), "nobody joins in")
	ok(hit.pos.distance_to(MID) < 0.1, "and the one who is hit stays")


func t_no_help_too_far_from_home() -> void:
	var hit := still(mine("hulk", 5))
	hit.d["speed"] = 0.0
	var helper := mine("archer")
	var t := tough(foe("howitzer_set", 17.5, 0, false))
	t.orders = [{"t": "attack", "u": hit.id}]
	run(4)
	ok(hit.hp < hit.hp_max and helper.pos.distance_to(MID) < 0.1, "a foe beyond the leash is let be")


func t_steps_away() -> void:
	var fly := tough(mine("blowfly"))
	var idler := tough(mine("mechanic", 0, 8))
	var digs := tough(mine("mechanic", 0, -8))
	tell(digs, {"t": "hold"})
	var t := foe("slinger", 4, 0)
	for u: Unit in [fly, idler, digs]:
		w.hurt(u, 1.0, t)
	run(0.1)
	eq(fly.orders[0].t if not fly.orders.is_empty() else "", "flee", "who has no weapon moves")
	run(3)
	ok(fly.pos.x < MID.x - 1.0 and fly.pos.distance_to(MID) < 4.5 and fly.orders.is_empty(), "a little, away from him")
	ok(idler.pos.distance_to(MID + Vector2(0, 8)) > 1.5, "an idle worker too")
	ok(digs.pos.distance_to(MID + Vector2(0, -8)) < 0.1, "not one with an order")
	var at := fly.pos
	w.hurt(fly, 1.0, mine("archer", 0, 3))
	run(1)
	ok(fly.pos.distance_to(at) < 0.1, "nor one hit by his own side")


# --- turrets ---

func t_turret_turns() -> void:
	for k: String in ["howitzer", "thunderer", "rover", "buggy", "ironbark", "sun_reed"]:
		var u := mine(k)
		u.auto["lock_on"] = false
		tell(u, {"t": "hold"})
		run(0.5)
		var t := tough(meek(foe("brute", -4.5, 0, false))) # right behind it
		var body := u.face
		var first := 0.0
		for i in 60:
			run(0.05)
			if u.fire_tick > 0:
				first = absf(angle_difference(w.aim_of(u), PI))
				break
		ok(u.fire_tick > 0 and first <= 0.21, k + " fires when its turret bears")
		ok(absf(angle_difference(u.face, body)) < 0.01, k + " keeps its body as it stands")
		eq(u.tgt, t.id, "")
		w.gone(t)
		run(1.5)
		eq(w.aim_of(u), u.face, k + " looks forward again")
		w.gone(u)
	var a := mine("howitzer")
	tell(a, {"t": "hold"})
	run(0.5)
	tough(meek(foe("brute", -4.5, 0, false)))
	var took := 0
	while a.fire_tick < 0 and took < 40:
		run(0.05)
		took += 1 if w.aim_of(a) != a.face else 0
	ok(took >= 7 and took <= 12, "half a turn takes half a second (%d ticks)" % took)


func t_turret_while_walking() -> void:
	var c := mine("rover")
	c.auto["lock_on"] = false
	var t := tough(meek(foe("brute", 1, 4, false)))
	tell(c, {"t": "move", "p": MID + Vector2(12, 0)})
	run(1.5)
	ok(c.moving and absf(c.face) < 0.3, "its body looks where it goes")
	eq(shot_at(c), [t.id], "it shoots")
	ok(absf(angle_difference(w.aim_of(c), (t.pos - c.pos).angle())) < 0.5, "its turret looks at whom it shoots")
	var h := mine("howitzer", 0, -6)
	tough(meek(foe("brute", 2, -9, false)))
	tell(h, {"t": "move", "p": MID + Vector2(12, -6)})
	run(2)
	ok(shot_at(h).is_empty(), "a Howitzer does not shoot while it drives")


func t_turret_of_a_tower() -> void:
	var g := w.spawn("guard_tower", 0, MID)
	var f := tough(meek(foe("ghoul", -4, 0, false)))
	run(1.5)
	ok(f.hp < f.hp_max and absf(angle_difference(w.aim_of(g), PI)) < 0.21, "turns to whom it shoots")
	w.gone(f)
	run(1)
	ok(absf(angle_difference(w.aim_of(g), PI)) < 0.21, "and stays so")
