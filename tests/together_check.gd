extends SceneTree
## godot --headless --path . -s tests/together_check.gd
## What the two players have of each other: pings with mouse and wheel, the ally's stock; camps on the minimap; title and end page.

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
	board.setup.ally = "gardener"
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1600, 900)
	play = board.play
	board.open("moor")
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	world = board.world
	ok(not play.hud.menu.visible, "a tool or a check goes straight into the game")
	play.select.put([])
	play.look(MID)
	await _frames()
	_pings()
	await _ally()
	await _camps()
	await _pages()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _frames() -> void:
	play.hud.stale()
	for i in 4:
		await process_frame


func _mouse(at: Vector2, down: bool, button := MOUSE_BUTTON_LEFT, held_alt := true) -> void:
	var m := InputEventMouseMotion.new()
	m.position = at
	m.global_position = at
	m.alt_pressed = held_alt
	root.push_input(m, true)
	var e := InputEventMouseButton.new()
	e.position = at
	e.global_position = at
	e.button_index = button
	e.pressed = down
	e.alt_pressed = held_alt
	root.push_input(e, true)


func _tip(part: Control, id: String) -> Array:
	return part.spots.filter(func(s: Dictionary) -> bool: return s.id == id)


## Presses Alt there, lets go `by` beside it, and gives back what was said.
func _said(at: Vector2, by: float) -> Dictionary:
	world.players[0].pinged = -99
	var n: int = world.events.size()
	_mouse(at, true)
	_mouse(at + Vector2(by, 0), false)
	var new: Array = world.events.slice(n).filter(func(e: Dictionary) -> bool: return e.e == "ping")
	return new[0] if new.size() == 1 else {}


func _pings() -> void:
	var at := Vector2(800, 400)
	var land: Vector2 = board.cam.pick(at)
	for q: Array in [[0.0, "look"], [-90.0, "danger"], [90.0, "coming"]]:
		var e := _said(at, q[0])
		ok(e.get("k", "") == q[1] and e.pos.distance_to(land) < 0.1, "Alt, pulled by %d: %s, where it was pressed" % [q[0], q[1]])
	var there: Vector2 = play.hud.minimap.at(Vector2(100, 46))
	var on_map := _said(there, 90.0)
	ok(on_map.get("k", "") == "coming" and on_map.pos.distance_to(Vector2(100, 46)) < 1.5, "on the minimap too")
	var n: int = world.events.size()
	_mouse(at, true)
	_mouse(at, true, MOUSE_BUTTON_RIGHT)
	_mouse(at, false)
	ok(world.events.size() == n and not play.words.held(), "the other button puts it away")
	_mouse(at, true)
	for down: bool in [true, false]:
		var k := InputEventKey.new()
		k.keycode = KEY_ESCAPE
		k.physical_keycode = KEY_ESCAPE
		k.pressed = down
		root.push_input(k, true)
	ok(not play.words.held() and not play.menu_open(), "so does Escape, and no more than that")
	_mouse(at, false)
	ok(world.events.size() == n, "and nothing is said")
	play.pings.clear()
	play.news.clear()
	for o: int in [0, 1, 2]:
		play.words.heard({"e": "ping", "k": "danger", "owner": o, "pos": MID})
	ok(play.pings.size() == 2, "one's own and the ally's are shown, not the enemy's")
	ok(play.news.size() == 1, "Space goes to the ally's")


func _ally() -> void:
	world.spawn("bloomwood", 1, Vector2(92.5, 19.5)) # no map has a place for him now
	world.step()
	world.players[1].ore = 432.0
	await _frames()
	var s := _tip(play.hud.top, "ally")
	ok(s.size() == 1 and s[0].tip.call().lines[0][1] == "432", "the ally's ore under his colour")
	s[0].act.call()
	ok(world.units.any(func(u: RefCounted) -> bool: return u.owner == 1 and play.select.in_sight(u)), "a click goes to him")


func _camps() -> void:
	var s := _tip(play.hud.minimap, "camp")
	ok(s.size() == world.camps.size() and s.size() > 0, "every camp of the minimap says what it is")
	var c: Dictionary = world.camps[0]
	ok(s[0].tip.call().name == c.d.name and s[0].tip.call().more == "", "who is in")
	c.state = 3
	c.back = world.tick + 20 * 30
	ok("0:3" in s[0].tip.call().more or "0:2" in s[0].tip.call().more, "when they are back")
	c.back = world.tick
	ok(not "0:00" in s[0].tip.call().more, "never in 0:00")
	c.state = 0


func _pages() -> void:
	var menu: Control = play.hud.menu
	menu.greet()
	await _frames()
	ok(menu.visible and play.paused and not play.hud.top.visible and _tip(menu, "play").size() == 1, "the title, over a land that waits")
	menu.turn("settings")
	menu.back()
	menu.back()
	ok(menu.visible and menu.greeting, "Escape goes back to the title, not past it")
	await _frames()
	_tip(menu, "play")[0].act.call()
	ok(menu.visible and menu.page == "stand", "Play goes on to the heroes of Last Stand")
	await _frames()
	ok(["hunger", "regard", "underneath", "random"].all(func(k: String) -> bool: return _tip(menu, "hero_" + k).size() == 1) and _tip(menu, "start").size() == 1, "three, Random, and Start")
	_tip(menu, "hero_regard")[0].act.call()
	ok(play.hud.Settings.start.hero == "regard", "a press takes one")
	_tip(menu, "missions")[0].act.call()
	ok(menu.page == "start", "the missions are behind a small button")
	menu.back()
	ok(menu.page == "stand", "and Back to the heroes")
	menu.back()
	ok(menu.visible and menu.page == "", "and Back to the title")
	menu.leave()
	await _frames()
	ok(menu.visible and menu.page == "start" and _tip(menu, "start").size() == 1, "Leave: the page where one chooses the next game")
	_tip(menu, "me_shepherd")[0].act.call()
	_tip(menu, "game")[0].act.call()
	await _frames()
	_tip(menu, "game_")[0].act.call()
	await _frames()
	for i in 3: # a press turns to the next land
		if play.hud.Settings.start.land != "mesa":
			_tip(menu, "land")[0].act.call()
	await _frames()
	ok(play.hud.Settings.start.me == "shepherd" and play.hud.Settings.start.game == "" and play.hud.Settings.start.land == "mesa", "commander, sandbox and land are chosen there")
	_tip(menu, "start")[0].act.call()
	world = board.world
	ok(board.name_of == "mesa" and world.players[0].commander == "shepherd" and not menu.visible and not play.paused and play.hud.top.visible, "Start begins just that")
	menu.end("lost")
	await _frames()
	ok(_tip(menu, "restart").size() == 1, "the page at the end")
	_tip(menu, "resume")[0].act.call()
	ok(not menu.visible, "one may look around")
