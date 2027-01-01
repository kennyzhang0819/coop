extends SceneTree
## godot --headless --path . -s tests/hud_check.gd [-- size=1280x720]
## The HUD opens, keeps to the screen with long queues, many commands and crowds, and everything on it can be pressed, at four sizes, with real
## mouse and key events. The whole of the controls is played by tests/controls_check.gd.

const Settings := preload("res://view/settings.gd")
const Brush := preload("res://view/hud/brush.gd")

var bad := 0
var board: Node
var play: Node
var world: RefCounted


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var sizes := ["1280x720", "1600x900", "2560x1440", "3456x2168"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("size="):
			sizes = [a.substr(5)]
	_pictures()
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	play = board.play
	for s: String in sizes:
		root.size = Vector2i(int(s.get_slice("x", 0)), int(s.get_slice("x", 1)))
		await _try(s)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


## Everything a player can meet has its painted icon or portrait.
func _pictures() -> void:
	const D := preload("res://sim/defs.gd")
	var none: Array = []
	for all: Dictionary in [D.ABILITIES, D.UPGRADES, D.POWERS]:
		for k: String in all:
			if Brush.tex("icons/" + all[k].icon) == null:
				none.append(all[k].icon)
	for k: String in D.UNITS:
		var d: Dictionary = D.UNITS[k]
		if not d.has("resource") and not d.has("ghost") and Brush.tex("faces/" + d.art) == null:
			none.append(d.art)
	for n: String in ["arrow", "arrow_red", "arrow_green", "arrow_gold", "aim_red", "aim_hit", "aim_green", "aim_cast", "aim_dim"]:
		if Brush.tex("pointers/" + n) == null:
			none.append(n)
	ok(none.is_empty(), "every ability, upgrade, power and kind has its picture %s" % ", ".join(none))


func _try(size: String) -> void:
	print("-- ", size)
	board.setup.merge({"me": "marshal", "ore": "5000", "oil": "5000"}, true)
	board.open("trains")
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	world = board.world
	_run(1.0)
	await _frames()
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
	# a kind opens to its single units
	var crowd: Array = []
	for i in 14:
		crowd.append(world.spawn("raider", 0, world.near_free(home + Vector2(9 + i % 7, 6))).id)
	play.select.put(us + crowd)
	await _frames()
	_move(play.hud.view * 0.5)
	await _frames()
	OS.delay_msec(200)
	await _frames()
	_move(_spot("k_raider"))
	await _frames()
	ok(_spot("u%d" % crowd[3]).x > 0.0 and _tidy(), "the pointer on a kind opens its single units")
	var one := _spot("u%d" % crowd[3])
	_move(_spot("k_archer"))
	await _frames()
	ok(_spot("u%d" % crowd[3]).x > 0.0, "another one on the way does not take its place")
	_move(one)
	await _frames()
	ok(_spot("u%d" % crowd[3]).x > 0.0 and play.hud.solid(one), "and they stay while it goes there")
	_move(_spot("k_archer"))
	await _frames()
	OS.delay_msec(200)
	await _frames()
	ok(_spot("u%d" % us[0]).x > 0.0 and _spot("u%d" % crowd[3]).x < 0.0, "but does when the pointer rests there")
	_move(play.hud.view * 0.5)
	await _frames()
	OS.delay_msec(200)
	await _frames()
	ok(_spot("u%d" % us[0]).x < 0.0, "and it closes when it has gone")
	_move(_spot("k_raider"))
	await _frames()
	await _click(one, "shift")
	ok(play.select.ids.size() == 43 and not crowd[3] in play.select.ids, "Shift and a press takes one out")
	await _click(_spot("u%d" % crowd[5]))
	ok(play.select.ids == [crowd[5]], "a press takes only him")
	_move(play.hud.view * 0.5)
	await _frames()
	# a small army is shown one by one from the start
	OS.delay_msec(400)
	var few: Array = us.slice(0, 5) + us.slice(12, 15) + us.slice(18, 22)
	play.select.put(few)
	await _frames()
	ok(few.all(func(id: int) -> bool: return _spot("u%d" % id).x > 0.0) and _tidy(), "twelve of three kinds are shown one by one")
	var him := _spot("u%d" % few[2])
	await _click(him)
	ok(play.select.ids == [few[2]], "a press takes one of them")
	await _click(him)
	ok(play.select.ids.size() == 5 and play.select.kinds() == ["archer"], "a second one at once his kind")
	OS.delay_msec(400)
	# commands stand still, whoever is selected
	var at := {}
	var moved: Array = []
	var man: int = world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.d.has("worker"))[0].id
	for who: Array in [[us[0]], us.slice(0, 5), few, us.slice(0, 13), us, us + crowd, [us[13]], us.slice(12, 18), [man], us.slice(18, 24)]:
		play.select.put(who)
		await _frames()
		for id: String in ["move", "stop", "hold", "patrol", "amove"]:
			var p := _spot(id)
			if p.x > 0.0 and at.get(id, p) != p:
				moved.append("%s with %d" % [id, who.size()])
			if p.x > 0.0:
				at[id] = p
		if not _tidy():
			moved.append("untidy with %d" % who.size())
	ok(at.size() == 5 and moved.is_empty(), "Move, Stop, Hold, Patrol and Attack never move %s" % ", ".join(moved))
	# long queues, many commands
	var den: RefCounted = world.spawn("great_den", 0, world.near_free(home + Vector2(20, 12)))
	den.larvae = 15
	_run(0.2)
	play.select.put([den.id])
	for i in 14:
		world.command(0, {"c": "train", "b": [den.id], "k": "wolf"})
	await _frames()
	await _key(KEY_S)
	ok(play.hud.card.spots.size() >= 10 and _tidy(), "a den with all its larvae and %d growing fits" % den.queue.size())
	# what cannot be had says why
	play.select.put([world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.d.has("worker"))[0].id])
	await _key(KEY_V)
	var locked: Array = play.hud.card.spots.filter(func(s: Dictionary) -> bool: return s.tip.call().bad != "")
	ok(not locked.is_empty() and locked[0].tip.call().costs.size() > 0, "a house that cannot be had yet tells its cost and why")
	await _key(KEY_ESCAPE)
	for n in 10:
		play.select.groups[n] = us.slice(n, n + 3)
	play.select.put(us + crowd)
	await _frames()
	_move(_spot("k_raider"))
	await _frames()
	ok(_spot("u%d" % crowd[1]).x > 0.0 and not play.hud.minimap.spots.any(func(s: Dictionary) -> bool: return s.r.intersects(play.hud._twig)), "with ten groups an opened kind stands beside them")
	_move(play.hud.view * 0.5)
	play.select.put([])
	await _frames()
	OS.delay_msec(300)
	await _frames()
	ok(_tidy() and not play.hud._ink.visible and not play.hud.solid(Vector2(play.hud.view.x * 0.6, play.hud.view.y - 8)), "ten groups; with nobody selected the ink has dried")
	# the menu and the end
	await _click(_spot("menu"))
	ok(play.hud.menu.visible, "the menu opens")
	await _click(_spot("keys"))
	ok(play.hud.menu.page == "keys" and _tidy(), "it lists the keys")
	await _key(KEY_ESCAPE)
	await _click(_spot("settings"))
	ok(play.hud.menu.page == "settings" and _tidy(), "and has the settings")
	for id: String in ["hud+", "camera+", "motion", "letters", "edges"]:
		await _click(_spot(id))
	ok(Settings.hud == 1.1 and Settings.camera == 1.25 and not Settings.motion and not Settings.letters and not Settings.edges, "each can be changed")
	await _key(KEY_ESCAPE)
	await _key(KEY_ESCAPE)
	ok(not play.hud.menu.visible, "and Escape goes back to the game")
	for v: float in Settings.CHOICES.hud: # the whole HUD at each size
		Settings.set_to("hud", v)
		play.hud.settle()
		var wrong := ""
		for who: Array in [us, us + crowd, few, [us[18]], [den.id]]:
			play.select.put(who)
			await _frames()
			if not _tidy():
				wrong += " %d" % who.size()
		ok(wrong == "", "at %d%% nothing overlaps%s" % [roundi(v * 100), wrong])
	for k: String in ["hud", "camera"]:
		Settings.set_to(k, 1.0)
	for k: String in ["motion", "letters", "edges"]:
		Settings.set_to(k, true)
	play.hud.settle()
	play.select.put([])
	world.state = "lost"
	await _frames()
	ok(play.hud.menu.visible and play.hud.menu.over == "lost", "the end of the game is shown")
	await _click(_spot("resume"))
	await _frames()
	ok(not play.hud.menu.visible, "and can be put away to look around")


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
		for s: Dictionary in play.hud.minimap.spots:
			if q[i].r.grow(-3).intersects(s.r.grow(-3)):
				return false
	for s: Dictionary in play.hud.panel.spots:
		if play.hud.map_box.intersects(s.r.grow(-3)):
			print("  over the map: ", s.id)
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


func _move(at: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	root.push_input(e, true)


func _key(code: Key) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.pressed = down
		root.push_input(e, true)
	await _frames()


func _click(at: Vector2, mods := "") -> void:
	_move(at)
	for down: bool in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.shift_pressed = "shift" in mods
		e.position = at
		e.global_position = at
		root.push_input(e, true)
	await _frames()
