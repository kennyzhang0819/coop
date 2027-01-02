extends "res://sim/missions/mission.gd"
## Stands in for the mission of Last Stand over the one of the hunt, which has a real hero with real skills: for tests/stand_check.gd and
## tools/stand_shot.gd, until both halves are there.

var inner: RefCounted
var had := {"q1": true, "q2": true, "q3a": true, "w1": true, "h1": true}
var gone := 400.0 # seconds gone at the start
var life := [0.0, 0.42, 0.86, 1.0]


static func over(w: RefCounted) -> RefCounted:
	var s: RefCounted = new()
	s.inner = w.mission
	s.foe = s.inner.foe
	s.bosses = s.inner.bosses
	s.d = s.inner.d.duplicate()
	s.d.merge({"name": "Last Stand", "mode": "stand", "resource": {"name": "Essence", "icon": "blood"}}, true)
	w.mission = s
	return s


func step(w: RefCounted) -> void:
	inner.step(w)


func it(w: RefCounted) -> RefCounted:
	return inner.it(w)


func fell(w: RefCounted, t: RefCounted, tag: String) -> void:
	inner.fell(w, t, tag)


func landed(w: RefCounted, u: RefCounted, a: String, killed: bool) -> void:
	inner.landed(w, u, a, killed)


func hero_told(w: RefCounted) -> Dictionary:
	return inner.hero_told(w)


func skill_error(w: RefCounted, k: String) -> String:
	return inner.skill_error(w, k)


func skills(w: RefCounted) -> Array:
	var shape := {"q": "circle", "w": "cone", "e": "unit", "r": "ring"}
	return inner.skills(w).map(func(s: Dictionary) -> Dictionary: return s.merged({"shape": shape[s.k]}))


func command(w: RefCounted, c: Dictionary) -> String:
	if c.c != "node":
		return inner.command(w, c)
	for n: Dictionary in tree(w):
		if n.id == c.k and n.state == "can":
			had[n.id] = true
			w.players[0].ore -= n.cost
			return ""
	return "Cannot buy that"


func tree(w: RefCounted) -> Array:
	var out: Array = []
	var icons := {"q": ["leap", "dash", "venom", "feeds"], "w": ["venom", "corrode", "fungus", "stew"], "e": ["devour", "heavy", "rise", "barbs"], "r": ["blood", "time", "feeds", "mend"]}
	for col: String in icons:
		for i in 4:
			out.append({"id": col + ["1", "2", "3a", "3b"][i], "col": col, "step": [1, 2, 3, 3][i], "side": [0, 0, 1, 2][i], "name": "Step %d" % [1, 2, 3, 3][i], "icon": icons[col][i], "text": "What changes, in a line.", "cost": [60, 120, 220, 220][i]})
	for i in 6:
		out.append({"id": "h%d" % (i + 1), "col": "hero", "step": i + 1, "side": 0, "name": "Body %d" % (i + 1), "icon": ["mend", "attack", "heavy", "mend", "attack", "rise"][i], "text": "+15% health.", "cost": 50 + i * 40})
	for n: Dictionary in out:
		var other: bool = out.any(func(o: Dictionary) -> bool: return o.col == n.col and o.step == n.step and o.id != n.id and had.has(o.id))
		var before: bool = n.step == 1 or out.any(func(o: Dictionary) -> bool: return o.col == n.col and o.step == n.step - 1 and had.has(o.id))
		n.state = "taken" if had.has(n.id) else ("shut" if other else ("locked" if not before else ("can" if w.players[0].ore >= n.cost else "poor")))
	return out


func clock(w: RefCounted) -> Dictionary:
	var t: float = gone + w.tick * w.DT
	var marks: Array = []
	for q: Array in [[180, "elite", "First elite"], [300, "boss", "Swollen One"], [600, "boss", "Howler"], [840, "quiet", "Quiet"], [900, "boss", "Gravekite"], [1140, "boss", "Bellbreaker"]]:
		marks.append({"t": float(q[0]), "kind": q[1], "name": q[2], "done": q[0] < t})
	var next: Array = marks.filter(func(m: Dictionary) -> bool: return not m.done)
	return {"t": t, "end": 1200.0, "marks": marks, "next": {"name": next[0].name, "kind": next[0].kind, "seconds": next[0].t - t} if not next.is_empty() else {}}


func defences(w: RefCounted) -> Array:
	var out: Array = []
	for i in 4:
		out.append({"id": i, "name": ["North gate", "West gate", "East gate", "Keep"][i], "kind": "gate" if i < 3 else "keep", "p": Vector2(w.size) * [Vector2(0.5, 0.1), Vector2(0.1, 0.5), Vector2(0.9, 0.5), Vector2(0.5, 0.6)][i], "life": life[i], "ring": 2 if i == 2 else 1, "state": "broken" if life[i] <= 0.0 else ("cracked" if life[i] < 0.5 else "whole")})
	return out


func strongholds(w: RefCounted) -> Array:
	return inner.strongholds(w)


func goals(_w: RefCounted) -> Array:
	return [[], []]
