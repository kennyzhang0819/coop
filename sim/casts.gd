extends "res://sim/combat.gd"
## Every ability of a unit: whether it can, what it does, and the areas it leaves behind.


func spot(kind: String) -> Dictionary:
	return Defs.ABILITIES[kind]


## Why a unit cannot cast now, or "".
func cast_error(u: Unit, a: String) -> String:
	var ab := spot(a)
	var p: RefCounted = players[u.owner]
	if u.stunned or u.built < 1.0 or u.mirage or u.inside != 0 or not a in u.d.abilities:
		return "Cannot do that now"
	if a == "shade" and u.buff("shaded"):
		return "" # calls it back
	if ab.has("jumps") and u.rooted:
		return "Cannot move now"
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
	if ab.has("cost") and p.ore < ab.cost[0]:
		return "Not enough ore"
	if ab.has("cost") and p.gas < ab.cost[1]:
		return "Not enough oil"
	if ab.has("grow"):
		var more := float(Defs.UNITS[ab.grow].supply) - float(u.d.supply)
		if more > 0.0 and p.supply + more > p.supply_max:
			return "The army is full"
	if a == "unload" and u.cargo.is_empty():
		return "No units inside"
	return ""


func name_of(what: String) -> String:
	if what.begins_with("size "): # of the Hunger
		return Defs.UNITS[Defs.COMMANDERS.hunger.hero.kind].name + " at " + what
	if Defs.NODES.has(what):
		return "the node " + Defs.NODES[what].name
	return Defs.UPGRADES[what].name if Defs.UPGRADES.has(what) else Defs.UNITS[what].name


## Whether `owner` has a finished building or an upgrade. The economy floor knows better.
func meets(_owner: int, _what: String) -> bool:
	return true


func range_of(u: Unit, a: String) -> float:
	if a == "load" and u.d.has("load_r"):
		return u.d.load_r
	return float(spot(a).get("range", 0.0)) + (2.0 if a == "defend" and players[u.owner].up("big_guns") else 0.0)


## Why an ability cannot go to a place, or "".
func point_error(u: Unit, a: String, at: Vector2) -> String:
	var ab := spot(a)
	if not Rect2(Vector2.ZERO, size).has_point(at):
		return "Not on the map"
	if ab.has("clamp"):
		at = u.pos + (at - u.pos).limit_length(range_of(u, a))
	if ab.has("sight") and u.team == 0 and not seen_at(at):
		return "Needs sight there"
	return ""


## Too heavy or too fast in the ground to be pushed, stunned or scared.
func firm(t: Unit) -> bool:
	return t.attr("structure") or t.attr("massive") or t.d.has("rail")


func good_target(u: Unit, a: String, t: Unit) -> bool:
	var ab := spot(a)
	if t == null or t.hp <= 0.0 or t.team > 1 or t.d.has("resource") or t.d.has("ghost") or t.inside != 0 or t.buff("stasis") or t.buff("leap"):
		return false
	var house := t.attr("structure")
	match ab.aim:
		"enemy":
			if not may_attack(u, t) and not (ab.has("friend") and may_hit(u, t)): return false
		"ally":
			if t.team != u.team or t == u: return false
		"unit":
			if t == u or house or t.d.has("rail") or not can_see(u.team, t) or (t.team == u.team and t.owner != u.owner): return false
		"hall":
			return t.team == u.team and hatches(t) and t.built >= 1.0
		"own_building":
			return t.owner == u.owner and t.structure and t.built >= 1.0
	match ab.get("only", ""):
		"bio": return t.attr("bio") and (not house or ab.has("houses"))
		"unit": return not house and not t.d.has("hero") and not t.d.has("rail") and not t.buff("egg") and not t.buff("control")
		"structure": return house and not (a == "gum" and not t.structure)
		"mech_psi": return (t.attr("mech") or t.attr("psionic")) and not house
		"air": return t.air
		"energy": return t.energy > 0.0 and not house
		"liftable": return not t.air and not t.lifted and not firm(t)
	if a == "load":
		return may_board(t, u)
	if a == "mirage":
		return not house and not t.mirage and not t.d.has("hero") and not t.d.has("unique") and not t.buff("egg") and t.dies == 0
	return true


## Why an ability cannot go to somebody, in words for the player, or "".
func target_error(u: Unit, a: String, t: Unit) -> String:
	if good_target(u, a, t):
		return ""
	var ab := spot(a)
	if t == null or t.hp <= 0.0:
		return "It is gone"
	if t == u:
		return "Not on itself"
	if t.d.has("resource") or t.team > 1 or not ab.has("aim"):
		return "Not a target for that"
	if t.buff("stasis"):
		return "Nothing can reach it now"
	if t.team != u.team and not can_see(u.team, t):
		return "Cannot be seen"
	match ab.aim:
		"enemy":
			if t.team == u.team and not ab.has("friend"): return "Only on an enemy"
		"ally":
			if t.team != u.team: return "Only on an ally"
		"hall":
			return "Only on a den"
		"own_building":
			return "Only on your own building"
		"unit":
			if t.structure: return "Not on structures"
			if t.team == u.team: return "Not on your ally's units"
	match ab.get("only", ""):
		"bio": return "Only on the living" if not t.attr("bio") else "Not on structures"
		"structure": return "Only on structures"
		"mech_psi": return "Only on machines and psionics"
		"air": return "Only on air units"
		"energy": return "It has no energy"
		"liftable": return "It is in the air" if t.air or t.lifted else "Too heavy"
		"unit": return "Not on structures" if t.attr("structure") else "Not on that one"
	if a == "load":
		return "Not your unit" if t.owner != u.owner else ("No room" if not t.air and not t.structure and not room_for(u, t) else "Cannot be carried")
	return "Not a target for that"


func cargo_size(t: Unit) -> int:
	return int(t.d.get("size", clampi(ceili(float(t.d.supply)), 1, 8)))


func may_board(t: Unit, u: Unit) -> bool:
	return u.hp > 0.0 and u.built >= 1.0 and u != t and t.owner == u.owner and not t.air and not t.attr("structure") and not t.lifted and not t.d.has("rooted") and not t.d.has("rail") and not t.d.has("ghost") and not t.buff("egg") and not t.buff("stasis") and room_for(u, t)


func room_for(u: Unit, t: Unit) -> bool:
	if not u.d.has("hold"):
		return false
	var used := 0
	for id: int in u.cargo:
		var c := unit(id)
		if c != null:
			used += cargo_size(c)
	if u.d.has("bunker") and not (t.attr("bio") and t.attr("light") or t.kind in ["sapper", "marksman"]):
		return false
	return used + cargo_size(t) <= int(u.d.hold)


func board(u: Unit, t: Unit) -> void:
	if not may_board(t, u):
		return
	t.inside = u.id
	t.channel = {}
	t.path_to = Vector2.INF
	t.buffs.erase("locking")
	t.orders.clear()
	t.moving = false
	t.tgt = 0
	t.wet = true # it shoots from the wall now
	u.cargo.append(t.id)


func let_out(u: Unit, at: Vector2) -> void:
	var i := 0
	for id: int in u.cargo:
		var c := unit(id)
		if c == null:
			continue
		c.inside = 0
		put_at(c, near_free(at + Vector2.from_angle(i * 2.4) * (0.4 + 0.35 * sqrt(i) + (u.r if u.structure else 0.0))))
		i += 1
	u.cargo.clear()


## Somebody is somewhere else at once.
func put_at(u: Unit, at: Vector2) -> void:
	u.pos = at
	if not u.flies and not u.structure and free_at(at):
		u.pos = _way_out(u)
		at = u.pos
	u.was = at
	u.home = at
	u.stray = false
	u.path_to = Vector2.INF
	u.stuck_at = at
	u.coast = 0


## He comes down where he aimed, and what stands there feels it.
func _landed(u: Unit, b: Dictionary) -> void:
	var ab := spot(b.v.a)
	var killed := u.kills
	put_at(u, b.v.to)
	_enlist(u)
	emit("landed", u.pos, {"u": u.id, "a": b.v.a})
	for o in near(u.pos, ab.r, 1 - u.team):
		hurt(o, ab.dmg * (1.0 + 0.1 * (players[u.owner].hero_level - 1)), u)
		if not firm(o):
			add_buff(o, "stun", 0.8)
	if u.kills > killed and (players[u.owner].up("s_spring") or players[u.owner].up("e_leap")):
		u.ab_cd.erase(b.v.a)
	if mission != null and mission.d.has("mode"):
		mission.landed(self, u, b.v.a, u.kills > killed)


## Runs a cast order; true when it is over.
func run_cast(u: Unit, o: Dictionary) -> bool:
	var a: String = o.a
	var ab := spot(a)
	var t: Unit = unit(o.get("u", 0))
	if a == "merge":
		return _merge(u, t)
	var err := cast_error(u, a)
	if err == "" and ab.get("aim", "") == "point":
		err = point_error(u, a, o.get("p", u.pos))
	if err != "":
		emit("error", u.pos, {"text": err, "owner": u.owner})
		return true
	var at: Vector2 = o.get("p", u.pos)
	var far := range_of(u, a)
	if ab.has("aim") and ab.aim != "point":
		if not good_target(u, a, t):
			return true
		at = t.pos
	if ab.has("clamp"):
		at = u.pos + (at - u.pos).limit_length(far)
	elif ab.has("aim") and not ab.has("free") and not (a == "unload" and (u.structure or u.d.has("rooted"))):
		var reach: float = far + u.r + (t.r if t != null else 0.0)
		if u.pos.distance_to(at) > reach:
			go(u, at, reach * 0.95)
			if u.d.speed <= 0.0 or u.d.has("rooted"):
				emit("error", u.pos, {"text": "Out of range", "owner": u.owner})
				return true
			return false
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
	if a == "shade" and u.buff("shaded"):
		if unit(u.buffs.shaded.v) != null:
			gone(unit(u.buffs.shaded.v))
		u.buffs.erase("shaded")
		return
	u.energy -= ab.get("energy", 0.0)
	if ab.has("cd"):
		u.ab_cd[a] = tick + Defs.ticks(20.0 if a == "barrage" and p.up("m_iron") else float(ab.cd))
	if ab.has("hp"):
		u.hp -= ab.hp
	if ab.has("cost"):
		p.ore -= ab.cost[0]
		p.gas -= ab.cost[1]
	u.cast_tick = tick
	emit("cast", u.pos, {"u": u.id, "a": a, "to": at, "t": t.id if t != null else 0})
	if ab.has("grow"):
		var time: float = Defs.UNITS[ab.grow].time
		add_buff(u, "egg", time + 1.0)
		p.supply += maxf(0.0, float(Defs.UNITS[ab.grow].supply) - float(u.d.supply))
		u.channel = {"a": a, "end": tick + Defs.ticks(time), "from": tick, "p": at, "u": 0}
	elif ab.has("to"):
		var time: float = ab.time
		if ab.has("faster") and p.up(ab.faster):
			time /= 3.0
		if p.up("servos") and u.d.race == "humans":
			time /= 2.0
		if a in ["siege", "unsiege"] and p.up("m_anchor"):
			time = minf(time, 0.7)
		u.channel = {"a": a, "end": tick + Defs.ticks(time), "from": tick, "p": at, "u": 0}
	elif ab.has("channel"):
		u.channel = {"a": a, "end": tick + Defs.ticks(ab.channel), "from": tick, "p": at, "u": t.id if t != null else 0}
		if a == "lift":
			add_buff(t, "lift", ab.channel, 1.0, u.id)
		elif a == "drink":
			add_buff(t, "melt", ab.channel, 200.0 / ab.channel, u.id)
			add_buff(u, "drinking", ab.channel, 50.0 / ab.channel)
		elif a == "dominate":
			var was := t.owner
			t.owner = u.owner
			t.team = u.team
			t.orders.clear()
			t.channel = {}
			t.tgt = 0
			t.home = t.pos
			add_buff(t, "control", ab.channel, was, u.id)
			emit("beam", u.pos, {"to": t.pos, "color": "c86bff", "wide": 3})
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
		if ab.has("to"): # a change of form only waits
			c.end += 1
		else:
			stop_cast(u)
		return false
	if c.u != 0 and (t == null or t.hp <= 0.0 or (t.inside != 0 and c.a != "dominate") or t.buff("stasis") or (t.team != u.team and not can_see(u.team, t))):
		stop_cast(u)
		return false
	if t != null:
		if u.turret == 0.0:
			u.face = (t.pos - u.pos).angle()
		else:
			swing(u, t.pos)
	match c.a:
		"barrage":
			add_buff(t, "stun", 0.2)
			if (tick - c.from) % 4 == 0:
				emit("fire", u.pos, {"u": u.id, "t": t.id, "w": u.d.w[0], "to": t.pos, "kind": u.kind})
				hurt(t, ab.dmg / floorf(ab.channel * TICK / 4.0), u)
		"caustic":
			hurt(t, ab.dps * DT, u)
			if tick % 6 == 0:
				emit("spray", u.pos, {"to": t.pos})
		"snipe":
			if gap(u, t) > 14.0:
				stop_cast(u)
				return false
	if tick < c.end:
		return true
	u.channel = {}
	if ab.has("grow"):
		_become(u, ab.grow)
		u.buffs.erase("egg")
	elif ab.has("to"):
		_become(u, ab.to)
		if ab.has("aim"):
			u.zone = c.p
			u.face = (c.p - u.pos).angle()
		else:
			u.zone = Vector2.INF
		if ab.to.begins_with("seed_gate"):
			_renew_grounds()
	else:
		_effect(u, c.a, c.p, t)
	return false


## Breaks off what a unit is casting. A shot that never left costs nothing.
func stop_cast(u: Unit) -> void:
	if u.channel.is_empty() or not spot(u.channel.a).has("channel"):
		return
	var ab := spot(u.channel.a)
	if ab.has("back"):
		u.energy = minf(u.energy_max, u.energy + ab.get("energy", 0.0))
		u.ab_cd.erase(u.channel.a)
	u.buffs.erase("drinking")
	u.channel = {}


## An egg opens again before its time.
func stop_egg(u: Unit) -> void:
	if u.channel.is_empty() or not spot(u.channel.a).has("grow"):
		return
	var cost: Array = spot(u.channel.a).cost
	players[u.owner].ore += cost[0] * 0.75
	players[u.owner].gas += cost[1] * 0.75
	u.channel = {}
	u.buffs.erase("egg")


func _become(u: Unit, kind: String) -> void:
	var part := u.hp / u.hp_max
	_wear(u, kind)
	var top := max_hp(u) * (float(diff.hp) if u.team == 1 else 1.0)
	u.hp_max = top
	u.hp = top * part
	if u.d.has("energy") and u.energy_max <= 0.0:
		u.energy = u.d.energy[0]
		u.energy_max = u.d.energy[1]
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
	if t != null and t.tame and t.team != u.team: # a spell wakes a camp, whether it hurts or not
		t.hit_tick = tick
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
				add_buff(o, "shown", 7.0)
		"nuke":
			emit("nuke", at, {"r": ab.r})
			for o in near(at, ab.r, 1 - u.team):
				var share := 1.0 if o.pos.distance_to(at) < ab.r * 0.5 else 0.6
				hurt(o, (ab.dmg + (ab.b if o.structure else 0)) * share, u)
		"lock_on":
			add_buff(u, "locking", ab.time, t.id)
		"barrage", "caustic", "lift", "drink", "dominate":
			pass
		"load":
			board(u, t)
		"unload":
			let_out(u, u.pos if u.structure or u.d.has("rooted") else at)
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
			put_at(u, at)
			emit("boom", at, {"r": 2.0, "tone": "cyan"})
		"bile":
			_zone("bile", u, at, ab, {"until": tick + Defs.ticks(ab.fuse), "start": u.pos})
		"transfuse":
			t.hp = minf(t.hp_max, t.hp + ab.heal)
			add_buff(t, "heal", 7.0, 50.0 / 7.0)
			emit("mend", t.pos, {"r": t.r})
		"fungus":
			emit("fungus", at, {"r": ab.r})
			for o in near(at, ab.r, 1 - u.team):
				if not o.structure:
					add_buff(o, "fungus_hold", ab.time, ab.dmg / ab.time, u.id)
					add_buff(o, "shown", ab.time)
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
			var by_me := u.pos + (t.pos - u.pos).normalized() * (u.r + t.r)
			put_at(t, by_me if t.air else near_free(by_me))
			add_buff(t, "stun", 0.3)
		"murk":
			_zone("murk", u, at, ab)
		"plague":
			emit("boom", at, {"r": ab.r, "tone": "leaf"})
			_zone("haze", u, at, ab, {"on": t.id})
		"impostor":
			var s := spawn("changeling", u.owner, near_free(at))
			s.dies = tick + Defs.ticks(ab.time)
		"gum":
			add_buff(t, "stop_work", ab.time)
			emit("fungus", t.pos, {"r": t.r})
		"leap":
			add_buff(u, "leap", ab.flight, {"from": u.pos, "to": near_free(at), "a": a, "since": tick})
			u.stunned = true
			u.moving = false
			_enlist(u)
		"roar":
			if players[u.owner].up("s_howl"):
				for i in 4:
					var wolf := spawn("wolf", u.owner, near_free(u.pos + Vector2.from_angle(i * TAU / 4.0) * 2.0))
					wolf.dies = tick + 20 * TICK
					emit("pod", wolf.pos, {"u": wolf.id})
			emit("ring", u.pos, {"r": ab.r, "color": "ffb347"})
			for o in near(u.pos, ab.r, 1 - u.team):
				if not firm(o):
					stop_cast(o)
					add_buff(o, "fear", ab.time)
					o.orders.push_front({"t": "flee", "p": o.pos + (o.pos - u.pos).normalized() * 8.0, "until": tick + Defs.ticks(ab.time)})
		"devour":
			hurt(t, ab.dmg if t.attr("massive") else 9999.0, u)
			u.hp = minf(u.hp_max, u.hp + 200.0)
			emit("mend", u.pos, {"r": 1.0})
		"blink", "blink_dark":
			emit("blink", u.pos, {"to": at})
			put_at(u, near_free(at))
			if a == "blink" and players[u.owner].up("g_blink"):
				u.shield = minf(u.shield_max, u.shield + 40.0)
		"ward":
			_zone("ward", u, u.pos, ab, {"on": u.id})
		"wall_in":
			_zone("wall", u, at, ab)
		"mirage":
			for i in 2:
				var c := spawn(t.d.get("base", t.kind) if t.d.has("rooted") else t.kind, u.owner, near_free(t.pos + Vector2.from_angle(i * PI + 0.7) * (t.r + 0.5)) if not t.air else t.pos + Vector2.from_angle(i * PI))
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
					put_at(o, q if o.air else near_free(q))
					i += 1
		"scan":
			_zone("reveal", u, at, ab, {"detects": true, "sight": float(ab.r)})
		_:
			if mission != null:
				mission.cast(self, u, a)


func can_merge(u: Unit) -> bool:
	return u != null and u.hp > 0.0 and u.inside == 0 and not u.mirage and not u.buff("egg") and "merge" in u.d.abilities


## Two walk to one another and are one.
func _merge(u: Unit, mate: Unit) -> bool:
	if not can_merge(u) or not can_merge(mate) or mate == u or mate.owner != u.owner:
		return true
	if gap(u, mate) > 0.6:
		go(u, mate.pos, 0.3)
		return false
	var b := spawn("elder_bloom", u.owner, near_free((u.pos + mate.pos) / 2.0))
	add_buff(b, "egg", float(b.d.time))
	emit("cast", b.pos, {"u": b.id, "a": "merge", "to": b.pos, "t": 0})
	gone(u)
	gone(mate)
	return true


## What a unit does by itself: name -> whether it is on.
func auto_of(u: Unit) -> Dictionary:
	var all: Dictionary = u.d.get("auto", {}).duplicate()
	for a: String in all:
		all[a] = u.auto.get(a, all[a])
	return all


## Areas on the ground and what they do each tick.
func _zones() -> void:
	var keep: Array = []
	for z: Dictionary in zones:
		var ab: Dictionary = z.get("ab", {})
		if z.has("on"):
			var u := unit(z.on)
			if u != null and u.hp > 0.0:
				z.pos = u.pos
			elif z.k != "haze":
				continue
		var over: bool = tick >= z.until
		match z.k:
			"storm":
				if (tick - z.from) % 4 == 0 and not over:
					for o in near(z.pos, z.r, 1 - z.team):
						if not o.structure and o.ab_cd.get("_storm", -9) <= tick - 4: # storms do not add up
							o.ab_cd["_storm"] = tick
							hurt(o, ab.dmg / ceilf(ab.time * TICK / 4.0), unit(z.src))
			"haze":
				for o in near(z.pos, z.r, 1 - z.team):
					if o.air:
						add_buff(o, "plague", 0.1, ab.dmg / ab.time, z.src)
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
					if not o.air:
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
						if not firm(o) and not o.air:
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
	zones = keep


func _zone_more(_z: Dictionary, _over: bool) -> void:
	pass


## What a unit's own passives and long casts do, each tick.
func _live(u: Unit, dt := DT) -> void:
	if u.energy_max > 0.0 and u.energy < u.energy_max and not u.buff("cloak"):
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
		if u.stunned or not may_hit(u, t) or gap(u, t) > spot("lock_on").keep:
			u.buffs.erase("locking")
			swing(u, Vector2.INF)
		elif (u.buffs.locking.until - tick) % 8 == 0:
			hurt(t, spot("lock_on").dmg / floorf((spot("lock_on").time * TICK - 1.0) / 8.0), u)
			swing(u, t.pos)
			u.fire_tick = tick
			emit("fire", u.pos, {"u": u.id, "t": t.id, "w": u.d.w[0], "to": t.pos, "kind": u.kind})
	if u.buff("shaded") and u.buffs.shaded.until - tick <= TICK:
		var s := unit(u.buffs.shaded.v)
		if s != null:
			emit("blink", u.pos, {"to": s.pos})
			put_at(u, near_free(s.pos))
			gone(s)
		u.buffs.erase("shaded")
	if u.d.has("auto") and u.auto.get("lock_on", u.d.auto.get("lock_on", false)):
		_auto_lock(u)
	if u.stunned or u.mirage:
		return
	if u.d.has("heal") and u.energy >= 1.0 and u.auto.get("heal", true):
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


func _auto_lock(u: Unit) -> void:
	if (tick + u.id) % 5 != 0 or u.buff("locking") or not (u.orders.is_empty() or u.orders[0].t in ["amove", "hold", "patrol"]):
		return
	var t := unit(u.tgt)
	if t == null or t.team == u.team or t.attr("structure") or cast_error(u, "lock_on") != "" or not good_target(u, "lock_on", t) or gap(u, t) > spot("lock_on").range:
		return
	begin_cast(u, "lock_on", t.pos, t)


## Whether a healer is for that one at all.
func heals(u: Unit, o: Unit) -> bool:
	return not o.structure and not o.attr("structure") if u.d.heal.attr == "any" else not o.structure and o.attr(u.d.heal.attr)


func _heal(u: Unit) -> void:
	var h: Dictionary = u.d.heal
	var t := unit(u.tgt)
	if t == null or t.team != u.team or t.hp >= t.hp_max or t.hp <= 0.0 or t.inside != 0 or gap(u, t) > h.r or not _mine_to_heal(u, t):
		u.tgt = 0
		if (tick + u.id) % 6 != 0:
			return
		var low := 3.0
		for o in near(u.pos, h.r + u.r, u.team):
			if o != u and heals(u, o) and o.hp < o.hp_max and o.hp / o.hp_max < low and _mine_to_heal(u, o):
				low = o.hp / o.hp_max
				u.tgt = o.id
		return
	t.healer = u.id
	t.healed = tick
	t.hp = minf(t.hp_max, t.hp + h.rate * DT)
	u.energy -= h.rate * DT / h.per
	u.cast_tick = tick
	if tick % 5 == u.id % 5:
		emit("beam", u.pos, {"to": t.pos, "color": "b8ff9e", "wide": 2})


func _mine_to_heal(u: Unit, t: Unit) -> bool:
	return t.healer == u.id or tick - t.healed > 2


## Whether a house makes its units out of larvae: economy.gd.
func hatches(_b: Unit) -> bool:
	return false
