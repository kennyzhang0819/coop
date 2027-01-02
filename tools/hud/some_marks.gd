extends "res://sim/missions/mission.gd"
## Stands in for a mission with one of every mark, as docs/sim.md has them: for tests/marks_check.gd and the scene `marks` of tools/hud_shot.gd.

var holds: Array = []
var more: Array = []


static func of(w: RefCounted) -> RefCounted:
	var m: RefCounted = new()
	m.d = {"name": "Marks"}
	m.foe = Foe.new(w)
	var s := Vector2(w.size)
	for q: Array in [[0.80, 0.14, 1], [0.84, 0.60, 2], [0.88, 0.64, 3], [0.97, 0.70, 4]]: # one wave, and one in three handfuls
		var g := {"k": Foe.WAVE, "ids": [], "at": Vector2.INF, "posts": {}, "with": 0, "angry": -1, "loose": false, "to": s * Vector2(0.2, 0.3), "uid": q[2]}
		for n in 5:
			g.ids.append(w.spawn("shambler", 2, s * Vector2(q[0], q[1]) + Vector2(n % 3, n / 3) * 1.5).id)
		m.foe.groups.append(g)
	m.holds = [{"id": 3, "name": "The Hulk", "p": s * Vector2(0.56, 0.50), "kind": "boss", "alive": true, "active": true, "life": 0.6, "hp": 3600.0, "hp_max": 6000.0, "fights": true, "seen": true},
		{"id": 4, "name": "The Warlord", "p": s * Vector2(0.9, 0.9), "kind": "boss", "alive": true, "active": false, "life": 1.0, "hp": 1500.0, "hp_max": 1500.0, "fights": false, "seen": true},
		{"id": 5, "name": "The Tower", "p": s * Vector2(0.15, 0.7), "kind": "place", "alive": false, "active": false, "life": 0.0}]
	m.more = [{"what": "bell", "p": s * Vector2(0.43, 0.24), "life": 0.9}, {"what": "nest", "p": s * Vector2(0.7, 0.3), "life": 1.0},
		{"what": "feeder", "p": s * Vector2(0.62, 0.78), "life": 1.0}]
	return m


func strongholds(_w: RefCounted) -> Array:
	return holds


func marks(_w: RefCounted) -> Array:
	return more


func step(_w: RefCounted) -> void:
	pass
