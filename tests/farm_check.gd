extends SceneTree
## godot --headless --path . -s tests/farm_check.gd
## The quick start on every map with camps: for each commander the base stands, units can be made from the first second, the squad clears the
## first camp within half a minute, and the same game comes out the same. Camps lie on free ground, and the board shows it all.

const World := preload("res://sim/world.gd")
const Camps := preload("res://sim/camps.gd")
const Defs := preload("res://sim/defs.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func army(w: RefCounted) -> Array:
	return w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure and not u.ghost and u.d.armed).map(func(u: RefCounted) -> int: return u.id)


func play(me: String, map := "moor", go := true) -> World:
	var w := World.new()
	w.begin({"mission": map, "commanders": [me, "gardener"], "seed": 5})
	for b: RefCounted in w.units.duplicate():
		if b.owner == 0 and b.structure and not b.d.makes.is_empty():
			for k: String in b.d.makes:
				if k in ["archer", "wolf"]:
					w.command(0, {"c": "train", "b": [b.id], "k": k, "n": 5})
				elif k == "thornblade":
					w.command(0, {"c": "warp", "k": k, "p": b.pos + Vector2(0, b.r + 1.5)})
	if go:
		w.command(0, {"c": "order", "units": army(w), "o": {"t": "amove", "p": w.camps[0].at}})
	return w


func _init() -> void:
	await process_frame
	Defs.load_all()
	for q: Array in [["marshal", "moor"], ["shepherd", "moor"], ["gardener", "moor"], ["marshal", "mesa"], ["gardener", "mesa"], ["marshal", "foundry"], ["shepherd", "foundry"], ["gardener", "foundry"]]:
		var me: String = q[0]
		var w := play(me, q[1])
		var twin := play(me, q[1])
		print("-- ", q[1])
		var houses: Array = w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.structure)
		ok(houses.size() >= 5 and houses.all(func(u: RefCounted) -> bool: return u.built >= 1.0), "%s: %d houses stand" % [me, houses.size()])
		ok(army(w).size() >= 5, "with a squad of %d" % army(w).size())
		var made := -1.0
		var won := -1.0
		for i in 20 * 30:
			w.step()
			twin.step()
			if made < 0.0 and houses.any(func(u: RefCounted) -> bool: return not u.queue.is_empty() or u.warp_t > 0.0):
				made = w.tick / 20.0
			if won < 0.0 and w.camps[0].state == Camps.CLEARED:
				won = w.tick / 20.0
		ok(made > 0.0 and made <= 1.0, "units are made from the first second (%.1f)" % made)
		ok(won > 0.0, "the first camp is cleared after %.0f s" % won)
		ok(w.print_of() == twin.print_of(), "the same twice")
	for map: String in Defs.CAMPS.maps:
		var v := play("marshal", map, false)
		for i in 400:
			v.step()
		ok(v.camps.all(func(c: Dictionary) -> bool: return c.state == Camps.ASLEEP), map + ": nobody wakes a camp by standing at home")
		v = play("marshal", map)
		for c: Dictionary in v.camps:
			var at: Vector2 = c.at
			ok(v._of_camp(c).size() == c.d.guards.size() and v._of_camp(c).all(func(u: RefCounted) -> bool: return v.free_at(u.pos) and v.clear_way(at, u.pos)), "%s at %s has room" % [c.d.name, at])
			ok(v.units.filter(func(u: RefCounted) -> bool: return u.owner < 2 and u.d.get("hall", false)).all(func(h: RefCounted) -> bool: return v.reachable(v.near_free(h.pos + Vector2(0, h.r + 1.0)), at).distance_to(at) < 1.0), "  both players can walk there")
			ok(range(-5, 6).all(func(y: int) -> bool: return range(-5, 6).all(func(x: int) -> bool: return v.land_at(at + Vector2(x, y)) != v.RAIL)), "  no rails run through it")

	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open("moor")
	var p: Node = board.play
	ok(p.select.group(1).size() >= 8 and not p.select.group(2).is_empty(), "the squad and the houses are groups 1 and 2")
	p.tell({"c": "train", "b": p.select.group(2), "k": "archer", "n": 5})
	p.tell({"c": "order", "units": p.select.group(1), "o": {"t": "amove", "p": board.world.camps[0].at}})
	p.look(board.world.camps[0].at)
	for i in 20 * 25:
		board.world.step()
		p.heard()
		if i % 20 == 0:
			p._process(0.05)
			await process_frame
	ok(p.signs.paid.size() == 1, "the price of the first camp floats up")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
