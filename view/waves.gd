extends RefCounted
## Attack waves as the minimap shows them: one dot each, in the middle of those who march, however many handfuls they come in. Who fights is
## not in it any more and has a dot of his own. Only what goes for the player's side counts: no guards, no escorts. docs/hud.md

const Foe := preload("res://sim/missions/foe.gd")
const NEAR := 26.0 # cells: two that are so close are one
const LINE := 70.0 # and those who come from the same side, one behind the other, up to here
const SIDE := 0.45 # the same side: radians, seen from where they go
const FIGHTS := 4.0 # seconds since he struck or was struck
const FEW := 0.2 # when no more than that part still marches, the wave has arrived
const SOFT := 0.6 # seconds it takes a dot to follow

var dots: Array = [] # {p, ids: [uid of its groups], n, since: tick}
var _in := {} # id of a body -> true while the dot stands for it
var _tick := -1
var _world: RefCounted


## Whether the dot of a wave stands for him.
func holds(id: int) -> bool:
	return _in.has(id)


func step(w: RefCounted, bosses: Array) -> void:
	if w != _world:
		_world = w
		_tick = -1
		dots = []
		_in = {}
	if w.tick == _tick:
		return
	var part := 1.0 - exp(-(w.tick - _tick) * w.DT / SOFT)
	_tick = w.tick
	_in = {}
	if w.mission == null or w.mission.foe == null:
		dots = []
		return
	var halls: Array = w._houses.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.d.get("hall", false))
	var home: Vector2 = halls[0].pos if not halls.is_empty() else Vector2(w.size) / 2.0
	var sets: Array = [] # {p, n, all, ids, who}
	for g: Dictionary in w.mission.foe.groups:
		if g.k != Foe.WAVE:
			continue
		var s := {"p": Vector2.ZERO, "n": 0, "all": 0, "ids": [g.uid], "who": []}
		for id: int in g.ids:
			var u: RefCounted = w.unit(id)
			if u == null or u.hp <= 0.0 or id in bosses:
				continue
			s.all += 1
			if (w.tick - maxi(u.hit_tick, u.fire_tick)) * w.DT > FIGHTS:
				s.who.append(id)
				s.n += 1
				s.p += u.pos
		if s.n > 0:
			s.p /= s.n
			sets.append(s)
	var out := _gather(sets, home).filter(func(s: Dictionary) -> bool: return s.n > s.all * FEW)
	var old := dots.duplicate()
	dots = []
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.n > b.n)
	for s: Dictionary in out:
		for id: int in s.who:
			_in[id] = true
		var was: Array = old.filter(func(d: Dictionary) -> bool: return d.ids.any(func(i: int) -> bool: return i in s.ids) or d.p.distance_to(s.p) < NEAR)
		was.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.since < b.since)
		if was.is_empty():
			dots.append({"p": s.p, "ids": s.ids, "n": s.n, "since": w.tick})
		else:
			old.erase(was[0])
			dots.append({"p": was[0].p.lerp(s.p, part), "ids": s.ids, "n": s.n, "since": was[0].since})


## Puts together what is one wave, until nothing more goes together.
static func _gather(sets: Array, home: Vector2) -> Array:
	var i := 0
	while i < sets.size():
		var joined := false
		for j in range(sets.size() - 1, i, -1):
			if _one(sets[i].p, sets[j].p, home):
				var a: Dictionary = sets[i]
				var b: Dictionary = sets[j]
				a.p = (a.p * a.n + b.p * b.n) / (a.n + b.n)
				a.n += b.n
				a.all += b.all
				a.ids.append_array(b.ids)
				a.who.append_array(b.who)
				sets.remove_at(j)
				joined = true
		if joined:
			i = 0
		else:
			i += 1
	return sets


static func _one(a: Vector2, b: Vector2, home: Vector2) -> bool:
	var far := a.distance_to(b)
	return far < NEAR or far < LINE and absf((a - home).angle_to(b - home)) < SIDE
