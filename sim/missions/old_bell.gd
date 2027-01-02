extends "res://sim/missions/mission.gd"
## The Old Bell: assaults on a bell that is the player's. Ringing it helps and cracks it; a feeder destroyed halves what comes from its
## side. docs/missions.md

var bell := 0
var broken := false
var sent: Array = [] # assaults under way: {n, groups, boss: id or 0, at}
var next := 0
var beaten := 0
var feeders: Array = [] # {d, at, id, towers, all, group}
var _sides: Array = [] # of each assault
var _warned := -1
var _raid := 0
var _picket := {}
var _shown := false # whether the player was told that he can ring
var _dared := false # and that there is time for a feeder
var _call_at := 0 # tick in which the army is to stand by the bell


func _begin(w: RefCounted) -> void:
	var u := stand(w, "temple_bell", at(w, d.bell[0], d.bell[1], d.bell[2]), 0)
	bell = u.id
	u.tag = "bell"
	bonus_of = d.sides.size()
	for q: Dictionary in d.sides if not d.sides[0].has("hold") else []:
		var p := at(w, q.at[0], q.at[1], q.at[2])
		var f := {"d": q, "at": p, "id": 0, "towers": [], "group": null}
		for h: Array in d.feeder:
			var b := stand(w, h[0], p + Vector2(h[1], h[2]))
			if f.id == 0:
				f.id = b.id
				f.at = b.pos
			else:
				f.towers.append(b.id)
		f.group = foe.guard(w, q.guard * float(w.diff.camp), 5.0, w.near_free(f.at + Vector2(0, 5)))
		feeders.append(f)
	foe.halls = feeders.size()
	_picket = foe.muster(w, Foe.GUARD, _times(d.picket[0][0], d.picket[0][1]), w.near_free(at(w, d.picket[1][0], d.picket[1][1], d.picket[1][2])))
	var bag: Array = []
	for a: Dictionary in d.assaults: # every side has come once before one comes again
		var mine: Array = []
		while mine.size() < int(a.sides):
			if bag.is_empty():
				bag = range(d.sides.size())
			var fresh: Array = bag.filter(func(i: int) -> bool: return not i in mine)
			if fresh.is_empty():
				bag = range(d.sides.size()).filter(func(i: int) -> bool: return not i in mine)
				continue
			var i: int = fresh[w.rng.randi() % fresh.size()]
			mine.append(i)
			bag.erase(i)
		mine.sort()
		_sides.append(mine)
	say(w, "The Old Bell: hold the temple", "start", u.pos)


## Where the land has strongholds a feeder is one of them.
func _fortified(_w: RefCounted) -> void:
	for q: Dictionary in d.sides:
		for h: Dictionary in holds.all:
			if h.name == q.get("hold", ""):
				feeders.append({"d": q, "at": h.at, "id": 0, "towers": [], "group": null, "hold": h})


static func _times(kind: String, n: int) -> Array:
	var out: Array = []
	for i in n:
		out.append(kind)
	return out


func _standing(w: RefCounted, side: int) -> bool:
	if feeders[side].has("hold"):
		return not feeders[side].hold.taken
	return w.unit(feeders[side].id) != null and w.unit(feeders[side].id).hp > 0.0


## What a feeder takes along is only what comes from its side, so this does not count them as foe.budget does.
func _points(w: RefCounted, minute: float) -> float:
	var g: Array = foe.armies.grow
	return (g[0] + g[1] * minute + g[2] * minute * minute) * float(w.diff.budget) * float(d.by[w.difficulty])


func _second(w: RefCounted) -> void:
	var s: int = w.tick / TICK
	var b: RefCounted = w.unit(bell)
	if b == null or b.hp <= 0.0:
		if w.state == "playing":
			say(w, "The bell is broken", "hall", Vector2.ZERO, true)
			finish(w, "lost")
		return
	if not _shown and w.near(b.pos, 14.0, 0).any(func(u: RefCounted) -> bool: return u.armed and not u.structure):
		_shown = true
		say(w, "The bell is yours to ring. Select it: stun enemies, heal your army, or call it here. Each toll cracks the bell", "toll", b.pos)
	if w.tick - b.hit_tick > 8 * TICK:
		b.hp = minf(b.hp_max, b.hp + float(d.mend))
	if next < d.assaults.size():
		var a: Dictionary = d.assaults[next]
		if _warned < next and s >= int(a.at) - int(d.warn):
			_warned = next
			var names := " and ".join(_sides[next].map(func(i: int) -> String: return d.sides[i].name)) if _sides[next].size() < 3 else "all three sides"
			say(w, "Assault %d in %d seconds, from %s%s" % [next + 1, int(a.at) - s, "the " if _sides[next].size() < 3 else "", names], "assault", _gate(w, _sides[next][0]), true)
			w.emit("goals", Vector2.ZERO)
		if s >= int(a.at):
			_send(w, a)
	var raids: Array = d.raids.get(w.difficulty, [])
	if _raid < raids.size() and s >= int(raids[_raid][0]):
		foe.wave(w, _points(w, s / 60.0) * float(raids[_raid][1]), s / 60.0, _gate(w, int(d.raid_side)))
		say(w, "A small raid on your base, about a minute away", "wave", _gate(w, int(d.raid_side)), true)
		_raid += 1
	if s % int(d.grows.every) == 0:
		for i in feeders.size():
			if _standing(w, i) and not feeders[i].has("hold"):
				_strengthen(w, feeders[i], s / 60.0)
	for q: Dictionary in sent.duplicate():
		q.groups = q.groups.filter(func(g: Dictionary) -> bool: return not g.ids.is_empty())
		if q.groups.is_empty() and w.unit(q.boss) == null:
			sent.erase(q)
			beaten += 1
			pay(w, d.pays.assault)
			if beaten < d.assaults.size():
				say(w, "Assault %d is beaten, +%d ore, +%d oil" % [q.n + 1, d.pays.assault[0], d.pays.assault[1]], "day", b.pos)
			if beaten >= 2 and not _dared and bonus == 0 and sent.is_empty():
				_dared = true
				later(w, 6.0, "There is time to strike at a feeder. The bell can call the army back", "note", feeders[0].at)
			w.emit("goals", Vector2.ZERO)
	if beaten >= d.assaults.size():
		say(w, "The bell still hangs", "won", Vector2.ZERO)
		finish(w, "won")


func _gate(w: RefCounted, side: int) -> Vector2:
	var q: Array = d.sides[side].from
	return w.near_free(at(w, q[0], q[1], q[2]))


func _send(w: RefCounted, a: Dictionary) -> void:
	var q := {"n": next, "groups": [], "boss": 0}
	var minute := float(a.at) / 60.0
	for i: int in _sides[next]:
		var points: float = _points(w, minute) * float(a.size) / _sides[next].size() * (1.0 if _standing(w, i) else 0.5) * holds.road_left(d.sides[i].name)
		var g: Dictionary = foe.wave(w, maxf(points, 75.0), minute, _gate(w, i))
		g["aim"] = bell
		g.uid = 10000 + next * 10 + i
		q.groups.append(g)
	if a.has("boss"):
		var u: RefCounted = w.spawn(a.boss, 2, w.near_free(at(w, d.boss_from[0], d.boss_from[1], d.boss_from[2])))
		u.hp_max *= float(d.boss_hp[w.difficulty])
		u.hp = u.hp_max
		u.tag = "boss"
		q.boss = u.id
		bosses.add(w, u)
		var g: Dictionary = foe.muster(w, Foe.WAVE, [], u.pos)
		g.ids = [u.id]
		g["aim"] = bell
		q.groups.append(g)
		say(w, "%s comes for the bell. Step out of the circles" % u.d.name, "boss", u.pos, true)
	else:
		say(w, "Assault %d sets out" % (next + 1), "wave", _gate(w, _sides[next][0]), true)
	sent.append(q)
	next += 1
	w.emit("goals", Vector2.ZERO)


## More come to a feeder as long as it stands and nobody is at it.
func _strengthen(w: RefCounted, f: Dictionary, minute: float) -> void:
	if f.group.angry >= 0:
		return
	var more: Dictionary = foe.guard(w, _points(w, minute) * float(d.grows.share), minute, w.near_free(f.at + Vector2(0, 5)))
	if f.group.ids.is_empty():
		f.group = more
		return
	f.group.ids.append_array(more.ids)
	f.group.posts.merge(more.posts)
	foe.groups.erase(more)


func _still(_w: RefCounted, note: Dictionary) -> bool:
	return not note.has("picket") or not _picket.ids.is_empty()


func cast(w: RefCounted, u: RefCounted, a: String) -> void:
	var ab: Dictionary = Defs.ABILITIES[a]
	for other: String in u.d.abilities: # one rope for all three
		u.ab_cd[other] = w.tick + Defs.ticks(ab.cd)
	match a:
		"toll_stone":
			for f: RefCounted in w.near(u.pos, ab.r, 1):
				if not f.structure and not f.tame:
					w.stop_cast(f)
					w.add_buff(f, "stun", ab.stagger if f.attr("massive") else ab.time)
					f.wet = true
		"toll_mend":
			for f: RefCounted in w.near(u.pos, ab.r, 0):
				if not f.structure:
					w.add_buff(f, "heal", ab.time, f.hp_max * float(ab.part) / float(ab.time))
					f.wet = true
		"toll_call":
			_call_at = w.tick + Defs.ticks(ab.wait)
	w.emit("goals", Vector2.ZERO)


func _step(w: RefCounted) -> void:
	if _call_at == 0 or w.tick < _call_at:
		return
	_call_at = 0
	var b: RefCounted = w.unit(bell)
	if b == null:
		return
	var i := 0
	for u: RefCounted in w.units.duplicate():
		if u.owner != 0 or u.structure or u.ghost or u.odd or u.inside != 0 or u.buff("egg") or u.d.speed <= 0.0 or u.pos.distance_to(b.pos) < 14.0:
			continue
		w.emit("blink", u.pos, {"to": b.pos})
		var p: Vector2 = b.pos + Vector2.from_angle(i * 2.39996) * (4.5 + 0.8 * sqrt(i))
		w.stop_cast(u)
		u.orders.clear()
		u.tgt = 0
		w.put_at(u, p if u.air else w.near_free(p))
		u.wake = 0
		i += 1


func fell(w: RefCounted, u: RefCounted, tag: String) -> void:
	if tag == "boss":
		bosses.fell(w, u)
		w.emit("goals", Vector2.ZERO)
		return
	for f: Dictionary in feeders:
		if f.id == u.id and not f.has("hold"):
			pay(w, d.pays.feeder)
			for id: int in f.towers:
				if w.unit(id) != null:
					w.kill(w.unit(id), null)
			_starved(w, f)


func held(w: RefCounted, h: Dictionary) -> void:
	for f: Dictionary in feeders:
		if f.get("hold") == h:
			_starved(w, f)
			return
	if h.road != "":
		later(w, 5.0, "Fewer enemies come from the %s from now on: %d%%" % [h.road, roundi(holds.road_left(h.road) * 100.0)], "nest", h.at)


func _starved(w: RefCounted, f: Dictionary) -> void:
	bonus += 1
	var b: RefCounted = w.unit(bell)
	if b != null:
		b.hp = minf(b.hp_max, b.hp + b.hp_max * float(d.gives_back))
	say(w, "Bonus: the %s feeder is destroyed. Half as many enemies come from there, and the bell is repaired by %d%%" % [f.d.name, roundi(float(d.gives_back) * 100.0)], "nest", f.at)
	w.emit("goals", Vector2.ZERO)


func goals(w: RefCounted) -> Array:
	var b: RefCounted = w.unit(bell)
	var life: float = b.hp / b.hp_max if b != null else 0.0
	var clocks: Array = []
	if next < d.assaults.size():
		clocks.append({"text": "Assault %d, %s" % [next + 1, " and ".join(_sides[next].map(func(i: int) -> String: return d.sides[i].name)) if _sides[next].size() < 3 else "all sides"] if _warned >= next else "Assault %d" % (next + 1),
			"seconds": d.assaults[next].at - w.tick / float(TICK), "bad": true})
	return [[
		{"text": "Beat the assaults", "progress": "%d/%d" % [beaten, d.assaults.size()], "state": "done" if w.state == "won" else "open"},
		{"text": "Do not let the bell break", "progress": "%d%%" % ceili(life * 100.0), "state": "failed" if life <= 0.0 else "done" if w.state == "won" else "open"},
		{"text": "Destroy the feeders", "progress": "%d/%d" % [bonus, bonus_of], "bonus": true, "state": "done" if bonus == bonus_of else "open"}], clocks]


func marks(w: RefCounted) -> Array:
	var out: Array = []
	var b: RefCounted = w.unit(bell)
	if b != null:
		out.append({"what": "bell", "p": b.pos, "life": b.hp / b.hp_max, "name": b.d.name})
	for i in feeders.size():
		if feeders[i].has("hold"):
			if _standing(w, i):
				out.append({"what": "feeder", "p": feeders[i].at, "life": 1.0, "name": "The %s feeder" % feeders[i].d.name})
		elif _standing(w, i):
			var u: RefCounted = w.unit(feeders[i].id)
			out.append({"what": "feeder", "p": u.pos, "life": u.hp / u.hp_max, "name": "The %s feeder" % feeders[i].d.name})
	return out


func strongholds(w: RefCounted) -> Array:
	var out: Array = super(w)
	for i in feeders.size():
		if _standing(w, i) and not feeders[i].has("hold"):
			var u: RefCounted = w.unit(feeders[i].id)
			out.append({"id": u.id, "name": "The %s feeder" % feeders[i].d.name, "p": u.pos, "kind": "place", "alive": true, "active": feeders[i].group.angry >= 0, "life": u.hp / u.hp_max})
	return out


func _announced(w: RefCounted) -> Array:
	if next >= d.assaults.size() or _warned < next or w.unit(bell) == null:
		return []
	var to: Vector2 = w.unit(bell).pos
	return _sides[next].map(func(i: int) -> Dictionary:
		return {"id": 10000 + next * 10 + i, "p": _gate(w, i), "to": to, "strength": clampi(roundi(float(d.assaults[next].size) * 1.5 / _sides[next].size()), 1, 3), "n": 0, "when": maxf(0.0, d.assaults[next].at - w.tick / float(TICK)), "home": false})


func print_of() -> Array:
	return super() + [next, beaten, _call_at, _raid]
