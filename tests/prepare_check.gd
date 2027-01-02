extends SceneTree
## godot --headless --path . -s tests/prepare_check.gd
## The screen before a game: everything is in the window at every size, for every commander and mission and with each choice open; at rest no
## sentence stands on it; what is chosen is kept; keys reach all of it; the clips and pictures it names are there.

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
	var wrong: Array = []
	var loud: Array = []
	var n := 0
	for size: Vector2i in [Vector2i(1280, 720), Vector2i(1600, 900), Vector2i(1728, 1117), Vector2i(2560, 1080), Vector2i(1024, 768)]:
		root.size = size
		await _frames()
		var window := Rect2(Vector2.ZERO, Vector2(size)).grow(1.0)
		for me: String in Prepare.to_choose():
			for m: String in all.map(func(q: Dictionary) -> String: return q.id) + [""]:
				if all.any(func(q: Dictionary) -> bool: return q.id == m and not q.who in ["", me]):
					continue
				menu.start._choose("me", me)
				menu.start._choose("game", m)
				for o: String in ["", "game", "level", "tree"]:
					menu.start.open = o if o != "tree" else ""
					menu.start.tree.open(o == "tree")
					await _frames()
					n += 1
					if o == "":
						loud.append_array(Array(menu.start.said).filter(func(t: String) -> bool: return t.split(" ").size() > 3 or t.ends_with(".")))
					var spots: Array = menu.spots.filter(func(q: Dictionary) -> bool: return q.id != "shut")
					for s: Dictionary in spots:
						if not window.encloses(s.r) or not s.r.has_area():
							wrong.append("%s %s %s %s: %s" % [size, me, m, o, s.id])
					for i in spots.size():
						for j in i:
							if spots[i].r.grow(-2.0).intersects(spots[j].r):
								wrong.append("%s %s %s %s: %s on %s" % [size, me, m, o, spots[i].id, spots[j].id])
				menu.start.open = ""
				menu.start.tree.open(false)
	ok(wrong.is_empty() and n >= 24, "%d pages, everything in the window and nothing on anything else %s" % [n, ", ".join(wrong.slice(0, 4))])
	ok(loud.is_empty() and not menu.start.said.is_empty(), "at rest no sentence stands on the page %s" % ", ".join(loud.slice(0, 4)))
	root.size = Vector2i(1280, 720)
	# keys
	menu.start._choose("game", "freight")
	menu.start._choose("me", "marshal")
	await _frames()
	_key(KEY_RIGHT)
	ok(menu.Settings.start.me == "shepherd", "right: the next commander")
	_key(KEY_UP)
	ok(menu.Settings.start.game == "", "up from the first mission: the sandbox")
	_key(KEY_DOWN)
	_key(KEY_3)
	ok(menu.Settings.start.game == "freight" and menu.Settings.start.level == "hard", "down again, and 3 is Hard")
	await _frames()
	# what his kit changes
	for s: Dictionary in menu.spots.filter(func(q: Dictionary) -> bool: return q.id.begins_with("kit_")):
		play.orders.mouse = s.r.get_center()
		await _frames()
		ok(Defs.KITS[s.id.trim_prefix("kit_")].name in menu.start.said, "a piece of the kit says what it is when pointed at: " + s.id)
	var without: Array = []
	for me: String in Prepare.to_choose():
		menu.start._choose("me", me)
		await _frames()
		if menu.spots.filter(func(q: Dictionary) -> bool: return q.id.begins_with("kit_")).size() != Defs.COMMANDERS[me].get("kit", {}).size():
			without.append(me)
	ok(without.is_empty(), "every piece of every kit has its icon %s" % ", ".join(without))
	menu.start._choose("me", "shepherd")
	await _frames()
	# the two choices
	_key(KEY_TAB)
	await _frames()
	var pictures: Array = menu.spots.filter(func(s: Dictionary) -> bool: return s.id.begins_with("game_"))
	ok(pictures.size() == all.size() + 1 and not menu.spots.any(func(s: Dictionary) -> bool: return s.id == "start"), "Tab: every mission as a picture, and nothing beneath can be pressed")
	play.orders.mouse = pictures[0].r.get_center()
	await _frames()
	ok(all[0].goals[0] in menu.start.said, "its goals show on the one that is pointed at")
	pictures[1].act.call()
	await _frames()
	ok(menu.Settings.start.game == all[1].id and menu.start.open == "", "a press takes it and closes the choice")
	_press("level")
	await _frames()
	_press("level_casual")
	ok(menu.Settings.start.level == "casual" and menu.start.open == "", "the same for how hard")
	_key(KEY_TAB)
	_key(KEY_ESCAPE)
	ok(menu.start.open == "" and menu.page == "start", "Escape closes the choice first")
	menu.start._choose("game", "hunt")
	ok(menu.Settings.start.me == "hunger", "the hunt brings the commander it is for")
	menu.start._choose("me", "marshal")
	ok(menu.Settings.start.game == "freight", "and another commander leaves it")
	menu.start._choose("level", "hard")
	menu.start._choose("game", "freight")
	play.orders.mouse = Vector2(-9, -9)
	await _frames()
	# what is shown is there
	var none: Array = []
	for me: String in Prepare.to_choose():
		var c: Dictionary = Defs.COMMANDERS[me]
		if Brush.tex("people/" + me) == null or Brush.tex("people/dye/" + me) == null:
			none.append(me)
		for p: String in c.powers:
			if Brush.tex("icons/" + Defs.POWERS[p].icon) == null or Brush.tex("clips/" + p) == null:
				none.append(p)
	ok(none.is_empty(), "every power has its icon and its clip, every commander his portrait %s" % ", ".join(none))
	await _tree()
	menu.Settings.won = {}
	menu.Settings.win("freight", "hard")
	menu.Settings.win("freight", "casual")
	ok(menu.Settings.won.freight == "hard", "the hardest victory is remembered")
	# one figure alive, and the land behind not drawn
	menu.start._choose("me", "gardener")
	menu.start._came = -9999
	await _frames()
	ok(root.disable_3d and menu.start._person != null and menu.start._who == "gardener", "the Gardener stands there alive, and the land is not drawn behind")
	menu.start._choose("me", "gardener")
	ok(menu.start._person.play.current_animation == "chosen", "picked again she answers")
	menu.turn("")
	ok(not root.disable_3d and menu.start._person == null, "the page is closed: nobody stands there, and the land is back")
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
		await _frames()
		ok(menu.page == "start" and menu.spots.any(func(s: Dictionary) -> bool: return s.id == "tree"), "which opens them")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _tree() -> void:
	var tree: RefCounted = menu.start.tree
	var p: GDScript = tree.profile
	menu.start._choose("me", "marshal")
	play.orders.mouse = Vector2(-9, -9)
	await _frames()
	ok(not menu.spots.any(func(s: Dictionary) -> bool: return s.id.begins_with("node_")), "small, the tree is only pressed as a whole")
	_press("tree")
	await _frames()
	var spots: Array = menu.spots.filter(func(s: Dictionary) -> bool: return s.id.begins_with("node_"))
	ok(tree.whole and spots.size() == tree.of("marshal").size() and not menu.spots.any(func(s: Dictionary) -> bool: return s.id == "start"), "a press opens all %d nodes, and nothing beneath can be pressed" % spots.size())
	var mute: Array = []
	for s: Dictionary in spots:
		play.orders.mouse = s.r.get_center()
		await process_frame
		play._process(0.05)
		await process_frame
		if not tree.nodes[s.id.trim_prefix("node_")].name in menu.start.said and s.id != "node_m_heart":
			mute.append(s.id)
	ok(mute.is_empty(), "each says what it is when pointed at %s" % ", ".join(mute))
	p.clear("marshal")
	var can: Array = tree.of("marshal").filter(func(n: String) -> bool: return not p.has("marshal", n) and p.why_not("marshal", n) == "")
	ok(not can.is_empty(), "something can be taken at the start")
	_press("node_" + can[0])
	ok(p.has("marshal", can[0]), "a click takes it")
	for s: Dictionary in spots:
		if s.id == "node_" + can[0]:
			s.alt.call()
	ok(not p.has("marshal", can[0]), "the right button gives it back")
	# wheel and drag
	var at := Vector2(400, 300)
	var under: Vector2 = (at - tree._mid) / tree._step
	_mouse(MOUSE_BUTTON_WHEEL_UP, true, at)
	await _frames()
	ok(tree.zoom > 1.0 and ((at - tree._mid) / tree._step).distance_to(under) < 0.05, "the wheel zooms, and what is under the pointer stays there")
	var had: Array = tree.of("marshal").filter(func(n: String) -> bool: return p.has("marshal", n))
	var from: Vector2 = tree.at(can[0])
	var mid: Vector2 = tree._mid
	_mouse(MOUSE_BUTTON_LEFT, true, from)
	for i in 4:
		var e := InputEventMouseMotion.new()
		e.button_mask = MOUSE_BUTTON_MASK_LEFT
		e.relative = Vector2(5, 3)
		e.position = from + e.relative * (i + 1)
		play.orders._unhandled_input(e)
	_mouse(MOUSE_BUTTON_LEFT, false, from + Vector2(20, 12))
	await _frames()
	ok(tree._mid.distance_to(mid + Vector2(20, 12)) < 1.5 and tree.of("marshal").filter(func(n: String) -> bool: return p.has("marshal", n)) == had, "a drag moves the tree and takes nothing")
	# keys
	_key(KEY_D)
	_key(KEY_W)
	await _frames()
	ok(menu.start.focus.begins_with("node_") and menu.start.focus != "node_m_heart", "W A S D go from node to node")
	_key(KEY_ESCAPE)
	ok(not tree.whole and menu.page == "start", "Escape closes the tree first")
	# mastery, in a tree that stands in
	var some: RefCounted = load("res://tools/hud/some_tree.gd").new("marshal")
	menu.start.tree = load("res://view/hud/tree.gd").new(menu.start, some.nodes, some)
	menu.start.tree.open(true)
	for id: String in ["p1", "n10", "n12"]:
		some.take("marshal", id)
	await _frames()
	_press("node_m1")
	play.orders.shift = true
	_press("node_m1")
	play.orders.shift = false
	await _frames()
	ok(some.count("marshal", "m1") == 11 and "11/30" in menu.start.said, "a click lays one point of mastery, with Shift ten")
	menu.start.tree = tree
	menu.start._choose("me", "shepherd")


func _mouse(which: MouseButton, down: bool, at: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = which
	e.pressed = down
	e.position = at
	play.orders._unhandled_input(e)


func _press(id: String) -> void:
	for s: Dictionary in menu.spots.duplicate():
		if s.id == id:
			s.act.call()


func _key(code: Key) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = true
	play.orders._unhandled_input(e)


func _frames() -> void:
	for i in 3:
		play._process(0.05)
		await process_frame
