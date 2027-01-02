extends "res://tools/hero_bot.gd"
## Somebody's first run: looks up every two seconds, casts one skill at a time at whoever is nearest, buys what is there at random, stays in
## the circles and goes home too late.

var _n := 0
var _rng := RandomNumberGenerator.new()


func think(world: RefCounted) -> void:
	w = world
	m = w.mission
	_n += 1
	var h: RefCounted = m.it(w)
	if h == null or _n % 4 != 0:
		return
	if _n % 32 == 0:
		var can: Array = m.tree(w).filter(func(q: Dictionary) -> bool: return q.state == "can")
		if not can.is_empty():
			var q: Dictionary = can[_rng.randi() % can.size()]
			if w.command(0, {"c": "node", "k": q.id}) == "":
				bought.append("%s %d:%02d" % [q.id, w.tick / 1200, w.tick / 20 % 60])
	var near: RefCounted = m.prey(w, h, h.pos, 12.0)
	if near != null:
		for s: Dictionary in m.skills(w):
			if s.err == "" and w.command(0, {"c": "skill", "k": s.k, "p": near.pos}) == "":
				casts += 1
				break
	if _n % 8 == 0:
		var to := _worst(h) if h.hp > h.hp_max * 0.15 else m.rise_at(w) as Vector2
		if to != Vector2.INF:
			w.command(0, {"c": "order", "units": [h.id], "o": {"t": "amove", "p": w.near_free(to)}})
