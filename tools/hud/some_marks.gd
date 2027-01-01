extends "res://sim/missions/mission.gd"
## Stands in for a mission with one of every mark, as docs/sim.md has them: for tests/marks_check.gd and the scene `marks` of tools/hud_shot.gd.

var list: Array = []


static func of(w: RefCounted) -> RefCounted:
	var m: RefCounted = new()
	m.d = {"name": "Marks"}
	m.foe = Foe.new(w)
	var s := Vector2(w.size)
	var t: int = w.tick
	m.list = [
		{"what": "wave", "id": 1, "p": s * Vector2(0.80, 0.14), "to": s * Vector2(0.2, 0.3), "army": 12.0, "since": t - 400},
		{"what": "wave", "id": 2, "p": s * Vector2(0.86, 0.62), "to": s * Vector2(0.3, 0.3), "army": 90.0, "since": t - 30},
		{"what": "boss", "id": 3, "p": s * Vector2(0.56, 0.50), "life": 0.6, "state": "on", "since": t - 40},
		{"what": "boss", "id": 4, "p": s * Vector2(0.9, 0.9), "life": 1.0, "state": "waits", "since": 0},
		{"what": "goal", "id": 5, "p": s * Vector2(0.43, 0.24), "life": -1.0, "state": "on", "since": t - 300},
		{"what": "goal", "id": 6, "p": s * Vector2(0.15, 0.7), "life": -1.0, "state": "done", "since": 0},
		{"what": "bonus", "id": 7, "p": s * Vector2(0.62, 0.78), "life": 0.3, "state": "on", "since": t - 300}]
	return m


func marks(_w: RefCounted) -> Array:
	return list


func step(_w: RefCounted) -> void:
	pass
