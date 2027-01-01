extends "res://tests/kits/bench.gd"


func call_in(k: String, x := 0.0, y := 0.0, owner := 0) -> String:
	w.players[owner].power_at[k] = 0
	return w.command(owner, {"c": "power", "k": k, "p": MID + Vector2(x, y)})


func t_rules() -> void:
	eq(w.command(0, {"c": "power", "k": "p_gunships", "p": MID}), "Not ready yet", "not from the start")
	eq(w.command(0, {"c": "power", "k": "p_wolves", "p": MID}), "Not yours", "nobody else's")
	eq(w.command(2, {"c": "power", "k": "p_wolves", "p": MID}), "Not yours", "nor the enemy's")
	eq(call_in("p_gunships"), "", "comes")
	eq(w.command(0, {"c": "power", "k": "p_gunships", "p": MID}), "Not ready yet", "then waits")
	eq(w.players[0].power_at.p_gunships, w.tick + 150 * 20, "150 s")
	w.sees.fill(0)
	eq(call_in("p_barrage"), "Needs sight there", "only where we see")


func t_gunships() -> void:
	var t := foe("hulk", 4)
	w.recount()
	var had: float = w.players[0].supply
	call_in("p_gunships")
	run(5)
	eq(all("chopper").size(), 5, "five")
	ok(t.hp < 1000.0, "fight")
	w.recount()
	eq(w.players[0].supply, had, "cost no supply")
	run(20.1)
	eq(all("chopper").size(), 0, "25 s")


func t_standard() -> void:
	var a := mine("howitzer", 0, 0, 1)
	a.hp = 50.0
	var far := mine("howitzer", 12)
	far.hp = 50.0
	eq(call_in("p_standard"), "", "stands")
	run(5)
	eq(a.hp, 67.5, "2% a second, machines and allies too", 1.8)
	eq(far.hp, 50.0, "8 far")
	eq(a.m_attack, 1.15, "15% faster")
	eq(far.m_attack, 1.0, "only near it")
	call_in("p_standard", 12)
	run(1)
	eq(w.zones.filter(func(z: Dictionary) -> bool: return z.k == "standard").size(), 1, "there is one")
	eq(a.m_attack, 1.0, "and who is left behind is as before")
	eq(far.m_attack, 1.15, "the others are not")
	run(60)
	eq(far.m_attack, 1.0, "60 s")


func t_barrage() -> void:
	var t := foe("hulk")
	var a := still(mine("archer", 0, 1, 1))
	call_in("p_barrage")
	run(6)
	eq(count("strike"), 20, "twenty shells")
	ok(t.hp < 900.0, "hurt")
	eq(fmod(1200.0 - t.hp, 50.0), 0.0, "50 each")
	eq(a.hp, 45.0, "never friends")


func t_daybreak() -> void:
	var t := foe("hulk", 5)
	t.hp = 5000.0
	call_in("p_daybreak")
	run(5)
	var d: Unit = all("daybreak")[0]
	ok(t.hp < 4500.0, "fights")
	eq(cast(d, "yamato_free", t), "", "and has a cannon")
	run(55.2)
	eq(all("daybreak").size(), 0, "60 s")


func t_wolves() -> void:
	field("shepherd")
	call_in("p_wolves")
	run(0.2)
	eq(all("wolf").size(), 12, "twelve")
	run(45)
	eq(all("wolf").size(), 0, "45 s")


func t_honey() -> void:
	field("shepherd")
	var b := mine("sapper", 2, 0, 1)
	b.hp = 20.0
	var far := mine("sapper", 9, 0, 1)
	far.hp = 20.0
	call_in("p_honey")
	run(2)
	eq(b.hp, 50.0, "15 health a second", 2.0)
	b.pos = MID + Vector2(12, 4)
	b.home = b.pos
	run(1)
	var left := b.hp
	run(2)
	eq(b.hp, left, "only in it")
	eq(far.hp, 20.0, "6 far")
	b.pos = MID
	b.home = MID
	run(16)
	b.hp = 10.0
	run(1)
	eq(b.hp, 10.0, "20 s")


func t_bile_rain() -> void:
	field("shepherd")
	var t := foe("hulk", 3)
	var h := foe("wound", -3)
	call_in("p_bile_rain")
	run(6.5)
	eq(t.hp, 800.0, "400", 0.5)
	eq(h.hp, 700.0, "800 to a structure", 0.5)


func t_stampede() -> void:
	field("shepherd")
	var a := mine("wolf")
	var m := mine("ore_beetle", 3)
	var ally := mine("archer", 5, 0, 1)
	call_in("p_stampede", 8)
	run(0.1)
	eq(all("rhino").size(), 4, "four")
	eq(w.speed_of(a), 4.13 * 1.4, "the pack is faster", 0.01)
	ok(not m.buff("rush") and not ally.buff("rush"), "its army only")
	run(45.1)
	eq(all("rhino").size(), 0, "45 s")
	eq(w.speed_of(a), 4.13, "over")


func t_field() -> void:
	field("gardener")
	w.recount()
	eq(call_in("p_field"), "", "seeds")
	ok(w.in_field(MID + Vector2(5, 0)), "at once")
	eq(call_in("p_field"), "No room there", "not on another")
	run(0.1)
	eq(count("built"), 1, "is told")
	eq(count("power"), 1, "and so is the power")


func t_sunstrike() -> void:
	field("gardener")
	var t := foe("hulk")
	call_in("p_sunstrike")
	run(3)
	eq(count("strike"), 5, "five")
	eq(fmod(1200.0 - t.hp, 100.0), 0.0, "100 each")


func t_dewfall() -> void:
	field("gardener")
	var a := mine("archer", 0, 0, 1)
	var h := w.spawn("glass_bud", 0, MID + Vector2(6, 0))
	eq(call_in("p_dewfall"), "", "falls")
	eq(a.extra, 200.0, "on allies too")
	eq(h.extra, 0.0, "not on houses")
	w.hurt(a, 50.0, null)
	call_in("p_dewfall")
	eq(a.extra, 200.0, "does not add up")
	run(19.8)
	eq(a.extra, 200.0, "20 s")
	run(0.4)
	eq(a.extra, 0.0, "over")


func t_sunbeam() -> void:
	field("gardener")
	var t := foe("hulk", 3)
	t.hp = 3000.0
	call_in("p_sunbeam")
	run(8.5)
	eq(t.hp, 1800.0, "1200 in 8 s", 0.5)
	var x := foe("hulk", 20)
	x.hp = 3000.0
	call_in("p_sunbeam", 3)
	run(1)
	eq(w.power_left(0, "p_sunbeam"), 0.0, "can be moved while it burns")
	eq(w.command(0, {"c": "power", "k": "p_sunbeam", "p": MID + Vector2(20, 0)}), "", "goes there")
	run(7.5)
	ok(x.hp < 2700.0, "and burns there")
	ok(w.power_left(0, "p_sunbeam") > 200.0, "the wait is not begun anew, nor shortened")


func t_guard() -> void:
	field("gardener", "marshal")
	var a := mine("thornblade")
	w.hurt(a, 9999.0, null)
	eq(a.hp, 1.0, "is saved")
	eq(a.extra, 100.0, "behind a shield of 100")
	w.hurt(a, 40.0, null)
	eq(a.hp, 1.0, "that holds")
	run(5.1)
	eq(a.extra, 0.0, "for 5 s")
	w.hurt(a, 9999.0, null)
	ok(a.hp <= 0.0, "once a minute")
	var b := mine("archer", 3, 0, 1)
	w.hurt(b, 9999.0, null)
	ok(b.hp <= 0.0, "only the Gardener's")
	var c := mine("thornblade", 3)
	c.mirage = true
	w.hurt(c, 9999.0, null)
	ok(c.hp <= 0.0, "no mirages")
