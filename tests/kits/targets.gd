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
