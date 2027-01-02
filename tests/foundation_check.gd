extends SceneTree
## godot --headless --path . -s tests/foundation_check.gd
## The data hangs together, every map opens, miners earn, units train, fight and walk, and the same game comes out the same.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func game(mission: String, them: Array) -> World:
	var w := World.new()
	w.begin({"mission": mission, "commanders": them, "seed": 7})
	return w


func run(w: World, seconds: float) -> void:
	for i in Defs.ticks(seconds):
		w.step()


## Walks the buckets with a limit: with a ring in them the sim itself would never come back.
func ends(w: World) -> bool:
	for s: int in w._head:
		var n := 0
		while s >= 0:
			s = w._next[s]
			n += 1
			if n > w._who.size():
				return false
	return true


func _init() -> void:
	Defs.load_all()
	var gone: Array = []
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		if not d.has("resource") and not d.has("ghost") and not FileAccess.file_exists("res://art/hud/faces/%s.webp" % d.art):
			gone.append(k)
		for x: String in d.makes + d.req:
			if not Defs.UNITS.has(x) and not Defs.UPGRADES.has(x):
				gone.append(x)
		for x: String in d.abilities:
			if not Defs.ABILITIES.has(x):
				gone.append(x)
	ok(gone.is_empty(), "data hangs together %s" % [gone])
	for m: String in ["trains", "nights", "bell", "foundry", "moor", "mesa"]:
		ok(game(m, ["marshal", "shepherd"]).units.size() > 40, "map opens: " + m)
	for who: String in Defs.COMMANDERS.keys() + Defs.FACTIONS.keys():
		var w := game("trains", [who, "gardener"])
		run(w, 60)
		ok(w.players[0].mined > 600 and w.players[0].mined < 900, "%s earns with twelve workers: %d ore in a minute" % [who, w.players[0].mined])

	var w := game("trains", ["marshal", "gardener"])
	var hall: RefCounted = w.nearest_hall(Vector2.ZERO, 0)
	ok(w._houses.filter(func(u: RefCounted) -> bool: return u.owner == 0).size() == 1 and w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.worker).size() == 12 and w.players[0].ore == 50.0 and w.players[0].gas == 0.0, "one begins with a hall, twelve workers and 50 ore")
	ok(w.command(0, {"c": "train", "b": [hall.id], "k": "mechanic"}) == "", "which buy the next worker")
	w.players[0].ore = 1000.0
	var at := Vector2.INF
	for i in 400:
		var p: Vector2 = (hall.pos + Vector2.from_angle(i * 2.4) * (4.0 + i * 0.03)).floor()
		if w.build_error(0, "counting_house", p) == "":
			at = p
			break
	ok(w.command(0, {"c": "build", "k": "counting_house", "p": at, "units": w.units.filter(func(u: RefCounted) -> bool: return u.worker and u.owner == 0).map(func(u: RefCounted) -> int: return u.id)}) == "", "a worker is told to build")
	run(w, 42)
	ok(w.has_built(0, "counting_house"), "and stands")

	w = game("trains", ["marshal", "gardener"])
	var us: Array = []
	for i in 8:
		us.append(w.spawn("archer", 0, Vector2(30 + i % 4, 34 - i / 4)))
	var foe := w.spawn("brute", 2, Vector2(33, 40))
	run(w, 12)
	ok(foe.hp <= 0.0, "archers kill what comes near")
	us = us.filter(func(u: RefCounted) -> bool: return u.hp > 0.0)
	w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "move", "p": Vector2(70, 51)}})
	run(w, 25)
	ok(not us.is_empty() and us.all(func(u: RefCounted) -> bool: return u.pos.distance_to(Vector2(70, 51)) < 5.0), "and find their way down the ramp")

	# killed and replaced on one spot between two ticks: a slot taken anew while its bucket still held it pointed at itself
	w = game("trains", ["marshal", "gardener"])
	var spot: Vector2 = w.near_free(Vector2(33, 40))
	var old := w.spawn("brute", 2, spot)
	w.step()
	old.hp = 0.0
	w._reap()
	w.spawn("brute", 2, spot)
	ok(ends(w), "every list of a bucket ends, when one is put where one just fell")
	if ends(w): # or the next tick would never come back
		w.step()
		ok(ends(w) and w._gone.is_empty(), "and in the tick after its slot is free again")

	# every unit fights both kinds of target without a script error
	w = game("bell", ["shepherd", "gardener"])
	var n := 0
	for k: String in Defs.UNITS:
		if not Defs.UNITS[k].has("structure") and not Defs.UNITS[k].has("resource") and not Defs.UNITS[k].has("rail"):
			w.spawn(k, 2 if Defs.UNITS[k].race in ["blight", "wild"] else n % 2, Vector2(50 + n % 12 * 2, 52 + n / 12 * 2))
			n += 1
	run(w, 20)
	ok(w.tick == 400, "%d kinds of unit share a field" % n)

	var a := game("nights", ["shepherd", "marshal"])
	var b := game("nights", ["shepherd", "marshal"])
	run(a, 30)
	run(b, 30)
	ok(a.print_of() == b.print_of(), "the same game twice")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
