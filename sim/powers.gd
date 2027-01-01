extends "res://sim/economy.gd"
## What a commander calls down himself, from the bar at the top.


func power_error(owner: int, k: String, at: Vector2) -> String:
	var p: RefCounted = players[owner]
	if not k in p.c.powers:
		return "Not yours"
	if p.power_at.get(k, 0) > tick:
		return "Not ready yet"
	if Defs.POWERS[k].aim:
		if not seen_at(at):
			return "Needs sight there"
		if k == "p_field" and place_error(owner, "glass_bud", at.floor()) != "":
			return "No room there"
	return ""


func power(owner: int, k: String, at: Vector2) -> String:
	var err := power_error(owner, k, at)
	if err != "":
		return err
	var p: RefCounted = players[owner]
	var d: Dictionary = Defs.POWERS[k]
	p.power_at[k] = tick + Defs.ticks(d.cd)
	emit("power", at, {"k": k, "owner": owner})
	var from := {"team": 0, "owner": owner, "src": 0, "pos": at, "from": tick, "r": float(d.get("r", 1.0))}
	match k:
		"p_gunships":
			_call(owner, "chopper", 5, at, d.time, true)
		"p_daybreak":
			_call(owner, "daybreak", 1, at, d.time, true)
		"p_wolves":
			_call(owner, "wolf", 12, at, d.time, false)
		"p_stampede":
			_call(owner, "rhino", 4, at, d.time, false)
			for u in units:
				if u.owner == owner and not u.structure and not u.d.has("worker") and not u.d.has("resource"):
					add_buff(u, "rush", d.time)
		"p_repair":
			for o in near(at, d.r, 0):
				add_buff(o, "heal", 5.0, 40.0)
			emit("ring", at, {"r": d.r, "color": "9dff8a"})
		"p_field":
			var b := raise(owner, "glass_bud", at.floor())
			b.built = 1.0
			b.hp = b.hp_max
			b.shield = b.shield_max
			emit("built", b.pos, {"u": b.id, "owner": owner, "kind": b.kind})
			_renew_grounds()
			_grounds()
			recount()
		"p_dewfall":
			for u in units:
				if u.team == 0 and not u.structure and u.hp > 0.0 and not u.d.has("resource"):
					cover(u, "dewfall", d.time, 200.0)
		"p_honey":
			zones.append(from.merged({"k": "honey", "heal": d.heal, "until": tick + Defs.ticks(d.time), "sight": 7.0}))
		"p_barrage":
			zones.append(from.merged({"k": "rain", "every": 5, "dmg": 50.0, "each": 1.6, "tone": "fire", "until": tick + 5 * TICK, "sight": 6.0}))
		"p_sunstrike":
			zones.append(from.merged({"k": "rain", "every": 8, "dmg": 100.0, "each": 1.5, "tone": "gold", "until": tick + 40, "sight": 5.0}))
		"p_bile_rain":
			zones.append(from.merged({"k": "burn", "dps": 400.0 / 6.0, "twice": true, "tone": "leaf", "until": tick + 6 * TICK, "sight": 6.0}))
		"p_sunbeam":
			zones.append(from.merged({"k": "burn", "dps": 1200.0 / 8.0, "tone": "gold", "until": tick + 8 * TICK, "sight": 8.0}))
	return ""


func _call(owner: int, kind: String, n: int, at: Vector2, time: float, fly: bool) -> void:
	for i in n:
		var q := at + Vector2.from_angle(i * 2.4) * sqrt(i) * 0.9
		var u := spawn(kind, owner, q if fly else near_free(q))
		u.dies = tick + Defs.ticks(time)
		u.tag = "called"
		if not fly:
			emit("pod", u.pos, {"u": u.id})
		u.orders = [{"t": "amove", "p": at}]


func _zone_more(z: Dictionary, _over: bool) -> void:
	match z.k:
		"rain":
			if (tick - z.from) % int(z.every) == 0:
				var at: Vector2 = z.pos + Vector2.from_angle(rng.randf() * TAU) * z.r * sqrt(rng.randf())
				if rng.randf() < 0.6: # most of them find somebody
					var there := near(z.pos, z.r, 1)
					if not there.is_empty():
						at = there[rng.randi() % there.size()].pos
				emit("strike", at, {"tone": z.tone, "r": z.each})
				for o in near(at, z.each, 1):
					hurt(o, z.dmg, null)
		"honey":
			if (tick - z.from) % 10 == 1:
				for o in near(z.pos, z.r, 0):
					add_buff(o, "heal", 0.6, z.heal)
		"burn":
			if (tick - z.from) % 4 == 0:
				for o in near(z.pos, z.r, 1):
					hurt(o, z.dps * 0.2 * (2.0 if z.has("twice") and o.structure else 1.0), null)
				emit("strike", z.pos + Vector2.from_angle(rng.randf() * TAU) * z.r * sqrt(rng.randf()), {"tone": z.tone, "r": 1.0})


func _heroes() -> void:
	for p: RefCounted in players:
		if p.commander != "shepherd" or p.hero != 0 or tick < p.hero_back:
			continue
		var hall := nearest_hall(Vector2.ZERO, p.id)
		if hall == null:
			continue
		var h := spawn("pack_alpha", p.id, near_free(hall.pos + Vector2(0, hall.r + 1.5)))
		p.hero = h.id
		h.hp_max = float(h.d.hp) * (1.0 + 0.1 * (p.hero_level - 1))
		h.hp = h.hp_max
		emit("pod", h.pos, {"u": h.id})
