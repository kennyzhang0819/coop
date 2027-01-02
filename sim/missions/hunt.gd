extends "res://sim/missions/mission.gd"
## The hunt: no economy and no houses. One steers the monster, its four skills can always be cast, the army is called out of the ground near
## it for the ore that kills bring, and now and then one of three boons is taken. Numbers: data/missions/hunt.json, boons: data/boons.json.
## A boon is an upgrade known from then on (`p.up("b_ring")`); what it changes in a blow itself stands in combat.gd. docs/hunt.md.

const KEYS: Array[String] = ["q", "w", "e", "r"]
const HEEL := 6.0 # so near to it the army is content

static var BOONS := {}

var ready_at := {} # skill -> the tick it can be cast again
var throats := 0 # Swallows left, with Two Throats
var calls := {} # kind -> [charges, tick of the next one]
var rising: Array = [] # {tick, kind, at, heel}: who is still under the ground
var offers: Array = [] # three boons each, the oldest first
var taken: Array = [] # in the order they were taken
var holds: Array = [] # {name, at, core, pay, kind, state: "" | "taken", r, seen}
var way_home := {} # {until, to}: while it digs itself home
var was_at := Vector2.INF # where it went home from
var posted := {} # id -> true: told to stay somewhere, until it is called to heel
var famine := 0 # until this tick
var waves := 0
var next_wave := 0
var heart: Dictionary
var earned := 0.0
var _purse: Array = [] # [place, ore] of the last half second
var _ore_part := 0.0
var _level := 1
var _egg := 0
var _up_again := {} # {tick, at}


func _begin(w: RefCounted) -> void:
	BOONS = Defs.read("res://data/boons.json") if BOONS.is_empty() else BOONS
	var p: RefCounted = w.players[0]
	p.c = p.c.duplicate(true)
	p.c.hero.merge(d.hero, true)
	p.c.powers = []
	p.ore = float(d.start)
	p.gas = 0.0
	p.hero_back = 0
	for k: String in d.kinds:
		w._own(p, k).merge(d.kinds[k], true)
	w.diff.hp *= float(d.foe.hp)
	w.diff.dmg *= float(d.foe.dmg)
	var hall: RefCounted = w.spawn(p.c.hall, 0, w.on_grid(p.c.hall, _p(d.hall)))
	hall.hp_max = float(d.hall_hp)
	hall.hp = hall.hp_max
	hall.born = -30 * TICK
	for q: Array in d.houses:
		stand(w, q[0], hall.pos + Vector2(q[1], q[2]), 0)
	for q: Array in d["with"]:
		for i in int(q[1]):
			w.spawn(q[0], 0, w.near_free(hall.pos + Vector2(7 + i % 3, 7 + i / 3)))
	for q: Array in d.guards:
		for i in int(q[1]):
			posted[w.spawn(q[0], 0, w.near_free(hall.pos + Vector2(4 + i * 2, 8))).id] = true
	for t: Dictionary in d.troops:
		calls[t.kind] = [int(t.most), 0]
	for k in KEYS:
		ready_at[k] = 0
	throats = 1
	for q: Dictionary in d.holds:
		_hold(w, q, "strong")
	var b: RefCounted = w.spawn(d.boss.kind, 2, w.near_free(_p(d.boss.at)))
	b.orders = [{"t": "hold"}] if w.ORDERS.has("hold") else []
	bosses.add(w, b)
	_garrison(w, d.boss.guard, b.pos)
	holds.append({"name": b.d.name, "at": b.pos, "core": b.id, "pay": d.boss.pay, "kind": "boss", "state": "", "r": 8.0})
	_hold(w, d.heart, "heart")
	heart = holds[-1]
	next_wave = Defs.ticks(d.waves.first)


static func _p(q: Array) -> Vector2:
	return Vector2(q[0], q[1])


func _hold(w: RefCounted, q: Dictionary, kind: String) -> void:
	var core := stand(w, q.core[0], _p(q.at))
	core.hp_max = float(q.core[1]) * float(w.diff.hp)
	core.hp = core.hp_max
	for h: Array in q.houses:
		stand(w, h[0], _p(q.at) + Vector2(h[1], h[2]))
	_garrison(w, q.guard, _p(q.at))
	holds.append({"name": q.name, "at": core.pos, "core": core.id, "pay": q.pay, "kind": kind, "state": "", "r": float(q.wild), "brood": q.brood, "next": 0})


## In small groups round the middle, so that one meets them one after the other.
func _garrison(w: RefCounted, kinds: Array, at_: Vector2) -> void:
	var all: Array = []
	for q: Array in kinds:
		for i in maxi(1, roundi(float(q[1]) * float(w.diff.budget) / 0.65)):
			all.append(q[0])
	var n := maxi(1, ceili(all.size() / 9.0))
	for g in n:
		var part := all.filter(func(_k: String) -> bool: return true)
		var mine: Array = []
		for i in range(g, part.size(), n):
			mine.append(part[i])
		foe.muster(w, Foe.GUARD, mine, w.near_free(at_ + Vector2.from_angle(g * TAU / n + 2.4) * (3.0 + 5.0 * int(n > 1))))


func it(w: RefCounted) -> RefCounted:
	var h: RefCounted = w.unit(w.players[0].hero)
	return h if h != null and h.hp > 0.0 else null


func hall_of(w: RefCounted) -> RefCounted:
	for h: RefCounted in w._houses:
		if h.owner == 0 and h.hp > 0.0 and h.d.get("hall", false):
			return h
	return null


# --- what a player can say ---

## Commands of this mode, and orders on their way to the units. Gives back why it cannot be, "" if it is done, or "-" if it is none of these.
func command(w: RefCounted, c: Dictionary) -> String:
	match c.c:
		"skill":
			return skill(w, c.k, c.p)
		"summon":
			return summon(w, c.k, c.p)
		"boon":
			return take(w, c.k)
		"home":
			return go_home(w)
		"heel":
			posted.clear()
			for u: RefCounted in army(w):
				u.orders.clear()
				u.holds = false
				u.wake = 0
			return ""
		"train", "warp", "build", "research", "power":
			return "Nothing is built here"
		"order":
			var with_it: bool = w.players[0].hero in c.units
			if with_it and c.o.t != "stop":
				way_home = {}
			for id: int in c.units:
				if with_it or not c.o.t in ["move", "amove", "hold", "patrol"]:
					posted.erase(id)
				else:
					posted[id] = true
	return "-"


func army(w: RefCounted) -> Array:
	return w._doers.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure and u.hp > 0.0 and not u.d.has("hero") and not u.ghost)


## How much more its blows are worth by its size.
func force(w: RefCounted) -> float:
	return 1.0 + 0.1 * (w.players[0].hero_level - 1)


func skill_error(w: RefCounted, k: String) -> String:
	if not k in KEYS:
		return "?"
	var h := it(w)
	if h == null:
		return "It is not there"
	if ready_at[k] > w.tick and not (k == "e" and throats > 0):
		return "Not ready yet"
	return "Cannot do that now" if h.stunned or h.buff("leap") else ""


func skill(w: RefCounted, k: String, p: Vector2) -> String:
	var err := skill_error(w, k)
	if err != "":
		return err
	var h := it(w)
	var s: Dictionary = d.skills[k]
	var me: RefCounted = w.players[0]
	var to: Vector2 = h.pos + (p - h.pos).limit_length(s.range) if s.range > 0 else h.pos
	match k:
		"q":
			to = w.near_free(to)
			w.add_buff(h, "leap", Defs.ABILITIES.hunt_pounce.flight, {"from": h.pos, "to": to, "a": "hunt_pounce", "since": w.tick})
			h.stunned = true
			h.moving = false
			h.face = (to - h.pos).angle() if to != h.pos else h.face
			w._enlist(h)
		"w":
			var way: Vector2 = (p - h.pos).normalized() if p != h.pos else Vector2.from_angle(h.face)
			h.face = way.angle()
			for o: RefCounted in w.near(h.pos, s.range + h.r, 1):
				if me.up("b_ring") == 0 and absf(way.angle_to(o.pos - h.pos)) > deg_to_rad(s.arc / 2.0) + o.r / maxf(1.0, o.pos.distance_to(h.pos)):
					continue
				if not o.structure:
					w.add_buff(o, "soft", s.soft)
					if not w.firm(o):
						w.add_buff(o, "slow", s.slow, 0.5)
					if me.up("b_sour") > 0:
						w.add_buff(o, "plague", 5.0, 15.0 * me.up("b_sour"), h.id)
				w.hurt(o, s.dmg * force(w), h)
		"e":
			var prey := _prey(w, h, p, s.range)
			if prey == null:
				return "Nobody to swallow there"
			to = prey.pos
			h.face = (to - h.pos).angle()
			if w.firm(prey):
				w.hurt(prey, s.dmg * force(w), h)
			else:
				w.emit("gulp", prey.pos, {"u": h.id})
				w.kill(prey, h)
			h.hp = minf(h.hp_max, h.hp + h.hp_max * s.heal)
			if me.up("b_burst") > 0:
				w.emit("boom", h.pos, {"r": 3.5, "tone": "leaf"})
				for o: RefCounted in w.near(h.pos, 3.5 + h.r, 1):
					w.hurt(o, 90.0 * me.up("b_burst"), h)
			throats -= 1
		"r":
			famine = w.tick + Defs.ticks(s.time + 3.0 * me.up("b_long"))
			for u: RefCounted in army(w) + [h]:
				w.add_buff(u, "famine", s.time + 3.0 * me.up("b_long"), 0.5)
	if k != "e" or ready_at.e <= w.tick:
		ready_at[k] = w.tick + Defs.ticks(s.cd)
	w.emit("skill", h.pos, {"u": h.id, "k": k, "to": to})
	return ""


## Whoever is nearest to the pointer, of those it can reach.
func _prey(w: RefCounted, h: RefCounted, p: Vector2, far: float) -> RefCounted:
	var best: RefCounted = null
	for o: RefCounted in w.near(h.pos, far + h.r, 1):
		if w.may_hit(h, o) and not o.d.has("rail") and (best == null or o.pos.distance_squared_to(p) < best.pos.distance_squared_to(p)):
			best = o
	return best


func troop(kind: String) -> Dictionary:
	for t: Dictionary in d.troops:
		if t.kind == kind:
			return t
	return {}


func most(w: RefCounted, t: Dictionary) -> int:
	return int(t.most) + w.players[0].up("b_more")


func bodies(w: RefCounted, t: Dictionary) -> int:
	return int(t.n) + (2 * w.players[0].up("b_litter") if t.kind == "hunger_pack" else 0)


## Supply of who is there and who is on the way up.
func counted(w: RefCounted) -> float:
	var n := 0.0
	for u: RefCounted in army(w):
		n += float(u.d.supply)
	for q: Dictionary in rising:
		n += float(w.d_of(0, q.kind).supply)
	return n


func summon_error(w: RefCounted, t: Dictionary) -> String:
	if t.is_empty():
		return "?"
	var miss: String = w.lacks(0, w.d_of(0, t.kind))
	if miss != "":
		return "Needs " + w.name_of(miss)
	if calls[t.kind][0] <= 0:
		return "Not ready yet"
	if w.players[0].ore < t.cost:
		return "Not enough ore"
	if counted(w) + float(w.d_of(0, t.kind).supply) > w.players[0].supply_max:
		return "The army is full"
	return ""


## Where somebody comes up who is called there: near the monster, or near the Maw; who points further gets the edge.
func rise_at(w: RefCounted, p: Vector2) -> Vector2:
	var h := it(w)
	var hall := hall_of(w)
	var near_hall: bool = hall != null and p.distance_to(hall.pos) <= d.hall_reach
	if h == null and hall == null:
		return Vector2.INF
	if near_hall:
		return p
	if h == null:
		return hall.pos + (p - hall.pos).limit_length(d.hall_reach)
	return h.pos + (p - h.pos).limit_length(d.reach)


func summon(w: RefCounted, kind: String, p: Vector2) -> String:
	var t := troop(kind)
	var err := summon_error(w, t)
	if err != "":
		return err
	var at_ := rise_at(w, p)
	if at_ == Vector2.INF:
		return "It is not there"
	var me: RefCounted = w.players[0]
	me.ore -= t.cost
	if calls[kind][0] == most(w, t):
		calls[kind][1] = w.tick + Defs.ticks(t.back)
	calls[kind][0] -= 1
	var h := it(w)
	var stay: bool = h == null or h.pos.distance_to(at_) > float(d.reach) + 1.0
	var left: float = me.supply_max - counted(w)
	for i in bodies(w, t):
		left -= float(w.d_of(0, kind).supply)
		if left < 0.0:
			break
		_rise(w, kind, at_ + Vector2.from_angle(i * 2.4) * 1.1 * sqrt(i), stay)
	return ""


func _rise(w: RefCounted, kind: String, p: Vector2, stay: bool) -> void:
	var q: Vector2 = w.near_free(p)
	rising.append({"tick": w.tick + Defs.ticks(d.rise), "kind": kind, "at": q, "stay": stay})
	w.emit("rises", q, {"kind": kind, "wait": d.rise})


func _come_up(w: RefCounted) -> void:
	while not rising.is_empty() and rising[0].tick <= w.tick:
		var q: Dictionary = rising.pop_front()
		var u: RefCounted = w.spawn(q.kind, 0, w.near_free(q.at))
		if q.stay:
			posted[u.id] = true
		w.emit("risen", u.pos, {"u": u.id})
		var bite: int = w.players[0].up("b_bite")
		if bite > 0:
			w.emit("boom", u.pos, {"r": 1.8, "tone": "leaf"})
			for o: RefCounted in w.near(u.pos, 1.8 + u.r, 1):
				w.hurt(o, 40.0 * bite, u)
				if not w.firm(o):
					w.add_buff(o, "stun", 0.6)


func go_home(w: RefCounted) -> String:
	var h := it(w)
	var hall := hall_of(w)
	if h == null or hall == null:
		return "It is not there"
	if not way_home.is_empty():
		way_home = {}
		return ""
	var to: Vector2 = hall.pos + Vector2(6, 6)
	if h.pos.distance_to(hall.pos) < 16.0:
		if was_at == Vector2.INF:
			return "It is at home"
		to = was_at
	h.orders.clear()
	h.tgt = 0
	var time: float = 1.0 if w.players[0].up("b_home") else float(d.home.time)
	way_home = {"from": w.tick, "until": w.tick + Defs.ticks(time), "to": to}
	w.emit("digs_home", h.pos, {"u": h.id, "wait": time})
	return ""


func _homeward(w: RefCounted) -> void:
	if way_home.is_empty():
		return
	var h := it(w)
	if h == null:
		way_home = {}
		return
	h.orders = [{"t": "none"}] # it digs, and does nothing else
	h.tgt = 0
	h.moving = false
	h.coast = 0
	h.wake = 0
	if w.tick < way_home.until:
		return
	var from: Vector2 = h.pos
	h.orders.clear()
	var hall := hall_of(w)
	was_at = from if hall != null and from.distance_to(hall.pos) >= 16.0 else Vector2.INF
	var heal: float = 1.0 if w.players[0].up("b_home") else float(d.home.heal) if was_at != Vector2.INF else 0.0
	for u: RefCounted in [h] + w.near(from, d.home.reach, 0).filter(func(o: RefCounted) -> bool: return o != h):
		if u.owner != 0 or u.structure or u.ghost or u.hp <= 0.0 or posted.has(u.id):
			continue
		if u.planted:
			w._become(u, u.d.base)
			u.channel = {}
		w.put_at(u, w.near_free(way_home.to + (u.pos - from) * 0.7))
		u.orders.clear()
		u.tgt = 0
		w._enlist(u)
		u.hp = minf(u.hp_max, u.hp + u.hp_max * heal)
	w.emit("home", from, {"u": h.id, "to": way_home.to})
	way_home = {}


# --- boons ---

func offer(w: RefCounted) -> void:
	var me: RefCounted = w.players[0]
	var promised := {}
	for o: Array in offers:
		for k: String in o:
			promised[k] = true
	var able: Array = BOONS.keys().filter(func(k: String) -> bool: return me.up(k) < int(BOONS[k].most) and not promised.has(k))
	var three: Array = []
	while three.size() < 3 and not able.is_empty():
		three.append(able.pop_at(w.rng.randi() % able.size()))
	if not three.is_empty():
		offers.append(three)
		w.emit("offer", Vector2.ZERO)


func take(w: RefCounted, k: String) -> String:
	if offers.is_empty() or not k in offers[0]:
		return "That is not offered"
	offers.pop_front()
	taken.append(k)
	w.players[0].ups[k] = w.players[0].up(k) + 1
	if k == "b_twice":
		throats += 1
	elif k == "b_more":
		for kind: String in calls:
			calls[kind][0] += 1
	w.emit("boon", Vector2.ZERO, {"k": k})
	return ""


# --- what happens by itself ---

func _step(w: RefCounted) -> void:
	var me: RefCounted = w.players[0]
	_come_up(w)
	_homeward(w)
	var h := it(w)
	if h != null and famine > w.tick and w.tick % 2 == 0:
		_drag(w, h)
	if ready_at.e <= w.tick:
		throats = 1 + me.up("b_twice")
	for t: Dictionary in d.troops:
		var c: Array = calls[t.kind]
		if c[0] < most(w, t) and w.tick >= c[1]:
			c[0] += 1
			c[1] = w.tick + Defs.ticks(t.back)
	if not _up_again.is_empty() and w.tick >= _up_again.tick:
		me.hero_back = w.tick
		if it(w) == null and hall_of(w) != null:
			me.hero = w._alpha(me)
			h = w.unit(me.hero)
			w.put_at(h, w.near_free(_up_again.at))
			w._enlist(h)
			h.hp = h.hp_max * 0.5
		_up_again = {}
	if w.tick % 10 == 0:
		for q: Array in _purse:
			w.emit("paid", q[0], {"ore": q[1]})
		_purse.clear()
	if w.tick % 5 == 0:
		_lead_army(w, h)
	while _level < me.hero_level:
		_level += 1
		if float(_level) in d.levels:
			offer(w)


## What stands near is drawn to its mouth, and worn down.
func _drag(w: RefCounted, h: RefCounted) -> void:
	var s: Dictionary = d.skills.r
	for o: RefCounted in w.near(h.pos, famine_reach(w) + h.r, 1):
		w.hurt(o, s.dps * force(w) * 2 * w.DT, h)
		if o.hp > 0.0 and not w.firm(o) and not o.flies and o.pos.distance_to(h.pos) > h.r + o.r + 0.2:
			w._shift(o, o.pos.move_toward(h.pos, s.pull * 2 * w.DT))


func famine_reach(w: RefCounted) -> float:
	return float(d.skills.r.r) + 1.5 * w.players[0].up("b_long")


## Who was not told to stay goes where it goes; Lurks dig in when somebody comes, and out again.
func _lead_army(w: RefCounted, h: RefCounted) -> void:
	var me: RefCounted = w.players[0]
	if h != null:
		var wild := 2.0 if me.up("b_starve") and h.hp < h.hp_max * 0.5 else 1.0
		if h.spur != wild:
			h.spur = wild
			h.wet = true
	for u: RefCounted in army(w):
		if (w.tick / 5 + u.id) % 4 != 0 or u.stunned or u.inside != 0:
			continue
		if u.kind == "hunger_lurk" and u.channel.is_empty() and (u.orders.is_empty() or u.orders[0].t == "amove") and not w.near(u.pos, 7.0, 1).is_empty():
			u.orders = [{"t": "cast", "a": "burrow_lurk"}]
			u.wake = 0
			continue
		if u.kind == "hunger_lurk_set" and u.channel.is_empty() and u.orders.is_empty() and w.near(u.pos, 9.0, 1).is_empty():
			u.orders = [{"t": "cast", "a": "unburrow_lurk"}]
			u.wake = 0
			continue
		if u.kind == "hunger_pack" and me.up("b_packleap") and u.tgt != 0 and u.ab_cd.get("pack_leap", 0) <= w.tick:
			var t: RefCounted = w.unit(u.tgt)
			if t != null and t.pos.distance_to(u.pos) > 2.5 and t.pos.distance_to(u.pos) < 7.5:
				u.ab_cd["pack_leap"] = w.tick + 7 * TICK
				w.add_buff(u, "leap", Defs.ABILITIES.pack_leap.flight, {"from": u.pos, "to": w.near_free(t.pos), "a": "pack_leap", "since": w.tick})
				u.stunned = true
				u.moving = false
				w._enlist(u)
				continue
		if h == null or posted.has(u.id) or u.planted or u.tgt != 0 or u.pos.distance_to(h.pos) < HEEL:
			continue
		if u.orders.is_empty() or u.orders[0].has("heel") and u.orders[0].p.distance_to(h.pos) > 3.0:
			u.orders = [{"t": "amove", "p": w.near_free(h.pos + Vector2.from_angle(u.id * 2.4) * (2.0 + u.id % 3)), "heel": true}]
			u.wake = 0


func _second(w: RefCounted) -> void:
	var me: RefCounted = w.players[0]
	me.ore += float(d.trickle)
	var minute: float = w.tick / (60.0 * TICK)
	if w.tick == next_wave - Defs.ticks(d.waves.warn):
		say(w, "A wave comes for the Maw in %d s" % int(d.waves.warn), "wave", _gate(), true)
	if w.tick >= next_wave:
		foe.wave(w, foe_budget(w, minute), minute, w.near_free(_gate()))
		say(w, "A wave is on its way to the Maw", "wave", _gate(), true)
		waves += 1
		next_wave += Defs.ticks(d.waves.every)
		if me.up("b_guard") and hall_of(w) != null:
			for i in 2:
				_rise(w, "hunger_shell", hall_of(w).pos + Vector2(5 + i * 2, 8), true)
	for q: Dictionary in holds:
		if q.state == "" and w.unit(q.core) == null:
			_taken(w, q)
		elif q.state == "" and q.has("brood") and w.tick >= q.next and not w.near(q.at, 14.0, 0).is_empty():
			if q.next > 0: # the house sends out more as long as it stands and is fought over
				var more: Array = []
				for i in maxi(1, roundi(float(q.brood[1]) * float(w.diff.budget) / 0.65)):
					more.append(q.brood[0])
				foe.muster(w, Foe.GUARD, more, w.near_free(q.at + Vector2(0, 3)))
			q.next = w.tick + Defs.ticks(d.brood_every)
	w.emit("goals", Vector2.ZERO)


func foe_budget(w: RefCounted, minute: float) -> float:
	var g: Array = d.waves.grow
	return (g[0] + g[1] * minute + g[2] * minute * minute) * float(w.diff.budget) / 0.65


func _gate() -> Vector2:
	return _p(d.waves.from[waves % d.waves.from.size()])


func _taken(w: RefCounted, q: Dictionary) -> void:
	q.state = "taken"
	if q.kind == "heart":
		say(w, "The heart burns", "won", q.at)
		finish(w, "won")
		return
	_paid(w, q.pay, q.at)
	for u: RefCounted in w.near(q.at, 24.0, 1):
		if u.structure and q.kind != "boss":
			w.kill(u, null)
	say(w, "%s has fallen: +%d ore" % [q.name, q.pay], "hold", q.at)
	offer(w)


func _paid(w: RefCounted, n: float, p: Vector2) -> void:
	w.players[0].ore += n
	w.players[0].mined += n
	earned += n
	for q: Array in _purse:
		if q[0].distance_to(p) < 6.0:
			q[1] += n
			return
	_purse.append([p, n])


func fell(w: RefCounted, t: RefCounted, _tag: String) -> void:
	var me: RefCounted = w.players[0]
	var h := it(w)
	if t.team == 1:
		if t.camp:
			_paid(w, 12.0 * maxf(1.0, t.d.supply), t.pos)
		elif not t.structure:
			_paid(w, t.d.cost[0] * float(d.pay), t.pos)
		elif t.d.cost[0] == 0 and t.hp_max < 1000.0:
			_paid(w, 20.0, t.pos)
		if me.up("b_free") and h != null and h.pos.distance_to(t.pos) <= w.eats_from(me):
			for k: String in calls:
				calls[k][1] -= TICK / 2 * me.up("b_free")
		return
	if t.owner != 0 or t.structure:
		return
	posted.erase(t.id)
	if t.d.has("hero"):
		way_home = {}
		famine = 0
		was_at = Vector2.INF
		if me.up("b_egg") and w.tick >= _egg:
			_egg = w.tick + 100 * TICK
			_up_again = {"tick": w.tick + 2 * TICK, "at": t.pos}
		say(w, "The Hunger has fallen", "hero", t.pos, true)
		return
	var kind: String = t.d.get("base", t.kind)
	var call := troop(kind)
	if me.up("b_bones") and not call.is_empty():
		me.ore += float(call.cost) / int(call.n) * 0.5
	if me.up("b_fallen") and h != null and h.pos.distance_to(t.pos) <= w.eats_from(me):
		h.hp = minf(h.hp_max, h.hp + t.hp_max * 0.5)
		w._hero_fed(me, maxi(1, int(t.d.supply)))
		w.emit("fed", t.pos, {"u": h.id})
	if kind == "hunger_shell" and me.up("b_shells"):
		w.emit("boom", t.pos, {"r": 3.0, "tone": "leaf"})
		for o: RefCounted in w.near(t.pos, 3.0, 1):
			w.hurt(o, 110.0, t)
	elif kind == "hunger_horn" and me.up("b_split"):
		for i in 6:
			w.spawn("hunger_pack", 0, w.near_free(t.pos + Vector2.from_angle(i * TAU / 6.0)))


## It came down from a leap.
func landed(w: RefCounted, u: RefCounted, a: String, killed: bool) -> void:
	if a != "hunt_pounce":
		return
	var me: RefCounted = w.players[0]
	if killed and me.up("b_chain"):
		ready_at.q = w.tick
	if me.up("b_pool"):
		w.zones.append({"k": "drool", "team": 0, "owner": 0, "src": u.id, "pos": u.pos, "from": w.tick, "r": 3.5, "power": "p_drool", "dps": 0.0, "until": w.tick + 5 * TICK, "sight": 4.0})
	if me.up("b_loose"):
		for o: RefCounted in w.near(u.pos, 9.0, 0):
			if o.owner == 0 and not o.structure:
				w.add_buff(o, "rush", 4.0)


# --- for the HUD ---

## {id, art, name, level, part: 0..1 to the next, hp, hp_max, back: seconds until it rises again}
func hero_told(w: RefCounted) -> Dictionary:
	var me: RefCounted = w.players[0]
	var h := it(w)
	var u: Dictionary = w.d_of(0, me.c.hero.kind)
	return {"id": h.id if h != null else 0, "art": u.art, "name": u.name, "level": me.hero_level, "part": float(me.hero_kills) / me.hero_needs() if me.hero_needs() > 0 else 1.0,
		"hp": h.hp if h != null else 0.0, "hp_max": h.hp_max if h != null else 1.0, "back": 0.0 if h != null else maxf(0.0, (me.hero_back - w.tick) * w.DT)}


## [{k, icon, name, text, cd, left: seconds, r, range, err, n: how often, if more than once}]
func skills(w: RefCounted) -> Array:
	var out: Array = []
	for k in KEYS:
		var s: Dictionary = d.skills[k]
		out.append({"k": k, "icon": s.icon, "name": s.name, "text": s.text, "cd": float(s.cd), "left": maxf(0.0, (ready_at[k] - w.tick) * w.DT), "r": famine_reach(w) if k == "r" else float(s.get("r", 0.0)), "range": float(s.range),
			"arc": 0.0 if k != "w" else 360.0 if w.players[0].up("b_ring") else float(s.arc), "err": skill_error(w, k), "n": throats if k == "e" and w.players[0].up("b_twice") else -1})
	return out


## [{kind, art, name, text, n, cost, charges, most, left: seconds to the next, back, err}]
func troops(w: RefCounted) -> Array:
	return d.troops.map(func(t: Dictionary) -> Dictionary:
		var u: Dictionary = w.d_of(0, t.kind)
		var c: Array = calls[t.kind]
		return {"kind": t.kind, "art": u.art, "name": u.name, "text": u.text, "n": bodies(w, t), "cost": int(t.cost), "charges": c[0], "most": most(w, t),
			"left": maxf(0.0, (c[1] - w.tick) * w.DT) if c[0] < most(w, t) else 0.0, "back": float(t.back), "err": summon_error(w, t)})


func goals(w: RefCounted) -> Array:
	var out: Array = []
	for q: Dictionary in holds:
		if q.kind != "boss":
			out.append({"text": ("Burn " if q.kind == "heart" else "Break ") + q.name, "state": "done" if q.state == "taken" else "open"})
		else:
			out.append({"text": "Bring down " + q.name, "state": "done" if q.state == "taken" else "open", "bonus": true})
	return [out, [{"text": "Next wave for the Maw", "seconds": maxi(0, (next_wave - w.tick) / TICK), "bad": true}]]


func strongholds(w: RefCounted) -> Array:
	return holds.map(func(q: Dictionary) -> Dictionary:
		var u: RefCounted = w.unit(q.core)
		return {"id": q.core, "name": q.name, "p": u.pos if u != null else q.at, "kind": "boss" if q.kind == "boss" else "place", "alive": u != null, "active": u != null and w.tick - u.hit_tick < 6 * TICK, "life": u.hp / u.hp_max if u != null else 0.0,
			"hp": u.hp if u != null else 0.0, "hp_max": u.hp_max if u != null else 1.0, "fights": u != null and w.tick - u.hit_tick < 6 * TICK})


func _announced(w: RefCounted) -> Array:
	var wait: float = (next_wave - w.tick) * w.DT
	return [] if wait > float(d.waves.warn) else [{"id": -1 - waves, "p": _gate(), "to": _p(d.hall), "strength": 2, "n": 0, "when": wait, "home": true}]


func print_of() -> Array:
	return super() + [waves, taken.size(), earned, rising.size()]
