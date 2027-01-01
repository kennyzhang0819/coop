extends "res://tests/kits/bench.gd"
## The rules of the three commanders, and each of their nodes.


func call_in(k: String, x := 0.0, y := 0.0) -> String:
	w.players[0].power_at[k] = 0
	return w.command(0, {"c": "power", "k": k, "p": MID + Vector2(x, y)})


func with(me: String, ids: Array) -> void:
	field(me, "marshal", "hard", ids)
	rich()


func house(kind: String, x := -20.5, y := 0.5) -> Unit:
	var b := w.spawn(kind, 0, MID + Vector2(x, y))
	w.recount()
	return b


func make(b: Unit, kind: String) -> Array:
	eq(w.command(0, {"c": "train", "b": [b.id], "k": kind}), "", "a " + kind)
	run(float(Defs.UNITS[kind].time) + 0.3)
	return all(kind)


func beat(u: Unit, n: int, kind := "shambler") -> void:
	for i in n:
		w.hurt(foe(kind, 30), 9999.0, u)
	run(0.1)


func t_data() -> void:
	for me: String in Defs.COMMANDERS:
		var c: Dictionary = Defs.COMMANDERS[me]
		var his := Defs.NODES.keys().filter(func(k: String) -> bool: return Defs.NODES[k].of == me)
		eq(his.size(), 12, me + " has twelve nodes")
		for b: Array in c.branches:
			for i in 4:
				eq(his.filter(func(k: String) -> bool: return Defs.NODES[k].branch == b[0] and int(Defs.NODES[k].place) == i + 1).size(), 1, "%s %s %d" % [me, b[0], i + 1])
		for k: String in c.powers:
			ok(Defs.POWERS.has(k), k)
		for k: String in c.shine:
			ok(Defs.UNITS.has(k), k)
		ok(c.title != "" and c.who.size() == 2 and c.rules.size() == 3 and c.signature.text != "", me + " is told")
	for k: String in Defs.NODES:
		var n: Dictionary = Defs.NODES[k]
		ok(FileAccess.file_exists("res://art/hud/icons/%s.webp" % n.icon), "%s: no icon %s" % [k, n.icon])
		for q: String in n.needs:
			ok(Defs.NODES[q].branch == n.branch and Defs.NODES[q].of == n.of, k + " stands on its own branch")
	eq(Defs.LEVELS.levels.size(), 12, "twelve levels")
	var page := FileAccess.get_file_as_string("res://docs/commanders.md")
	for d: Dictionary in Defs.NODES.values() + Defs.COMMANDERS.values().map(func(c: Dictionary) -> Dictionary: return c.signature):
		ok(d.text in page, "docs/commanders.md is not up to date, run tools/commanders.py: " + d.name)
	field("marshal", "gardener", "hard", ["m_shifts", "g_rest"])
	eq([w.players[0].up("m_shifts"), w.players[0].up("g_rest"), w.players[1].up("g_rest")], [1, 0, 1], "each learns only his own")
	field("marshal", "gardener", "hard", "all")
	ok(w.players[0].up("m_flag") == 1 and w.players[1].up("g_noon") == 1, "or all")
	field()
	eq(Defs.UNITS.motor_pool.get("slots", 1), 1, "the numbers of the next game are as they were")


# --- the Marshal ---

func t_post() -> void:
	with("marshal", [])
	var b := house("archer_range")
	w.command(0, {"c": "rally", "b": [b.id], "p": MID + Vector2(-10, 10), "u": 0})
	call_in("p_standard", 10)
	var a: Unit = make(b, "archer")[0]
	ok(a.pos.distance_to(MID + Vector2(10, 0)) < 3.0, "lands at the Standard, whatever the rally point")
	ok(a.orders.is_empty(), "and stays there")


func t_stripes() -> void:
	with("marshal", [])
	var a := mine("archer")
	a.hp = 20.0
	beat(a, 3)
	eq(a.level, 0, "three Shamblers are not enough")
	beat(a, 1)
	eq(a.level, 1, "two worth of kills")
	eq(a.hp_max, 49.5, "+10% health")
	eq(a.hp, 20.0 + 4.5 + 49.5 * 0.3, "and heals 30%", 0.1)
	var t := foe("hulk", 5)
	eq(w.damage_of(a, a.d.w[0], t), 6.6, "+10% damage")
	beat(a, 30)
	eq(a.level, 3, "three at most")
	give("long_coats")
	eq(w.max_hp(a), 55.0 * 1.3, "on top of what was learned")
	var c := mine("chopper")
	c.dies = w.tick + 9999
	beat(c, 30)
	eq(c.level, 0, "not who is only called")
	var h := mine("howitzer")
	beat(h, 6)
	eq(h.level, 0, "a Howitzer counts 3, it needs 6")
	beat(h, 6)
	eq(h.level, 1, "then it has it")


func t_line() -> void:
	with("marshal", ["m_kit", "m_stripe"])
	var a := mine("sapper")
	a.hp = 50.0
	run(7.5)
	eq(a.hp, 50.0 + 7.5 * 2.8, "Field Dressings", 1.5)
	var b := house("archer_range")
	var n: Unit = make(b, "archer")[0]
	eq(n.level, 1, "Old Hands")
	eq(n.hp, 49.5, "whole")


func t_planted() -> void:
	with("marshal", ["m_planted"])
	call_in("p_standard")
	eq(w.power_left(0, "p_standard"), 30.0, "30 s")
	var a := mine("archer")
	run(70)
	eq(a.m_attack, 1.2, "stays")
	call_in("p_standard", 20)
	run(1)
	eq(a.m_attack, 1.0, "until planted elsewhere")


func t_nobody() -> void:
	with("marshal", ["m_nobody"])
	call_in("p_standard")
	var a := mine("archer", 2)
	var far := mine("archer", 20)
	beat(a, 4)
	w.hurt(a, 9999.0, null)
	w.hurt(far, 9999.0, null)
	run(11)
	eq(all("archer").size(), 0, "not at once")
	run(1.5)
	eq(all("archer").size(), 1, "comes back after 12 s, who fell near it")
	var b: Unit = all("archer")[0]
	eq(b.level, 1, "with his stripe")
	w.hurt(b, 9999.0, null)
	run(13)
	eq(all("archer").size(), 0, "once")


func t_works() -> void:
	with("marshal", ["m_shifts", "m_anchor", "m_welders", "m_iron"])
	var b := house("motor_pool")
	w.command(0, {"c": "train", "b": [b.id], "k": "howitzer", "n": 2})
	run(32.3)
	eq(all("howitzer").size(), 2, "two at a time")
	var h: Unit = all("howitzer")[0]
	cast(h, "siege")
	run(0.9)
	eq(h.kind, "howitzer_set", "Quick Anchors")
	eq(w.command(0, {"c": "train", "b": [b.id], "k": "thunderer"}), "", "Heavy Works is known")
	var t := still(mine("thunderer", 10, 10))
	cast(t, "barrage", foe("hulk", 14, 10))
	run(0.2)
	eq(t.ab_cd.barrage - t.cast_tick, 20 * 20, "Barrage after 20 s")
	var m := mine("ambulance", 0, -10)
	var g := still(mine("buggy", 1, -10))
	g.hp = 20.0
	run(3)
	ok(g.hp > 45.0, "Ambulances mend machines")
	field("marshal")
	mine("ambulance", 0, -10)
	g = still(mine("buggy", 1, -10))
	g.hp = 20.0
	run(3)
	eq(g.hp, 20.0, "others do not")


func t_sky() -> void:
	with("marshal", ["m_hot", "m_wings", "m_tar", "m_flag"])
	var b := house("archer_range")
	call_in("p_standard", 10)
	var t := foe("hulk", 10.5, 1)
	make(b, "sapper")
	ok(t.hp <= 1175.0, "Hot Landing")
	call_in("p_gunships", -10)
	run(0.1)
	eq(all("ambulance").size(), 2, "two Ambulances")
	heard.clear()
	t = foe("brute", 0, 20)
	t.hp_max = 9999.0
	t.hp = 9999.0
	call_in("p_barrage", 0, 20)
	run(7.6)
	eq(count("strike"), 30, "thirty shells")
	ok(t.buff("slow"), "slowed")
	call_in("p_daybreak", 20, 20)
	run(70)
	eq(all("daybreak").size(), 1, "the Daybreak stays")
	eq(cast(all("daybreak")[0], "jump", MID + Vector2(-20, -20)), "", "and jumps")
	run(3.3)
	ok(all("daybreak")[0].pos.distance_to(MID + Vector2(-20, -20)) < 1.0, "there")
	run(50)
	eq(all("daybreak").size(), 0, "120 s")


# --- the Shepherd ---

func alpha(ids: Array) -> Unit:
	with("shepherd", ids)
	house("great_den")
	w.players[0].hero_back = 0
	w.players[0].mate_back = 0
	run(0.2)
	var h := w.unit(w.players[0].hero)
	h.pos = MID
	h.home = MID
	return h


func t_pack() -> void:
	var h := alpha([])
	var a := mine("wolf", 3)
	var far := mine("wolf", -14, 14)
	run(1)
	eq(a.m_attack, 1.15, "bites faster near him")
	eq(a.m_speed, 1.15, "and runs")
	eq(far.m_attack, 1.0, "8 far")
	eq(h.m_attack, 1.0, "not he himself")
	w.kill(h, null)
	run(1)
	eq(a.m_attack, 1.0, "over when he falls")
	ok(w.players[0].hero == 0 and w.players[0].hero_back > w.tick + 40 * 20, "45 s")


func t_alpha() -> void:
	var h := alpha(["s_spring", "s_howl", "s_feast", "s_mate"])
	eq(all("pack_alpha").size(), 2, "the Mate")
	var m := w.unit(w.players[0].mate)
	m.pos = MID + Vector2(-25, 25)
	m.home = m.pos
	still(h)
	foe("shambler", 6)
	cast(h, "leap", MID + Vector2(6, 0))
	run(0.7)
	ok(not h.ab_cd.has("leap"), "Leap again at once")
	foe("hulk", 1)
	h.pos = MID
	h.home = MID
	cast(h, "leap", MID)
	run(0.7)
	ok(h.ab_cd.has("leap"), "if it kills")
	h.hp = 100.0
	w.hurt(foe("shambler", 3), 999.0, null)
	eq(h.hp, 115.0, "Feast", 1.0)
	cast(h, "roar")
	run(0.1)
	eq(all("wolf").size(), 4, "Answered Roar")
	run(20.1)
	eq(all("wolf").size(), 0, "20 s")
	w.kill(m, null)
	run(1)
	ok(w.players[0].mate == 0 and w.players[0].hero == h.id, "each falls for himself")
	run(45)
	ok(w.players[0].mate != 0, "and comes back")


func t_small() -> void:
	with("shepherd", ["s_litter", "s_last", "s_stay", "s_tide"])
	var d := house("great_den")
	d.larvae = 1
	make(d, "wolf")
	eq(all("wolf").size(), 3, "threes")
	eq(w.players[0].ore, 4950.0, "for the price of two")
	for a: Unit in all("wolf"):
		w.hurt(a, 999.0, null)
	run(0.3)
	eq(all("wolf").size(), 2, "two for three")
	w.players[0].supply_max = 0
	for i in 3:
		w.hurt(mine("wolf"), 999.0, null)
	run(0.3)
	eq(all("wolf").size(), 2, "but not into a full army")
	w.players[0].supply_max = 200
	w.hurt(mine("snapper"), 999.0, null)
	run(0.2)
	eq(all("mothling").size(), 2, "Something Inside")
	run(8)
	eq(all("mothling").size(), 0, "8 s")
	w.recount()
	var had: float = w.players[0].supply
	call_in("p_wolves")
	run(50)
	eq(all("wolf").size(), 14, "they stay")
	eq(w.players[0].supply, had + 6.0, "and count")
	w.players[0].supply_max = int(w.players[0].supply) + 1
	w.recount()
	w.players[0].supply_max = int(w.players[0].supply) + 1
	call_in("p_wolves")
	run(0.1)
	eq(all("wolf").size(), 16, "no more than there is room for")


func t_wilds() -> void:
	with("shepherd", ["s_nectar", "s_sticky", "s_deep", "s_blood"])
	var d := house("great_den")
	d.larvae = 1
	eq(w.command(0, {"c": "train", "b": [d.id], "k": "quillback"}), "", "a Deep Den from the start")
	mine("nurse")
	var a := still(mine("rhino", 2))
	a.hp = 100.0
	run(4)
	eq(a.hp, 100.0 + 4 * 9.38, "Nectar", 5.0)
	var t := foe("brute", 0, 15)
	call_in("p_honey", 0, 15)
	run(1)
	eq(t.m_speed, 0.5, "Sticky Honey")
	var r := mine("rhino", -10)
	r.hp = 100.0
	w.strike(r, r.d.w[0], foe("shambler", -9))
	eq(r.hp, 117.5, "half of 35")


# --- the Gardener ---

func t_fields() -> void:
	with("gardener", [])
	w.spawn("glass_bud", 0, MID)
	run(0.2)
	var a := mine("thornblade", 3)
	var far := mine("thornblade", 12)
	for u: Unit in [a, far]:
		w.hurt(u, 49.0, null)
	run(4)
	eq(a.shield, 21.0, "5 a second, soon after a blow", 2.6)
	eq(far.shield, 1.0, "only in a field")
	eq(w.spawn("sporecaller", 0, MID + Vector2(20, 20)).energy, 50.0, "no more energy than others")


func t_beds() -> void:
	with("gardener", ["g_briar", "g_seeds", "g_rest", "g_summer"])
	house("bower")
	var t := foe("brute", 2)
	eq(w.power_left(0, "p_field"), 14.5, "the first as soon as without it", 1.0)
	w.players[0].power_at.p_field = 0
	eq(w.command(0, {"c": "power", "k": "p_field", "p": MID}), "", "one seed")
	eq(w.command(0, {"c": "power", "k": "p_field", "p": MID + Vector2(14, 0)}), "", "two")
	eq(w.command(0, {"c": "power", "k": "p_field", "p": MID + Vector2(0, 14)}), "Not ready yet", "no third")
	run(1)
	eq(t.m_speed, 0.65, "Briar Beds")
	var a := mine("thornblade", 3, 2)
	a.hp = 50.0
	run(4)
	eq(a.hp, 62.0, "Soft Ground", 1.6)
	eq(w.command(0, {"c": "warp", "k": "thornblade", "p": MID + Vector2(0, 4)}), "", "grows")
	run(0.8)
	var b: Unit = all("thornblade")[1]
	ok(not b.buff("egg") and b.extra == 100.0, "at once, behind a shield")
	run(10)
	eq(b.extra, 0.0, "10 s")


func t_grove() -> void:
	with("gardener", ["g_charge", "g_blink", "g_shelter", "g_oath"])
	eq(w.players[0].up("charge"), 1, "Charge")
	var s := mine("bramble")
	s.shield = 10.0
	eq(cast(s, "blink", MID + Vector2(6, 0)), "", "Blink")
	run(0.1)
	eq(s.shield, 50.0, "40 back", 1.0)
	var i := mine("ironbark", 0, 12)
	var a := mine("thornblade", 2, 12)
	w.hurt(i, 20.0, null)
	eq(a.extra, 50.0, "Under the Branches")
	var v := mine("thornblade", 0, -14)
	var t := foe("hulk", 2, -14)
	w.hurt(v, 9999.0, null)
	eq(v.hp, 1.0, "saved")
	eq(t.hp, 1200.0 - 60.0, "The Oath")
	eq(v.guard_t, w.tick + 600, "30 s")


func t_sun() -> void:
	with("gardener", ["g_glare", "g_storm", "g_dew", "g_noon"])
	var c := w.spawn("sporecaller", 0, MID)
	eq(c.energy, 100.0, "twice the energy")
	eq(w.players[0].up("storm"), 1, "Spore Storm")
	call_in("p_dewfall")
	eq(c.energy, 150.0, "Heavy Dew")
	var t := foe("brute", 15)
	t.hp_max = 9999.0
	t.hp = 9999.0
	call_in("p_sunstrike", 15)
	run(1.2)
	ok(t.buff("stun"), "Glare")
	var a := still(mine("thornblade", 0, 15))
	a.hp = 10.0
	t = foe("hulk", 3, 15)
	t.hp = 5000.0
	call_in("p_sunbeam", 0, 15)
	run(2)
	ok(a.hp > 40.0, "Long Noon heals")
	run(14.5)
	eq(t.hp, 2600.0, "16 s", 40.0)
