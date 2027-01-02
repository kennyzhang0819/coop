extends "res://sim/missions/mission.gd"
## The Long Night: by day one burns the Blight's houses, by night its swarm comes up the roads whose hamlets still stand. docs/missions.md

const TOWERS: Array[String] = ["blight_spine", "blight_spore"] # fall with the last house beside them, and are not counted

const NEVER := 99999

var hamlets: Array = [] # {d, at, ids, towers, all}
var monsters: Array = [] # {k, lair: number, at, life, from: first night, id, guards: group, slain, known}
var night := 0 # how many have begun
var is_night := false
var until := 0 # second in which day or night ends
var since := 0 # and in which the last night began
var burned := 0
var houses := 0
var _warned := false
var _turn := 0
var _order: Array = [] # of the roads: in the first nights only the first ones of it are open
var _purse := [0.0, 0.0] # for the houses, for the army


func _begin(w: RefCounted) -> void:
	until = int(d.first_day)
	for q: Dictionary in d.hamlets:
		var at := at(w, q.at[0], q.at[1], q.at[2])
		var v := {"d": q, "at": at, "ids": [], "towers": [], "all": 0}
		for h: Array in q.houses:
			var u := stand(w, h[0], at + Vector2(h[1], h[2]))
			(v.towers if h[0] in TOWERS else v.ids).append(u.id)
		v.all = v.ids.size()
		houses += v.all
		hamlets.append(v)
		foe.guard(w, q.guard * float(d.guards[w.difficulty]), 4.0 + q.guard / 150.0, w.near_free(at + Vector2(1, 4)))
	var kinds: Array = d.monsters.duplicate()
	var lairs: Array = range(d.lairs.size())
	bonus_of = 3
	for i in bonus_of:
		var k: String = kinds.pop_at(w.rng.randi() % kinds.size())
		var n: int = lairs.pop_at(w.rng.randi() % lairs.size())
		var m := {"k": k, "at": w.near_free(at(w, d.lairs[n][0], d.lairs[n][1], d.lairs[n][2])), "life": 1.0, "from": i + 2, "id": 0, "slain": false, "known": false, "out": false, "lair": n + 1}
		monsters.append(m)
		_to_lair(w, m)
		foe.guard(w, float(d.lair_guard) * float(d.guards[w.difficulty]), 5.0, w.near_free(m.at + Vector2(3, 3)))
	_order = range(d.roads.size())
	if d.has("open"):
		for i in range(_order.size() - 1, 0, -1):
			var j: int = w.rng.randi() % (i + 1)
			var k: int = _order[i]
			_order[i] = _order[j]
			_order[j] = k
	say(w, "The Long Night: burn the Blight's houses while it is day", "start", Vector2.ZERO)


## Where the land has strongholds the Blight's houses stand in them; one is taken when its last house burns.
func _fortified(_w: RefCounted) -> void:
	for h: Dictionary in holds.all:
		var road := -1
		for i: int in d.roads.size():
			if d.roads[i].name == h.road:
				road = i
		hamlets.append({"d": {"name": h.name, "road": road}, "at": h.at, "ids": h.houses.duplicate(), "towers": h.guns.duplicate(), "all": h.houses.size(), "hold": h})
		houses += h.houses.size()


func dark(w: RefCounted) -> float:
	var left: float = until - w.tick / float(TICK)
	return clampf(left / 10.0, 0.0, 1.0) if is_night else clampf(1.0 - left / 20.0, 0.0, 1.0)


## The roads that still have a house beside them.
func roads() -> Array:
	return range(d.roads.size()).filter(func(i: int) -> bool: return hamlets.any(func(v: Dictionary) -> bool: return v.d.road == i and not v.ids.is_empty()))


## Those of them by which the swarm comes in the n-th night.
func open_in(n: int) -> Array:
	var fed := roads()
	var few: Array = d.get("open", [])
	if n > few.size():
		return fed
	return _order.filter(func(i: int) -> bool: return i in fed).slice(0, int(few[n - 1]))


func _named(open: Array) -> String:
	var names: Array = open.map(func(i: int) -> String: return d.roads[i].name)
	return ", ".join(names.slice(0, -1)) + " and " + names[-1] if names.size() > 1 else names[0]


func _second(w: RefCounted) -> void:
	var s: int = w.tick / TICK
	if not is_night and not _warned and s >= until - int(d.warn):
		_warned = true
		var open := open_in(night + 1)
		say(w, "Night in %d seconds. " % (until - s) + ("Only the heart still sends its own" if open.is_empty() else "The swarm comes up all %s roads" % ["", "", "", "three", "four"][open.size()] if open.size() == d.roads.size() else "The swarm comes from the %s" % _named(open)), "night", Vector2.ZERO, true)
		w.emit("goals", Vector2.ZERO)
	if s >= until:
		if is_night:
			_daybreak(w)
		else:
			_nightfall(w)
	# the first ones rise at dusk
	if (s < until - 15 if is_night else s >= until - int(d.warn) / 4) and s % int(d.every) == 0:
		_rise(w, s)
	for m: Dictionary in monsters:
		if not m.known and not m.slain and m.id != 0 and w.unit(m.id) != null and w.can_see(0, w.unit(m.id)):
			m.known = true
			say(w, "%s sleeps here. %s" % [w.unit(m.id).d.name, _hint(m)], "lair", m.at)


func _hint(m: Dictionary) -> String:
	return Defs.read("res://data/missions/bosses.json")[m.k].hint


## What a whole night is worth, in ore.
func worth(w: RefCounted, n: int) -> float:
	var i := mini(n, d.swarm.size()) - 1
	return float(d.swarm[i]) * pow(float(d.grows), n - 1 - i) * float(d.by[w.difficulty]) * w.waves * (1.0 - float(d.spared) * burned / maxf(1.0, houses)) * (1.0 if not roads().is_empty() else 0.5)


## A handful more, up one of the roads that are still fed.
func _rise(w: RefCounted, s: int) -> void:
	var n := night if is_night else night + 1
	if until == NEVER: # with every minute as if another night had passed
		n += (s - since) / int(d.last_grows)
	var open := open_in(night if is_night else night + 1)
	var feet: Array = d.roads[open[_turn % open.size()]].foot if not open.is_empty() else d.heart
	_turn += 1
	var at := Vector2.INF
	for q: Array in feet: # where nobody looks, if there is such a place
		var p: Vector2 = w.near_free(at(w, q[0], q[1], q[2]))
		if at == Vector2.INF or w.seen_at(at) and not w.seen_at(p):
			at = p
	var beats: float = (float(d.night[mini(n, d.night.size()) - 1])) / float(d.every)
	var home: float = d.home[w.difficulty]
	for i in 2:
		_purse[i] += worth(w, n) / beats * (home if i == 0 else 1.0 - home)
		if _purse[i] < 50.0:
			continue
		var kinds: Array = foe.buy(w, _purse[i], s / 60.0)
		for k: String in kinds:
			_purse[i] -= Defs.UNITS[k].cost[0]
		if kinds.is_empty():
			continue
		var g: Dictionary = foe.muster(w, Foe.WAVE, kinds, at)
		g["night"] = true
		if i == 1:
			g["hunt"] = true


func _nightfall(w: RefCounted) -> void:
	night += 1
	is_night = true
	_warned = false
	if night >= int(d.last):
		since = until
		until = NEVER
		say(w, "The long night. The sun will not rise again, and the swarm only grows", "night", Vector2.ZERO, true)
	else:
		until += int(d.night[mini(night, d.night.size()) - 1])
		say(w, "Night %d" % night, "night", Vector2.ZERO, true)
	var out := 0
	for m: Dictionary in monsters:
		if m.slain or night < m.from:
			continue
		var u: RefCounted = w.unit(m.id)
		if u == null:
			continue
		if w.tick - u.hit_tick > 5 * TICK: # else it is being fought in its lair, and stays
			m.life = u.hp / u.hp_max
			_forget(u.id)
			w.gone(u)
			var open := open_in(night)
			var q: Array = d.roads[open[w.rng.randi() % open.size()]].foot[0] if not open.is_empty() else d.heart[0]
			u = _monster(w, m, w.near_free(at(w, q[0], q[1], q[2])), true)
		m.out = true
		var g: Dictionary = foe.muster(w, Foe.WAVE, [], u.pos)
		g.ids = [u.id]
		if m.k != "swollen_one":
			g["hunt"] = true
		later(w, 4.5 * (1 + out), "%s is out tonight. %s" % [u.d.name, _hint(m)], "boss", u.pos, true) # one after the other, so that each is read
		out += 1
	w.emit("goals", Vector2.ZERO)


func _daybreak(w: RefCounted) -> void:
	is_night = false
	until += int(d.day)
	for g: Dictionary in foe.groups:
		if g.has("night"):
			for id: int in g.ids:
				var u: RefCounted = w.unit(id)
				if u != null:
					w.add_buff(u, "plague", 9.0, u.hp_max / 5.0)
					u.wet = true
	for m: Dictionary in monsters:
		if m.slain or not m.out:
			continue
		var u: RefCounted = w.unit(m.id)
		if u != null:
			m.life = maxf(0.4, u.hp / u.hp_max)
			_forget(u.id)
			w.gone(u)
		m.out = false
		_to_lair(w, m)
	say(w, "Daybreak. What is left of the swarm burns", "day", Vector2.ZERO)
	w.emit("goals", Vector2.ZERO)


func _still(_w: RefCounted, note: Dictionary) -> bool:
	return not note.has("hamlet") or hamlets.any(func(v: Dictionary) -> bool: return v.d.name == note.hamlet and not v.ids.is_empty())


func _forget(id: int) -> void:
	bosses.all = bosses.all.filter(func(b: Dictionary) -> bool: return b.id != id)
	for g: Dictionary in foe.groups:
		g.ids.erase(id)


func _monster(w: RefCounted, m: Dictionary, at: Vector2, active: bool) -> RefCounted:
	var u: RefCounted = w.spawn(m.k, 2, at)
	u.hp_max *= float(d.monster[w.difficulty]) * (1.0 + 0.25 * maxi(0, night - 2))
	u.hp = u.hp_max * m.life
	u.tag = "monster"
	m.id = u.id
	m.known = m.known or active
	bosses.add(w, u, active)
	return u


func _to_lair(w: RefCounted, m: Dictionary) -> void:
	var u := _monster(w, m, m.at, false)
	foe.groups.append({"k": Foe.GUARD, "ids": [u.id], "at": m.at, "posts": {u.id: u.pos}, "with": 0, "angry": -1, "loose": false, "to": Vector2.INF, "uid": -m.lair})


func _step(w: RefCounted) -> void:
	if w.tick % 10 != 0 or is_night:
		return
	for b: Dictionary in bosses.all: # who is hit in his lair wakes
		var u: RefCounted = w.unit(b.id)
		if u != null:
			b.active = w.tick - u.hit_tick < 6 * TICK


func fell(w: RefCounted, u: RefCounted, tag: String) -> void:
	if tag == "monster":
		bosses.fell(w, u)
		for m: Dictionary in monsters:
			if m.id != u.id:
				continue
			m.id = 0
			if m.out:
				m.life = 0.5
				say(w, "%s is driven off. It sleeps in its lair by day" % u.d.name, "boss", u.pos)
			else:
				m.slain = true
				bonus += 1
				pay(w, d.pays.lair)
				say(w, "Bonus: %s is killed, +%d ore, +%d oil" % [u.d.name, d.pays.lair[0], d.pays.lair[1]], "lair", u.pos)
		w.emit("goals", Vector2.ZERO)
		return
	if u.owner != 2 or not u.structure:
		return
	for v: Dictionary in hamlets:
		if not u.id in v.ids:
			continue
		var was := roads()
		v.ids.erase(u.id)
		burned += 1
		if v.ids.is_empty() and v.has("hold"):
			for id: int in v.towers:
				if w.unit(id) != null:
					w.kill(w.unit(id), null)
			holds._take(w, v.hold)
		elif v.ids.is_empty():
			pay(w, d.pays.hamlet)
			for id: int in v.towers:
				if w.unit(id) != null:
					w.kill(w.unit(id), null)
			say(w, "%s burns, +%d ore, +%d oil" % [v.d.name.left(1).to_upper() + v.d.name.substr(1), d.pays.hamlet[0], d.pays.hamlet[1]], "nest", v.at)
		if v.ids.is_empty():
			if roads().size() < was.size():
				say(w, "The %s road is silent. No enemies come that way any more" % d.roads[v.d.road].name, "day", v.at)
		if burned >= houses:
			say(w, "The last house burns", "won", Vector2.ZERO)
			finish(w, "won")
		w.emit("goals", Vector2.ZERO)


func goals(w: RefCounted) -> Array:
	var over: String = {"won": "done", "lost": "failed"}.get(w.state, "open")
	var s: float = w.tick / float(TICK)
	return [[
		{"text": "Burn the Blight's houses", "progress": "%d/%d" % [burned, houses], "state": "done" if w.state == "won" else "open"},
		{"text": "Keep a hall standing", "state": over},
		{"text": "Slay the night's monsters in their lairs", "progress": "%d/%d" % [bonus, bonus_of], "bonus": true, "state": "done" if bonus == bonus_of else "open"}],
		[{"text": "Night %d, daybreak in" % night if is_night else "Night %d falls in" % (night + 1) if night + 1 < int(d.last) else "The long night falls in", "seconds": until - s, "bad": not is_night}] if until != NEVER else []]


func marks(w: RefCounted) -> Array:
	var out: Array = []
	for v: Dictionary in hamlets:
		if not v.ids.is_empty():
			out.append({"what": "nest", "p": v.at, "life": v.ids.size() / float(v.all), "name": v.d.name})
	for m: Dictionary in monsters:
		if m.known and not m.slain and not m.out and w.unit(m.id) != null:
			out.append({"what": "lair", "p": m.at, "life": w.unit(m.id).hp / w.unit(m.id).hp_max, "name": w.unit(m.id).d.name})
	return out


## Only who is known: a lair nobody has seen stays a secret.
func strongholds(w: RefCounted) -> Array:
	var known: Array = monsters.filter(func(m: Dictionary) -> bool: return m.known).map(func(m: Dictionary) -> int: return m.id)
	var out: Array = super(w).filter(func(b: Dictionary) -> bool: return b.kind == "place" or b.id in known)
	var v: Dictionary = hamlets[-1]
	if not v.has("hold") and not v.ids.is_empty():
		out.append({"id": v.ids[0], "name": "The heart of the Blight", "p": v.at, "kind": "place", "alive": true, "active": false, "life": v.ids.size() / float(v.all)})
	return out


## The swarm comes in handfuls: those that walk near one another are one attack on the map.
func attacks(w: RefCounted) -> Array:
	var out: Array = []
	for a: Dictionary in super(w):
		var near: Array = out.filter(func(o: Dictionary) -> bool: return o.home == a.home and o.p.distance_to(a.p) < 16.0)
		if near.is_empty() or a.n == 0:
			out.append(a)
			continue
		var o: Dictionary = near[0]
		o.p = (o.p * o.n + a.p * a.n) / (o.n + a.n)
		o.n += a.n
		o.strength = 1 if o.n < 8 else 2 if o.n < 25 else 3
	return out


func _announced(w: RefCounted) -> Array:
	var left: float = until - w.tick / float(TICK)
	if is_night or not _warned:
		return []
	return open_in(night + 1).map(func(i: int) -> Dictionary:
		var q: Array = d.roads[i].foot[0]
		return {"id": 10000 + night * 10 + i, "p": at(w, q[0], q[1], q[2]), "to": Vector2(w.map.starts[0][0], w.map.starts[0][1]), "strength": clampi(night + 1, 1, 3), "n": 0, "when": maxf(0.0, left), "home": true})


func print_of() -> Array:
	return super() + [night, is_night, burned, bonus] + _purse + monsters.map(func(m: Dictionary) -> float: return m.life)
