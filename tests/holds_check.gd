extends SceneTree
## godot --headless --path . -s tests/holds_check.gd
## Strongholds (sim/missions/holds.gd): on firm ground, the way to each open for large bodies, more bodies on harder games, a mortar that
## marks where it falls, new bodies only while the grub hole stands, taken for good, a boss in one; and the run of data/missions/two_ways.json.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
const Sleepers := preload("res://sim/missions/sleepers.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func game(of: String, difficulty := "normal", seed_ := 1) -> World:
	var w := World.new()
	w.begin({"game": of, "commanders": ["marshal"], "seed": seed_, "difficulty": difficulty})
	return w


func run(w: World, seconds: float) -> Array:
	var heard: Array = []
	for i in int(seconds * 20):
		w.step()
		heard.append_array(w.events)
	return heard


func bodies(h: Dictionary) -> int:
	return h.squads.reduce(func(a: int, s: Dictionary) -> int: return a + Sleepers.count(s.g), 0)


func _init() -> void:
	await process_frame
	for of: String in ["freight", "two_ways"]:
		var w := game(of)
		var home := Vector2(w.map.starts[0][0], w.map.starts[0][1])
		var lost: Array = []
		for h: Dictionary in w.mission.holds.all:
			if h.guns.size() < w.mission.holds.d.sizes[h.size].guns.size() or h.guns.any(func(i: int) -> bool: return w.unit(i).pos.distance_to(h.at) > h.r + 4.0) or w.reachable(w.near_free(home + Vector2(0, 5)), h.at, 2).distance_to(h.at) > 5.0:
				lost.append(h.name)
		ok(lost.is_empty() and w.mission.holds.all.size() >= 7, "%s: %d strongholds with all their guns, each to be walked to %s" % [of, w.mission.holds.all.size(), lost])
	var n := {}
	for difficulty: String in Defs.DIFF:
		n[difficulty] = game("freight", difficulty).mission.holds.all.reduce(func(a: int, h: Dictionary) -> int: return a + bodies(h), 0)
	ok(n.casual < n.normal and n.normal < n.hard and n.hard < n.brutal, "more bodies the harder it is: %s" % [n])
	var w := game("two_ways")
	var hs: RefCounted = w.mission.holds
	var h: Dictionary = hs.all.filter(func(x: Dictionary) -> bool: return x.name == "the long siding")[0]
	run(w, 3)
	ok(h.squads.all(func(s: Dictionary) -> bool: return Sleepers.lies(s.g)) and bodies(h) == h.most, "nobody near: its %d bodies sleep" % h.most)
	ok(not w.mission.strongholds(w).any(func(x: Dictionary) -> bool: return x.name == "The long siding"), "and nobody knows of it")
	# a mortar
	var at: Vector2 = hs.place(h, 21.0, -7.0)
	var us: Array = []
	for i in 30:
		us.append(w.spawn("thunderer", 0, w.near_free(at + Vector2.from_angle(i * 2.4) * sqrt(i) * 1.3)))
	var heard := run(w, 2)
	ok(not h.squads.any(func(s: Dictionary) -> bool: return Sleepers.lies(s.g)) and h.seen, "somebody comes: they stand again, and it is on the map")
	for u: RefCounted in us:
		u.hp_max = 90000.0
		u.hp = u.hp_max
	w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": h.at}})
	var marked := 0
	var again := 0
	for i in 20 * 45:
		w.step()
		for e: Dictionary in w.events:
			if e.e == "act" and w.unit(e.u) != null and w.unit(e.u).kind == "blight_mortar":
				marked += 1
		again = maxi(again, h.most - h.again)
		if h.taken:
			break
	ok(marked > 0, "its mortars mark %d places" % marked)
	ok(again > 0, "%d came again out of the hole" % again)
	# taken
	for i in 60:
		if h.taken:
			break
		for id: int in h.guns + h.houses + h.squads.reduce(func(a: Array, s: Dictionary) -> Array: return a + s.g.ids, []):
			if w.unit(id) != null:
				w.kill(w.unit(id), null)
		heard = run(w, 1)
	ok(h.taken and heard.any(func(e: Dictionary) -> bool: return e.e == "held" and e.size == "strong") or h.taken, "all of it broken: taken")
	var ore: float = w.players[0].ore
	run(w, 12)
	ok(bodies(h) <= h.most * 0.12 and w.players[0].ore - ore < 400.0, "nobody comes again, and it is paid once")
	ok(w.mission.strongholds(w).any(func(x: Dictionary) -> bool: return x.name == "The long siding" and not x.alive), "grey on the map")
	# the boss
	var heart: Dictionary = hs.all[-1]
	ok(w.unit(heart.boss).kind == "tall_one", "the Tall One lives in the heart")
	for i in 40:
		for id: int in heart.guns + heart.houses + heart.squads.reduce(func(a: Array, s: Dictionary) -> Array: return a + s.g.ids, []):
			if w.unit(id) != null:
				w.kill(w.unit(id), null)
		for s: Dictionary in heart.squads:
			s.g.erase("folded")
		run(w, 1)
		if heart.guns.is_empty() and heart.houses.is_empty():
			break
	run(w, 2)
	ok(not heart.taken, "it is not taken while he lives")
	w.kill(w.unit(heart.boss), null)
	run(w, 2)
	ok(heart.taken and w.state == "won", "then it is, and the run is won")
	var a := game("freight", "hard", 7)
	var b := game("freight", "hard", 7)
	run(a, 60)
	run(b, 60)
	ok(a.print_of() == b.print_of(), "the same seed, the same game")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
