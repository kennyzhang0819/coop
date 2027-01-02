extends "res://sim/leaders.gd"
## Camps: guards who mind their own business until somebody hits them or casts at them, and go home when he leaves. Who clears one is
## paid, and so is his ally; after a while they are back, a little stronger. Wounds stay when they go home, and heal slowly there. What each does: data/camps.json.

const ASLEEP := 0
const ANGRY := 1
const GOING_HOME := 2
const CLEARED := 3
const GROUND := 6.0 # how far from its middle a point still means the camp
const HARMS: Array[String] = ["stun", "jam", "stasis", "fungus_hold", "lift", "slow", "warp", "corrode", "murk", "fear", "plague", "melt"]

var camps: Array = [] # {k, d, at, state, ids, posts, more, since, back, times, pump}
var _vents := {} # where the vent of a camp is -> its camp


func _lay_camps(mission_: String) -> void:
	for q: Array in Defs.CAMPS.maps.get(mission_, []):
		add_camp(q[0], Vector2(q[1], q[2]))


func add_camp(kind: String, at: Vector2) -> Dictionary:
	var c := {"k": kind, "d": Defs.CAMPS.kinds[kind], "at": at, "state": ASLEEP, "ids": [], "posts": {}, "more": [], "since": tick, "back": 0, "times": 0, "pump": 0}
	camps.append(c)
	if c.d.has("node"):
		var p := at + Vector2(c.d.node[0], c.d.node[1])
		spawn("vent", 3, p).tag = "node"
		_vents[p] = c
	_fill_camp(c)
	return c


func tag_of_vent(pump: Unit) -> String:
	return "node" if _vents.has(pump.pos) else ""


func _fill_camp(c: Dictionary) -> void:
	c.ids.clear()
	c.more.clear()
	c.posts.clear()
	c.state = ASLEEP
	c.since = tick
	var strong := minf(2.0, 1.0 + float(Defs.CAMPS.grow) * c.times)
	for g: Array in c.d.guards:
		var u := spawn(g[0], 2, near_free(c.at + Vector2(g[1], g[2])))
		u.hp_max *= strong
		u.hp = u.hp_max
		u.camp = true
		c.ids.append(u.id)
		c.posts[u.id] = u.pos
		u.face = _outward(c, u.pos)
	_temper(c, true)


func _temper(c: Dictionary, tame: bool) -> void:
	for u in _of_camp(c):
		u.tame = tame
		u.wake = 0
		u.tgt = 0
		if u.slot >= 0:
			_enlist(u)


func _of_camp(c: Dictionary) -> Array[Unit]:
	var out: Array[Unit] = []
	for id: int in c.ids:
		var u := unit(id)
		if u != null and u.hp > 0.0 and u.team == 1:
			out.append(u)
	return out


func _callers(p: Vector2, reach: float) -> Array[Unit]:
	return near(p, reach, 0).filter(func(u: Unit) -> bool: return not u.ghost and not u.odd)


func _keep_camps() -> void:
	for i in camps.size():
		if (tick + i) % 5 == 0:
			_keep_camp(camps[i], (tick + i) % TICK < 5)


func _keep_camp(c: Dictionary, second: bool) -> void:
	if c.pump != 0 and second:
		_milk(c)
	if c.state == CLEARED:
		if c.pump != 0 and absi(c.back - 15 * TICK - tick) < 3:
			emit("stirs", c.at, {"k": c.k})
		if tick >= c.back and (c.pump != 0 or not _warned(1, c.at) or _callers(c.at, 9.0).is_empty()):
			_fill_camp(c)
			emit("returned", c.at, {"k": c.k})
			if c.pump != 0:
				_rouse(c)
		return
	var us := _of_camp(c)
	var taken: Array = c.ids.map(unit).filter(func(u: Unit) -> bool: return u != null and u.hp > 0.0 and u.buff("control"))
	for u: Unit in taken: # he fights for another for a while, and is still one of them
		u.tame = false
	if us.is_empty():
		if taken.is_empty():
			_cleared(c)
		return
	match c.state:
		ASLEEP:
			if us.any(func(u: Unit) -> bool: return not u.tame): # he is his own master again
				_send_home(c, us)
			elif not taken.is_empty() or us.any(func(u: Unit) -> bool: return u.hit_tick > c.since or not u.buffs.is_empty() and HARMS.any(u.buff)):
				_rouse(c)
			else:
				_heal_guards(c, us)
				for u in us: # who was pushed aside steps back
					if u.orders.is_empty() and c.posts.has(u.id) and u.pos.distance_to(c.posts[u.id]) > 1.0:
						u.orders = [{"t": "move", "p": c.posts[u.id]}]
		ANGRY:
			_fight(c, us)
		GOING_HOME:
			if us.any(func(u: Unit) -> bool: return u.hit_tick > c.since + TICK / 2 and u.pos.distance_to(c.at) < Defs.CAMPS.leash): # not by what was still in the air
				_rouse(c)
				return
			var there := true
			for u in us:
				if not c.posts.has(u.id): # called, and not there when the others were sent home
					c.ids.erase(u.id)
					gone(u)
					continue
				var post: Vector2 = c.posts[u.id]
				if u.pos.distance_to(post) > 0.6 and u.orders.is_empty() and tick - c.since < 20 * TICK:
					u.orders = [{"t": "move", "p": post}]
				elif u.orders.is_empty() and not u.moving:
					u.face = _outward(c, post)
				there = there and u.orders.is_empty()
			if there:
				c.state = ASLEEP
				c.since = tick


## The camp a point lies in, or -1.
func camp_at(p: Vector2) -> int:
	for i in camps.size():
		if camps[i].state != CLEARED and p.distance_to(camps[i].at) <= GROUND:
			return i
	return -1


## Who was sent at a camp begins with the nearest of its guards, though they mind nobody yet. True while it does.
func _hunt(u: Unit, which: int) -> bool:
	var c: Dictionary = camps[which]
	if not u.armed or u.disarmed or not c.state in [ASLEEP, GOING_HOME]:
		return false
	var best: Unit = null
	for t in _of_camp(c):
		if weapon_for(u, t) >= 0 and may_hit(u, t) and (best == null or t.pos.distance_squared_to(u.pos) < best.pos.distance_squared_to(u.pos)):
			best = t
	if best == null or gap(u, best) > u.sight:
		return false
	u.tgt = best.id
	return attack(u, best, true)


## Slowly, each at his post, when nobody has hit him for a while.
func _heal_guards(c: Dictionary, us: Array[Unit]) -> void:
	var m: Dictionary = Defs.CAMPS.mend
	for u in us:
		if c.posts.has(u.id) and not u.moving and tick - u.hit_tick > float(m.wait) * TICK:
			u.hp = minf(u.hp_max, u.hp + u.hp_max * float(m.rate) * 5.0 / TICK)


func _rouse(c: Dictionary) -> void:
	c.state = ANGRY
	c.since = tick
	_temper(c, false)
	for u in _of_camp(c):
		u.orders.clear()
		u.ab_cd["slam"] = maxi(u.ab_cd.get("slam", 0), tick + 2 * TICK)
		u.ab_cd["call_pack"] = maxi(u.ab_cd.get("call_pack", 0), tick + 3 * TICK)
	emit("roused", c.at, {"k": c.k})


func _fight(c: Dictionary, us: Array[Unit]) -> void:
	var leash: float = Defs.CAMPS.leash
	if us.any(func(u: Unit) -> bool: return tick - u.hit_tick < 2 * TICK): # who shoots from beyond it is gone after as well
		leash += float(Defs.CAMPS.chase)
	var foes := _callers(c.at, leash)
	if not foes.is_empty():
		c.since = tick
	if tick - c.since > 2 * TICK or us.any(func(u: Unit) -> bool: return u.pos.distance_to(c.at) > Defs.CAMPS.leash + 4.0):
		_send_home(c, us)
		return
	if foes.is_empty():
		return
	for u in us:
		if u.stunned or not u.channel.is_empty():
			continue
		var best: Unit = null
		for f in foes:
			if weapon_for(u, f) >= 0 and can_see(1, f) and (best == null or f.pos.distance_squared_to(u.pos) < best.pos.distance_squared_to(u.pos)):
				best = f
		if best == null:
			continue
		if "slam" in u.d.abilities and cast_error(u, "slam") == "" and not best.air and gap(u, best) < range_of(u, "slam"):
			u.orders.clear()
			u.moving = false
			u.face = (best.pos - u.pos).angle()
			begin_cast(u, "slam", best.pos, null)
		elif "call_pack" in u.d.abilities and cast_error(u, "call_pack") == "" and gap(u, best) < 10.0:
			u.orders.clear()
			u.moving = false
			begin_cast(u, "call_pack", u.pos, null)
		elif u.orders.is_empty() and u.tgt == 0:
			u.orders = [{"t": "amove", "p": best.pos}]
	var bound := us.filter(func(u: Unit) -> bool: return u.d.has("bond"))
	if bound.size() == 2 and bound[0].pos.distance_to(bound[1].pos) < float(bound[0].d.bond):
		for u: Unit in bound:
			add_buff(u, "bond", 0.35)
		if tick - c.get("beam", 0) >= 10:
			c["beam"] = tick
			emit("beam", bound[0].pos, {"to": bound[1].pos, "color": "ffb45a", "wide": 3})


func _send_home(c: Dictionary, us: Array[Unit]) -> void:
	c.state = GOING_HOME
	c.since = tick
	_trade_posts(c, us)
	for u in us:
		stop_cast(u)
		if not c.posts.has(u.id): # whoever was called goes back to where he came from
			c.ids.erase(u.id)
			gone(u)
		else:
			u.orders = [{"t": "move", "p": c.posts[u.id]}]
	_temper(c, true)
	c.more.clear()


## Two of a kind trade places if that is nearer for both together, or they would cross the camp and shove through the others.
func _trade_posts(c: Dictionary, us: Array[Unit]) -> void:
	var traded := true
	var rounds := 0
	while traded and rounds < 8:
		traded = false
		rounds += 1
		for i in us.size():
			for j in range(i + 1, us.size()):
				var a := us[i]
				var b := us[j]
				if a.kind != b.kind or not c.posts.has(a.id) or not c.posts.has(b.id):
					continue
				var pa: Vector2 = c.posts[a.id]
				var pb: Vector2 = c.posts[b.id]
				if a.pos.distance_squared_to(pb) + b.pos.distance_squared_to(pa) < a.pos.distance_squared_to(pa) + b.pos.distance_squared_to(pb) - 0.1:
					c.posts[a.id] = pb
					c.posts[b.id] = pa
					traded = true


## Guards look away from the middle of their camp; who stands in it looks at us.
func _outward(c: Dictionary, post: Vector2) -> float:
	var off: Vector2 = post - c.at
	return off.angle() if off.length() > 0.8 else PI / 2.0


func _cleared(c: Dictionary) -> void:
	c.state = CLEARED
	c.times += 1
	c.back = tick + Defs.ticks(c.d.back)
	for p: RefCounted in players:
		if p.team == 0 and p.plays():
			p.ore += c.d.pays[0]
			p.gas += c.d.pays[1]
			p.mined += c.d.pays[0] + c.d.pays[1]
	emit("cleared", c.at, {"k": c.k, "ore": c.d.pays[0], "oil": c.d.pays[1]})
	if not c.d.has("node") or unit(c.pump) != null:
		return
	var at: Vector2 = c.at + Vector2(c.d.node[0], c.d.node[1])
	var owner := 0
	var low := INF
	for u in _callers(c.at, 20.0):
		if u.pos.distance_to(c.at) < low:
			low = u.pos.distance_to(c.at)
			owner = u.owner
	if vent_at(at) != null:
		var b := raise(owner, players[owner].c.gas, at)
		b.tag = "node"
		c.pump = b.id


## Once a second: what the pump on a held vent brings, to whoever plays.
func _milk(c: Dictionary) -> void:
	var b := unit(c.pump)
	if b == null or b.hp <= 0.0:
		c.pump = 0
		emit("lost_node", c.at, {"k": c.k})
	elif b.built >= 1.0:
		for p: RefCounted in players:
			if p.team == 0 and p.plays():
				p.gas += Defs.RULES.node_oil
				p.mined += Defs.RULES.node_oil


# --- what guards can do ---

func begin_cast(u: Unit, a: String, at: Vector2, t: Unit) -> void:
	super(u, a, at, t)
	if a == "slam":
		_zone("slam", u, at, spot(a), {"until": u.channel.end})


## A blow hard enough breaks off what he is calling, and he staggers.
func _channel(u: Unit) -> bool:
	if not u.channel.is_empty() and spot(u.channel.a).has("breaks"):
		var now := u.hp + u.shield
		if not u.channel.has("hp"):
			u.channel["hp"] = now
		elif u.channel.hp - now >= float(spot(u.channel.a).breaks):
			stop_cast(u)
			add_buff(u, "stun", 3.0)
			emit("broke", u.pos, {"u": u.id})
			return false
	return super(u)


func _effect(u: Unit, a: String, at: Vector2, t: Unit) -> void:
	var ab := spot(a)
	match a:
		"slam":
			emit("boom", at, {"r": ab.r, "tone": "fire"})
			for o in near(at, ab.r, 1 - u.team):
				if not o.air:
					hurt(o, ab.dmg, u)
					if not firm(o) and not o.structure and not o.ghost:
						add_buff(o, "stun", 0.5)
		"call_pack":
			emit("ring", u.pos, {"r": 4.0, "color": "b46bff"})
			for c: Dictionary in camps:
				if not u.id in c.ids:
					continue
				for i in int(ab.n):
					var q := near_free(u.pos + Vector2.from_angle(i * TAU / ab.n) * 2.2)
					var m := spawn(ab.kind, u.owner, q)
					m.camp = true
					c.ids.append(m.id)
					c.more.append(m.id)
					emit("pod", m.pos, {"u": m.id})
		_:
			super(u, a, at, t)


func _zone_more(z: Dictionary, over: bool) -> void:
	if z.k == "slam":
		var u := unit(z.src)
		if u == null or u.channel.get("a", "") != "slam":
			z.until = tick
	elif z.k == "doom": # a boss's blow: it falls whether he still stands or not
		if over:
			emit("boom", z.pos, {"r": z.r, "tone": z.ab.get("tone", "fire")})
			for o in near(z.pos, z.r, 1 - z.team):
				if not (o.air and z.ab.get("ground", false)) and (o.structure or o.pos.distance_to(z.pos) <= z.r): # his middle counts, so that who looks to be out is out
					var much: float = float(z.ab.dmg) * (float(z.ab.get("house", 1.0)) if o.structure else 1.0)
					hurt(o, maxf(much, o.hp_max * float(z.ab.get("share", 0.0))) if o.d.has("hero") else much, unit(z.src))
	else:
		super(z, over)
