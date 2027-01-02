extends "res://tests/kits/bench.gd"
## Camps: sim/camps.gd, data/camps.json.

const Camps := preload("res://sim/camps.gd")


func camp(kind: String) -> Dictionary:
	var c := w.add_camp(kind, MID)
	run(0.5)
	return c


func them(kind: String, n: int, at: Vector2) -> Array:
	var out: Array = []
	for i in n:
		out.append(mine(kind, at.x + i % 6, at.y + i / 6))
	return out


func t_they_mind_nobody() -> void:
	var c := camp("bull")
	var a := them("archer", 6, Vector2(-13, 0))
	run(4)
	eq(c.state, Camps.ASLEEP, "nobody near, nobody cares")
	eq(w.players[0].kills, 0, "and ours leave them alone too, close as they are")
	ok(all("moor_bull")[0].hp == all("moor_bull")[0].hp_max, "not a scratch")
	tell(a[0], {"t": "attack", "u": all("moor_bull")[0].id})
	run(3)
	ok(heard.any(func(e: Dictionary) -> bool: return e.e == "roused"), "one shot wakes the whole camp")


func t_who_comes_near_is_let_be() -> void:
	var c := camp("bull")
	var a := mine("archer", 0, 12)
	tell(a, {"t": "move", "p": MID + Vector2(0, 1)})
	run(8)
	ok(a.pos.distance_to(MID) < 3.0 and c.state == Camps.ASLEEP and a.hp == a.hp_max, "he stands among them and nothing happens")
	# an attack-move that only passes, right through the camp
	var us := them("archer", 6, Vector2(-15, 0))
	tell_all(us, {"t": "amove", "p": MID + Vector2(18, 0)})
	run(14)
	ok(us[0].pos.x > MID.x + 14.0 and c.state == Camps.ASLEEP and w.players[0].kills == 0, "who attacks on his way to somewhere else passes by")
	run(4)
	ok(all("moor_bull")[0].pos.distance_to(c.posts[all("moor_bull")[0].id]) < 1.2, "who was shoved steps back to his place")


func t_sent_at_the_camp() -> void:
	var c := camp("bull")
	var us := them("archer", 6, Vector2(-15, 0))
	tell_all(us, {"t": "amove", "p": MID + Vector2(2, 2)})
	run(5)
	ok(c.state == Camps.ANGRY and w._of_camp(c).any(func(u: Unit) -> bool: return u.hp < u.hp_max), "an attack-move whose goal lies in the camp attacks it")


func t_unarmed_wake_nobody() -> void:
	var c := camp("bull")
	var m := mine("mechanic", 0, 12)
	tell(m, {"t": "amove", "p": MID})
	run(8)
	ok(m.pos.distance_to(MID) < 3.0 and c.state == Camps.ASLEEP and m.hp == m.hp_max, "who has no weapon only walks there")


func t_spells_wake_them() -> void:
	for a: String in ["abduct", "corrode", "dominate"]:
		field()
		var c := camp("bull")
		var who: String = {"abduct": "mosquito", "corrode": "hacker", "dominate": "sporecap"}[a]
		var u := tough_one(mine(who, 0, 9))
		u.energy = 200.0
		var wolf: Unit = all("moor_wolf")[2]
		eq(cast(u, a, wolf if a != "corrode" else MID), "", a)
		run(3)
		eq(c.state, Camps.ANGRY, a + " wakes them, without a wound")


func t_go_home() -> void:
	var c := camp("bull")
	var a := tough_one(mine("raider", 0, 9))
	tell(a, {"t": "attack", "u": all("moor_bull")[0].id})
	run(2.5)
	eq(c.state, Camps.ANGRY, "awake")
	var bull: Unit = all("moor_bull")[0]
	bull.hp = 200.0
	tell(a, {"t": "move", "p": MID + Vector2(0, 30)})
	wait_for(c, Camps.ASLEEP)
	eq(c.state, Camps.ASLEEP, "back to sleep when he is gone")
	ok(bull.pos.distance_to(c.posts[bull.id]) < 2.0, "at their places")
	ok(bull.hp < 200.0 + bull.hp_max * 0.03, "with the wounds he had")
	run(5)
	var was := bull.hp
	run(10)
	ok(absf(bull.hp - was - bull.hp_max * 0.1) < bull.hp_max * 0.011, "a hundredth a second: %.0f of %.0f in ten" % [bull.hp - was, bull.hp_max])
	w.hurt(bull, 50.0, null)
	was = bull.hp
	eq(c.state, Camps.ASLEEP, "asleep until the camp's turn")
	run(3)
	ok(bull.hp <= was, "a hit stops it")
	run(120)
	eq(bull.hp, bull.hp_max, "whole in the end")


func wait_for(c: Dictionary, state: int) -> void:
	for i in 300:
		if c.state == state:
			return
		run(0.1)


func t_hit_on_the_way_home() -> void:
	var c := camp("bull")
	var a := tough_one(mine("raider", 0, 9))
	tell(a, {"t": "attack", "u": all("moor_bull")[0].id})
	run(2.5)
	tell(a, {"t": "move", "p": MID + Vector2(0, 30)})
	wait_for(c, Camps.GOING_HOME)
	eq(c.state, Camps.GOING_HOME, "he lets go")
	var bull: Unit = all("moor_bull")[0]
	bull.hp = 300.0
	run(0.7)
	eq(c.state, Camps.GOING_HOME, "and walks")
	var b := post(mine("archer", bull.pos.x - MID.x, bull.pos.y - MID.y + 5))
	w.hurt(bull, 10.0, b)
	run(0.3)
	ok(c.state == Camps.ANGRY and not bull.tame, "hit on the way he turns round")
	ok(bull.hp < 300.0, "with the health he has")
	run(4)
	ok(b.hp < b.hp_max, "and fights")


func t_go_home_smoothly() -> void:
	# lured off to one side: they take whichever place of their kind is near, shove nobody, and look outward
	for kind: String in ["bull", "hexer"]:
		for d in 2:
			field()
			var c := w.add_camp(kind, MID)
			run(0.5)
			var way := Vector2.from_angle(d * 2.4 + 0.2)
			var a := tough_one(mine("raider", way.x * 4, way.y * 4))
			tell(a, {"t": "move", "p": MID + way * 12.0})
			run(1.5)
			tell(a, {"t": "move", "p": MID + way * 30.0})
			for i in 300:
				if c.state == Camps.GOING_HOME:
					break
				run(0.05)
			var us: Array = w._of_camp(c)
			var deep := 0.0
			for i in 100:
				run(0.05)
				for u: Unit in us:
					for o: Unit in us:
						if o.id > u.id:
							deep = maxf(deep, 1.0 - u.pos.distance_to(o.pos) / (u.r + o.r))
			var name := "%s %d: " % [kind, d]
			eq(c.state, Camps.ASLEEP, name + "asleep five seconds later")
			ok(deep < 0.3, name + "nobody walks through another: %.2f" % deep)
			ok(us.all(func(u: Unit) -> bool: return u.pos.distance_to(c.posts[u.id]) < 0.7 and not u.moving), name + "each stands at a place")
			ok(us.all(func(u: Unit) -> bool: return c.posts[u.id].distance_to(MID) < 0.8 or Vector2.from_angle(u.face).dot((c.posts[u.id] - MID).normalized()) > 0.7), name + "and looks outward")


## Stands where it is put, whatever hits it.
func post(u: Unit) -> Unit:
	tough_one(still(u))
	tell(u, {"t": "hold"})
	return u


func tough_one(u: Unit) -> Unit:
	u.hp_max = 5000.0
	u.hp = 5000.0
	return u


func t_pays_both_and_comes_back() -> void:
	w.players[0].ore = 0.0
	w.players[1].ore = 0.0
	var c := camp("bull")
	for u: Unit in all("moor_bull") + all("moor_wolf"):
		w.kill(u, null)
	run(0.5)
	eq(c.state, Camps.CLEARED, "cleared")
	eq(w.players[0].ore, 100.0, "paid at once")
	eq(w.players[1].ore, 100.0, "and the ally as much")
	var a := mine("archer", 0, 3)
	run(float(c.d.back) + 2.0)
	eq(c.state, Camps.CLEARED, "nobody comes back while one stands there")
	w.gone(a)
	run(1.5)
	eq(c.state, Camps.ASLEEP, "then they do")
	ok(all("moor_bull")[0].hp_max > 420.0, "a little stronger")


func t_slam() -> void:
	camp("bull")
	for u: Unit in all("moor_wolf"):
		w.gone(u)
	var a := post(mine("archer", 0, 4))
	w._rouse(w.camps[0])
	for i in 100:
		run(0.1)
		if count("cast") > 0:
			break
	eq(w.zones.filter(func(z: Dictionary) -> bool: return z.k == "slam").size(), 1, "the circle shows")
	var hp := a.hp
	a.pos += Vector2(3.5, 3.5)
	a.home = a.pos
	run(1.5)
	eq(count("boom"), 1, "he slams")
	eq(a.hp, hp, "who stepped out is not hurt")
	a.pos = MID + Vector2(0, 4)
	a.home = a.pos
	heard.clear()
	for i in 150:
		tell(a, {"t": "hold"})
		run(0.1)
		if count("boom") > 0:
			break
	ok(a.hp <= hp - 40.0, "who stands in it is")


func t_call_is_broken() -> void:
	var c := camp("hexer")
	for u: Unit in all("bog_imp") + all("moor_wolf"):
		w.gone(u)
	var h: Unit = all("bog_hexer")[0]
	tough_one(h)
	post(mine("archer", 0, 4))
	w._rouse(w.camps[0])
	run(4)
	ok(not h.channel.is_empty(), "he calls")
	run(4.2)
	eq(all("runner").size(), 3, "left alone, three come")
	eq(c.ids.size(), 9, "and belong to the camp")
	run(12)
	ok(not h.channel.is_empty(), "again")
	w.hurt(h, 130.0, all("archer")[0])
	run(0.2)
	ok(h.channel.is_empty() and h.stunned, "a hard blow breaks it off, and he staggers")
	run(4)
	eq(all("runner").size(), 3, "nobody came")


func t_brothers() -> void:
	camp("brothers")
	var b: Array = all("stone_brother")
	var a := post(mine("archer", 0, 4))
	w._rouse(w.camps[0])
	run(1)
	ok(b.all(func(u: Unit) -> bool: return u.buff("bond")), "side by side")
	var hp: float = b[0].hp
	w.hurt(b[0], 100.0, a)
	eq(hp - b[0].hp, 35.0, "a third gets through", 0.1)
	b[0].pos += Vector2(-9, 0)
	run(0.6)
	hp = b[0].hp
	w.hurt(b[0], 100.0, a)
	eq(hp - b[0].hp, 100.0, "pulled apart, all of it", 0.1)


func t_node() -> void:
	var c := camp("brothers")
	var gas: float = w.players[1].gas
	mine("archer", 12, 12)
	eq(w.place_error(0, "oil_pump", w._vents.keys()[0]), "Its guards hold it", "nobody builds on it himself")
	for u: Unit in all("stone_brother"):
		w.kill(u, null)
	run(24)
	var pump: Unit = w.unit(c.pump)
	ok(pump != null and pump.built >= 1.0 and pump.owner == 0, "a pump rises for who cleared it")
	run(10)
	eq(w.players[1].gas - gas, 200.0 + 2.7 * 12.0, "and pays both", 5.0)
	ok(w.near_base(0, "guard_tower", pump.pos + Vector2(4, 0)), "one may build beside it")
	run(140)
	eq(count("stirs"), 1, "a warning before they come back")
	run(20)
	eq(c.state, Camps.ANGRY, "they come for the pump")
	run(40)
	ok(w.unit(pump.id) == null and c.pump == 0, "and tear it down if nobody holds it")
	ok(all("vent").size() == 1 and all("vent")[0].tag == "node", "the vent is there for the next time")
	eq(count("lost_node"), 1, "told")


func t_dominated_is_not_gone() -> void:
	var c := camp("bull")
	var wolves := all("moor_wolf")
	for u: Unit in wolves.slice(1) + all("moor_bull"):
		w.gone(u)
	var s := mine("sporecap", 0, 9)
	eq(cast(s, "dominate", wolves[0]), "", "takes over the last one")
	run(3)
	eq(wolves[0].team, 0, "he is ours")
	ok(c.state != Camps.CLEARED and count("cleared") == 0, "that does not clear the camp")
	w.gone(s)
	run(30)
	ok(wolves[0].team == 1 and wolves[0].tame and wolves[0].pos.distance_to(c.posts[wolves[0].id]) < 2.0, "set free, he goes home")


func t_called_and_dominated_when_they_go_home() -> void:
	# one of the called pack is ours for a while as the others go home: he has no place in the camp to come back to
	var c := camp("hexer")
	for u: Unit in all("bog_imp") + all("moor_wolf"):
		w.gone(u)
	tough_one(all("bog_hexer")[0])
	var a := post(mine("archer", 0, 4))
	w._rouse(w.camps[0])
	run(8.2)
	var r: Unit = all("runner")[0]
	eq(r.id in c.more, true, "he was called")
	w.gone(a)
	w.add_buff(r, "control", 9.0, 2)
	r.owner = 0
	r.team = 0
	w._send_home(c, w._of_camp(c))
	r.owner = 2
	r.team = 1
	r.buffs.erase("control")
	run(40)
	ok(c.state == Camps.ASLEEP and all("runner").is_empty(), "the camp falls asleep without him")


func t_camps_do_not_help_each_other() -> void:
	camp("bull")
	var other := w.add_camp("bull", MID + Vector2(0, -8))
	run(0.5)
	var a := mine("archer", 0, 12)
	w.hurt(all("moor_bull")[0], 5.0, a)
	run(0.2)
	ok(other.ids.all(func(id: int) -> bool: return w.unit(id).tgt == 0 and w.unit(id).tame), "the one next to it sleeps on")


func t_nobody_is_shot_from_outside() -> void:
	var c := camp("bull")
	var h := mine("howitzer_set", 0, 16.5)
	tell(h, {"t": "attack", "u": all("moor_wolf")[2].id})
	run(40)
	eq(c.state == Camps.CLEARED, false, "a Howitzer beyond their leash does not clear a camp")

