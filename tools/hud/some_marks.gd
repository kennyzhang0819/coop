extends "res://sim/missions/mission.gd"
## Stands in for a mission with one of every mark, as docs/sim.md has them: for tests/marks_check.gd and the scene `marks` of tools/hud_shot.gd.

var coming: Array = []
var holds: Array = []
var more: Array = []


static func of(w: RefCounted) -> RefCounted:
	var m: RefCounted = new()
	m.d = {"name": "Marks"}
	m.foe = Foe.new(w)
	var s := Vector2(w.size)
	m.coming = [{"id": 1, "p": s * Vector2(0.80, 0.14), "to": s * Vector2(0.2, 0.3), "strength": 1, "n": 6, "when": 0, "home": true},
		{"id": 2, "p": s * Vector2(0.86, 0.62), "to": s * Vector2(0.3, 0.3), "strength": 3, "n": 40, "when": 12, "home": true}]
	m.holds = [{"id": 3, "name": "The Hulk", "p": s * Vector2(0.56, 0.50), "kind": "boss", "alive": true, "active": true, "life": 0.6, "hp": 3600.0, "hp_max": 6000.0, "fights": true, "seen": true},
		{"id": 4, "name": "The Warlord", "p": s * Vector2(0.9, 0.9), "kind": "boss", "alive": true, "active": false, "life": 1.0, "hp": 1500.0, "hp_max": 1500.0, "fights": false, "seen": true},
		{"id": 5, "name": "The Tower", "p": s * Vector2(0.15, 0.7), "kind": "place", "alive": false, "active": false, "life": 0.0}]
	m.more = [{"what": "bell", "p": s * Vector2(0.43, 0.24), "life": 0.9}, {"what": "nest", "p": s * Vector2(0.7, 0.3), "life": 1.0},
		{"what": "feeder", "p": s * Vector2(0.62, 0.78), "life": 1.0}]
	return m


func attacks(_w: RefCounted) -> Array:
	return coming


func strongholds(_w: RefCounted) -> Array:
	return holds


func marks(_w: RefCounted) -> Array:
	return more


func step(_w: RefCounted) -> void:
	pass
