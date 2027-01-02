extends "res://sim/economy.gd"
## What a commander calls down himself, from the bar at the top.


## A power's numbers and text as `owner` has it, with his nodes.
func power_data(owner: int, k: String) -> Dictionary:
	return players[owner].powers.get(k, Defs.POWERS[k]) if owner < players.size() else Defs.POWERS[k]


## Seconds until it can be called. What can be kept twice waits only when none is left; the First Beam can be moved while it burns.
func power_left(owner: int, k: String) -> float:
	var d := power_data(owner, k)
	if d.has("pace") and not _running(owner, k).is_empty():
		return 0.0
	return maxf(0.0, (players[owner].power_at.get(k, 0) - tick) * DT - float(d.cd) * (int(d.get("keep", 1)) - 1))


## The area of a power that is still going on, or nothing.
func _running(owner: int, k: String) -> Dictionary:
	for z: Dictionary in zones:
		if z.get("power", "") == k and z.owner == owner and z.until > tick:
			return z
	return {}


func power_error(owner: int, k: String, at: Vector2) -> String:
	var p: RefCounted = players[owner]
	if not k in p.c.powers:
		return "Not yours"
	if power_left(owner, k) > 0.0:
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
	var d := power_data(owner, k)
	if d.has("pace"):
		var z := _running(owner, k)
		if not z.is_empty():
			z["to"] = at
			emit("ring", at, {"r": 1.5, "color": "ffd24a"})
			return ""
	p.power_at[k] = maxi(tick, p.power_at.get(k, 0)) + Defs.ticks(d.cd)
	emit("power", at, {"k": k, "owner": owner})
	var from := {"team": 0, "owner": owner, "src": 0, "pos": at, "from": tick, "r": float(d.get("r", 1.0)), "power": k}
	match k:
		"p_gunships":
			_call(owner, "chopper", int(d.n), at, d.time, true)
			if p.up("m_wings"):
				_call(owner, "ambulance", 2, at, d.time, true)
		"p_daybreak":
			_call(owner, "daybreak", 1, at, d.time, true)
		"p_wolves":
			_call(owner, "wolf", 12 if d.time > 0 else mini(12, floori((p.supply_max - p.supply) * 2.0)), at, d.time, false)
		"p_stampede":
			_call(owner, "rhino", int(d.n), at, d.time, false)
			for u in units:
				if u.owner == owner and not u.structure and not u.d.has("resource"):
					add_buff(u, "rush", d.time)
		"p_standard":
			var old := _running(owner, k)
			if not old.is_empty():
				old.until = tick
			zones.append(from.merged({"k": "standard", "until": tick + Defs.ticks(d.time) if d.time > 0 else 1 << 40, "sight": 9.0}))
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
					cover(u, "dewfall", d.time, d.shield)
					if p.up("g_dew"):
						u.energy = minf(u.energy_max, u.energy + 50.0)
		"p_honey":
			zones.append(from.merged({"k": "honey", "heal": d.heal, "slow": p.up("s_sticky") > 0, "until": tick + Defs.ticks(d.time), "sight": 7.0}))
		"p_call":
			_call(owner, "hunger_pack", int(d.n) if d.time > 0 else mini(int(d.n), floori((p.supply_max - p.supply) * 2.0)), at, d.time, false)
		"p_drool":
			zones.append(from.merged({"k": "drool", "dps": float(d.get("dps", 0.0)), "until": tick + Defs.ticks(d.time), "sight": 7.0}))
		"p_gorge":
			p.hero_back = tick
			var h := unit(p.hero)
			if h != null:
				h.hp = h.hp_max
			p.gorged = p.up("e_wild") > 0
		"p_famine":
			for u in units:
				if u.owner == owner and not u.structure and u.hp > 0.0 and not u.d.has("resource"):
					add_buff(u, "famine", d.time, d.heal)
		"p_barrage":
			zones.append(from.merged({"k": "rain", "every": 5, "dmg": 50.0, "each": 1.6, "tone": "fire", "slow": p.up("m_tar") > 0, "until": tick + Defs.ticks(d.time), "sight": 6.0}))
		"p_sunstrike":
			zones.append(from.merged({"k": "rain", "every": 8, "dmg": 100.0, "each": 1.5, "tone": "gold", "stun": p.up("g_glare") > 0, "until": tick + int(d.n) * 8, "sight": 5.0}))
		"p_bile_rain":
			zones.append(from.merged({"k": "burn", "dps": 400.0 / 6.0, "twice": true, "tone": "leaf", "until": tick + 6 * TICK, "sight": 6.0}))
		"p_sunbeam":
			zones.append(from.merged({"k": "burn", "dps": 1200.0 / 8.0, "pace": d.pace, "heal": p.up("g_noon") > 0, "tone": "gold", "until": tick + Defs.ticks(d.time), "sight": 8.0}))
	return ""


func _call(owner: int, kind: String, n: int, at: Vector2, time: float, fly: bool) -> void:
	for i in n:
		var q := at + Vector2.from_angle(i * 2.4) * sqrt(i) * 0.9
		var u := spawn(kind, owner, q if fly else near_free(q))
		u.dies = tick + Defs.ticks(time) if time > 0.0 else 0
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
					if z.get("slow", false):
						add_buff(o, "slow", 3.0, 0.5)
					if z.get("stun", false) and not firm(o):
						add_buff(o, "stun", 1.5)
		"drool":
			if (tick - z.from) % 10 == 1:
				for o in near(z.pos, z.r, 1):
					if not o.structure:
						add_buff(o, "soft", 1.0)
						if not o.air and not o.d.has("rail"):
							add_buff(o, "slow", 0.6, 0.5)
					if z.dps > 0.0:
						hurt(o, z.dps * 10 * DT, unit(players[z.owner].hero))
		"honey":
			if (tick - z.from) % 10 == 1:
				for o in near(z.pos, z.r, 0):
					add_buff(o, "heal", 0.6, z.heal)
				if z.slow:
					for o in near(z.pos, z.r, 1):
						if not o.structure and not o.air:
							add_buff(o, "slow", 0.6, 0.5)
		"burn":
			if z.has("to"):
				z.pos = z.pos.move_toward(z.to, float(z.pace) * DT)
			if z.get("heal", false) and (tick - z.from) % 10 == 1:
				for o in near(z.pos, z.r, 0):
					add_buff(o, "heal", 0.6, 20.0)
			if (tick - z.from) % 4 == 0:
				for o in near(z.pos, z.r, 1):
					hurt(o, z.dps * 0.2 * (2.0 if z.has("twice") and o.structure else 1.0), null)
				emit("strike", z.pos + Vector2.from_angle(rng.randf() * TAU) * z.r * sqrt(rng.randf()), {"tone": z.tone, "r": 1.0})
