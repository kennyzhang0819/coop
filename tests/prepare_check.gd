extends SceneTree
## godot --headless --path . -s tests/prepare_check.gd
## The screen before a game: everything is in the window at every size and for every commander, mission and tab; what is chosen is kept;
## keys reach all of it; the clips and pictures it names are there.

const Defs := preload("res://sim/defs.gd")
const Brush := preload("res://view/hud/brush.gd")
const Prepare := preload("res://view/hud/prepare.gd")

var bad := 0
var play: Node
var menu: Control


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.open("moor")
	board.set_process(false)
	play = board.play
	menu = play.hud.menu
	menu.leave()
	var all := Prepare.missions()
	ok(not all.is_empty() and all[0].id == "freight" and all.all(func(m: Dictionary) -> bool: return m.name != "" and m.text != ""), "missions in order: %s" % ", ".join(all.map(func(m: Dictionary) -> String: return m.name)))
	var tabs: Array = Prepare.TABS.map(func(t: Array) -> String: return t[0]).filter(func(t: String) -> bool: return t != "ups" or menu.start._profile != null)
	var wrong: Array = []
	var n := 0
	for size: Vector2i in [Vector2i(1280, 720), Vector2i(1728, 1117), Vector2i(2560, 1080), Vector2i(1024, 768)]:
		root.size = size
		await _frames()
		var window := Rect2(Vector2.ZERO, Vector2(size)).grow(1.0)
		for me: String in Defs.COMMANDERS:
			for m: String in all.map(func(q: Dictionary) -> String: return q.id) + [""]:
				menu.start._choose("me", me)
				menu.start._choose("game", m)
				for t: String in tabs:
					menu.start.turn(t)
					await _frames()
					n += 1
					for s: Dictionary in menu.spots:
						if not window.encloses(s.r) or not s.r.has_area():
							wrong.append("%s %s %s %s: %s" % [size, me, m, t, s.id])
					for i in menu.spots.size():
						for j in i:
							if menu.spots[i].r.grow(-2.0).intersects(menu.spots[j].r) and not (menu.spots[j].id.begins_with("game_") and menu.spots[i].id.begins_with("land_")):
								wrong.append("%s %s %s %s: %s on %s" % [size, me, m, t, menu.spots[i].id, menu.spots[j].id])
	ok(wrong.is_empty() and n >= 24, "%d pages, everything in the window and nothing on anything else %s" % [n, ", ".join(wrong.slice(0, 4))])
	root.size = Vector2i(1280, 720)
	# keys
	menu.start._choose("game", "freight")
	menu.start._choose("me", "marshal")
	menu.start.turn("powers")
	await _frames()
	_key(KEY_RIGHT)
	ok(menu.Settings.start.me == "shepherd", "right: the next commander")
	_key(KEY_UP)
	ok(menu.Settings.start.game == "", "up from the first mission: the sandbox")
	_key(KEY_DOWN)
	_key(KEY_3)
	ok(menu.Settings.start.game == "freight" and menu.Settings.start.level == "hard", "down again, and 3 is Hard")
	await _frames()
	_key(KEY_S)
	_key(KEY_S)
	await _frames()
	ok(menu.start.focus.begins_with("power_") and menu.start._shown == menu.start.focus.trim_prefix("power_"), "S goes down the powers, and the clip follows")
	_key(KEY_TAB)
	await _frames()
	ok(Prepare.tab == "army" and menu.start._parade != null and menu.start._parade._stands.size() == 4, "Tab: the army, four of it alive")
	# what is shown is there
	var none: Array = []
	for me: String in Defs.COMMANDERS:
		var c: Dictionary = Defs.COMMANDERS[me]
		for k: String in c.get("shine", []):
			if not Defs.UNITS.has(k) or Defs.UNITS[k].has("shelf"):
				none.append(k)
		for p: String in c.powers:
			if Brush.tex("icons/" + Defs.POWERS[p].icon) == null or Brush.tex("clips/" + p) == null:
				none.append(p)
	ok(none.is_empty(), "every power has its icon and its clip, every unit that shines can be had %s" % ", ".join(none))
	if menu.start._profile != null:
		await _nodes()
	menu.Settings.won = {}
	menu.Settings.win("freight", "hard")
	menu.Settings.win("freight", "casual")
	ok(menu.Settings.won.freight == "hard", "the hardest victory is remembered")
	# one figure alive, and the land behind not drawn
	menu.start._choose("me", "gardener")
	menu.start._came = -9999
	await _frames()
	ok(root.disable_3d and menu.start._person != null and menu.start._person.who == "gardener", "the Gardener stands there alive, and the land is not drawn behind")
	menu.start._choose("me", "gardener")
	ok(menu.start._person._play.current_animation == "chosen", "picked again she answers")
	menu.turn("")
	ok(not root.disable_3d and menu.start._person.who == "", "the page is closed: nobody stands there, and the land is back")
	menu.turn("start")
	menu.start._choose("me", "shepherd")
	await _frames()
	_key(KEY_ENTER)
	ok(not menu.visible and play.world.players[0].commander == "shepherd" and play.world.difficulty == "hard", "Enter begins just that")
	# a new level leads to the nodes
	ok(board._told_of("freight").name == "Night Freight" and board._told_of("").is_empty(), "the loading picture tells of the mission")
	play.world.mission.finish(play.world, "won")
	play.heard()
	play.mission.gained = {"xp": 150, "level_before": 1, "level_after": 2}
	play.mission._paid = play.world
	await _frames()
	var learn: Array = menu.spots.filter(func(s: Dictionary) -> bool: return s.id == "learn")
	ok(learn.size() == 1, "a new level, and a way to the nodes")
	if learn.size() == 1:
		learn[0].act.call()
		ok(menu.page == "start" and Prepare.tab == "ups", "which opens them")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _nodes() -> void:
	var p: GDScript = menu.start._profile
	menu.start.turn("ups")
	menu.start._choose("me", "marshal")
	await _frames()
	var spots: Array = menu.spots.filter(func(s: Dictionary) -> bool: return s.id.begins_with("node_"))
	for s: Dictionary in spots: # what each does opens beside it, inside the window
		play.orders.mouse = s.r.get_center()
		await process_frame
		play._process(0.05)
	ok(spots.size() == 12, "twelve nodes")
	p.clear("marshal")
	var first: Array = spots.filter(func(s: Dictionary) -> bool: return menu.start._nodes[s.id.trim_prefix("node_")].needs.is_empty())
	var id: String = first[0].id.trim_prefix("node_")
	var can: bool = p.why_not("marshal", id) == ""
	first[0].act.call()
	ok(p.has("marshal", id) == can, "a click takes one, if there are points")
	first[0].alt.call()
	ok(not p.has("marshal", id), "the right button gives it back")
	menu.start._choose("me", "shepherd")


func _key(code: Key) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = true
	play.orders._unhandled_input(e)


func _frames() -> void:
	for i in 3:
		play._process(0.05)
		await process_frame
