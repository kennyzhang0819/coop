extends "res://sim/missions/heroes.gd"
## A test bed for the heroes: swarms from the three roads to the middle, a few allies, no fortress and no end. Not for players.

var _n := 0


func _begin(w: RefCounted) -> void:
	super(w)
	for i in 14:
		w.spawn("archer", 1, w.near_free(Vector2(64, 76) + Vector2.from_angle(i * 2.4) * (3.0 + 0.4 * i)))


func rise_at(_w: RefCounted) -> Vector2:
	return Vector2(64, 80)


func _second(w: RefCounted) -> void:
	super(w)
	if w.tick % (10 * TICK) != 0:
		return
	_n += 1
	var road: Array = w.map.roads[_n % 3].line
	var kinds: Array = []
	for i in mini(50, 14 + _n * 2):
		kinds.append("brute" if i % 14 == 13 else "slinger" if i % 5 == 4 else "runner" if i % 7 == 3 else "shambler")
	for i in kinds.size():
		var u: RefCounted = w.spawn(kinds[i], 2, w.near_free(Vector2(road[2][0], road[2][1]) + Vector2.from_angle(i * 2.4) * 0.9 * sqrt(i)))
		if i == 0:
			u.hp_max *= 5.0
			u.hp = u.hp_max
			u.tag = "elite"
		u.orders = [{"t": "amove", "p": Vector2(64, 76)}]
