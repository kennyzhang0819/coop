extends SceneTree
## The fortress of the Last Stand: its pieces, its gates, breaches, and the allies who hold it. godot --headless --path . -s tests/fort_check.gd

const World := preload("res://sim/world.gd")
const Fort := preload("res://sim/fort.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print(("ok    " if yes else "FAIL  ") + what)
	bad += int(not yes)


func land() -> World:
	var w := World.new()
	w.begin({"mission": "last_gate", "commanders": ["marshal"], "seed": 5})
	Fort.lay(w)
	return w


func run(w: World, seconds: float) -> void:
	for i in int(seconds * 20.0):
		w.step()


func _init() -> void:
	var w := land()
	var f: RefCounted = w.fort
	ok(f.pieces.size() == w.map.walls.size() and f.gates.size() == 6 and f.keep != null, "%d pieces stand, six gates, the keep" % f.pieces.size())
	# ours walk out, through both gates
	var a := w.spawn("archer", 0, Vector2(64, 80))
	w.command(0, {"c": "order", "units": [a.id], "o": {"t": "move", "p": Vector2(20, 74)}})
	run(w, 24.0)
	ok(a.pos.distance_to(Vector2(20, 74)) < 1.5, "one of ours walks out through two gates, to %s" % a.pos)
	# an enemy goes for the keep, and is stopped by the gate
	w.gone(a)
	var foes: Array = []
	for i in 30:
		foes.append(w.spawn("shambler", 2, Vector2(16 + i % 6, 72 + i / 6)))
	w.command(2, {"c": "order", "units": foes.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": Vector2(64, 78)}})
	var gate: RefCounted = f.gates.filter(func(g: RefCounted) -> bool: return f.side_of(g) == "west" and f.ring_of(g) == 1)[0]
	var inside := 0
	for i in 20 * 25:
		w.step()
		if gate.hp > 0.0:
			inside += foes.filter(func(u: RefCounted) -> bool: return u.hp > 0.0 and u.pos.x > 30.0).size()
	var tower: float = f.pieces.filter(func(q: RefCounted) -> bool: return q.hp < q.hp_max).size()
	ok(inside == 0 and tower > 0, "nobody of them gets in, and they hit the gate or what is beside it: %d of %d" % [gate.hp, gate.hp_max])
	# a wall breaks: its cells are free, and it is told
	w = land()
	f = w.fort
	var wall: RefCounted = f.pieces.filter(func(q: RefCounted) -> bool: return q.kind == "fort_wall" and f.side_of(q) == "north")[3]
	ok(not w.free_at(wall.pos), "a wall bars the way")
	var men: Array = f.garrison.muster(w, "archer", 20, "north")
	men.append_array(f.garrison.muster(w, "thornblade", 8, "north"))
	ok(men.filter(func(u: RefCounted) -> bool: return u.up > 0.0).size() == 20, "archers stand on the wall, the others behind the gate")
	run(w, 2.0)
	ok(men.all(func(u: RefCounted) -> bool: return u.pos.distance_to(f.garrison.men[u.id].p) < 1.2), "and stay there")
	w.hurt(wall, 99999.0)
	w.step()
	var told: Array = w.events.duplicate()
	for i in 6:
		w.step()
		told.append_array(w.events)
	ok(w.free_at(wall.pos) and told.any(func(e: Dictionary) -> bool: return e.e == "breach" and e.side == "north"), "broken, it lets through, and the breach is told")
	# a few who get in are met; many more, and the side falls back
	var some: Array = []
	for i in 5:
		some.append(w.spawn("shambler", 2, Vector2(wall.pos.x + i * 0.5, 44)))
	run(w, 12.0)
	ok(some.all(func(u: RefCounted) -> bool: return u.hp <= 0.0) and f.garrison.ring == 1, "five who got in are dead, the ring holds")
	for i in 90:
		var u := w.spawn("shambler", 2, Vector2(50 + i % 15, 46 + i / 15))
		w.command(2, {"c": "order", "units": [u.id], "o": {"t": "amove", "p": Vector2(64, 78)}})
	var back := false
	for i in 20 * 30:
		w.step()
		back = back or f.garrison.lost[1].has("north")
	ok(back, "against ninety the side is given up")
	run(w, 5.0)
	var left := men.filter(func(u: RefCounted) -> bool: return u.hp > 0.0)
	ok(left.is_empty() or left.all(func(u: RefCounted) -> bool: return f.garrison.men[u.id].ring == 2), "%d are left and hold the inner ring" % left.size())
	# calm: the walls are mended
	w = land()
	f = w.fort
	f.garrison.muster(w, "archer", 10, "east")
	gate = f.gates.filter(func(g: RefCounted) -> bool: return f.side_of(g) == "east" and f.ring_of(g) == 1)[0]
	w.hurt(gate, 1000.0)
	var was: float = gate.hp
	run(w, 20.0)
	ok(gate.hp > was + 100.0, "when it is calm they mend the gate: %d to %d" % [was, gate.hp])
	# a large one of ours walks out through gates his own stand behind, without a stop
	w = land()
	for side: String in ["north", "west", "east"]:
		w.fort.garrison.muster(w, "archer", 14, side)
		w.fort.garrison.muster(w, "thornblade", 14, side)
		w.fort.garrison.muster(w, "thornblade", 6, side, 2)
	a = w.spawn("rhino", 0, Vector2(64, 80))
	w.command(0, {"c": "order", "units": [a.id], "o": {"t": "move", "p": Vector2(64, 30)}})
	var stood := 0
	var took := 0
	while a.pos.distance_to(Vector2(64, 30)) > 1.5 and took < 600:
		var p := a.pos
		w.step()
		took += 1
		stood += int(a.pos.distance_to(p) < 0.02)
	ok(took < 300 and stood < 4, "a large one of ours is out of the north gate in %.1f s, past all who hold it" % (took / 20.0))
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
