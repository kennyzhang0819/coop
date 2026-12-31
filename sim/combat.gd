extends "res://sim/move.gd"
## Who shoots whom, and what it does.

const RACE_LETTER := {"humans": "h", "beasts": "b", "plants": "p", "blight": "b"}


func can_hit(u: Unit, t: Unit, w: Dictionary) -> bool:
	if t.d.get("tall", false):
		return true
	return ("a" if t.air or t.lifted else "g") in w.t


func reach_of(u: Unit, w: Dictionary) -> float:
	var r: float = w.r
	var p: RefCounted = players[u.owner]
	if u.buff("murk") and not u.air:
		return minf(r, 1.0)
	match u.kind:
		"quillback":
			if p.up("quill_range"): r += 1.0
		"croc_set":
			if p.up("croc_range"): r += 2.0
		"sun_reed":
			if p.up("long_reeds"): r += 2.0
		"bomber_set":
			if p.up("big_guns"): r += 2.0
		"guard_tower":
			if p.up("h_range"): r += 1.0
	if u.inside != 0:
		r += 1.0 + (1.0 if p.up("h_range") else 0.0)
	return r


func may_attack(u: Unit, t: Unit) -> bool:
	return t != null and t.hp > 0.0 and t.inside == 0 and t.team != u.team and t.hidden <= 0.0 and not t.d.has("resource") and not t.d.has("ghost") and not t.buff("stasis") and can_see(u.team, t)


## The weapon for this target, or -1.
func weapon_for(u: Unit, t: Unit) -> int:
	if t.tall:
		return 0 if u.armed else -1
	return u.w_air if t.air or t.lifted else u.w_ground


func in_reach(u: Unit, t: Unit, w: Dictionary) -> bool:
	if u.zone != Vector2.INF and w.has("zone"):
		return t.pos.distance_to(u.zone) <= w.zone + t.r
	return _within(u, t, w, reach_of(u, w))


func _within(u: Unit, t: Unit, w: Dictionary, reach: float) -> bool:
	if t.structure or u.zone != Vector2.INF:
		if u.zone != Vector2.INF and w.has("zone"):
			return t.pos.distance_to(u.zone) <= w.zone + t.r
		var g := gap(u, t)
		return g <= reach + 0.05 and (w.min <= 0.0 or g >= w.min)
	var d := u.pos.distance_to(t.pos) - u.r - t.r
	return d <= reach + 0.05 and (d >= 3.0 or w.min <= 0.0 or d >= w.min)


## The best target within `look`: rings of buckets from the inside out, until nothing further away can be better.
func acquire(u: Unit, look: float) -> Unit:
	var team := 1 - u.team
	if u.aims == 0 or (look <= ALERT and not _warned(u.team, u.pos)):
		return null
	var picky: bool = u.d.w[0].has("zone") or u.d.w[0].min > 0.0
	for again in 3:
		var s := _nearest(u, look, team, picky)
		if s < 0:
			return null
		var t := _who[s]
		if t.team == team and may_attack(u, t):
			return t
		_enlist(t) # what is known of it was old
		if _mask[s] != 0:
			return null
	return null


func _nearest(u: Unit, look: float, team: int, picky: bool) -> int:
	var p := u.pos
	var r := u.r
	var aims := u.aims
	var best := -1
	var low := INF
	var reach := look + r
	var cx := clampi(int(p.x) / BUCKET, 0, _bw - 1)
	var cy := clampi(int(p.y) / BUCKET, 0, _bh - 1)
	var ex := p.x - cx * BUCKET
	var ey := p.y - cy * BUCKET
	var edge := minf(minf(ex, BUCKET - ex), minf(ey, BUCKET - ey)) - BUCKET # to the first ring, less one bucket
	var off := team * _cells
	for ring in 30:
		if ring > 0:
			var least := edge + ring * BUCKET
			if least > reach + 2.5 or least - 1.5 - r > low:
				break
		for y in range(maxi(cy - ring, 0), mini(cy + ring, _bh - 1) + 1):
			var row := y * _bw + off
			var stride := 1 if y == cy - ring or y == cy + ring else ring * 2
			for x in range(cx - ring, cx + ring + 1, stride):
				if x < 0 or x >= _bw:
					continue
				var s := _head[x + row]
				while s >= 0:
					if _mask[s] & aims:
						var d := p.distance_to(_px[s]) - _rad[s]
						if d <= reach:
							var score := d - r + _pen[s]
							if score < low or _layer[s] == 3:
								var t := _who[s]
								if t != null:
									if _layer[s] == 3:
										score = gap(u, t) + _pen[s]
									if score < low and (not picky or in_reach(u, t, u.d.w[weapon_for(u, t)])):
										low = score
										best = s
					s = _next[s]
	return best


## Fights what is near; true while it has something to fight. `chase` is how far it goes for it.
func engage(u: Unit, chase: float, from := Vector2.INF) -> bool:
	if not u.armed or u.disarmed or u.stunned:
		return false
	var t: Unit = by_id.get(u.tgt) if u.tgt != 0 else null
	if t != null and (t.hp <= 0.0 or t.team == u.team or t.inside != 0 or _mask[t.slot] == 0 or (chase >= 0.0 and from != Vector2.INF and t.pos.distance_to(from) > chase + 10.0)):
		t = null
		u.tgt = 0
	if t == null or tick >= u.next_look:
		if t == null and not _warned(u.team, u.pos) and chase < 1.0:
			return false
		u.next_look = tick + (STRIDE if t == null else STRIDE * 3)
		if t == null or t.structure or gap(u, t) > 1.5:
			var far := 0.0
			for r in u.reach:
				far = maxf(far, r)
			var n := acquire(u, far + maxf(chase, 0.0))
			if n != null:
				t = n
	if t == null:
		return false
	u.tgt = t.id
	return attack(u, t, chase > 0.0)


## Goes for one target; false if it cannot.
func attack(u: Unit, t: Unit, follow: bool) -> bool:
	var wi := weapon_for(u, t)
	if wi < 0:
		return false
	var w: Dictionary = u.d.w[wi]
	var reach := u.reach[wi]
	if _within(u, t, w, reach):
		u.moving = false
		u.face = (t.pos - u.pos).angle()
		if u.cds[wi] <= 0.0 and not u.disarmed:
			fire(u, wi, t)
		# whatever befalls the target, there is no shot before that
		u.wake = tick + clampi(ceili(u.cds[wi] / (DT * maxf(u.m_attack, 0.1)) - 0.01), 1, 8)
		return true
	if not follow or u.stays:
		return false
	if u.kind == "thornblade" and players[u.owner].up("charge") and not u.buff("charging") and u.ab_cd.get("charge", 0) <= tick and gap(u, t) < 4.0:
		u.ab_cd["charge"] = tick + 7 * TICK
		add_buff(u, "charging", 2.5)
	go(u, t.pos, 0.1, reach + u.r + t.r)
	return true


## Nothing to do for a while but wait, `seconds` at most.
func _rest(u: Unit, seconds := 1.0) -> void:
	u.wake = tick + clampi(ceili(seconds / (DT * maxf(u.m_attack, 0.1)) - 0.01), 1, _until_turn(u))


## Fires at whatever is in reach without stopping.
func strafe(u: Unit) -> void:
	if u.stunned or u.disarmed:
		return
	var t := unit(u.tgt)
	if not may_attack(u, t) or weapon_for(u, t) < 0 or not in_reach(u, t, u.d.w[weapon_for(u, t)]):
		if tick < u.next_look:
			return
		u.next_look = tick + 4
		var reach := 0.0
		for w: Dictionary in u.d.w:
			reach = maxf(reach, reach_of(u, w))
		t = acquire(u, reach)
		u.tgt = t.id if t != null else 0
	if t != null:
		var wi := weapon_for(u, t)
		if u.cds[wi] <= 0.0 and in_reach(u, t, u.d.w[wi]):
			fire(u, wi, t)


func attack_level(u: Unit) -> int:
	return players[u.owner].up(RACE_LETTER.get(u.d.race, "h") + "_attack") if not u.structure else 0


func damage_of(u: Unit, w: Dictionary, t: Unit) -> float:
	var d: float = w.d
	d += attack_level(u) * maxf(1.0, roundf(d * 0.1))
	for a: String in w.b:
		if a == "shield":
			if t.shield > 0.0: d += w.b[a]
		elif a in t.d.attrs:
			d += w.b[a]
	var p: RefCounted = players[u.owner]
	if p.up("blue_flame") and u.kind in ["buggy", "flamer"]:
		if u.kind == "flamer": d += 12
		elif t.attr("light"): d += 5
	if u.buff("aligned") and t.attr("armored"):
		d += 6
	if u.d.has("hero"):
		d *= 1.0 + 0.08 * (players[u.owner].hero_level - 1)
	return d


func fire(u: Unit, wi: int, t: Unit) -> void:
	var w: Dictionary = u.d.w[wi]
	var cd: float = w.cd
	if w.has("drones"):
		cd /= w.drones
	u.cds[wi] = maxf(u.cds[wi], -DT) + cd
	u.fire_tick = tick
	u.heat += 1
	if u.buff("cloak_soft"):
		u.buffs.erase("cloak_soft")
	emit("fire", u.pos, {"u": u.id, "t": t.id, "w": w, "to": t.pos, "kind": u.kind})
	if w.has("line") or w.has("cone"):
		_sweep_line(u, w, t)
	elif w.has("sweep"):
		var across := (t.pos - u.pos).orthogonal().normalized()
		for o in near(t.pos, w.sweep[0], 1 - u.team):
			var off := o.pos - t.pos
			if can_hit(u, o, w) and not o.d.has("ghost") and absf(off.dot(across.orthogonal())) <= w.sweep[1] + o.r:
				strike(u, w, o)
	elif w.fx.begins_with("p/") or w.fx.begins_with("s/"):
		shots.append({"p": u.pos, "was": u.pos, "t": t.id, "to": t.pos, "v": 22.0 if w.fx.begins_with("p/") else 14.0, "w": w, "src": u.id, "u": u, "fx": w.fx, "left": w.bounce[0] if w.has("bounce") else 0, "share": 1.0, "hit": [], "arc": w.get("arc", false)})
	else:
		land_hit(u, w, t, t.pos)
	if w.has("suicide"):
		kill(u, null)


func _sweep_line(u: Unit, w: Dictionary, t: Unit) -> void:
	var dir := (t.pos - u.pos).normalized()
	var far := reach_of(u, w) + u.r
	for o in near(u.pos, far + 0.5, 1 - u.team):
		if not can_hit(u, o, w) or o.d.has("ghost") or not may_attack(u, o) and o != t:
			continue
		var off := o.pos - u.pos
		if w.has("cone"):
			if absf(off.angle_to(dir)) <= deg_to_rad(w.cone) + 0.1 or o == t:
				strike(u, w, o)
		elif off.dot(dir) > 0.0 and absf(off.dot(dir.orthogonal())) <= w.line + o.r:
			strike(u, w, o)


## A hit arrives at `at`, on `t` if it still lives.
func land_hit(u: Unit, w: Dictionary, t: Unit, at: Vector2, share := 1.0) -> void:
	if w.has("splash"):
		var amount: float = w.splash[1]
		for o in near(at, w.splash[0], 1 - u.team):
			if o == t or o.d.has("ghost") or not can_hit(u, o, w):
				continue
			if amount < 0.0:
				strike(u, w, o, share)
			else:
				hurt(o, maxf(0.5, amount + attack_level(u) - armor_of(o)), u)
	if t == null or t.hp <= 0.0:
		return
	strike(u, w, t, share)
	if w.has("cleave"):
		for o in near(t.pos, w.cleave[0], 1 - u.team):
			if o != t and can_hit(u, o, w) and not o.d.has("ghost"):
				strike(u, w, o, w.cleave[1])
	if w.has("brood") and t != null:
		var b := spawn(w.brood, u.owner, near_free(at + Vector2.from_angle(rng.randf() * TAU) * 0.8))
		b.dies = tick + Defs.ticks(5.0)
		b.orders = [{"t": "attack", "u": t.id}]
	if w.has("slow") and players[u.owner].up(w.slow) and not t.attr("massive"):
		add_buff(t, "slow", 1.07, 0.5)


func armor_of(t: Unit) -> float:
	var a: float = t.d.armor + t.m_armor
	if t.structure:
		if players[t.owner].up("h_range") and t.kind in ["safehouse", "guard_tower"]:
			a += 2
		return a
	a += players[t.owner].up(RACE_LETTER.get(t.d.race, "h") + "_armor")
	if t.kind == "rhino" and players[t.owner].up("plating"):
		a += 2
	return a


func strike(u: Unit, w: Dictionary, t: Unit, share := 1.0) -> void:
	if u.mirage:
		hurt(t, 0.0, u)
		return
	var d := damage_of(u, w, t) * share
	if t.shield <= 0.0 and t.extra <= 0.0:
		d -= armor_of(t)
	else:
		d -= players[t.owner].up("p_shield")
	if t.buff("ward") and w.r > 2.0:
		d -= 2.0
	hurt(t, maxf(0.5, d) * int(w.n), u)


## Takes health; every wound in the game comes through here.
func hurt(t: Unit, amount: float, u: Unit = null) -> void:
	if t.hp <= 0.0 or t.d.has("resource") or t.buff("stasis") or t.d.has("ghost"):
		return
	if u != null and u.team == 1:
		amount *= diff.dmg
	if t.mirage:
		amount *= 2.0
	if t.d.has("barrier") and t.barrier_t <= tick and amount > 0.0:
		t.barrier_t = tick + Defs.ticks(t.d.barrier[2])
		t.extra += t.d.barrier[0]
		add_buff(t, "barrier", t.d.barrier[1])
	if t.team == 1 and mutator == "tough" and t.barrier_t == 0 and not t.structure:
		t.barrier_t = 1
		t.extra += t.hp_max * 0.5
	t.hit_tick = tick
	if t.extra > 0.0:
		var e := minf(t.extra, amount)
		t.extra -= e
		amount -= e
	if t.shield > 0.0:
		var s := minf(t.shield, amount)
		t.shield -= s
		amount -= s
	t.hp -= amount
	if u != null and u.team != t.team and u.hp > 0.0 and t.tgt == 0 and u.inside == 0:
		if t.d.armed and can_see(t.team, u) and weapon_for(t, u) >= 0 and (t.orders.is_empty() or t.orders[0].t in ["amove", "guard"]):
			t.tgt = u.id
		elif t.team == 1 and t.camp and t.orders.is_empty() and not t.structure:
			t.orders = [{"t": "amove", "p": u.pos}]
	if t.hp <= 0.0:
		if t.team == 0 and not t.structure and not t.mirage and t.dies == 0 and players[t.owner].commander == "gardener" and t.guard_t <= tick:
			t.guard_t = tick + 60 * TICK
			t.hp = 1.0
			t.extra = 100.0
			add_buff(t, "saved", 5.0)
			emit("saved", t.pos, {"u": t.id})
			return
		kill(t, u)


func kill(t: Unit, u: Unit) -> void:
	if t.hp <= 0.0 and t.tag == "dead":
		return
	t.hp = 0.0
	var tag := t.tag
	t.tag = "dead"
	emit("die", t.pos, {"kind": t.kind, "r": t.r, "face": t.face, "structure": t.structure, "air": t.air, "team": t.team, "id": t.id})
	if t.owner < 2:
		players[t.owner].lost += 1
	if u != null and u.team != t.team:
		u.kills += 1
		var p: RefCounted = players[u.owner]
		p.kills += 1
		if p.commander == "shepherd" and not t.mirage and p.hero_level < 10:
			p.hero_kills += maxi(1, ceili(float(t.d.supply)))
			if p.hero_kills >= p.hero_level * 12:
				p.hero_kills = 0
				p.hero_level += 1
				_hero_grew(p)
	if not t.cargo.is_empty():
		for id: int in t.cargo:
			var c := unit(id)
			if c != null:
				c.inside = 0
				c.pos = near_free(t.pos + Vector2.from_angle(id * 1.7) * 0.8)
				c.was = c.pos
				if t.air:
					kill(c, u)
		t.cargo.clear()
	if t.team == 1 and mutator == "boom" and not t.structure:
		emit("boom", t.pos, {"r": 1.5, "tone": "leaf"})
		for o in near(t.pos, 1.5, 0):
			hurt(o, 12.0 + t.hp_max * 0.05, null)
	if t.owner < 2 and players[t.owner].hero == t.id:
		players[t.owner].hero = 0
		players[t.owner].hero_back = tick + 45 * TICK
	if mission != null:
		mission.fell(t, tag)


func _hero_grew(p: RefCounted) -> void:
	var h := unit(p.hero)
	if h != null:
		h.hp_max = float(h.d.hp) * (1.0 + 0.1 * (p.hero_level - 1))
		h.hp = minf(h.hp_max, h.hp + h.hp_max * 0.3)
		emit("grew", h.pos, {"u": h.id})


func _fly_shots() -> void:
	var keep: Array = []
	for s: Dictionary in shots:
		s.was = s.p
		var t := unit(s.t)
		if t != null and t.hp > 0.0 and t.inside == 0:
			s.to = t.pos
		var to: Vector2 = s.to - s.p
		var step: float = s.v * DT
		if to.length() > step + (t.r * 0.5 if t != null else 0.0):
			s.p += to.normalized() * step
			keep.append(s)
			continue
		s.p = s.to
		emit("land", s.to, {"fx": s.fx, "was": s.was})
		land_hit(s.u, s.w, t if t != null and t.hp > 0.0 else null, s.to, s.share)
		if s.left > 0:
			s.hit.append(s.t)
			var next: Unit = null
			var low := 3.0
			for o in near(s.to, 3.0, 1 - s.u.team):
				if not o.id in s.hit and may_attack(s.u, o) and can_hit(s.u, o, s.w) and o.pos.distance_to(s.to) < low + o.r:
					low = o.pos.distance_to(s.to)
					next = o
			if next != null:
				s.t = next.id
				s.left -= 1
				s.share *= 0.6 if players[s.u.owner].up("bat_speed") else float(s.w.bounce[1])
				keep.append(s)
	shots = keep


# --- what clings to a unit for a while ---

func add_buff(u: Unit, name: String, seconds: float, v: Variant = 1.0) -> void:
	u.buffs[name] = {"until": tick + Defs.ticks(seconds), "v": v}


func _wane(u: Unit) -> void:
	_clings(u)
	if not u.stays:
		u.pace = speed_of(u)
	if u.armed:
		if u.reach.size() != u.d.w.size():
			u.reach.resize(u.d.w.size())
		for i in u.reach.size():
			u.reach[i] = reach_of(u, u.d.w[i])


func _clings(u: Unit) -> void:
	u.stunned = false
	u.rooted = false
	u.disarmed = false
	u.lifted = false
	u.m_speed = 1.0
	u.m_attack = 1.0
	u.m_armor = 0.0
	u.cloaked = u.d.get("cloaked", false) or (u.team == 1 and mutator == "cloaked" and not u.structure)
	if u.kind == "wolf" and players[u.owner].up("wolf_rage"):
		u.m_attack *= 1.4
	elif u.kind == "glaive_fern" and players[u.owner].up("fern_glaives"):
		u.m_attack *= 1.45
	if u.buffs.is_empty():
		return
	for name: String in u.buffs.keys():
		var b: Dictionary = u.buffs[name]
		if b.until <= tick:
			u.buffs.erase(name)
			if name == "barrier" or name == "dewfall" or name == "saved":
				u.extra = 0.0
			elif name == "control":
				u.owner = b.v
				u.team = players[u.owner].team
				u.orders.clear()
				u.tgt = 0
			continue
		match name:
			"stun", "stasis", "jam", "egg":
				u.stunned = true
				u.rooted = true
			"fungus_hold":
				u.rooted = true
			"lift":
				u.stunned = true
				u.lifted = true
			"slow", "warp": 
				u.m_speed *= b.v
				if name == "warp":
					u.m_attack *= b.v
			"stim":
				u.m_speed *= 1.5
				u.m_attack *= 1.5
			"rush":
				u.m_speed *= 1.4
				u.m_attack *= 1.4
			"boost":
				u.m_speed *= 1.7
			"charging":
				u.m_speed *= 1.6
			"aligned":
				u.m_speed *= 0.6
			"corrode":
				u.m_armor -= 2.0
			"cloak", "canopy":
				u.cloaked = true
			"fear":
				u.disarmed = true
			"plague":
				hurt(u, b.v * DT)
			"melt":
				hurt(u, b.v * DT)
			"heal":
				u.hp = minf(u.hp_max, u.hp + b.v * DT)
			"stop_work":
				u.stunned = true
				u.disarmed = true
