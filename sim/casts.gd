extends "res://sim/combat.gd"
## Every ability of a unit: whether it can, what it does, and the areas it leaves behind.


func spot(kind: String) -> Dictionary:
	return Defs.ABILITIES[kind]


## Why a unit cannot cast now, or "".
func cast_error(u: Unit, a: String) -> String:
	var ab := spot(a)
	var p: RefCounted = players[u.owner]
	if u.stunned or u.built < 1.0 or u.mirage or not a in u.d.abilities:
		return "Cannot do that now"
	if ab.has("up") and not p.up(ab.up):
		return "Needs " + Defs.UPGRADES[ab.up].name
	if ab.has("req") and not meets(u.owner, ab.req):
		return "Needs " + name_of(ab.req)
	if u.energy < ab.get("energy", 0.0) and not (ab.has("toggle") and u.buff("cloak")):
		return "Not enough energy"
	if u.ab_cd.get(a, 0) > tick:
		return "Not ready yet"
	if ab.has("hp") and u.hp <= ab.hp:
		return "Not enough health"
	if ab.has("cost") and (p.ore < ab.cost[0] or p.gas < ab.cost[1]):
		return "Not enough resources"
	if ab.has("once") and u.ab_cd.has(a + "_used"):
		return "Already used"
	return ""


func name_of(what: String) -> String:
	return Defs.UPGRADES[what].name if Defs.UPGRADES.has(what) else Defs.UNITS[what].name


## Whether `owner` has a finished building or an upgrade. The economy floor knows better.
func meets(_owner: int, _what: String) -> bool:
	return true


func good_target(u: Unit, a: String, t: Unit) -> bool:
	var ab := spot(a)
	if t == null or t.hp <= 0.0 or t.d.has("resource") or t.d.has("ghost") or t.inside != 0:
		return false
	match ab.aim:
		"enemy":
			if not may_attack(u, t): return false
		"ally":
			if t.team != u.team or t == u: return false
		"unit":
			if t == u or t.structure or not can_see(u.team, t): return false
		"hall":
			return t.team == u.team and t.d.has("larva") and t.built >= 1.0
		"own_building":
			return t.owner == u.owner and t.structure and t.built >= 1.0
	match ab.get("only", ""):
		"bio": return t.attr("bio") and not t.structure
		"unit": return not t.structure and not t.d.has("hero") and not t.d.has("rail") and (a == "devour" or not t.attr("massive"))
		"structure": return t.structure
		"mech_psi": return (t.attr("mech") or t.attr("psionic")) and not t.structure
		"air": return t.air
		"energy": return t.energy > 0.0
		"liftable": return not t.air and not t.structure and not t.attr("massive") and not t.d.has("rail")
	if a == "load":
		return t.owner == u.owner and not t.air and not t.structure and room_for(u, t)
	if a == "mirage":
		return not t.structure and not t.mirage and not t.d.has("hero")
	return true


func cargo_size(t: Unit) -> int:
	return clampi(ceili(float(t.d.supply)), 1, 8)


func room_for(u: Unit, t: Unit) -> bool:
	var used := 0
	for id: int in u.cargo:
		var c := unit(id)
		if c != null:
			used += cargo_size(c)
	if u.d.has("bunker") and not (t.attr("bio") and t.attr("light") or t.kind in ["sapper", "marksman", "mechanic"]):
		return false
	return used + cargo_size(t) <= int(u.d.hold)


func board(u: Unit, t: Unit) -> void:
	if not room_for(u, t):
		return
	t.inside = u.id
	t.orders.clear()
	t.moving = false
	t.tgt = 0
	u.cargo.append(t.id)


func let_out(u: Unit, at: Vector2) -> void:
	var i := 0
	for id: int in u.cargo:
		var c := unit(id)
		if c == null:
			continue
		c.inside = 0
		c.pos = near_free(at + Vector2.from_angle(i * 2.4) * (0.4 + 0.35 * sqrt(i) + (u.r if u.structure else 0.0)))
		c.was = c.pos
		c.home = c.pos
		i += 1
	u.cargo.clear()


## Runs a cast order; true when it is over.
func run_cast(u: Unit, o: Dictionary) -> bool:
	var a: String = o.a
	var ab := spot(a)
	var t: Unit = unit(o.get("u", 0))
	if cast_error(u, a) != "":
		return true
	var at: Vector2 = o.get("p", u.pos)
	if ab.has("aim") and ab.aim != "point":
		if not good_target(u, a, t):
			return true
		at = t.pos
	if ab.has("clamp"):
		at = u.pos + (at - u.pos).limit_length(ab.range)
	elif ab.has("aim") and not ab.has("free"):
		var reach: float = ab.range + u.r + (t.r if t != null else 0.0)
		if u.pos.distance_to(at) > reach:
			go(u, at, reach * 0.95)
			return u.d.speed <= 0.0 or u.d.has("rooted")
	u.moving = false
	if at != u.pos:
		u.face = (at - u.pos).angle()
	begin_cast(u, a, at, t)
	return true


func begin_cast(u: Unit, a: String, at: Vector2, t: Unit) -> void:
	var ab := spot(a)
	var p: RefCounted = players[u.owner]
	if ab.has("toggle") and u.buff("cloak"):
		u.buffs.erase("cloak")
		return
	u.energy -= ab.get("energy", 0.0)
	if ab.has("cd"):
		u.ab_cd[a] = tick + Defs.ticks(ab.cd)
	if ab.has("hp"):
		u.hp -= ab.hp
	if ab.has("cost"):
		p.ore -= ab.cost[0]
		p.gas -= ab.cost[1]
	u.cast_tick = tick
	emit("cast", u.pos, {"u": u.id, "a": a, "to": at, "t": t.id if t != null else 0})
	if ab.has("grow"):
		var time: float = Defs.UNITS[ab.grow].time
		add_buff(u, "egg", time)
		u.channel = {"a": a, "end": tick + Defs.ticks(time), "from": tick, "p": at, "u": 0}
	elif ab.has("to"):
		var time: float = ab.time
		if ab.has("faster") and p.up(ab.faster):
			time /= 3.0
		if p.up("servos") and u.d.race == "humans":
			time /= 2.0
		u.channel = {"a": a, "end": tick + Defs.ticks(time), "from": tick, "p": at, "u": 0}
	elif ab.has("channel"):
		u.channel = {"a": a, "end": tick + Defs.ticks(ab.channel), "from": tick, "p": at, "u": t.id if t != null else 0}
		if a == "lift":
			add_buff(t, "lift", ab.channel)
		elif a == "nuke":
			zones.append({"k": "nuke", "pos": at, "r": float(ab.r), "until": tick + Defs.ticks(ab.channel), "team": u.team, "owner": u.owner, "src": u.id})
	else:
		_effect(u, a, at, t)


## One tick of what a unit is casting; true while it goes on.
func _channel(u: Unit) -> bool:
	if u.channel.is_empty():
		return false
	var c: Dictionary = u.channel
	var ab := spot(c.a)
	var t := unit(c.u)
	if u.stunned and not u.buff("egg"):
		u.channel = {}
		return false
	if c.u != 0 and (t == null or t.hp <= 0.0):
		u.channel = {}
		return false
	if t != null:
		u.face = (t.pos - u.pos).angle()
	match c.a:
		"barrage":
			add_buff(t, "stun", 0.2)
			if (tick - c.from) % 4 == 0:
				emit("fire", u.pos, {"u": u.id, "t": t.id, "w": u.d.w[0], "to": t.pos, "kind": u.kind})
				hurt(t, ab.dmg * 4.0 / (ab.channel * TICK), u)
		"caustic":
			hurt(t, ab.dps * DT, u)
			if tick % 6 == 0:
				emit("spray", u.pos, {"to": t.pos})
		"snipe":
			if gap(u, t) > 14.0:
				u.channel = {}
				return false
	if tick < c.end:
		return true
	u.channel = {}
	if ab.has("grow"):
		_become(u, ab.grow)
		u.buffs.erase("egg")
		if ab.grow == "gazer":
			_renew_grounds()
	elif ab.has("to"):
		_become(u, ab.to)
		if ab.has("aim"):
			u.zone = c.p
			u.face = (c.p - u.pos).angle()
		else:
			u.zone = Vector2.INF
		if ab.to == "seed_gate_set" or c.a == "unphase":
			_renew_grounds()
	else:
		_effect(u, c.a, c.p, t)
	return false


func _become(u: Unit, kind: String) -> void:
	var part := u.hp / u.hp_max
	_wear(u, kind)
	var top := max_hp(u) * (float(diff.hp) if u.team == 1 else 1.0)
	u.hp_max = top
	u.hp = top * part
	u.path_to = Vector2.INF
	u.tgt = 0
	if not u.air:
		u.pos = near_free(u.pos)
	u.home = u.pos
	emit("morph", u.pos, {"u": u.id})


func _zone(k: String, u: Unit, at: Vector2, ab: Dictionary, more := {}) -> Dictionary:
	var z := {"k": k, "pos": at, "r": float(ab.get("r", 1.0)), "until": tick + Defs.ticks(ab.get("time", 1.0)), "from": tick, "team": u.team, "owner": u.owner, "src": u.id, "ab": ab}
	z.merge(more, true)
	zones.append(z)
	return z


func _effect(u: Unit, a: String, at: Vector2, t: Unit) -> void:
	var ab := spot(a)
	match a:
		"stim", "stim_heavy":
			add_buff(u, "stim", ab.time)
		"cloak", "cloak_ship":
			add_buff(u, "cloak", 9999.0)
		"blast_charge":
			_zone("charge", u, at, ab, {"until": tick + Defs.ticks(ab.fuse)})
		"snipe":
			var d: float = ab.dmg + (ab.plus.psionic if t.attr("psionic") else 0)
			hurt(t, d, u)
			emit("beam", u.pos, {"to": t.pos, "color": "ffe9a8", "wide": 3})
		"blackout":
			emit("boom", at, {"r": ab.r, "tone": "cyan"})
			for o in near(at, ab.r, 1 - u.team):
				o.shield = maxf(0.0, o.shield - ab.burn)
				o.energy = 0.0
				o.buffs.erase("cloak")
		"nuke":
			emit("nuke", at, {"r": ab.r})
			for o in near(at, ab.r, 1 - u.team):
				var share := 1.0 if o.pos.distance_to(at) < ab.r * 0.5 else 0.6
				hurt(o, (ab.dmg + (ab.b if o.structure else 0)) * share, u)
		"lock_on":
			add_buff(u, "locking", ab.time, t.id)
		"barrage", "caustic", "lift":
			pass
		"load":
			board(u, t)
		"unload":
			let_out(u, u.pos if not u.structure else u.pos)
		"boost":
			add_buff(u, "boost", ab.time)
		"autogun":
			var g := spawn("autogun", u.owner, near_free(at))
			g.dies = tick + Defs.ticks(ab.time)
		"jam":
			add_buff(t, "jam", ab.time)
		"corrode":
			emit("boom", at, {"r": ab.r, "tone": "purple"})
			for o in near(at, ab.r, 1 - u.team):
				add_buff(o, "corrode", ab.time)
		"yamato", "yamato_free":
			emit("beam", u.pos, {"to": t.pos, "color": "ff9a3c", "wide": 7})
			emit("boom", t.pos, {"r": 2.0, "tone": "fire"})
			hurt(t, ab.dmg, u)
		"jump":
			emit("blink", u.pos, {"to": at})
			u.pos = at
			u.was = at
			emit("boom", at, {"r": 2.0, "tone": "cyan"})
		"bile":
			_zone("bile", u, at, ab, {"until": tick + Defs.ticks(ab.fuse), "start": u.pos})
		"inject":
			t.buffs["inject"] = {"until": tick + 21 * TICK, "v": 3}
			emit("mend", t.pos, {"r": 2.0})
		"tumor", "tumor_spread":
			var c := at.floor() + Vector2(0.5, 0.5)
			if on_moss(c) and free_at(c):
				var b := spawn("tumor", u.owner, c)
				b.ab_cd["tumor_spread"] = tick + 14 * TICK
				if a == "tumor_spread":
					u.ab_cd["tumor_spread_used"] = 1
		"transfuse":
			t.hp = minf(t.hp_max, t.hp + ab.heal)
			add_buff(t, "heal", 7.0, 50.0 / 7.0)
			emit("mend", t.pos, {"r": t.r})
		"fungus":
			emit("fungus", at, {"r": ab.r})
			for o in near(at, ab.r, 1 - u.team):
				if not o.structure:
					add_buff(o, "fungus_hold", ab.time)
					add_buff(o, "plague", ab.time, ab.dmg / ab.time)
		"dominate":
			var was := t.owner
			t.owner = u.owner
			t.team = u.team
			t.orders.clear()
			t.tgt = 0
			add_buff(t, "control", ab.time, was)
			emit("beam", u.pos, {"to": t.pos, "color": "c86bff", "wide": 3})
		"sprout":
			var s := spawn("sporeling", u.owner, near_free(at))
			s.dies = tick + Defs.ticks(ab.time)
		"hatch":
			for i in 2:
				var s := spawn("locust", u.owner, near_free(u.pos + Vector2.from_angle(u.face + i - 0.5)))
				s.dies = tick + Defs.ticks(ab.time)
				s.orders = [{"t": "amove", "p": at}]
		"abduct":
			emit("tongue", u.pos, {"to": t.pos})
			t.pos = near_free(u.pos + (t.pos - u.pos).normalized() * (u.r + t.r)) if not t.air else u.pos + (t.pos - u.pos).normalized()
			t.was = t.pos
			t.path_to = Vector2.INF
			add_buff(t, "stun", 0.3)
		"murk":
			_zone("murk", u, at, ab)
		"plague":
			emit("boom", at, {"r": ab.r, "tone": "leaf"})
			for o in near(at, ab.r, 1 - u.team):
				if o.air:
					add_buff(o, "plague", ab.time, ab.dps)
		"drink":
			add_buff(t, "melt", ab.time, 200.0 / ab.time)
			add_buff(u, "drinking", ab.time, 50.0 / ab.time)
		"impostor":
			var s := spawn("changeling", u.owner, near_free(at))
			s.dies = tick + Defs.ticks(ab.time)
		"gum":
			add_buff(t, "stop_work", ab.time)
			emit("fungus", t.pos, {"r": t.r})
		"leap":
			emit("blink", u.pos, {"to": at})
			u.pos = near_free(at)
			u.path_to = Vector2.INF
			emit("boom", u.pos, {"r": ab.r, "tone": "gold"})
			for o in near(u.pos, ab.r, 1 - u.team):
				hurt(o, ab.dmg * (1.0 + 0.1 * players[u.owner].hero_level), u)
				if not o.structure and not o.attr("massive"):
					add_buff(o, "stun", 0.8)
		"roar":
			emit("ring", u.pos, {"r": ab.r, "color": "ffb347"})
			for o in near(u.pos, ab.r, 1 - u.team):
				if not o.structure and not o.attr("massive"):
					add_buff(o, "fear", ab.time)
					o.orders.push_front({"t": "flee", "p": o.pos + (o.pos - u.pos).normalized() * 8.0, "until": tick + Defs.ticks(ab.time)})
		"devour":
			hurt(t, ab.dmg if t.attr("massive") else 9999.0, u)
			u.hp = minf(u.hp_max, u.hp + 200.0)
			emit("mend", u.pos, {"r": 1.0})
		"blink", "blink_dark":
			emit("blink", u.pos, {"to": at})
			u.pos = near_free(at)
			u.path_to = Vector2.INF
		"ward":
			_zone("ward", u, u.pos, ab, {"on": u.id})
		"wall_in":
			_zone("wall", u, at, ab)
		"mirage":
			for i in 2:
				var c := spawn(t.kind, u.owner, near_free(t.pos + Vector2.from_angle(i * PI + 0.7) * (t.r + 0.5)) if not t.air else t.pos + Vector2.from_angle(i * PI))
				c.mirage = true
				c.dies = tick + Defs.ticks(ab.time)
		"shade":
			var s := spawn("fern_shade", u.owner, u.pos)
			s.orders = [{"t": "move", "p": at}]
			s.dies = tick + Defs.ticks(ab.time)
			add_buff(u, "shaded", ab.time + 1.0, s.id)
		"storm", "storm_hex":
			_zone("storm", u, at, ab)
		"backfire":
			hurt(t, t.energy * 0.5, u)
			t.energy = 0.0
			emit("boom", t.pos, {"r": 1.0, "tone": "cyan"})
		"merge":
			var mate: Unit = null
			for o in near(u.pos, 8.0, u.team):
				if o != u and o.owner == u.owner and o.kind in ["sporecaller", "nightthorn"] and not o.buff("merged") and (mate == null or o.pos.distance_to(u.pos) < mate.pos.distance_to(u.pos)):
					mate = o
			if mate != null and not u.buff("merged"):
				add_buff(u, "merged", 1.0)
				add_buff(mate, "merged", 1.0)
				var b := spawn("elder_bloom", u.owner, near_free((u.pos + mate.pos) / 2.0))
				add_buff(b, "egg", 3.0)
				for o: Unit in [u, mate]:
					o.mirage = true # leaves without a death of its own
					o.guard_t = tick + 9999
					kill(o, null)
		"nova_ball":
			_zone("nova", u, u.pos, ab, {"to": at})
		"align":
			add_buff(u, "aligned", ab.time)
		"reveal":
			_zone("reveal", u, at, ab, {"detects": true, "sight": float(ab.r)})
		"stasis":
			_zone("trap", u, at, ab, {"until": tick + Defs.ticks(ab.life)})
		"canopy":
			_zone("canopy", u, u.pos, ab, {"on": u.id})
		"timewarp":
			_zone("warp", u, at, ab)
		"recall":
			emit("ring", at, {"r": ab.r, "color": "9ad8ff"})
			var i := 0
			for o in near(at, ab.r, u.team):
				if o.owner == u.owner and not o.structure and o != u and not o.d.has("rail"):
					var q := u.pos + Vector2.from_angle(i * 2.4) * 0.7 * sqrt(i + 1.0)
					o.pos = q if o.air else near_free(q)
					o.was = o.pos
					o.path_to = Vector2.INF
					i += 1
		"mule":
			for i in 2:
				var m := spawn("mechanic", u.owner, near_free(u.pos + Vector2(0, u.r + 0.6 + i * 0.5)))
				m.dies = tick + Defs.ticks(ab.time)
				m.tag = "loader"
		"scan":
			_zone("reveal", u, at, ab, {"detects": true, "sight": float(ab.r)})
		"quicken":
			add_buff(t, "quicken", ab.time)
			emit("mend", t.pos, {"r": t.r})


## Areas on the ground and what they do each tick.
func _zones() -> void:
	var keep: Array = []
	for z: Dictionary in zones:
		var ab: Dictionary = z.get("ab", {})
		if z.has("on"):
			var u := unit(z.on)
			if u == null or u.hp <= 0.0:
				continue
			z.pos = u.pos
		var over: bool = tick >= z.until
		match z.k:
			"storm":
				if (tick - z.from) % 4 == 0:
					for o in near(z.pos, z.r, 1 - z.team):
						if not o.structure:
							hurt(o, ab.dmg * 4.0 / (ab.time * TICK), unit(z.src))
			"ward":
				for o in near(z.pos, z.r, z.team):
					add_buff(o, "ward", 0.2)
			"canopy":
				for o in near(z.pos, z.r, z.team):
					if o.id != z.on:
						add_buff(o, "canopy", 0.3)
			"warp":
				for o in near(z.pos, z.r, 1 - z.team):
					add_buff(o, "warp", 0.2, 0.5)
			"murk":
				for o in near(z.pos, z.r, 1 - z.team):
					if not o.air and not o.structure:
						add_buff(o, "murk", 0.3)
			"wall":
				for t in 2:
					for o in near(z.pos, z.r - 0.2, t):
						if o.air or o.structure or o.d.has("rail") or o.d.has("ghost"):
							continue
						if o.attr("massive"):
							over = true
							continue
						var off: Vector2 = o.pos - z.pos
						if off == Vector2.ZERO:
							off = Vector2.RIGHT
						_shift(o, z.pos + off.normalized() * (z.r + o.r))
			"nova":
				var to: Vector2 = z.to - z.pos
				z.pos += to.limit_length(5.95 * DT)
				if over:
					emit("boom", z.pos, {"r": z.r + 0.5, "tone": "cyan"})
					for o in near(z.pos, z.r, 1 - z.team):
						if not o.air:
							hurt(o, ab.dmg + (ab.plus_shield if o.shield > 0.0 else 0), unit(z.src))
			"trap":
				if tick - z.from > 3 * TICK:
					for o in near(z.pos, 1.5, 1 - z.team):
						if not o.structure and not o.air and not o.d.has("rail"):
							over = true
					if over and tick < z.until:
						emit("boom", z.pos, {"r": 2.0, "tone": "cyan"})
						for o in near(z.pos, z.r, 1 - z.team):
							if not o.structure and not o.d.has("rail"):
								add_buff(o, "stasis", ab.time)
			"charge":
				if over:
					emit("boom", z.pos, {"r": z.r, "tone": "fire"})
					for o in near(z.pos, z.r, 1 - z.team):
						hurt(o, ab.dmg, unit(z.src))
						if not o.structure and not o.attr("massive") and not o.air:
							_shift(o, o.pos + (o.pos - z.pos).normalized() * 2.0)
							add_buff(o, "stun", 0.3)
			"bile":
				if over:
					emit("boom", z.pos, {"r": 1.0, "tone": "leaf"})
					for o in near(z.pos, z.r, 1 - z.team):
						hurt(o, ab.dmg, unit(z.src))
					for y: Dictionary in zones:
						if y.k == "wall" and y.pos.distance_to(z.pos) < y.r:
							y.until = tick
			"nuke":
				var u := unit(z.src)
				if u == null or u.channel.get("a", "") != "nuke":
					over = true
			_:
				_zone_more(z, over)
		if not over:
			keep.append(z)
		elif z.k == "moss":
			_renew_grounds()
	zones = keep


func _zone_more(_z: Dictionary, _over: bool) -> void:
	pass


## What a unit's own passives and long casts do, each tick.
func _live(u: Unit, dt := DT) -> void:
	if u.energy_max > 0.0 and u.energy < u.energy_max:
		u.energy += 0.7875 * dt
	if u.buff("cloak"):
		u.energy -= 1.26 * dt
		if u.energy <= 0.0:
			u.buffs.erase("cloak")
	if u.buff("drinking"):
		u.energy = minf(u.energy_max, u.energy + u.buffs.drinking.v * dt)
	if u.d.regen > 0.0 and u.hp < u.hp_max:
		u.hp = minf(u.hp_max, u.hp + u.d.regen * dt)
	if u.d.has("mend") and u.hp < u.hp_max and tick - u.hit_tick > 7 * TICK:
		u.hp = minf(u.hp_max, u.hp + 2.8 * dt)
	if u.shield < u.shield_max and tick - u.hit_tick > 7 * TICK:
		u.shield = minf(u.shield_max, u.shield + 2.8 * dt)
	if u.buff("locking"):
		var t := unit(u.buffs.locking.v)
		if not may_attack(u, t) or gap(u, t) > 14.0:
			u.buffs.erase("locking")
		elif tick % 8 == u.id % 8:
			hurt(t, 400.0 * 8.0 / (14.0 * TICK), u)
			u.fire_tick = tick
			emit("fire", u.pos, {"u": u.id, "t": t.id, "w": u.d.w[0], "to": t.pos, "kind": u.kind})
	if u.buff("shaded") and u.buffs.shaded.until - tick <= TICK:
		var s := unit(u.buffs.shaded.v)
		if s != null:
			emit("blink", u.pos, {"to": s.pos})
			u.pos = near_free(s.pos)
			u.path_to = Vector2.INF
			s.mirage = true
			kill(s, null)
		u.buffs.erase("shaded")
	if u.d.has("heal") and u.energy >= 1.0:
		_heal(u)
	if u.d.has("charge_up") and u.energy >= 1.0 and u.built >= 1.0:
		var c: Dictionary = u.d.charge_up
		for o in near(u.pos, c.r, u.team):
			if o.shield < o.shield_max and o != u:
				var give := minf(c.rate * DT, o.shield_max - o.shield)
				o.shield += give
				u.energy -= give / c.per
				if tick % 5 == 0:
					emit("beam", u.pos, {"to": o.pos, "color": "8fe6ff", "wide": 2})
				break


func _heal(u: Unit) -> void:
	var h: Dictionary = u.d.heal
	var t := unit(u.tgt)
	if t == null or t.team != u.team or t.hp >= t.hp_max or t.hp <= 0.0 or gap(u, t) > h.r:
		u.tgt = 0
		if (tick + u.id) % 6 != 0:
			return
		var low := 1.0
		for o in near(u.pos, h.r + u.r, u.team):
			if o != u and o.attr(h.attr) and not o.structure and o.hp < o.hp_max and o.hp / o.hp_max < low and not o.d.has("worker"):
				low = o.hp / o.hp_max
				u.tgt = o.id
		return
	t.hp = minf(t.hp_max, t.hp + h.rate * DT)
	u.energy -= h.rate * DT / h.per
	u.cast_tick = tick
	if tick % 5 == u.id % 5:
		emit("beam", u.pos, {"to": t.pos, "color": "b8ff9e", "wide": 2})
