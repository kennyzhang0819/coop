extends SceneTree
## godot --headless --path . -s tests/speed_check.gd [-- part=same|walk|crowd|time]
## The same commands give the same game; armies arrive, also down the ramps; bodies do not stand in one another; a tick is quick.

const Scenes := preload("res://tools/sim_scenes.gd")
const Crowd := preload("res://tools/crowd_bench.gd")
const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var part := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("part="):
			part = a.substr(5)
	for p: String in ["same", "walk", "crowd", "time"]:
		if part == "" or part == p:
			call("_" + p)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _same() -> void:
	for name: String in Scenes.ALL:
		for seed_: int in [1, 2]:
			var a := Scenes.new(name, seed_)
			var b := Scenes.new(name, seed_)
			var same := true
			for i in 120:
				a.drive()
				a.world.step()
				b.drive()
				b.world.step()
				if i % 20 == 19 and a.world.print_of() != b.world.print_of():
					same = false
			ok(same, "the same game twice: %s, seed %d" % [name, seed_])


func _walk() -> void:
	var w := Crowd.fresh()
	var them := Crowd.crowd(w, Crowd.MIX, 120, Scenes.at(34, 72), 12, 1.4)
	Crowd.order(w, them, Scenes.at(75, 57))
	for i in 10:
		w.step()
	var off: int = them.filter(func(u: RefCounted) -> bool: return u.moving).size()
	ok(off > 110, "%d of 120 set off within half a second" % off)
	var t := Crowd.until(w, them, Scenes.at(75, 57), 14.0, 0.95, 40.0)
	ok(t < 20.0, "120 are down the ramps after %.1f s" % t)
	Crowd.until(w, them, Scenes.at(75, 57), 14.0, 1.0, 10.0)
	ok(them.all(func(u: RefCounted) -> bool: return u.pos.distance_to(Scenes.at(75, 57)) < 16.0), "nobody is left behind")
	Crowd.order(w, them, Scenes.at(44, 78))
	t = Crowd.until(w, them, Scenes.at(44, 78), 14.0, 0.95, 40.0)
	ok(t < 25.0, "and up again after %.1f s" % t)
	ok(them.all(func(u: RefCounted) -> bool: return w.free_at(u.pos)), "nobody stands in a wall")

	# a place walled in: they come as near as they can, and do not search the whole map for it each tick
	w = Crowd.fresh()
	for x in range(68, 73):
		for y in range(55, 60):
			if x in [68, 72] or y in [55, 59]:
				w.block(Rect2i(Vector2i(Scenes.at(x + 0.5, y + 0.5)), Vector2i.ONE), true)
	them = Crowd.crowd(w, ["archer"], 20, Scenes.at(50, 55), 5, 1.0)
	Crowd.order(w, them, Scenes.at(70.5, 57.5))
	ok(Crowd.until(w, them, Scenes.at(70.5, 57.5), 9.0, 1.0, 20.0) < 20.0, "a place walled in is walked up to")


func _crowd() -> void:
	for q: Array in [["60 on foot", Crowd.MIX, 60, 0.05, 0.2], ["40 flyers", Crowd.FLY, 40, 0.08, 0.2]]:
		var w := Crowd.fresh()
		var kinds: Array[String] = q[1]
		var them := Crowd.crowd(w, kinds, q[2], Scenes.at(42, 48), 10, 1.7)
		Crowd.order(w, them, Scenes.at(80, 55))
		var t := Crowd.until(w, them, Scenes.at(80, 55), 12.0, 0.95, 40.0, true)
		ok(t < 25.0, "%s arrive and stand after %.1f s" % [q[0], t])
		var stir := Crowd.jostle(w, them, 4.0)
		var deep := Crowd.overlap(them)
		ok(deep[0] < q[3] and deep[1] < q[4], "and stand in one another by %.1f%%, at worst %.1f%%" % [deep[0] * 100, deep[1] * 100])
		ok(stir < 0.15, "and hardly shift: %.3f cells a second" % stir)
	var w := Crowd.fresh()
	var them := Crowd.crowd(w, ["wolf"], 24, Scenes.at(56, 52), 4, 1.0)
	var foe: RefCounted = w.spawn("brute", 2, Scenes.at(70, 56))
	foe.hp_max = 1e6
	foe.hp = 1e6
	foe.buffs["stun"] = {"until": 99999, "v": 1.0}
	Crowd.order(w, them, Scenes.at(70, 56), "amove")
	for i in Defs.ticks(8.0):
		w.step()
	var hits := {}
	for i in Defs.ticks(3.0):
		w.step()
		for e: Dictionary in w.events:
			if e.e == "fire":
				hits[e.u] = true
	ok(hits.size() >= 8, "%d wolves get round one brute" % hits.size())


## Three to four times what the slowest machine so far needs, so that it only fails when something has gone badly wrong.
func _time() -> void:
	for q: Array in [["goal", 16.0], ["march", 10.0], ["waves", 9.0]]:
		var s := Scenes.new(q[0])
		var all := PackedFloat64Array()
		for i in 120:
			s.drive()
			var t := Time.get_ticks_usec()
			s.world.step()
			all.append((Time.get_ticks_usec() - t) / 1000.0)
		all.sort()
		ok(all[60] < q[1], "%s: half of all ticks take less than %.1f ms" % [q[0], all[60]])
