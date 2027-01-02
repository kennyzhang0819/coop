extends SceneTree
## Last Stand's screen: hero, four skills, the tree at the lower right, clock, gates; keys and clicks.
## godot --headless --path . -s tests/stand_hud_check.gd

const Brush := preload("res://view/hud/brush.gd")
const Keys := preload("res://view/keys.gd")
var bad := 0
var play: Node
var stand: Control


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += int(not yes)


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.mode = "stand"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	play = board.play
	var w: RefCounted = board.world
	stand = play.hunt
	w.players[0].ore = 150.0
	for i in 10:
		w.step()
	var hud: CanvasLayer = play.hud
	var wrong: Array = []
	for size: Vector2i in [Vector2i(1280, 720), Vector2i(1728, 1117), Vector2i(2560, 1080), Vector2i(1024, 768)]:
		root.size = size
		await _frames()
		var all: Array = [] # what can be pressed
		for part: Control in stand.parts:
			all.append_array(part.spots)
		for i in all.size():
			if not Rect2(Vector2.ZERO, Vector2(size)).grow(1.0).encloses(all[i].r) or all[i].r.intersects(hud.map_box):
				wrong.append("%s %s" % [size, all[i].id])
			for j in i:
				if "nature" in [all[i].id, all[j].id]: # it lies on his picture
					continue
				if all[i].r.grow(-2.0).intersects(all[j].r) and not (all[i].id.begins_with("node_") and all[j].id.begins_with("node_") and all[i].r.grow(-3.0).intersects(all[j].r) == false):
					wrong.append("%s %s on %s" % [size, all[i].id, all[j].id])
	ok(wrong.is_empty(), "everything on the screen, and nothing on anything else %s" % ", ".join(wrong.slice(0, 5)))
	root.size = Vector2i(1280, 720)
	await _frames()
	var m: RefCounted = w.mission
	ok(["q", "w", "e", "r", "hero"].all(func(k: String) -> bool: return stand.bar.spots.any(func(s: Dictionary) -> bool: return s.id == k)), "the hero and his four skills")
	ok(stand.tree.spots.filter(func(s: Dictionary) -> bool: return s.id.begins_with("node_")).size() == m.tree(w).size(), "every node of his tree")
	ok(m.tree(w).all(func(n: Dictionary) -> bool: return Brush.tex("icons/" + n.icon) != null and stand.tree.tip(n).name != ""), "each has its picture and says what it is")
	ok(stand.top.spots.filter(func(s: Dictionary) -> bool: return s.id.begins_with("defence_")).size() == 4, "three gates and the keep")
	ok(not hud.goals.visible and not hud.card.visible and hud.powers().is_empty() and hud.stock().is_empty(), "and nothing of the other screen")
	# buying
	var ore: float = w.players[0].ore
	_press(stand.tree, "node_e1")
	ok(m.taken.has("e1") and w.players[0].ore < ore, "one click buys what is lit")
	_press(stand.tree, "node_r3a")
	ok(not m.taken.has("r3a") and hud.over.said != "", "and says why it cannot the rest: " + hud.over.said)
	w.players[0].ore = 900.0
	_key(KEY_W, true)
	_key(KEY_W, true)
	ok(m.taken.has("w1") and not m.taken.has("w2"), "a double press buys one step")
	OS.delay_msec(260)
	_key(KEY_W, true)
	ok(m.taken.has("w2"), "Ctrl+W buys the next step of W")
	OS.delay_msec(260)
	_key(KEY_W, true, true)
	ok(m.taken.has("w3b") and not m.taken.has("w3a"), "at the fork Ctrl+Shift takes the right one")
	ok(m.tree(w).filter(func(n: Dictionary) -> bool: return n.id == "w3a")[0].state == "shut", "and the other is shut")
	_key(KEY_F, true)
	ok(m.taken.has("h1"), "Ctrl+F the next of his own")
	# casting
	play.orders.mouse = Vector2(700, 300)
	_key(KEY_Q)
	ok(stand.arm.get("skill", "") == "q" and m.next.q <= w.tick, "Q takes it in hand, and no more")
	_key(KEY_Q)
	ok(stand.arm.is_empty(), "Q again puts it away")
	_key(KEY_Q)
	_click(MOUSE_BUTTON_RIGHT, Vector2(700, 300))
	ok(stand.arm.is_empty() and m.next.q <= w.tick, "so does the right button")
	_key(KEY_Q)
	_click(MOUSE_BUTTON_LEFT, Vector2(700, 300))
	ok(stand.arm.is_empty() and m.next.q > w.tick, "a left click casts it")
	# the view
	stand._process(0.05)
	ok(stand.follows and Keys.fixed, "the view goes with him, and the edge of the screen leaves it alone")
	_key(KEY_F)
	ok(not stand.follows, "F lets it go")
	stand.top.struck(1, true, Vector2(w.size) * Vector2(0.95, 0.5))
	await _frames()
	ok(stand.top.spots.any(func(s: Dictionary) -> bool: return s.id.begins_with("arrow_")), "an arrow to what breaks off the screen")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _press(part: Control, id: String) -> void:
	for s: Dictionary in part.spots.duplicate():
		if s.id == id:
			s.act.call()


func _key(code: Key, ctrl := false, shift := false) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = true
	e.ctrl_pressed = ctrl
	e.shift_pressed = shift
	stand.takes(e)


func _click(which: MouseButton, at: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = which
	e.pressed = true
	e.position = at
	stand.takes(e)


func _frames() -> void:
	for i in 3:
		stand._process(0.05)
		play._process(0.05)
		await process_frame
