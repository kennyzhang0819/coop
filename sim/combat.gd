extends "res://sim/move.gd"
## Who shoots whom, and what it does.

const RACE_LETTER := {"humans": "h", "beasts": "b", "plants": "p", "blight": "b", "hunger": "hunger"}


const LEASH := 15.0 # how far from its place a foe may be for whom an idle unit leaves it

var _cries := PackedInt32Array()


func can_hit(u: Unit, t: Unit, w: Dictionary) -> bool:
	if w.has("units") and t.attr("structure"):
		return false
	if t.d.get("tall", false):
		return true
	return ("a" if t.air or t.lifted else "g") in w.t


func reach_of(u: Unit, w: Dictionary) -> float:
	var r: float = w.r
	var p: RefCounted = players[u.owner]
	var host := unit(u.inside) if u.inside != 0 else null
	if host != null:
		r += host.r - u.r # from the wall, not from the middle
	if (host if host != null else u).buff("murk") and not u.air:
		return minf(r, 1.0 + (host.r - u.r if host != null else 0.0))
	match u.kind:
		"quillback":
			if p.up("quill_range"): r += 1.0
		"croc_set":
			if p.up("croc_range"): r += 2.0
		"sun_reed":
			if p.up("long_reeds"): r += 2.0
		"guard_tower":
			if p.up("h_range"): r += 1.0
	if u.up > 0.0:
		r += 1.0
	if u.inside != 0:
		r += 1.0 + (1.0 if p.up("h_range") else 0.0)
	return r


## Whether it can be shot at when told to: also one's own, the ally's, and what is nobody's.
func may_hit(u: Unit, t: Unit) -> bool:
	return t != null and t != u and t.hp > 0.0 and t.inside == 0 and not t.d.has("resource") and not t.d.has("ghost") and not t.buff("stasis") and not t.buff("leap") and can_see(u.team, t)


## Whether it is a foe that can be shot at. Nobody goes for anybody else by himself.
func may_attack(u: Unit, t: Unit) -> bool:
	return t != null and t.team == 1 - u.team and may_hit(u, t)


## A building in the dark that was seen once: one can still be sent there.
func remembered(u: Unit, t: Unit) -> bool:
	return t.structure and (t.seen or not t.cloaked) and not can_see(u.team, t) and known_at(t.pos)


## Why one cannot be told to attack another, or "".
func attack_error(u: Unit, t: Unit, near_by := true) -> String:
	if t == null or t.hp <= 0.0:
		return "It is gone"
	if t == u:
		return "Cannot attack itself"
	if t.d.has("resource") or t.d.has("ghost"):
		return "Nothing to shoot at"
	if t.buff("stasis") or t.buff("leap"):
		return "Nothing can hurt it now"
	if not may_hit(u, t) and not remembered(u, t):
		return "Cannot be seen"
	var who := u
	if u.d.has("bunker"):
		var guns := u.cargo.map(unit).filter(func(c: Unit) -> bool: return c != null and c.armed and c.d.w[0].r >= 2.0)
		if guns.is_empty():
			return "No units inside to shoot"
		var fit := guns.filter(func(c: Unit) -> bool: return weapon_for(c, t) >= 0)
		who = guns[0] if fit.is_empty() else fit[0]
	if not who.armed:
		return "Has no weapon"
	var wi := weapon_for(who, t)
	if wi < 0:
		return "Cannot hit air units" if t.air or t.lifted else ("Cannot hit structures" if t.structure and who.w_ground >= 0 else "Only hits air units")
	if near_by and (u.stays or u.structure) and not in_reach(who, t, who.d.w[wi]):
		return "Too close" if who.d.w[wi].min > 0.0 and gap(who, t) < who.d.w[wi].min else "Out of range"
	return ""


## The weapon for this target, or -1.
func weapon_for(u: Unit, t: Unit) -> int:
	if t.tall:
		return 0 if u.armed else -1
	if t.air or t.lifted:
		return u.w_air
	return u.w_house if t.structure else u.w_ground


func in_reach(u: Unit, t: Unit, w: Dictionary) -> bool:
	if u.zone != Vector2.INF and w.has("zone"):
		return t.pos.distance_to(u.zone) <= w.zone + t.r
	return _within(u, t, w, reach_of(u, w))


func _within(u: Unit, t: Unit, w: Dictionary, reach: float) -> bool:
	if u.keeps and w.has("keep") and u.tgt == t.id and tick - u.fire_tick < TICK * 2:
		return gap(u, t) <= w.keep
	if t.structure or u.zone != Vector2.INF:
		if u.zone != Vector2.INF and w.has("zone"):
			return t.pos.distance_to(u.zone) <= w.zone + t.r
		var g := gap(u, t)
		return g <= reach + 0.05 and (w.min <= 0.0 or g >= w.min)
	var d := u.pos.distance_to(t.pos) - u.r - t.r
	return d <= reach + 0.05 and (d >= 3.0 or w.min <= 0.0 or d >= w.min)


## The best target within `look`, by class and then by nearness (docs/sim.md, Whom a unit shoots at): rings of buckets from the
## inside out, until nothing further away can be better. `still`: only who can be shot from here.
func acquire(u: Unit, look: float, still := false) -> Unit:
	var team := 1 - u.team
	if u.aims == 0 or (look <= ALERT and not u.alarmed):
		return null
	for again in 3:
		var s := _nearest(u, look, team, still or u.picky or u.stays)
		if s < 0:
			return null
		var t := _who[s]
		if t.team == team and t.hp > 0.0 and t.inside == 0 and (t.seen or not t.cloaked):
			return t
		_enlist(t) # what is known of it was old
		if _mask[s] != 0:
			return null
	return null


func _nearest(u: Unit, look: float, team: int, still: bool) -> int:
	var p := u.pos
	var r := u.r
	var aims := u.aims if not u.bomb or u.team != 0 else u.aims & 3 # buildings only when told to
	var me := 4 if u.structure else 3 if u.tall else 2 if u.air else 1
	var shun := u.shun if u.shun_t > tick else 0
	var best := -1
	var low := INF
	var reach := look + r
	var cut := reach + (3.6 if aims & 4 else 2.5) # whose middle is further away than this cannot be better
	var cx := clampi(int(p.x) / BUCKET, 0, _bw - 1)
	var cy := clampi(int(p.y) / BUCKET, 0, _bh - 1)
	var ex := p.x - cx * BUCKET
	var ey := p.y - cy * BUCKET
	var edge := minf(minf(ex, BUCKET - ex), minf(ey, BUCKET - ey)) - BUCKET # to the first ring, less one bucket
	var off := team * _cells
	var mine := _land[u.slot] if not _bars.is_empty() and not u.flies else -2 # behind a wall only who can be shot from here
	for ring in 30:
		if ring > 0:
			var least := edge + ring * BUCKET
			if least > cut:
				break
		for y in range(maxi(cy - ring, 0), mini(cy + ring, _bh - 1) + 1):
			var row := y * _bw + off
			var stride := 1 if y == cy - ring or y == cy + ring else ring * 2
			for x in range(cx - ring, cx + ring + 1, stride):
				if x < 0 or x >= _bw:
					continue
				var s := _head[x + row]
				while s >= 0:
					var d := p.distance_to(_px[s])
					if d < cut and _mask[s] & aims:
						d = d - _rad[s] - r if _layer[s] != 3 else gap(u, _who[s])
						if d <= look:
							var score := d + _pen[s]
							if _hurts[s] & me == 0:
								score += CLASS
							if score < low:
								var t := _who[s]
								if t.id != shun and (not (still or mine != -2 and _land[s] != mine and _land[s] != -2 and _layer[s] != 2) or _can_now(u, t)):
									low = score
									best = s
									cut = minf(cut, low + r + 1.6)
					s = _next[s]
	return best


## Whether it could shoot at it from where it stands.
func _can_now(u: Unit, t: Unit) -> bool:
	var wi := weapon_for(u, t)
	return wi >= 0 and _within(u, t, u.d.w[wi], u.reach[wi])


## 0 is a danger to it, casts or heals; 1 a danger to others only; 2 does no harm; 3 is a building that does none.
func _class_of(u: Unit, t: Unit) -> int:
	return int(_pen[t.slot] / CLASS) + (0 if _hurts[t.slot] & (4 if u.structure else 3 if u.tall else 2 if u.air else 1) else 1)


## Fights what is near; true while it has something to fight. `chase` is how far it goes for it, `from` where it belongs.
func engage(u: Unit, chase: float, from := Vector2.INF) -> bool:
	if not u.armed or u.disarmed or u.stunned:
		return false
	if u.penned > tick:
		chase = minf(chase, 0.0)
	if u.tgt == 0 and not u.alarmed and u.w_far + chase <= ALERT: # as acquire would find
		return false
	var leash := LEASH if from != Vector2.INF else INF
	var t: Unit = by_id.get(u.tgt) if u.tgt != 0 else null
	if t != null and (t.hp <= 0.0 or t.team != 1 - u.team or t.inside != 0 or _mask[t.slot] == 0 or (leash < INF and t.pos.distance_to(from) > leash)):
		t = null
		u.tgt = 0
	if t == null and u.sap != 0 and tick < u.dull: # before a wall nobody looks round at every step
		return false
	if t == null or tick >= u.next_look:
		# who looks further than it shoots has time
		u.next_look = tick + (STRIDE * 4 if t != null else STRIDE * 2 if chase >= 3.0 else STRIDE)
		var fits := t != null and _can_now(u, t)
		var rank := _class_of(u, t) if t != null else 9
		if not fits or rank > 0:
			var far := u.w_far + maxf(chase, 0.0) + 0.05
			if t != null and not fits:
				var off := gap(u, t)
				if leash == INF and off > far + 0.5 and tick - u.mad > TICK * 4: # got away
					t = null
					u.tgt = 0
				elif off > u.near_d - 0.3 and off < 3.0 and (not u.moving or _halt[u.slot] >= tick - STRIDE * 4): # others stand in the way
					u.shun = t.id
					u.shun_t = tick + TICK * 2
				u.near_d = off
			var n := acquire(u, far, chase <= 0.0)
			if n != null and leash < INF and n.pos.distance_to(from) > leash and not _can_now(u, n):
				n = null
			if n != null and n != t:
				var other := _class_of(u, n)
				if t == null or other < rank or (other == rank and not fits): # whom it shoots at it goes on shooting at
					t = n
					u.near_d = INF
	if t == null:
		u.tgt = 0
		u.dull = tick + 12 + (u.slot & 3)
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
		if u.turret == 0.0:
			u.face = (t.pos - u.pos).angle()
		else:
			var left := swing(u, t.pos)
			if left > 0:
				u.wake = tick + mini(left, 8)
				return true
		if u.cds[wi] <= 0.0 and not u.disarmed and not u.buff("locking"):
			fire(u, wi, t)
		# whatever befalls the target, there is no shot before that
		u.wake = tick + clampi(ceili(u.cds[wi] / (DT * maxf(u.m_attack, 0.1)) - 0.01), 1, 8)
		return true
	if not follow or u.stays:
		return false
	if u.kind == "thornblade" and players[u.owner].up("charge") and not u.buff("charging") and u.ab_cd.get("charge", 0) <= tick and gap(u, t) < 4.0:
		u.ab_cd["charge"] = tick + 7 * TICK
		add_buff(u, "charging", 2.5)
	if t.structure and reach < 1.0 and not u.flies and gap(u, t) < 2.5 and _halt[u.slot] < tick - 10 and u.ring_t <= tick: # the way to a house may end at its corner, where no claw reaches
		var rect := Rect2(plot(t.kind, t.pos))
		var edge := u.pos.clamp(rect.position, rect.end)
		var foot := edge + (u.pos - edge).normalized() * u.r
		if free_at(foot) and clear_way(u.pos, foot):
			go(u, foot)
			return true
	if fort != null and u.team == 1 and not u.flies:
		var bar: Unit = fort.between(self, u, t)
		if bar != null and bar != t:
			u.tgt = bar.id
			return attack(u, bar, follow)
	go(u, t.pos, 0.1, reach + u.r + (t.r if t.half.x == t.half.y else minf(t.half.x, t.half.y)))
	if not u.moving and not u.flies and not u.rooted and not u.path.is_empty() and u.path_i >= u.path.size() - 1 and u.pos.distance_to(u.path[-1]) < 0.1:
		u.penned = tick + TICK * 5 # this is as near as it gets
	return true


const BEARS := 0.2 # so far off, in radians, a turret may be when it fires


## Where a unit looks with its weapon; `part` of a tick later for the view.
func aim_of(u: Unit, part := 0.0) -> float:
	if u.turret == 0.0:
		return u.face
	return rotate_toward(u.aim, u.face if u.aim_to == INF else u.aim_to, u.turret * (tick - u.aim_t + part) * DT)


## Turns the turret to a place, and how many ticks that still takes before it can fire; INF lets it look forward again.
func swing(u: Unit, at: Vector2) -> int:
	var now := aim_of(u)
	u.aim = now
	u.aim_t = tick
	if at == Vector2.INF:
		u.aim_to = INF
		return 0
	u.aim_to = (at - u.pos).angle()
	return maxi(0, ceili((absf(angle_difference(now, u.aim_to)) - BEARS) / (u.turret * DT) - 0.01))


## Nothing to do for a while but wait, `seconds` at most.
func _rest(u: Unit, seconds := 1.0) -> void:
	u.wake = tick + clampi(ceili(seconds / (DT * maxf(u.m_attack, 0.1)) - 0.01), 1, _until_turn(u))


## Fires at whatever is in reach without stopping.
func strafe(u: Unit) -> void:
	if u.stunned or u.disarmed or u.buff("locking"):
		return
	var t := unit(u.tgt)
	var fits := may_attack(u, t) and _can_now(u, t)
	if not fits:
		t = null
	if (t == null or _class_of(u, t) > 0) and tick >= u.next_look:
		u.next_look = tick + 4
		var n := acquire(u, u.w_far + 0.05, true)
		if t == null or (n != null and _class_of(u, n) < _class_of(u, t)):
			t = n
	u.tgt = t.id if t != null else 0
	if t != null:
		var wi := weapon_for(u, t)
		if (u.turret == 0.0 or swing(u, t.pos) == 0) and u.cds[wi] <= 0.0 and _can_now(u, t):
			fire(u, wi, t)


func attack_level(u: Unit) -> int:
	return players[u.owner].up(RACE_LETTER.get(u.d.race, "h") + "_attack") if not u.attr("structure") else 0


func damage_of(u: Unit, w: Dictionary, t: Unit) -> float:
	var d: float = w.d
	var n := attack_level(u) if w.get("up", 1) > 0 else 0
	d += n * float(w.get("up", maxf(1.0, roundf(d * 0.1))))
	for a: String in w.b:
		if (t.shield > 0.0) if a == "shield" else (a in t.d.attrs):
			d += w.b[a] + n * roundf(w.b[a] * 0.1)
	var p: RefCounted = players[u.owner]
	if p.up("blue_flame") and u.kind in ["buggy", "flamer"] and t.attr("light"):
		d += 12 if u.kind == "flamer" else 5
	if u.buff("aligned") and t.attr("armored"):
		d += 6
	if u.level > 0:
		d *= 1.0 + 0.1 * u.level
	if u.d.has("hero"):
		d *= 1.0 + float(p.c.get("hero", {}).get("dmg", 0.08)) * (p.hero_level - 1)
	return d


func fire(u: Unit, wi: int, t: Unit) -> void:
	var w: Dictionary = u.d.w[wi]
	var cd: float = w.cd
	if w.has("drones"):
		cd /= w.drones
	u.cds[wi] = maxf(u.cds[wi], -DT) + cd
	u.fire_tick = tick
	u.heat += 1
	emit("fire", u.pos, {"u": u.id, "t": t.id, "w": w, "to": t.pos, "kind": u.kind})
	if w.has("line") or w.has("cone"):
		_sweep_line(u, w, t)
	elif w.has("sweep"):
		var across := (t.pos - u.pos).orthogonal().normalized()
		for o in near(t.pos, w.sweep[0], 1 - u.team):
			var off := o.pos - t.pos
			if can_hit(u, o, w) and not o.d.has("ghost") and absf(off.dot(across.orthogonal())) <= w.sweep[1] + o.r:
				strike(u, w, o)
		if t.team != 1 - u.team: # a friend is hit if he is meant, and nobody beside him but foes
			strike(u, w, t)
	elif w.fx.begins_with("p/") or w.fx.begins_with("s/"):
		shots.append({"p": u.pos, "was": u.pos, "t": t.id, "to": t.pos, "v": 22.0 if w.fx.begins_with("p/") else 14.0, "w": w, "src": u.id, "u": u, "fx": w.fx, "left": w.bounce[0] if w.has("bounce") else 0, "share": 1.0, "hit": [], "arc": w.get("arc", false)})
	else:
		land_hit(u, w, t, t.pos)
	if w.has("suicide"):
		u.tag = "burst"
		kill(u, null)


func _sweep_line(u: Unit, w: Dictionary, t: Unit) -> void:
	var dir := (t.pos - u.pos).normalized()
	var far := reach_of(u, w) + u.r
	for o in near(u.pos, far + 0.5, 1 - u.team):
		if not can_hit(u, o, w) or o.d.has("ghost"):
			continue
		var off := o.pos - u.pos
		if w.has("cone"):
			if absf(off.angle_to(dir)) <= deg_to_rad(w.cone) + 0.1 or o == t:
				strike(u, w, o)
		elif off.dot(dir) > 0.0 and absf(off.dot(dir.orthogonal())) <= w.line + o.r:
			strike(u, w, o)
	if t.team != 1 - u.team:
		strike(u, w, t)


## A hit arrives at `at`, on `t` if it still lives.
func land_hit(u: Unit, w: Dictionary, t: Unit, at: Vector2, share := 1.0) -> void:
	if w.has("splash"):
		var amount: float = w.splash[1]
		for o in near(at, w.splash[0], 1 - u.team):
			if o == t or o.d.has("ghost") or not can_hit(u, o, w):
				continue
			if w.has("rings"): # [reach, share of the hit], from the middle out
				for ring: Array in w.rings:
					if o.pos.distance_to(at) - o.r <= ring[0]:
						strike(u, w, o, ring[1])
						break
			elif u.mirage:
				hurt(o, 0.0, u)
			elif amount < 0.0:
				strike(u, w, o, share)
			else:
				hurt(o, _through(o, amount + (w.get("splash_b", {}).get("shield", 0.0) if o.shield > 0.0 else 0.0) + (attack_level(u) if w.get("up", 1) > 0 else 0), 1), u)
	if t == null or t.hp <= 0.0:
		return
	strike(u, w, t, share)
	if w.has("cleave"):
		for o in near(t.pos, w.cleave[0], 1 - u.team):
			if o != t and can_hit(u, o, w) and not o.d.has("ghost"):
				strike(u, w, o, w.cleave[1])
	if w.has("brood") and not u.mirage:
		var b := spawn(w.brood, u.owner, near_free(at + Vector2.from_angle(rng.randf() * TAU) * 0.8))
		b.dies = tick + Defs.ticks(5.0)
		if t.team == 1 - u.team:
			b.orders = [{"t": "attack", "u": t.id}]
	if w.has("slow") and not u.mirage and players[u.owner].up(w.slow) and not t.attr("massive"):
		add_buff(t, "slow", 1.07, 0.5)


func armor_of(t: Unit) -> float:
	var a: float = t.d.armor + t.m_armor
	if t.owner >= players.size():
		return a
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
	if t.buffs.has("soft") and players[u.owner].up("e_tender"):
		d *= 1.2
	if t.buff("ward") and w.r > 2.0:
		d -= 2.0
	var took := _through(t, d, int(w.n))
	if u.team == 1 and mission != null and mission.bite > 0.0 and t.d.has("hero"):
		took = maxf(took, t.hp_max * mission.bite * float(w.d) * share)
	hurt(t, took, u)
	if (u.kind == "rhino" or u.d.has("hero")) and players[u.owner].up("s_blood") or (u.kind == "hunger_horn" or u.d.has("hero")) and players[u.owner].up("e_blood"):
		u.hp = minf(u.hp_max, u.hp + took * 0.5)
	if u.buffs.has("famine"):
		u.hp = minf(u.hp_max, u.hp + took * u.buffs.famine.v)
	if w.has("soft") and not t.structure:
		add_buff(t, "soft", w.soft)
	if w.has("holds") and not firm(t):
		add_buff(t, "slow", w.holds, 0.5)
		if players[u.owner].up("b_root"):
			add_buff(t, "fungus_hold", 1.0, 0.0)
	if w.has("soft") and players[u.owner].up("b_bounce"):
		for o in near(t.pos, 3.0, t.team):
			if o != t and can_hit(u, o, w):
				hurt(o, _through(o, d, 1), u)
				break
	if u.d.has("hero") and t.hp > 0.0 and t.buffs.has("soft") and not firm(t) and t.hp < t.hp_max * swallows(players[u.owner]):
		emit("gulp", t.pos, {"u": u.id})
		kill(t, u)


## Whom nothing holds: casts.gd.
func firm(_t: Unit) -> bool:
	return false


## Under what part of its health the hero swallows soft prey.
static func swallows(p: RefCounted) -> float:
	return 0.7 if p.up("e_gulp") else float(p.c.get("hero", {}).get("swallows", 0.0))


## What `n` hits of `d` come to: shields are worn down first and have an armor of their own, the body's counts after that.
func _through(t: Unit, d: float, n: int) -> float:
	var top := t.extra
	var skin := t.shield
	var all := 0.0
	var soft: float = (players[t.owner].up("p_shield") if t.owner < players.size() else 0) + minf(t.m_armor, 0.0)
	var hard := armor_of(t)
	for i in n:
		var x := maxf(0.5, d)
		var took := minf(top, x)
		top -= took
		all += took
		x -= took
		if x > 0.0 and skin > 0.0:
			x = maxf(0.5, x - soft)
			took = minf(skin, x)
			skin -= took
			all += took
			x -= took
		if x > 0.0:
			all += maxf(0.5, x - hard)
	return all


## Takes health; every wound in the game comes through here.
func hurt(t: Unit, amount: float, u: Unit = null) -> void:
	if t.hp <= 0.0 or t.d.has("resource") or t.buff("stasis") or t.buff("leap") or t.d.has("ghost"):
		return
	if u != null and u.team == 1:
		amount *= diff.dmg
	if t.mirage:
		amount *= 2.0
	if t.buffs.has("bond"):
		amount *= 0.35
	if t.gazed_t > tick: # in the gaze of the Regard
		amount *= 1.0 + t.gazed
	if t.buffs.has("stared"):
		amount *= 1.0 + t.buffs.stared.v
	if t.d.has("barrier") and t.barrier_t <= tick and amount > 0.0:
		t.barrier_t = tick + Defs.ticks(t.d.barrier[2])
		cover(t, "barrier", t.d.barrier[1], t.d.barrier[0])
		if players[t.owner].up("g_shelter"):
			for o in near(t.pos, 4.0, t.team):
				if o != t and not o.structure and o.hp > 0.0:
					cover(o, "bloom", 5.0, 50.0)
	if t.team == 1 and mutator == "tough" and t.barrier_t == 0 and not t.structure:
		t.barrier_t = 1
		t.extra += t.hp_max * 0.5
	t.hit_tick = tick
	if u != null and u.team == t.team:
		t.sore = tick
	if t.extra > 0.0:
		var e := minf(t.extra, amount)
		t.extra -= e
		amount -= e
	if t.shield > 0.0:
		var s := minf(t.shield, amount)
		t.shield -= s
		amount -= s
	t.hp -= amount
	if u != null and u.team == 1 - t.team and t.d.has("hero") and players[t.owner].up("b_thorns") and amount > 0.0:
		hurt(u, amount * 0.5, null)
	if u != null and u.team == 1 - t.team and u.hp > 0.0 and u.inside == 0 and (t.tgt == 0 or _idles(t)):
		if t.d.armed and not t.tame and can_see(t.team, u) and weapon_for(t, u) >= 0 and (t.orders.is_empty() or t.orders[0].t in ["amove", "guard", "patrol"]):
			t.tgt = u.id
			t.mad = tick
			t.near_d = INF
		if amount > 0.0 and not t.tame and can_see(t.team, u):
			_cry(t, u)
	if u != null and u.team == 1 - t.team and t.hp > 0.0 and t.orders.is_empty() and t.tgt == 0:
		_step_away(t, u)
	if t.hp <= 0.0:
		if t.team == 0 and not t.structure and not t.mirage and t.dies == 0 and players[t.owner].commander == "gardener" and t.guard_t <= tick:
			var oath: bool = players[t.owner].up("g_oath") > 0
			t.guard_t = tick + int((30 if oath else 60) * TICK * players[t.owner].mod("guard"))
			t.hp = 1.0
			cover(t, "saved", 5.0, 100.0)
			emit("saved", t.pos, {"u": t.id})
			if oath:
				emit("boom", t.pos, {"r": 3.0, "tone": "gold"})
				for o in near(t.pos, 3.0, 1 - t.team):
					hurt(o, 60.0, t)
			return
		kill(t, u)


const HELP := 6.0 # how far off a cry is heard
const CRY := 10 # ticks between two cries from the same coarse cell


## Idle friends near one who is hit go for who did it, if they can hurt him and he is not too far from their place.
func _cry(t: Unit, u: Unit) -> void:
	var cell := clampi(int(t.pos.x) / COARSE, 0, _aw - 1) + clampi(int(t.pos.y) / COARSE, 0, _ah - 1) * _aw + t.team * _aw * _ah
	if _cries.size() != _aw * _ah * 2:
		_cries.resize(_aw * _ah * 2)
		_cries.fill(-99)
	if _cries[cell] > tick - CRY:
		return
	_cries[cell] = tick
	for o in near(t.pos, HELP, t.team):
		if o == t or o.tame or o.tgt != 0 or not o.orders.is_empty() or not o.armed or o.structure or o.stays or (o.bomb and o.team == 0) or o.stunned or o.disarmed or not o.channel.is_empty() or weapon_for(o, u) < 0:
			continue
		if u.pos.distance_to(o.home) > LEASH and not _can_now(o, u):
			continue
		o.tgt = u.id
		o.mad = tick
		o.near_d = INF
		o.next_look = tick + STRIDE * 4
		o.wake = 0


## Idle, hit and with nothing to answer, it moves a little away.
func _step_away(t: Unit, u: Unit) -> void:
	if t.structure or t.stays or t.stunned or t.rooted or not t.channel.is_empty() or t.inside != 0 or t.mends and by_id.has(t.tgt):
		return
	if t.armed:
		return
	var way := (t.pos - u.pos).normalized()
	if way == Vector2.ZERO:
		way = Vector2.from_angle(t.id)
	for turn: float in [0.0, 0.8, -0.8, 1.6, -1.6]: # a wall behind it: along it
		var at := t.pos + way.rotated(turn) * 4.0
		if Rect2(Vector2.ONE, Vector2(size) - Vector2.ONE * 2.0).has_point(at) and (t.flies or clear_way(t.pos, at)):
			t.orders = [{"t": "flee", "p": at, "until": tick + 2 * TICK}]
			t.wake = 0
			return


## Whether it shoots at somebody who matters less than one who shoots at it.
func _idles(t: Unit) -> bool:
	var was: Unit = by_id.get(t.tgt)
	return was == null or was.slot < 0 or was.team == t.team or _class_of(t, was) > 1


func kill(t: Unit, u: Unit) -> void:
	if t.hp <= 0.0 and t.tag == "dead":
		return
	t.hp = 0.0
	var tag := t.tag
	t.tag = "dead"
	_left(t)
	emit("die", t.pos, {"kind": t.kind, "r": t.r, "face": t.face, "structure": t.structure, "air": t.air, "team": t.team, "id": t.id, "by": u.id if u != null else 0, "tag": tag})
	if t.owner < 2 and not t.mirage and t.dies == 0 and not t.buff("control"):
		players[t.owner].lost += 1
	if u != null and u.team != t.team and u.owner < players.size() and not t.mirage:
		u.kills += 1
		var p: RefCounted = players[u.owner]
		p.kills += 1
		if p.hero_needs() > 0:
			_hero_fed(p, _worth(p, t))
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
	if tag != "burst" and t.inside == 0 and not t.mirage and t.built >= 1.0: # what carries a charge goes off however it dies
		for w: Dictionary in t.d.w:
			if w.has("suicide"):
				emit("boom", t.pos, {"r": w.splash[0], "tone": "leaf"})
				land_hit(t, w, null, t.pos)
	if t.team == 1 and mutator == "boom" and not t.structure:
		emit("boom", t.pos, {"r": 1.5, "tone": "leaf"})
		for o in near(t.pos, 1.5, 0):
			hurt(o, 12.0 + t.hp_max * 0.05, null)
	if t.owner < 2 and t.d.has("hero"):
		var his: RefCounted = players[t.owner]
		if his.hero == t.id:
			his.hero = 0
			his.hero_back = tick + int(float(his.c.get("hero", {}).get("back", 45)) * TICK * his.mod("hero_back"))
		elif his.mate == t.id:
			his.mate = 0
			his.mate_back = tick + int(float(his.c.get("hero", {}).get("back", 45)) * TICK * his.mod("hero_back"))
	_fell(t, u, tag)
	if mission != null:
		if mission.d.has("mode"):
			mission.slayer = u
		mission.fell(self, t, tag)


## What commanders make of it: leaders.gd.
func _fell(_t: Unit, _u: Unit, _tag: String) -> void:
	pass


## Leaves without dying: nobody lost it, nobody killed it.
func gone(t: Unit) -> void:
	if t.tag == "dead":
		return
	t.hp = 0.0
	t.tag = "dead"
	_left(t)
	emit("gone", t.pos, {"id": t.id, "kind": t.kind, "team": t.team})


func _left(t: Unit) -> void:
	if t.inside != 0 and unit(t.inside) != null:
		unit(t.inside).cargo.erase(t.id)
	for q: Dictionary in t.queue:
		if q.has("up"):
			players[t.owner].busy_ups.erase(q.k)
		players[t.owner].ore += q.cost[0] # what was not done yet is paid back
		players[t.owner].gas += q.cost[1]
	t.queue = []
	if t.buff("shaded") and unit(t.buffs.shaded.v) != null:
		gone(unit(t.buffs.shaded.v))


## What a kill is worth to the hero: leaders.gd knows who stood near.
func _worth(_p: RefCounted, t: Unit) -> int:
	return maxi(1, ceili(float(t.d.supply)))


func _hero_fed(p: RefCounted, n: int) -> void:
	p.hero_kills += n
	while p.hero_needs() > 0 and p.hero_kills >= p.hero_needs():
		p.hero_kills -= p.hero_needs()
		p.hero_level += 1
		_grown(p, p.hero_level - 1)
		_hero_grew(p)


## What grows with the hero: leaders.gd.
func _grown(_p: RefCounted, _was: int) -> void:
	pass


func hero_hp(p: RefCounted, h: Unit) -> float:
	return float(h.d.hp) * (1.0 + float(p.c.get("hero", {}).get("hp", 0.1)) * (p.hero_level - 1))


func _hero_grew(p: RefCounted) -> void:
	for id: int in [p.hero, p.mate]:
		var h := unit(id)
		if h != null:
			h.hp_max = hero_hp(p, h)
			h.hp = minf(h.hp_max, h.hp + h.hp_max * 0.3)
			emit("grew", h.pos, {"u": h.id})


func _fly_shots() -> void:
	var keep: Array = []
	for s: Dictionary in shots:
		s.was = s.p
		var t := unit(s.t)
		if t != null and (t.hp <= 0.0 or t.inside != 0):
			t = null
		if t != null:
			s.to = t.pos
		var to: Vector2 = s.to - s.p
		var step: float = s.v * DT
		if to.length() > step + (t.r * 0.5 if t != null else 0.0):
			s.p += to.normalized() * step
			keep.append(s)
			continue
		s.p = s.to
		emit("land", s.to, {"fx": s.fx, "was": s.was})
		land_hit(s.u, s.w, t, s.to, s.share)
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

func add_buff(u: Unit, name: String, seconds: float, v: Variant = 1.0, by := 0) -> void:
	var until := tick + Defs.ticks(seconds)
	if u.buffs.has(name) and u.buffs[name].until > tick:
		var old: Dictionary = u.buffs[name]
		if name in ["heal", "plague"] and old.v > v:
			return
		if old.v == v:
			until = maxi(until, old.until)
	u.buffs[name] = {"until": until, "v": v, "by": by}


const COVERS := ["barrier", "dewfall", "saved", "bloom"]


## A shield on top for a while. Each kind counts once; what one leaves goes with it and spares the others.
func cover(u: Unit, name: String, seconds: float, amount: float) -> void:
	u.buffs.erase(name)
	u.extra = minf(u.extra, _covered(u)) + amount
	add_buff(u, name, seconds, amount)


func _covered(u: Unit) -> float:
	var all := 0.0
	for c: String in COVERS:
		if u.buffs.has(c):
			all += u.buffs[c].v
	return all


## Whether what clings to a unit still has its cause.
func _holds(u: Unit, name: String, b: Dictionary) -> bool:
	if not name in ["lift", "control", "melt"]:
		return true
	var o := unit(b.by)
	return o != null and o.hp > 0.0 and o.channel.get("u", 0) == u.id


func _landed(_u: Unit, _b: Dictionary) -> void:
	pass


## Something stops clinging to a unit; `early` if its cause went away first.
func _buff_over(u: Unit, name: String, b: Dictionary, _early: bool) -> void:
	if name in COVERS:
		u.extra = minf(u.extra, _covered(u))
	elif name == "leap":
		_landed(u, b)
	elif name == "control":
		var host := unit(u.inside)
		if host != null:
			host.cargo.erase(u.id)
			u.inside = 0
			u.pos = host.pos if u.air else near_free(host.pos)
			u.was = u.pos
		u.owner = b.v
		u.team = players[u.owner].team
		u.orders.clear()
		u.channel = {}
		u.home = u.pos
		u.tgt = 0


func _wane(u: Unit) -> void:
	_clings(u)
	if u.kind == "snapmine_set": # hides or not as its claws are ready
		u.wet = true
	if not u.stays:
		u.pace = speed_of(u)
	if u.armed:
		u.w_far = 0.0
		for i in u.reach.size():
			u.reach[i] = reach_of(u, u.d.w[i])
			u.w_far = maxf(u.w_far, u.reach[i])


func _clings(u: Unit) -> void:
	u.stunned = false
	u.rooted = false
	u.disarmed = false
	u.lifted = false
	u.m_speed = u.spur_walk
	u.m_attack = u.spur
	u.m_armor = 0.0
	u.cloaked = u.d.get("cloaked", false) and not (u.kind == "snapmine_set" and u.cds[0] > 0.0 and not players[u.owner].up("quick_mines")) or (u.team == 1 and mutator == "cloaked" and not u.structure)
	if u.kind == "wolf" and players[u.owner].up("wolf_rage"):
		u.m_attack *= 1.4
	elif u.kind == "glaive_fern" and players[u.owner].up("fern_glaives"):
		u.m_attack *= 1.45
	if u.buffs.is_empty():
		return
	for name: String in u.buffs.keys():
		var b: Dictionary = u.buffs[name]
		if b.until <= tick or not _holds(u, name, b):
			u.buffs.erase(name)
			_buff_over(u, name, b, b.until > tick)
			if u.hp <= 0.0:
				return
			continue
		match name:
			"stun", "stasis", "jam", "egg":
				u.stunned = true
				u.rooted = true
			"fungus_hold":
				u.rooted = true
				hurt(u, b.v * DT, unit(b.by))
			"leap": # through the air from one place to another
				u.stunned = true
				u.rooted = true
				u.pos = b.v.from.lerp(b.v.to, clampf(float(tick - b.v.since) / (b.until - b.v.since), 0.0, 1.0))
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
			"swift":
				u.m_speed *= b.v
			"armored":
				u.m_armor += b.v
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
			"shut":
				u.m_armor += b.v
			"cloak", "canopy":
				u.cloaked = true
			"fear":
				u.disarmed = true
			"plague":
				hurt(u, b.v * DT, unit(b.by))
			"melt": # never the end of a house
				u.hp = maxf(1.0, u.hp - b.v * DT)
			"heal":
				u.hp = minf(u.hp_max, u.hp + b.v * DT)
			"stop_work":
				u.stunned = true
				u.disarmed = true
