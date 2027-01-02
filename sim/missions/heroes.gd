extends "res://sim/missions/mission.gd"
## What every mode with one hero has: the hero, at most four skills cast by a click, what it does by itself, and a tree bought with what
## kills pay. A mode extends this, calls super() in _begin, _step, _second and fell, and says where the hero rises (`rise_at`).
## Numbers and texts: data/heroes.json. docs/heroes.md

const KEYS: Array[String] = ["q", "w", "e", "r"]
const TIMES: Array[String] = ["dmg", "dps", "heal", "hp", "burst", "wide", "cleave"] # a plain number in `do` multiplies these, and is added to all else
const BUFFS := 12 # ticks a state lasts that an area renews

var who := "" # hunger, regard or underneath
var h := {} # his entry in data/heroes.json, with what the tree has changed
var taken := {} # node -> true
var have := {"q": 1, "w": 1, "e": 1, "r": 1} # how often a skill can be cast now
var next := {"q": 0, "w": 0, "e": 0, "r": 0} # the tick it can once more
var blows: Array = [] # {tick, k, to, u}: what was cast and has not fallen yet
var deaths := 0
var earned := 0.0
var _purse: Array = []
var _egg := 0
var _up_again := {} # {tick, at}
var _seeds := 0 # enemies that died since the last Puff
var _eye_at := 0
var _light := {} # the great light while it burns


func _begin(w: RefCounted) -> void:
	var all: Dictionary = Defs.HEROES
	var p: RefCounted = w.players[0]
	if not all.heroes.has(p.commander): # nobody plays: for scripts
		return
	who = p.commander
	h = all.heroes[who].duplicate(true)
	p.commander = who
	p.c = {"name": h.name, "race": "", "powers": [], "kit": {}, "rules": [], "color": h.colors[1], "hero": {"kind": h.kind, "mission": true, "hp": 0.0, "dmg": 0.0, "size": [1.0, 0.0]}}
	p.kit = {}
	p.powers = {}
	p.ups = {}
	p.mods = {}
	p.shut = {}
	p.kinds = {}
	p.hero_level = 1
	p.ore = float(all.start)
	p.gas = 0.0
	_dress(w, true)
	if h.has("puffs"):
		_dress_puffs(w)
	_rise(w, rise_at(w))


## Where the hero stands at the start and rises again: a mode says it.
func rise_at(w: RefCounted) -> Vector2:
	return Vector2(w.size) / 2.0


func _homeless(_w: RefCounted) -> bool:
	return false


func it(w: RefCounted) -> RefCounted:
	var u: RefCounted = w.unit(w.players[0].hero)
	return u if u != null and u.hp > 0.0 else null


func has(node: String) -> bool:
	return taken.has(node)


## His numbers as they are now, for him who lives as well.
func _dress(w: RefCounted, fresh := false) -> void:
	var p: RefCounted = w.players[0]
	var u: Dictionary = w._own(p, h.kind)
	var n: Dictionary = h.unit
	u.hp = float(n.hp)
	u.speed = float(n.speed)
	u.regen = float(n.regen)
	u.armor = float(n.armor)
	u["move_fire"] = true
	for i: int in u.w.size():
		u.w[i].merge(n.w, true)
		if u.w[i].has("cleave") and n.has("cleave"):
			u.w[i].cleave = [float(n.w.cleave[0]) * n.cleave, 1.0]
			u.w[i].r = float(n.w.r) + 0.8
	if h.has("grow"):
		p.c.hero.merge(h.grow, true)
		p.c.hero["eats"] = {"r": h.eats.r, "times": 1, "heal": h.eats.heal}
		p.c.hero["feeds"] = {}
		p.c.hero["w"] = u.w.duplicate(true)
	if fresh:
		if p.c.hero.has("w"):
			w._grown(p, 1)
		return
	w._renew(p, h.kind)
	if p.c.hero.has("w"):
		w._grown(p, p.hero_level)
	var me := it(w)
	if me != null:
		var top: float = w.hero_hp(p, me)
		me.hp += maxf(0.0, top - me.hp_max)
		me.hp_max = top


func _dress_puffs(w: RefCounted) -> void:
	var u: Dictionary = w._own(w.players[0], h.puffs.kind)
	u.hp = float(h.puffs.hp)
	u.w[0].d = float(h.puffs.dmg)
	w._renew(w.players[0], h.puffs.kind)


func _rise(w: RefCounted, at_: Vector2) -> void:
	var p: RefCounted = w.players[0]
	var u: RefCounted = w.spawn(h.kind, 0, w.near_free(at_))
	p.hero = u.id
	u.hp_max = w.hero_hp(p, u)
	u.hp = u.hp_max
	u.face = -PI / 2.0
	u.gazed = float(h.unit.get("risk", 1.0)) - 1.0 # a crowd is a danger to one alone: what strikes him strikes so much harder
	u.gazed_t = 1 << 40
	w.emit("pod", u.pos, {"u": u.id})


# --- what a player can say ---

## "" if it is done, why it cannot be, or "-" if it is an ordinary order.
func command(w: RefCounted, c: Dictionary) -> String:
	if who == "":
		return "-"
	match c.c:
		"skill":
			return skill(w, c.k, c.p)
		"lead":
			if not _light.is_empty():
				_light["to"] = c.p
			return ""
		"node":
			return buy(w, c.k)
		"order":
			return "-"
	return "You cannot build here"


func skill_error(w: RefCounted, k: String) -> String:
	if not k in KEYS:
		return "?"
	var u := it(w)
	if u == null:
		return "You are dead"
	if have[k] <= 0:
		return "Not ready yet"
	return "Cannot do that now" if u.stunned or u.buff("leap") else ""


func charges(k: String) -> int:
	return int(h.skills[k].get("charges", 1))


func skill(w: RefCounted, k: String, p: Vector2) -> String:
	var err := skill_error(w, k)
	if err != "":
		return err
	var u := it(w)
	var s: Dictionary = h.skills[k]
	var to := p
	var t: RefCounted = null
	match s.shape:
		"unit":
			t = prey(w, u, p, s.range)
			if t == null:
				return "No enemy in range"
			to = t.pos
		"around", "ring":
			to = u.pos
		"line", "cone":
			to = u.pos + ((p - u.pos).normalized() if p != u.pos else Vector2.from_angle(u.face)) * float(s.range)
		"leap", "blink":
			to = w.near_free(u.pos + (p - u.pos).limit_length(s.range))
		_:
			to = u.pos + (p - u.pos).limit_length(s.range)
	if have[k] == charges(k):
		next[k] = w.tick + Defs.ticks(s.cd)
	have[k] -= 1
	if to != u.pos:
		u.face = (to - u.pos).angle()
	w.emit("skill", u.pos, {"u": u.id, "hero": who, "k": k, "to": to, "wait": float(s.wait), "r": float(s.get("r", 0.0)), "range": float(s.range), "t": t.id if t != null else 0})
	if s.shape == "leap":
		w.add_buff(u, "leap", s.flight, {"from": u.pos, "to": to, "a": "hunt_pounce", "since": w.tick})
		u.stunned = true
		u.moving = false
		w._enlist(u)
		return ""
	blows.append({"tick": w.tick + Defs.ticks(s.wait), "k": k, "to": to, "t": t.id if t != null else 0})
	if s.wait <= 0.0:
		_fall(w)
	return ""


## Whoever is nearest to the pointer, of the enemies he can reach.
func prey(w: RefCounted, u: RefCounted, p: Vector2, far: float) -> RefCounted:
	var best: RefCounted = null
	for o: RefCounted in w.near(u.pos, far + u.r, 1):
		if w.may_hit(u, o) and (best == null or o.pos.distance_squared_to(p) < best.pos.distance_squared_to(p)):
			best = o
	return best


## For the aim: whom a skill of shape `unit` would take.
func aimed_at(w: RefCounted, k: String, p: Vector2) -> RefCounted:
	return prey(w, it(w), p, h.skills[k].range) if it(w) != null else null


# --- the blows ---

func force(w: RefCounted) -> float:
	return 1.0 + (float(h.grow.dmg) * (w.players[0].hero_level - 1) if h.has("grow") else 0.0)


func _fall(w: RefCounted) -> void:
	for b: Dictionary in blows.duplicate():
		if b.tick > w.tick:
			continue
		blows.erase(b)
		var u := it(w)
		if u == null:
			continue
		call("_%s_%s" % [who, b.k], w, u, h.skills[b.k], b)
		w.emit("blow", u.pos, {"u": u.id, "hero": who, "k": b.k, "to": b.to, "r": float(h.skills[b.k].get("r", 0.0)), "t": b.t})


func _area(w: RefCounted, k: String, p: Vector2, r: float, seconds: float, more := {}) -> Dictionary:
	var z := {"k": k, "hero": who, "team": 0, "owner": 0, "src": w.players[0].hero, "pos": p, "r": r, "from": w.tick, "until": w.tick + Defs.ticks(seconds), "sight": r + 2.0}
	z.merge(more, true)
	w.zones.append(z)
	return z


func _hit(w: RefCounted, p: Vector2, r: float, dmg: float, stun := 0.0) -> int:
	var killed := 0
	var u := it(w)
	for o: RefCounted in w.near(p, r, 1):
		w.hurt(o, dmg, u)
		if o.hp <= 0.0:
			killed += 1
		elif stun > 0.0 and not w.firm(o):
			w.add_buff(o, "stun", stun)
	return killed


## It came down from a leap. World calls it, so that the blow falls in that very tick.
func landed(w: RefCounted, u: RefCounted, a: String, _killed: bool) -> void:
	if a != "hunt_pounce" or u.id != w.players[0].hero:
		return
	var s: Dictionary = h.skills.q
	var killed := _hit(w, u.pos, s.r, s.dmg * force(w), s.stun)
	if has("q3a") and killed >= 3:
		have.q = charges("q")
	if has("q3b"):
		_area(w, "pool", u.pos, s.r + 0.8, 6.0, {"dps": 50.0 * force(w), "slow": 0.5})
	w.emit("blow", u.pos, {"u": u.id, "hero": who, "k": KEYS[0], "to": u.pos, "r": float(s.r), "t": 0})


func _hunger_w(w: RefCounted, u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	var way: Vector2 = (b.to - u.pos).normalized() if b.to != u.pos else Vector2.from_angle(u.face)
	for o: RefCounted in w.near(u.pos, s.range + u.r, 1):
		if s.arc < 360.0 and absf(way.angle_to(o.pos - u.pos)) > deg_to_rad(s.arc / 2.0) + o.r / maxf(1.0, o.pos.distance_to(u.pos)):
			continue
		if not o.structure and not w.firm(o):
			w.add_buff(o, "slow", s.slow, 0.5)
		if has("w1") and not o.structure:
			w.add_buff(o, "plague", 4.0, 30.0 * force(w), u.id)
		w.hurt(o, s.dmg * force(w), u)


func _hunger_e(w: RefCounted, u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	var t: RefCounted = w.unit(b.t)
	if t == null or t.hp <= 0.0:
		have.e = mini(charges("e"), have.e + 1) # somebody else was quicker
		return
	var them: Array = [t]
	if has("e3a"):
		for o: RefCounted in w.near(t.pos, 5.0, 1):
			if o != t and them.size() < 3 and not _large(o):
				them.append(o)
	for o: RefCounted in them:
		if _large(o):
			w.hurt(o, s.dmg * force(w), u)
		else:
			w.emit("gulp", o.pos, {"u": u.id})
			w.kill(o, u)
	u.hp = minf(u.hp_max, u.hp + u.hp_max * s.heal)
	if has("e2"):
		w.emit("boom", u.pos, {"r": 4.0, "tone": "leaf"})
		_hit(w, u.pos, 4.0 + u.r, 200.0 * force(w))


func _large(o: RefCounted) -> bool:
	return o.tag == "boss" or o.structure or o.d.has("rail")


func _hunger_r(w: RefCounted, u: RefCounted, s: Dictionary, _b: Dictionary) -> void:
	w.add_buff(u, "famine", s.time, 0.25)
	_area(w, "famine", u.pos, s.r, s.time, {"with": u.id, "dps": s.dps, "pull": s.pull})


func _regard_q(w: RefCounted, u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	var way: Vector2 = (b.to - u.pos).normalized()
	var struck := {}
	for turn: float in ([-0.22, 0.0, 0.22] if has("q3b") else [0.0]):
		var d := way.rotated(turn)
		for o: RefCounted in w.near(u.pos + d * s.range / 2.0, s.range / 2.0 + 1.0, 1):
			var off: Vector2 = o.pos - u.pos
			if struck.has(o.id) or off.dot(d) < 0.0 or off.dot(d) > s.range + o.r or absf(off.dot(d.orthogonal())) > s.wide / 2.0 + o.r:
				continue
			struck[o.id] = true
			w.hurt(o, s.dmg, u)
		w.emit("beam", u.pos, {"to": u.pos + d * s.range, "color": "7ffff0", "wide": s.wide * 6.0})


func _regard_w(w: RefCounted, u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	var from: Vector2 = u.pos
	w.put_at(u, b.to)
	u.orders.clear()
	w._enlist(u)
	w.emit("blink", from, {"u": u.id, "to": u.pos})
	for p: Vector2 in [from, u.pos]:
		_hit(w, p, s.r, 120.0 if has("w1") else 0.0, s.stun)
	if has("w3b"):
		var q: RefCounted = w.spawn(h.kind, 0, from)
		q.mirage = true
		q.hp = 400.0
		q.hp_max = 400.0
		q.dies = w.tick + 6 * TICK
		q.orders = [{"t": "hold"}]
		q.tag = "image"


func _regard_e(w: RefCounted, u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	var t: RefCounted = w.unit(b.t)
	if t == null or t.hp <= 0.0:
		have.e = mini(charges("e"), have.e + 1)
		return
	var them: Array = [t]
	if has("e3a"):
		for o: RefCounted in w.near(t.pos, 6.0, 1):
			if o != t and them.size() < 5:
				them.append(o)
	for o: RefCounted in them:
		w.stop_cast(o)
		w.add_buff(o, "stun", s.time)
		w.add_buff(o, "stared", s.time, s.more)
		if has("e2"):
			w.add_buff(o, "plague", s.time, 80.0, u.id)
	w.emit("beam", u.pos, {"to": t.pos, "color": "7ffff0", "wide": 3})


func _regard_r(w: RefCounted, _u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	_light = _area(w, "great_light", b.to, s.r, s.time, {"to": b.to, "dps": s.dps, "pace": s.pace})


func _underneath_q(w: RefCounted, u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	if not b.has("flies"): # it is in the air now
		w.emit("lob", u.pos, {"to": b.to, "time": s.flight, "r": s.r})
		blows.append({"tick": w.tick + Defs.ticks(s.flight), "k": KEYS[0], "to": b.to, "t": 0, "flies": 2 if has("q3a") else 0, "way": (b.to - u.pos).normalized()})
		return
	w.emit("boom", b.to, {"r": float(s.r), "tone": "leaf"})
	_hit(w, b.to, s.r, s.dmg, 1.0 if has("q3b") else 0.0)
	for i in int(s.puffs):
		_puff(w, b.to + Vector2.from_angle(i * 2.4) * 0.6, true)
	if b.flies > 0:
		var on: Vector2 = b.to + b.way * 3.2
		w.emit("lob", b.to, {"to": on, "time": 0.3, "r": s.r})
		blows.append({"tick": w.tick + 6, "k": KEYS[0], "to": on, "t": 0, "flies": b.flies - 1, "way": b.way})


func _underneath_w(w: RefCounted, u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	for o: RefCounted in w.near(b.to, s.r, 1):
		if not o.structure and not o.flies:
			w.add_buff(o, "fungus_hold", s.time * (0.4 if o.tag == "boss" else 1.0), s.dps, u.id)
	_area(w, "roots", b.to, s.r, s.time)


func _underneath_e(w: RefCounted, u: RefCounted, s: Dictionary, _b: Dictionary) -> void:
	var z := _area(w, "ring", u.pos, s.r, s.time, {"dps": s.dps, "heal": s.heal})
	if has("e3b"):
		z["with"] = u.id


func _underneath_r(w: RefCounted, _u: RefCounted, s: Dictionary, b: Dictionary) -> void:
	for i in int(s.puffs):
		_puff(w, b.to + Vector2.from_angle(i * 2.4) * s.r * sqrt((i + 0.5) / s.puffs), true, s.time, has("r3a"))
	if has("r3b"):
		for q: RefCounted in w._houses:
			if q.team == 0 and q.hp > 0.0 and w.tick - q.hit_tick < 5 * TICK:
				for i in 3:
					_puff(w, q.pos + Vector2.from_angle(i * 2.1) * (q.r + 1.0), true, s.time, has("r3a"))


# --- what it does by itself ---

func puffs(w: RefCounted) -> Array:
	return w._doers.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.kind == "puff" and u.hp > 0.0) if h.has("puffs") else []


## One more, if there is room; those called up come in any case.
func _puff(w: RefCounted, p: Vector2, called := false, seconds := 0.0, strong := false) -> void:
	if not called and puffs(w).size() >= int(h.puffs.most):
		return
	var u: RefCounted = w.spawn("puff", 0, w.near_free(p))
	u.dies = w.tick + Defs.ticks(seconds if seconds > 0.0 else h.puffs.time)
	u.tag = "storm" if strong else "puff"
	w.emit("sprout", u.pos, {"u": u.id})


func _eyes(w: RefCounted, u: RefCounted) -> void:
	var there: Array = w._doers.filter(func(o: RefCounted) -> bool: return o.owner == 0 and o.kind == "regard_eye" and o.hp > 0.0)
	while there.size() < int(h.eyes) and w.tick >= _eye_at:
		var e: RefCounted = w.spawn("regard_eye", 0, u.pos)
		there.append(e)
	for i in there.size():
		var at_: Vector2 = u.pos + Vector2.from_angle(w.tick * 0.03 + TAU * i / there.size()) * 1.9
		var e: RefCounted = there[i]
		if e.pos.distance_to(at_) > 12.0:
			w.put_at(e, at_)
		e.orders = [{"t": "move", "p": at_}]
		e.wake = 0


func _follow(w: RefCounted, u: RefCounted) -> void:
	for o: RefCounted in puffs(w):
		if (w.tick / 5 + o.id) % 4 != 0 or o.tgt != 0 or o.pos.distance_to(u.pos) < 5.0:
			continue
		if o.orders.is_empty() or o.orders[0].get("p", u.pos).distance_to(u.pos) > 4.0:
			o.orders = [{"t": "amove", "p": w.near_free(u.pos + Vector2.from_angle(o.id * 2.4) * (2.0 + o.id % 3))}]
			o.wake = 0


## Whom it looks at takes more damage: `hurt` asks for it. No buff, or a hundred enemies would think in every tick.
func _gaze(w: RefCounted, u: RefCounted) -> void:
	var way := Vector2.from_angle(u.face)
	for o: RefCounted in w.near(u.pos, h.gaze.r, 1):
		if absf(way.angle_to(o.pos - u.pos)) <= deg_to_rad(h.gaze.arc / 2.0):
			o.gazed = float(h.gaze.more)
			o.gazed_t = w.tick + 8
			if has("h5b") and not w.firm(o) and not o.structure:
				w.add_buff(o, "slow", 0.5, 0.65)


func _step(w: RefCounted) -> void:
	if who == "":
		return
	var p: RefCounted = w.players[0]
	_fall(w)
	for k in KEYS:
		if have[k] < charges(k) and w.tick >= next[k]:
			have[k] += 1
			next[k] = w.tick + Defs.ticks(h.skills[k].cd)
	if p.hero == 0 and w.tick >= p.hero_back:
		_rise(w, rise_at(w))
	if not _up_again.is_empty() and w.tick >= _up_again.tick:
		_rise(w, _up_again.at)
		_up_again = {}
	var u := it(w)
	if w.tick % 2 == 0:
		_areas(w, u)
	if u != null and w.tick % 20 == 5:
		_hunt(w, u)
	if u != null and w.tick % 5 == 0:
		if h.has("gaze"):
			_gaze(w, u)
		if h.has("eyes"):
			_eyes(w, u)
		if h.has("puffs"):
			_follow(w, u)
		if has("h4") and who == "hunger":
			var wild := 2.0 if u.hp < u.hp_max * 0.5 else 1.0
			if u.spur != wild:
				u.spur = wild
				u.wet = true
	if w.tick % 10 == 0:
		for q: Array in _purse:
			w.emit("paid", q[0], {"ore": q[1]})
		_purse.clear()


## Elites come for him, not for the walls.
func _hunt(w: RefCounted, u: RefCounted) -> void:
	for o: RefCounted in w.near(u.pos, 26.0, 1):
		if o.tag == "elite" and not o.stunned and w.weapon_for(o, u) >= 0 and (o.orders.is_empty() or o.orders[0].get("u", 0) != u.id):
			o.orders = [{"t": "attack", "u": u.id}]
			o.wake = 0


func _areas(w: RefCounted, u: RefCounted) -> void:
	for z: Dictionary in w.zones:
		if not z.has("hero"):
			continue
		if z.has("with"):
			if u == null:
				z.until = w.tick
				continue
			z.pos = u.pos
		if z.has("pace"):
			z.pos = z.pos.move_toward(z.to, z.pace * 2.0 * w.DT)
		var beat: bool = (w.tick - z.from) % 10 == 2
		if z.has("pull"):
			for o: RefCounted in w.near(z.pos, z.r + 1.0, 1):
				if not w.firm(o) and not o.flies and o.pos.distance_to(z.pos) > 1.0 + o.r + 0.3:
					w._shift(o, o.pos.move_toward(z.pos, z.pull * 2.0 * w.DT))
		if not beat:
			continue
		if z.has("dps") or z.has("slow"):
			for o: RefCounted in w.near(z.pos, z.r, 1):
				if z.has("slow") and not o.structure and not w.firm(o):
					w.add_buff(o, "slow", 0.7, z.slow)
				if z.has("dps"):
					w.hurt(o, z.dps * force(w) * 0.5, u)
		var heal: float = z.get("heal", 0.0)
		if z.k == "great_light" and has("r3b"):
			heal = 60.0
		if z.k == "famine" and has("r3b"):
			for o: RefCounted in w.near(z.pos, 12.0, 0):
				if not o.structure:
					o.hp = minf(o.hp_max, o.hp + 20.0)
		if heal > 0.0:
			for o: RefCounted in w.near(z.pos, z.r, 0):
				if not o.structure or z.k == "great_light":
					o.hp = minf(o.hp_max, o.hp + heal * 0.5)
	if not _light.is_empty() and _light.until <= w.tick:
		_light = {}


func _second(w: RefCounted) -> void:
	if who == "":
		return
	w.players[0].ore += float(Defs.HEROES.pays.trickle)


# --- who falls ---

var slayer: RefCounted # who struck the last blow; combat.gd sets it before `fell`


func pays(t: RefCounted) -> float:
	var q: Dictionary = Defs.HEROES.pays
	var n: float = maxf(q.least, float(t.d.supply) * q.supply)
	return float(q.boss) if t.tag == "boss" else n + float(q.elite) if t.tag == "elite" else n


func fell(w: RefCounted, t: RefCounted, _tag: String) -> void:
	if who == "":
		return
	var p: RefCounted = w.players[0]
	var u := it(w)
	if t.team == 1:
		var n := pays(t) * (1.0 if slayer == null or slayer.owner == 0 else float(Defs.HEROES.pays.ally))
		if not t.structure:
			_pay(w, n, t.pos)
		if t.buffs.has("stared") and has("e3b") and who == "regard":
			w.emit("boom", t.pos, {"r": 4.5, "tone": "gold"})
			_hit(w, t.pos, 4.5, 400.0)
		if who == "hunger" and has("r3a") and u != null and u.buffs.has("famine") and have.r == 0:
			next.r -= TICK / 2
		if h.has("puffs") and u != null and not t.structure:
			_seed(w, u, t)
		return
	if t.owner != 0:
		return
	if t.kind == "puff":
		var r: float = h.puffs.burst_r
		w.emit("puffed", t.pos, {"r": r})
		_hit(w, t.pos, r, h.puffs.burst * (3.0 if t.tag == "storm" else 1.0))
	elif t.tag == "image" or _tag == "image":
		w.emit("boom", t.pos, {"r": 3.5, "tone": "cyan"})
		_hit(w, t.pos, 3.5, 250.0)
	elif t.id == p.hero or p.hero == 0 and t.d.has("hero"):
		_died(w, t)


func _seed(w: RefCounted, u: RefCounted, t: RefCounted) -> void:
	if has("w3b") and w.zones.any(func(z: Dictionary) -> bool: return z.k == "roots" and z.pos.distance_to(t.pos) <= z.r):
		_puff(w, t.pos, true)
		return
	if t.pos.distance_to(u.pos) <= h.puffs.r:
		_seeds += 1
		if _seeds >= int(h.puffs.each):
			_seeds = 0
			_puff(w, t.pos)


func _died(w: RefCounted, t: RefCounted) -> void:
	var p: RefCounted = w.players[0]
	var back: Array = Defs.HEROES.back
	p.hero = 0
	p.hero_back = w.tick + Defs.ticks(minf(back[2], back[0] + back[1] * deaths))
	deaths += 1
	blows.clear()
	if has("h5a") and who == "hunger" and w.tick >= _egg:
		_egg = w.tick + 120 * TICK
		_up_again = {"tick": w.tick + 2 * TICK, "at": t.pos}
		p.hero_back = w.tick + 9999 * TICK
	say(w, "%s has died" % h.name, "hero", t.pos, true)


func _pay(w: RefCounted, n: float, p: Vector2) -> void:
	w.players[0].ore += n
	earned += n
	for q: Array in _purse:
		if q[0].distance_to(p) < 6.0:
			q[1] += n
			return
	_purse.append([p, n])


# --- the tree ---

func _node(id_: String) -> Dictionary:
	for n: Dictionary in h.tree:
		if n.id == id_:
			return n
	return {}


func state_of(w: RefCounted, n: Dictionary) -> String:
	if taken.has(n.id):
		return "taken"
	var before: bool = n.step == 1
	for o: Dictionary in h.tree:
		if o.col == n.col and taken.has(o.id):
			if o.step == n.step:
				return "shut"
			before = before or o.step == n.step - 1
	return "locked" if not before else "can" if w.players[0].ore >= n.cost else "poor"


func buy(w: RefCounted, id_: String) -> String:
	var n := _node(id_)
	if n.is_empty():
		return "?"
	match state_of(w, n):
		"taken":
			return "Already bought"
		"locked":
			return "Needs the step before it"
		"shut":
			return "You chose the other one"
		"poor":
			return "Not enough " + Defs.HEROES.resource.name
	w.players[0].ore -= n.cost
	taken[n.id] = true
	for what: String in n.get("do", {}):
		_change(what, n.do[what])
	var me := it(w)
	if me != null and n.col == "hero":
		_dress(w)
	elif me == null:
		_dress(w, true)
	if h.has("puffs"):
		_dress_puffs(w)
	for k in KEYS: # a second charge is there at once
		have[k] = mini(have[k] + int(n.get("do", {}).has(k + ".charges")), charges(k))
	w.emit("node", Vector2.ZERO, {"k": n.id})
	return ""


func _change(what: String, by: Variant) -> void:
	var field := what.get_slice(".", 1) if "." in what else what
	var on: Dictionary = h
	if "." in what:
		var of := what.get_slice(".", 0)
		on = h.skills[of] if of in KEYS else h[of]
	elif what == "hp":
		on = h.unit
	elif what == "dmg":
		on = h.unit.w
		field = "d"
	elif what == "cleave":
		h.unit["cleave"] = float(by)
		return
	var was := float(on.get(field, 0.0))
	if by is String:
		on[field] = float(by.substr(1)) if by[0] == "=" else was * float(by.substr(1))
	elif field in TIMES or field == "d":
		on[field] = was * float(by)
	else:
		on[field] = was + float(by)


# --- for the HUD and the aims ---

func hero_told(w: RefCounted) -> Dictionary:
	var p: RefCounted = w.players[0]
	var u := it(w)
	return {"id": u.id if u != null else 0, "art": w.d_of(0, h.kind).art, "name": h.name, "kind": h.kind, "level": p.hero_level, "part": float(p.hero_kills) / p.hero_needs() if p.hero_needs() > 0 else 1.0,
		"hp": u.hp if u != null else 0.0, "hp_max": u.hp_max if u != null else 1.0, "back": 0.0 if u != null else maxf(0.0, ((_up_again.tick if not _up_again.is_empty() else p.hero_back) - w.tick) * w.DT)}


func skills(w: RefCounted) -> Array:
	return KEYS.map(func(k: String) -> Dictionary:
		var s: Dictionary = h.skills[k]
		return {"k": k, "icon": s.icon, "name": s.name, "text": s.text, "cd": float(s.cd), "left": maxf(0.0, (next[k] - w.tick) * w.DT) if have[k] <= 0 else 0.0, "range": float(s.range), "r": float(s.get("r", 0.0)),
			"arc": float(s.get("arc", 0.0)), "wide": float(s.get("wide", 0.0)), "shape": s.shape, "wait": float(s.wait), "err": skill_error(w, k), "n": have[k] if charges(k) > 1 else -1})


func tree(w: RefCounted) -> Array:
	return h.tree.map(func(n: Dictionary) -> Dictionary: return {"id": n.id, "col": n.col, "step": int(n.step), "side": int(n.side), "name": n.name, "icon": n.icon, "text": n.text, "cost": int(n.cost), "state": state_of(w, n)})


func resource(w: RefCounted) -> Dictionary:
	return {"name": Defs.HEROES.resource.name, "icon": Defs.HEROES.resource.icon, "n": int(w.players[0].ore)}


func nature(w: RefCounted) -> Dictionary:
	return {"name": h.nature.name, "icon": h.nature.icon, "text": h.nature.text, "n": puffs(w).size() if h.has("puffs") else int(h.eyes) if h.has("eyes") else w.players[0].hero_level}


## What a mode without a fortress or a line of time says of them.
func defences(_w: RefCounted) -> Array:
	return []


func clock(w: RefCounted) -> Dictionary:
	return {"t": w.tick / float(TICK), "end": 1200.0, "marks": [], "next": {}}


func print_of() -> Array:
	return super() + [earned, taken.size(), deaths, have.values(), _seeds]
