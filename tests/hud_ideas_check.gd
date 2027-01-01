extends SceneTree
## godot --headless --path . -s tests/hud_ideas_check.gd [-- hud=a size=1280x720]
## Each of the HUD ideas (docs/hud-ideas.md) opens, keeps to the screen, selects and orders, at three sizes. The whole of today's controls is
## played on one of them by tests/controls_check.gd -- hud=a.

const Ideas := preload("res://view/hud_ideas/pick.gd")
var bad := 0
var board: Node
var play: Node
var world: RefCounted


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var huds := ["a", "b", "c"]
	var sizes := ["1280x720", "1600x900", "3456x2168"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("hud="):
			huds = [a.substr(4)]
		elif a.begins_with("size="):
			sizes = [a.substr(5)]
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	play = board.play
	for h: String in huds:
		for s: String in sizes:
			root.size = Vector2i(int(s.get_slice("x", 0)), int(s.get_slice("x", 1)))
			await _try(h, s)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _try(h: String, size: String) -> void:
	print("-- ", h, " ", size)
	play.hud.free()
	play.hud = Ideas.make(play, h)
	play.add_child(play.hud)
	board.setup.merge({"me": "marshal", "ore": "5000", "oil": "5000"}, true)
	board.open("trains")
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	world = board.world
	_run(1.0)
	await _frames()
	ok(play.hud.get_script().resource_path.ends_with("/%s.gd" % h), "it is the one asked for")
	var home: Vector2 = play.select.halls()[0].pos
	ok(_tidy(), "the hall: nothing lies beyond the screen or on something else")
	var us: Array = []
	for k: String in ["archer", "sapper", "howitzer", "marksman", "ambulance"]:
		for i in 6:
			us.append(world.spawn(k, 0, world.near_free(home + Vector2(9 + i, 2))).id)
	play.select.put(us.slice(0, 6))
	play.select.set_group(1, false, false)
	play.select.put([])
	await _frames()
	ok(_tidy() and not play.hud.solid(Vector2(play.hud.view.x * 0.5, play.hud.view.y * 0.5)), "nothing selected: the middle is the land's")
	await _click(_spot("group1"))
	ok(play.select.ids.size() == 6, "a press on a group selects it")
	await _click(_spot("stop"))
	ok(play.hud.over.said == "", "Stop can be pressed")
	await _click(_spot("amove"))
	ok(play.orders.aim.get("t", "") == "amove", "Attack is aimed")
	var to := Vector2(60, 40)
	await _click(play.hud.minimap.at(to))
	var o: Array = world.unit(us[0]).orders
	ok(not o.is_empty() and o[0].t == "amove" and o[0].p.distance_to(to) < 5.0, "and given on the minimap")
	play.select.put(us)
	await _frames()
	ok(_tidy(), "an army of five kinds fits")
	var was: String = play.select.kind()
	var other: Array = play.select.kinds().filter(func(k: String) -> bool: return k != was)
	await _click(_spot("k_" + other[0]))
	ok(play.select.kind() == other[0], "a press on a kind makes it the one commanded")
	await _click(_spot("menu"))
	ok(play.hud.menu.visible, "the menu opens")
	await _click(_spot("resume"))
	ok(not play.hud.menu.visible, "and closes")


## What can be pressed lies on the screen, and no square of the card under another.
func _tidy() -> bool:
	var all := Rect2(Vector2.ZERO, play.hud.view).grow(1)
	for part: Control in play.hud._parts:
		for s: Dictionary in part.spots:
			if not all.encloses(s.r.intersection(Rect2(-9999, -9999, 99999, 9999 + play.hud.view.y))):
				print("  outside: ", s.id, " ", s.r)
				return false
	var q: Array = play.hud.card.spots
	for i in q.size():
		for j in i:
			if q[i].r.grow(-3).intersects(q[j].r.grow(-3)):
				print("  on one another: ", q[i].id, " ", q[j].id)
				return false
		for s: Dictionary in play.hud.panel.spots:
			if q[i].r.grow(-3).intersects(s.r.grow(-3)):
				print("  on one another: ", q[i].id, " ", s.id)
				return false
	return true


func _run(seconds: float) -> void:
	for i in int(seconds * 20):
		world.step()
		play.heard()


func _frames() -> void:
	play.hud.stale()
	for i in 3:
		await process_frame


func _spot(id: String) -> Vector2:
	for part: Control in play.hud._parts:
		for s: Dictionary in part.spots:
			if s.id == id:
				return s.r.get_center()
	print("  no ", id)
	return Vector2(-1, -1)


func _click(at: Vector2) -> void:
	for down: bool in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = at
		e.global_position = at
		root.push_input(e, true)
	await _frames()
