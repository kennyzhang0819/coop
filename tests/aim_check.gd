extends SceneTree
## godot --headless --path . -s tests/aim_check.gd
## What is shown of a spell in hand against what the sim then does: who casts, how far, how large, whom it touches; and quick cast.

const Settings := preload("res://view/settings.gd")
const Aim := preload("res://view/aim3d.gd")
const MID := Vector2(62, 56)

var bad := 0
var board: Node
var play: Node
var world: RefCounted


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1600, 900)
	play = board.play
	_lists()
	await _circles()
	await _reach()
	await _ball()
	await _on_units()
	await _quick()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _fresh() -> void:
	board.open("moor")
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	board.reveal = true
	world = board.world
	play.select.put([])
	play.look(MID)
	await _frames()


func _frames() -> void:
	play.hud.stale()
	for i in 3:
		await process_frame


func _put(kind: String, at: Vector2, owner := 0) -> RefCounted:
	var u: RefCounted = world.spawn(kind, owner, at)
	u.energy = 200.0
	u.energy_max = 200.0
	return u


func _take(u: RefCounted, a: String, at: Vector2) -> Dictionary:
	play.select.put([u.id])
	play.orders.take_aim({"t": "cast", "a": a})
	_point(at)
	play.marks.draw(0.0)
	return play.marks.planned


func _point(p: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))
	e.global_position = e.position
	root.push_input(e, true)


func _key(code: Key, down: bool, shift := false) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = down
	e.shift_pressed = shift
	root.push_input(e, true)


## The tables of aim3d.gd hold whatever the data has.
func _lists() -> void:
	var D: GDScript = preload("res://sim/defs.gd")
	var odd: Array = []
	var quiet := ["reveal", "scan", "defend"] # they touch nobody
	for a: String in D.ABILITIES:
		var ab: Dictionary = D.ABILITIES[a]
		if ab.get("aim", "") != "" and ab.has("r") and not Aim.TOUCHES.has(a) and not a in quiet:
			odd.append(a)
	for k: String in D.POWERS:
		if D.POWERS[k].has("r") and D.POWERS[k].aim and not Aim.TOUCHES.has(k):
			odd.append(k)
	ok(odd.is_empty(), "of every area it is known whom it touches %s" % ", ".join(odd))


## A row of foes across the edge of an area: those marked are those it touches.
func _circles() -> void:
	for q: Array in [["hacker", "corrode", "corrode"], ["marksman", "blackout", "shown"], ["sporecap", "fungus", "fungus_hold"]]:
		await _fresh()
		var u := _put(q[0], MID + Vector2(-5, 0))
		var foes: Array = []
		for i in 9:
			foes.append(_put("shambler", MID + Vector2(i * 0.55, (i % 2) * 0.4), 2))
		var s := _take(u, q[1], MID)
		ok(s.shape == "circle" and is_equal_approx(s.r, float(world.Defs.ABILITIES[q[1]].r)) and s.state == "in", "%s: a circle of %.2f at the pointer" % [q[1], s.r])
		var marked: Array = s.hits.map(func(o: RefCounted) -> int: return o.id)
		world._effect(u, q[1], s.at, null)
		var met: Array = foes.filter(func(o: RefCounted) -> bool: return o.buff(q[2])).map(func(o: RefCounted) -> int: return o.id)
		marked.sort()
		met.sort()
		ok(marked == met and met.size() > 1 and met.size() < 9, "%s: %d marked, the same %d touched" % [q[1], marked.size(), met.size()])


func _reach() -> void:
	await _fresh()
	var u := _put("hacker", MID)
	var far: float = world.range_of(u, "corrode") + u.r
	for d: Array in [[far - 0.2, "in"], [far + 0.6, "far"]]:
		var s := _take(u, "corrode", MID + Vector2(0, -d[0]))
		ok(s.state == d[1] and is_equal_approx(s.reach, far), "%.1f away with a reach of %.1f: %s" % [d[0], far, d[1]])
	play.orders.fire(null, MID + Vector2(0, -far - 0.6))
	ok(u.orders.size() == 1 and u.orders[0].t == "cast", "a click beyond it sends him there")
	for i in 100:
		world.step()
	ok(u.ab_cd.has("corrode") or u.energy < 199.0, "and he casts it")
	# two of them: the one shown is the one who casts
	await _fresh()
	var a := _put("hacker", MID + Vector2(-6, 0))
	var b := _put("hacker", MID + Vector2(5, 0))
	play.select.put([a.id, b.id])
	play.orders.take_aim({"t": "cast", "a": "corrode"})
	_point(MID + Vector2(2, 0))
	play.marks.draw(0.0)
	var who: RefCounted = play.marks.planned.who
	play.orders.fire(null, MID + Vector2(2, 0))
	ok(who == b and b.orders.any(func(o: Dictionary) -> bool: return o.t == "cast") and not a.orders.any(func(o: Dictionary) -> bool: return o.t == "cast"), "of two the reach is shown of the one who casts")


## It flies as far as it can and hits where it ends.
func _ball() -> void:
	await _fresh()
	var kind: String = world.Defs.UNITS.keys().filter(func(k: String) -> bool: return "nova_ball" in world.Defs.UNITS[k].get("abilities", []))[0]
	for d: float in [6.0, 20.0]:
		var u := _put(kind, MID + Vector2(-6, 0))
		var s := _take(u, "nova_ball", MID + Vector2(-6 + minf(d, 11.0), 0))
		if d > 12.0: # further than the screen shows
			s = play.marks.aim.plan({"t": "cast", "a": "nova_ball"}, u.pos + Vector2(d, 0), null)
		world._effect(u, "nova_ball", u.pos + Vector2(d, 0), null)
		var z: Dictionary = world.zones[-1]
		for i in 60:
			if z in world.zones:
				world._zones()
				world.tick += 1
		ok(s.shape == "path" and z.pos.distance_to(s.at) < 0.35, "the ball told to go %.0f ends where it is shown, %.1f away" % [d, s.at.distance_to(u.pos)])


func _on_units() -> void:
	await _fresh()
	var u := _put("marksman", MID)
	var foe := _put("brute", MID + Vector2(4, 0), 2)
	var tank := _put("howitzer", MID + Vector2(0, 4), 2)
	for i in 8: # until they have seen each other
		world.step()
	board.units.show_all(world, 1.0, true, 0.05)
	var s := _take(u, "snipe", foe.pos)
	ok(s.shape == "unit" and s.t == foe and s.state == "in" and s.r == 0.0, "on a unit: no circle, he himself is marked")
	s = _take(u, "snipe", tank.pos)
	ok(s.t != foe and (s.t == null or s.state == "no"), "one it cannot be cast on is no target")


func _quick() -> void:
	Settings.set_to("quick", true)
	await _fresh()
	var u := _put("hacker", MID)
	var at := MID + Vector2(4, -2)
	play.select.put([u.id])
	await _frames()
	_point(at)
	_key(KEY_R, true)
	play.marks.draw(0.0)
	ok(play.orders.aim.get("a", "") == "corrode" and not play.marks.planned.is_empty() and u.orders.is_empty(), "quick cast: while the key is held it is shown")
	_key(KEY_R, false)
	ok(play.orders.aim.is_empty() and not u.orders.is_empty() and u.orders[0].t == "cast" and u.orders[0].p.distance_to(at) < 0.3, "and cast at the pointer when it is let go")
	u.orders.clear()
	_key(KEY_R, true)
	_key(KEY_ESCAPE, true)
	_key(KEY_ESCAPE, false)
	_key(KEY_R, false)
	ok(play.orders.aim.is_empty() and u.orders.is_empty(), "Escape puts it away")
	Settings.set_to("quick", false)
	_key(KEY_R, true)
	_key(KEY_R, false)
	ok(play.orders.aim.get("a", "") == "corrode" and u.orders.is_empty(), "without it the key only takes it in hand")
	play.orders.quit_aim()
