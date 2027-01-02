extends SceneTree
## godot --headless --path . -s tests/sleepers_check.gd
## A garrison nobody is near is no bodies, and stands there again before anybody sees it: the same men, in their places, wounds and all.

const World := preload("res://sim/world.gd")
const Sleepers := preload("res://sim/missions/sleepers.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func run(w: World, seconds: float) -> void:
	for i in roundi(seconds * 20.0):
		w.step()


func _game() -> World:
	var w := World.new()
	w.begin({"game": "freight", "commanders": ["marshal"], "seed": 2, "camps": false})
	return w


func _init() -> void:
	var w := _game()
	var start := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	var at: Vector2 = w.near_free(Vector2(200, 60) if start.distance_to(Vector2(200, 60)) > 80.0 else Vector2(40, 180))
	var men: Dictionary = w.mission.foe.muster(w, 1, ["brute", "slinger", "shambler", "shambler"], at)
	run(w, 3)
	ok(Sleepers.count(men) == 4 and not Sleepers.lies(men), "who was not told to sleep stands")
	men["sleeps"] = true
	w.unit(men.ids[0]).hp *= 0.5
	var places: Array = men.posts.values()
	var bodies := w.units.size()
	var killed: int = w.players[0].kills
	run(w, 2.5)
	ok(Sleepers.lies(men) and men.ids.is_empty() and w.units.size() == bodies - 4, "with nobody near they are no bodies")
	ok(Sleepers.count(men) == 4 and men in w.mission.foe.groups and w.players[0].kills == killed, "but four are still counted, and nobody fell")
	run(w, 5)
	var a := w.spawn("archer", 0, w.near_free(at + Vector2(33, 0)))
	run(w, 1)
	ok(Sleepers.lies(men), "an Archer far off wakes nobody")
	w.command(0, {"c": "order", "units": [a.id], "o": {"t": "move", "p": at + Vector2(22, 0)}})
	var seen := false
	for i in 400:
		w.step()
		if Sleepers.lies(men):
			seen = seen or places.any(func(p: Vector2) -> bool: return w.seen_at(p))
	ok(not seen and not Sleepers.lies(men) and men.ids.size() == 4, "he comes nearer: they stand before he sees the place")
	var back: Array = men.ids.map(func(id: int) -> Vector2: return w.unit(id).pos)
	ok(range(4).all(func(i: int) -> bool: return back[i].distance_to(places[i]) < 0.7), "each in his place")
	ok(w.unit(men.ids[0]).hp < w.unit(men.ids[0]).hp_max * 0.9 and w.unit(men.ids[1]).hp == w.unit(men.ids[1]).hp_max, "the wound half mended")
	w.kill(w.unit(men.ids[3]), a)
	w.kill(a, null)
	run(w, 14)
	ok(Sleepers.lies(men) and Sleepers.count(men) == 3, "left alone three lie down again")
	var more: Dictionary = w.mission.foe.muster(w, 1, ["brute"], at)
	Sleepers.join(w, w.mission.foe.groups, men, more)
	ok(Sleepers.count(men) == 4 and not more in w.mission.foe.groups, "one more joins them in their sleep")
	run(w, 3)
	w.zones.append({"k": "eye", "pos": at, "r": 0.0, "until": w.tick + 100, "from": 0, "team": 0, "owner": 0, "src": 0, "sight": 9.0})
	run(w, 1)
	ok(not Sleepers.lies(men), "a look from afar finds them")

	var both: Array = []
	for i in 2:
		var g := _game()
		var m: Dictionary = g.mission.foe.muster(g, 1, ["brute", "slinger"], at)
		m["sleeps"] = true
		run(g, 20)
		g.spawn("archer", 0, g.near_free(at + Vector2(20, 0)))
		run(g, 20)
		both.append(g.print_of())
	ok(both[0] == both[1], "the same game twice")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
