extends "res://tests/kits/bench.gd"
## What holds for all of them, read out of the data: every ability asks what it says it asks, every weapon hits as hard as it says.


func casters() -> Array:
	var out: Array = []
	for k: String in Defs.UNITS:
		for a: String in Defs.UNITS[k].abilities:
			out.append([k, a])
	return out


func open(a: String, owner := 0) -> void: # all it needs
	var ab: Dictionary = Defs.ABILITIES[a]
	if ab.has("up"):
		give(ab.up, owner)
	if ab.has("req"):
		if Defs.UPGRADES.has(ab.req):
			give(ab.req, owner)
		else:
			w.spawn(ab.req, owner, Vector2(10, 10))
			w.recount()


func t_every_ability_asks_its_price() -> void:
	for pair: Array in casters():
		field()
		var a: String = pair[1]
		var ab: Dictionary = Defs.ABILITIES[a]
		var u := mine(pair[0])
		var name := "%s of %s" % [a, pair[0]]
		if a == "unload":
			eq(w.cast_error(u, a), "No units inside", name)
			continue
		if ab.has("up") or ab.has("req"):
			ok(w.cast_error(u, a).begins_with("Needs"), name + " needs something first")
			open(a)
		if ab.has("cost"):
			w.players[0].ore = 0.0
			eq(w.cast_error(u, a), "Not enough ore", name)
			w.players[0].ore = 500.0
			eq(w.cast_error(u, a), "Not enough oil", name)
			w.players[0].gas = 500.0
		w.players[0].supply_max = 200
		eq(w.cast_error(u, a), "", name)
		if ab.has("energy"):
			u.energy = ab.energy - 1.0
			eq(w.cast_error(u, a), "Not enough energy", name)
			u.energy = u.energy_max
		w.add_buff(u, "stun", 1.0)
		run(0.1)
		eq(w.cast_error(u, a), "Cannot do that now", name + " stunned")


## Casts each on what it is for, from its full range, and holds what it cost against the data.
func t_every_ability_takes_its_price() -> void:
	for pair: Array in casters():
		var a: String = pair[1]
		var ab: Dictionary = Defs.ABILITIES[a]
		if a in ["unload", "merge"]:
			continue # have tests of their own
		field("gardener" if Defs.UNITS[pair[0]].race == "plants" else "marshal")
		open(a)
		rich()
		w.players[0].supply_max = 200
		var u := mine(pair[0])
		u.d = u.d.duplicate()
		u.d["armed"] = false
		u.d["regen"] = 0.0
		var t: Unit = null
		var far := clampf(w.range_of(u, a), 0.0, 10.0) + u.r * 0.5
		match ab.get("aim", ""):
			"enemy", "unit":
				t = foe({"air": "ghoul", "structure": "wound", "mech_psi": "howitzer", "energy": "warlord"}.get(ab.get("only", ""), "brute"), far)
				t.energy = 50.0
			"ally":
				t = mine("sapper", far)
			"hall":
				t = w.spawn("great_den", 0, MID + Vector2(5.5, 0.5))
			"own_building":
				t = w.spawn("cellar", 0, MID + Vector2(5, 0))
				t.hp = 300.0
		var e := u.energy
		var ore: float = w.players[0].ore
		var gas: float = w.players[0].gas
		var name := "%s of %s" % [a, pair[0]]
		eq(cast(u, a, t if t != null else (MID + Vector2(far, 0) if ab.get("aim", "") == "point" else null)), "", name)
		for i in 60:
			if w.players[0].ore != ore or u.ab_cd.has(a) or count("cast") > 0:
				break
			run(0.05)
		run(0.05)
		eq(e - u.energy, ab.get("energy", 0.0), name + " energy", 0.3)
		eq(ore - w.players[0].ore, ab.get("cost", [0, 0])[0], name + " ore")
		eq(gas - w.players[0].gas, ab.get("cost", [0, 0])[1], name + " oil")
		eq(count("cast"), 1, name + " is told once")
		if ab.has("flight"):
			run(ab.flight)
		if ab.has("cd") and a != "shade":
			eq(w.cast_error(u, a), "Not ready yet", name + " waits", 0.0)
			ok(absi(u.ab_cd[a] - w.tick - roundi((ab.cd - ab.get("flight", 0.0)) * 20.0)) <= 1, name + " that long")
		if ab.has("to"):
			run(ab.time + 0.2)
			eq(u.kind, ab.to, name)
		if ab.has("grow"):
			run(Defs.UNITS[ab.grow].time + 0.2)
			eq(u.kind, ab.grow, name)


func t_wrong_targets() -> void:
	for pair: Array in casters():
		var a: String = pair[1]
		var aim: String = Defs.ABILITIES[a].get("aim", "")
		if not aim in ["enemy", "ally", "unit", "hall", "own_building"]:
			continue
		var u := mine(pair[0])
		var friend := mine("archer", 1, 0, 1)
		var enemy := foe("brute", 2)
		ok(not w.good_target(u, a, null), a + " nobody")
		ok(not w.good_target(u, a, w.spawn("ore", 3, Vector2(50, 50))), a + " ore")
		ok(not w.good_target(u, a, w.spawn("old_bell", 3, Vector2(50, 40))), a + " neutral")
		if aim == "enemy":
			ok(w.good_target(u, a, friend) == (Defs.ABILITIES[a].has("friend") and not Defs.ABILITIES[a].get("only", "") in ["energy", "structure"]), a + " a friend")
			enemy.cloaked = true
			enemy.seen = false
			ok(not w.good_target(u, a, enemy), a + " one unseen")
		else:
			ok(not w.good_target(u, a, enemy) or aim == "unit", a + " an enemy")
			ok(not w.good_target(u, a, u), a + " itself") if not u.structure else null
		run(0.05)
		for x: Unit in [u, friend, enemy]:
			w.gone(x)
		run(0.05)


## Each weapon against a body it is meant for: hits as hard, as often and as far as the data says.
func t_every_weapon() -> void:
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		if d.has("rail") or k == "daybreak":
			continue
		for i in d.w.size():
			var wp: Dictionary = d.w[i]
			if wp.has("suicide") or wp.has("zone") or wp.has("bounce") or (i > 0 and "g" in wp.t and "g" in d.w[0].t):
				continue
			field("marshal", "marshal")
			w.spawn("glass_bud", 0, MID + Vector2(-4, 0))
			var u := mine(k)
			var air: bool = not "g" in wp.t or ("a" in wp.t and i > 0)
			var t := foe("ghoul" if air else "hulk", 0, 0)
			t.d["armor"] = 0
			t.d["speed"] = 0.0
			t.hp_max = 100000.0
			t.hp = 100000.0
			var reach: float = w.reach_of(u, wp)
			t.pos = u.pos + Vector2(u.r + t.r + reach - 0.05, 0)
			var home := u.pos
			if not u.structure:
				tell(u, {"t": "attack", "u": t.id})
			var each: float = w.damage_of(u, wp, t) * wp.n
			var time: float = maxf(4.0, wp.cd * 2.0 + 2.0)
			run(time)
			var shots := heard.filter(func(e: Dictionary) -> bool: return e.e == "fire" and e.u == u.id).size()
			ok(u.pos.distance_to(home) < 0.4 or wp.has("brood"), "%s need not come closer than its range: %s" % [k, u.pos - home])
			ok(t.hp < 100000.0, k + " hits")
			var hits := (100000.0 - t.hp) / each
			ok(hits <= shots + 0.01 and hits >= shots - 2.01 and absf(hits - roundf(hits)) < 0.01 or wp.has("brood") or k == "pollen_mother", "%s: %s hits of %s in %d shots" % [k, hits, each, shots])
			var often: float = wp.cd / float(wp.get("drones", 1))
			ok(absi(shots - int(time / often) - 1) <= 2, "%s: %d shots in %s s, one in %s" % [k, shots, time, often])
			var other := foe("hulk" if air else "ghoul")
			eq(w.can_hit(u, other, wp), ("g" if air else "a") in wp.t, k + " and the other kind")


func t_every_unit_is_made_somewhere() -> void:
	var made := {}
	for k: String in Defs.UNITS:
		for x: String in Defs.UNITS[k].makes:
			made[x] = true
	for a: String in Defs.ABILITIES:
		for key in ["to", "grow"]:
			if Defs.ABILITIES[a].has(key):
				made[Defs.ABILITIES[a][key]] = true
	var free := ["blowfly", "elder_bloom", "autogun", "daybreak", "locust", "mothling", "changeling", "sporeling", "pack_alpha", "hunger_it", "fern_shade", "regard", "regard_eye", "underneath", "puff"] # the last four: sim/missions/heroes.gd
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		if not d.has("structure") and not d.race in ["blight", "wild"] and not k in free and not d.has("worker"):
			ok(made.has(k), k)
	var known := {}
	for k: String in Defs.UNITS:
		for x: String in Defs.UNITS[k].ups:
			known[x] = true
	for x: String in Defs.UPGRADES:
		ok(known.has(x) or Defs.UPGRADES[x].has("shelf"), x)


func t_control_keeps_no_leaks() -> void:
	for i in 6:
		var u := mine("ambulance", i)
		var p := mine("archer", i, 1)
		w.board(u, p)
		w.kill(u, null)
	run(1)
	eq(w.units.size(), 2, "nothing is left of the dead")
	eq(w.by_id.size(), 2, "nor by name")


func t_same_game_twice() -> void:
	var prints: Array = []
	for i in 2:
		field("shepherd", "gardener")
		var n := 0
		for k: String in Defs.UNITS:
			var d: Dictionary = Defs.UNITS[k]
			if not d.has("structure") and not d.has("resource") and not d.has("rail"):
				var u := mine(k, n % 10 - 5, n / 10 - 4, 2 if n % 2 else n / 2 % 2)
				for a: String in d.abilities:
					cast(u, a, MID + Vector2(n % 7, 3))
				n += 1
		run(15)
		prints.append(w.print_of())
	eq(prints[0], prints[1], "all at once, twice")
