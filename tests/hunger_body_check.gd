extends SceneTree
## godot --headless --path . -s tests/hunger_body_check.gd: the Hunger's body on the field does in the view what its skills do in the sim, runs,
## digs home, swallows a body whole, and wears more horns as it grows.

var bad := 0
var board: Node


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.mode = "hunt"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	var w: RefCounted = board.world
	_step(6)
	var h: RefCounted = w.mission.it(w)
	_want(h != null and board.units.by_id.has(h.id), "it stands there")
	var o: Dictionary = board.units.by_id[h.id]
	_want(o.has("it"), "it has the body of its own")
	for c: String in ["idle", "walk", "run", "attack", "leap", "spew", "swallow", "famine", "stagger", "digs", "born", "death", "death2"]:
		_want(o.play.has_animation(c), "no clip " + c)
	var at: Vector2 = h.pos
	_step(60)
	for q: Array in [["q", "leap"], ["w", "spew"], ["r", "famine"]]:
		_want(w.command(0, {"c": "skill", "k": q[0], "p": at + Vector2(3, 0)}) == "", q[0] + " is done")
		_step(3)
		_want(o.play.current_animation == q[1], "%s shows %s, not %s" % [q[0], q[1], o.play.current_animation])
		_step(200 if q[0] == "r" else 40)
	w.command(0, {"c": "order", "units": [h.id], "o": {"t": "move", "p": h.pos + Vector2(9, 0)}})
	_step(12)
	_want(o.play.current_animation == "run", "it runs, and does not " + o.play.current_animation)
	h.fire_tick = w.tick
	_step(1)
	_want(o.play.current_animation == "run" and o.layer.clip == o.play.get_animation("attack"), "it bites and runs on")
	_step(60)
	w.mission.was_at = Vector2(60, 60)
	w.command(0, {"c": "home"})
	_step(4)
	_want(w.mission.way_home.is_empty() or o.play.current_animation == "digs", "it digs its way home")
	w.mission.way_home = {}
	var prey: RefCounted = w.spawn("shambler", 2, h.pos + Vector2(3, 0))
	_step(1)
	w.mission.ready_at.e = 0
	_want(w.command(0, {"c": "skill", "k": "e", "p": prey.pos}) == "", "it swallows")
	_step(1)
	_want(not board.units.by_id.has(prey.id), "whom it swallowed is gone into it, and does not fall where he stood")
	_want(o.it.crowns.size.values().max() == 0.0, "a young one has one crown")
	w.players[0].hero_level = 10
	_step(40)
	_want(o.it.crowns.size.values().min() == 1.0, "a grown one has three")
	print("hunger body: %d wrong" % bad)
	quit(1 if bad else 0)


func _step(n: int) -> void:
	for i in n:
		board.world.step()
		board.fx.take(board.world)
		board.play.heard()
		board.show_all(1.0, 0.05)


func _want(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		printerr("FAIL ", what)
