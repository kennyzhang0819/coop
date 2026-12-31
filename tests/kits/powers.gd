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


func t_repair() -> void:
	var a := mine("sapper", 0, 0, 1)
	var h := w.spawn("wound", 0, MID + Vector2(4, 0))
	h.hp = 100.0
	var far := mine("sapper", 12)
	far.hp = 10.0
	a.d = a.d.duplicate()
	a.hp_max = 500.0
	a.hp = 10.0
	call_in("p_repair")
	run(2)
	w.add_buff(a, "heal", 7.0, 7.0)
	run(3.2)
	eq(a.hp, 210.0, "200 in 5 s, and a weaker cure does not end it", 9.0)
	eq(far.hp, 10.0, "8 far")
	ok(h.hp > 290.0, "structures too")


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


func t_moss() -> void:
	field("shepherd")
	var a := mine("wolf", 0, 0)
	var b := mine("archer", 2, 0, 1)
	b.hp = 5.0
	call_in("p_moss")
	run(0.3)
	ok(w.on_moss(MID + Vector2(5, 0)), "moss")
	eq(w.speed_of(a), 4.13 * 1.3, "beasts are faster on it", 0.01)
	run(1.5)
	eq(b.hp, 45.0, "heals allies")
	run(88.5)
	ok(not w.on_moss(MID), "90 s")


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
	var had: int = w.players[0].supply_max
	eq(call_in("p_field"), "", "seeds")
	ok(w.in_field(MID + Vector2(5, 0)), "at once")
	eq(w.players[0].supply_max, had + 8, "supply too")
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
	eq(w.spawn("sporecaller", 0, MID).energy, 100.0, "twice the energy to start")
	eq(w.spawn("marksman", 1, MID).energy, 75.0, "only the Gardener's")
