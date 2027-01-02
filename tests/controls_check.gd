extends SceneTree
## godot --headless --path . -s tests/controls_check.gd [-- size=1280x720 part=marshal|army|beasts|plants]
## Plays the sandbox with real mouse and key events, as a person would, at two window sizes. The board stands still
## between the steps of the check, so that nothing depends on the speed of the machine.

const Defs := preload("res://sim/defs.gd")
var bad := 0
var board: Node
var play: Node
var world: RefCounted
var sel: RefCounted
var hud: CanvasLayer


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	play = board.play
	edge_of_screen()
	var sizes := ["1280x720", "2560x1440"]
	var parts := {"marshal": as_marshal, "army": as_marshal_army, "beasts": as_shepherd, "plants": as_gardener}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("size="):
			sizes = [a.substr(5)]
		elif a.begins_with("part="):
			parts = {a.substr(5): parts[a.substr(5)]}
	for s: String in sizes:
		root.size = Vector2i(int(s.get_slice("x", 0)), int(s.get_slice("x", 1)))
		await process_frame
		print("-- ", s)
		ok(Vector2i(hud_view()) == root.size, "the HUD is laid out for the window")
		for p: String in parts:
			await parts[p].call()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func edge_of_screen() -> void:
	var size := Vector2(1600, 900)
	for c: Array in [[Vector2(800, 0), Vector2.UP], [Vector2(800, 899.5), Vector2.DOWN], [Vector2(800, 900), Vector2.DOWN], [Vector2(0, 450), Vector2.LEFT], [Vector2(1600, 450), Vector2.RIGHT], [Vector2(800, 450), Vector2.ZERO]]:
		for full: bool in [false, true]:
			ok(board.cam.edge_way(c[0], size, full) == c[1], "the pointer at %s moves the view %s" % [c[0], c[1]])
	ok(board.cam.edge_way(Vector2(800, -30), size, true) == Vector2.UP and board.cam.edge_way(Vector2(800, 930), size, true) == Vector2.DOWN, "beyond a full screen it still does")
	ok(board.cam.edge_way(Vector2(800, -30), size, false) == Vector2.ZERO, "beyond a window it does not")


func hud_view() -> Vector2:
	return play.hud.view


# --- hands ---

func start(me: String, ore := 5000, oil := 5000) -> void:
	board.setup.merge({"me": me, "ally": "gardener" if me != "gardener" else "marshal", "ore": str(ore), "oil": str(oil)}, true)
	board.open("trains")
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	world = board.world
	sel = play.select
	hud = play.hud
	run(1)
	await frame()


func run(seconds: float) -> void:
	for i in Defs.ticks(seconds):
		world.step()
		play.heard()
	board.units.show_all(world, 1.0, false, 0.05)


## Two frames: the first brings everything up to date, the second has it drawn, so that what can be pressed is where it shows.
func frame() -> void:
	await process_frame
	await process_frame


func button(at: Vector2, which: MouseButton, down: bool, mods := "") -> void:
	var e := InputEventMouseButton.new()
	e.button_index = which
	e.pressed = down
	_mods(e, mods)
	e.position = at
	e.global_position = at
	root.push_input(e, true)


func move(at: Vector2, held := false) -> void:
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if held else 0
	root.push_input(e, true)


func _mods(e: InputEventWithModifiers, mods: String) -> void:
	e.shift_pressed = "shift" in mods
	e.ctrl_pressed = "ctrl" in mods
	e.alt_pressed = "alt" in mods


func click(at: Vector2, mods := "", which := MOUSE_BUTTON_LEFT) -> void:
	move(at)
	button(at, which, true, mods)
	button(at, which, false, mods)
	await frame()


func right(at: Vector2, mods := "") -> void:
	await click(at, mods, MOUSE_BUTTON_RIGHT)


func drag(a: Vector2, b: Vector2, mods := "") -> void:
	move(a)
	button(a, MOUSE_BUTTON_LEFT, true, mods)
	move(a.lerp(b, 0.5), true)
	move(b, true)
	await frame()
	button(b, MOUSE_BUTTON_LEFT, false, mods)
	await frame()


func key(code: Key, mods := "") -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.pressed = down
		_mods(e, mods)
		root.push_input(e, true)
	await frame()


func shift(down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = KEY_SHIFT
	e.pressed = down
	e.shift_pressed = down
	root.push_input(e, true)
	await frame()


func on(p: Vector2) -> Vector2:
	return board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))


func body(u: RefCounted) -> Vector2:
	var b: Vector3 = sel.body(u)
	return Vector2(b.x, b.y)


func look(p: Vector2) -> void:
	play.look(p)
	await frame()


func spot(id: String) -> Vector2:
	for part: Control in hud._parts:
		for s: Dictionary in part.spots:
			if s.id == id:
				return s.r.get_center()
	return Vector2(-1, -1)


func mine(kind: String) -> Array:
	return world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.kind == kind)


func put(kind: String, n: int, at: Vector2, owner := 0) -> Array:
	var out: Array = []
	for i in n:
		out.append(world.spawn(kind, owner, at + Vector2(i * 1.8, 0)))
	return out


func first(u: RefCounted) -> Dictionary:
	return u.orders[0] if not u.orders.is_empty() else {}


## Free ground for a building near a point, on the screen and clear of the HUD.
func room(kind: String, near: Vector2) -> Vector2:
	for i in 500:
		var p: Vector2 = play.orders.snap(kind, near + Vector2.from_angle(i * 2.4) * i * 0.03)
		if world.place_error(0, kind, p) == "" and not hud.solid(on(p)):
			return p
	return Vector2.INF


# --- the marshal: a squad and houses ---

func as_marshal() -> void:
	await start("marshal")
	var hall: RefCounted = sel.halls()[0]
	var home: Vector2 = hall.pos
	world.kill(mine("archer_range")[1], null) # one is enough here
	run(0.1)
	await frame()
	var range_: RefCounted = mine("archer_range")[0]
	ok(sel.ids == [hall.id] and sel.group(1).is_empty(), "a game starts with the hall in hand, the groups are free")
	sel.put(sel.army())
	sel.set_group(1, false, false)
	sel.put(sel.makers())
	sel.set_group(2, false, false)
	var row := mine("archer")
	for u: RefCounted in mine("sapper"):
		world.gone(u)
	for i in row.size():
		row[i].pos = home + Vector2(5 + (i % 6) * 1.6, 6)
		row[i].was = row[i].pos
		row[i].home = row[i].pos
	run(0.3)
	await look(home + Vector2(4, 0))

	# selecting
	await click(body(row[0]))
	ok(sel.ids == [row[0].id], "a click selects an Archer")
	await click(on(home))
	ok(sel.ids == [hall.id], "and the hall")
	await click(body(row[0]))
	await click(body(row[1]), "shift")
	ok(sel.ids.size() == 2, "Shift adds")
	OS.delay_msec(360) # not a double click
	await click(body(row[1]), "shift")
	ok(sel.ids == [row[0].id], "and takes away")
	await drag(body(row[0]) - Vector2(30, 40) * hud.scale_of, body(row[2]) + Vector2(20, 20) * hud.scale_of)
	ok(sel.ids.size() == 3, "a box selects three (%d)" % sel.ids.size())
	await click(body(row[3]), "ctrl")
	ok(sel.ids.size() == 6, "Ctrl+click takes all of a kind on the screen")
	await key(KEY_ESCAPE)
	ok(hud.menu.visible and sel.ids.size() == 6, "Escape with nothing to cancel: the menu, whoever is selected")
	await key(KEY_ESCAPE)
	ok(not hud.menu.visible and sel.ids.size() == 6, "and back")
	await click(on(home))
	OS.delay_msec(360)
	button(body(row[0]), MOUSE_BUTTON_LEFT, true)
	button(body(row[0]), MOUSE_BUTTON_LEFT, false)
	button(body(row[0]), MOUSE_BUTTON_LEFT, true)
	button(body(row[0]), MOUSE_BUTTON_LEFT, false)
	await frame()
	ok(sel.ids.size() == 6, "a double click too")
	move(body(row[5]))
	OS.delay_msec(60)
	await frame()
	ok(sel.hover == row[5].id, "who is under the pointer is known")

	# groups
	await key(KEY_1, "ctrl")
	await click(on(home))
	await key(KEY_3, "ctrl")
	await key(KEY_1)
	ok(sel.ids.size() == 6, "group 1 comes back")
	await click(body(row[0]))
	await key(KEY_3, "shift")
	await key(KEY_3)
	ok(sel.ids.size() == 2 and sel.kinds() == ["archer", "citadel"], "Shift+3 adds to group 3")
	await key(KEY_TAB)
	ok(sel.kind() == "citadel", "Tab goes to the next kind")
	await click(spot("group1"))
	ok(sel.ids.size() == 6, "a group's tab selects it")
	await look(home + Vector2(30, -10))
	OS.delay_msec(420)
	await key(KEY_1)
	await key(KEY_1)
	ok(board.cam.target.distance_to(sel.middle(sel.ids)) < 8.0, "its key twice goes there")
	await look(home + Vector2(30, -10))
	await key(KEY_BACKSPACE)
	ok(board.cam.target.distance_to(home) < 6.0, "Backspace goes to the hall")
	await key(KEY_F1)
	ok(sel.ids.size() == 2 and sel.kinds().size() == 2, "F1 takes the houses that make units")
	# building, whoever is selected
	await key(KEY_1)
	await look(home + Vector2(5, 0))
	await key(KEY_B)
	ok(spot("archer_range").x > 0.0 and spot("drill_yard").x > 0.0 and spot("ore_drill").x > 0.0 and sel.ids.size() == 6, "B: all the houses, and whoever is selected stays so")
	await key(KEY_B)
	ok(spot("archer_range").x < 0.0 and sel.ids.size() == 6, "B again: away with them")
	await key(KEY_B)
	await key(KEY_ESCAPE)
	ok(spot("archer_range").x < 0.0 and sel.ids.size() == 6, "Escape: away with them")
	await key(KEY_M)
	ok(play.orders.aim.get("t", "") == "move" and spot("move").x < 0.0, "Move has a key and no cell")
	await key(KEY_P)
	ok(play.orders.aim.get("t", "") == "patrol", "Patrol too")
	await key(KEY_ESCAPE)
	await key(KEY_B)
	await key(KEY_E)
	ok(play.orders.aim.get("k", "") == "counting_house", "E takes a War College in hand")
	move(on(home))
	await frame()
	await click(on(home))
	ok(hud.over.said == "Cannot build there" and not play.orders.aim.is_empty(), "on the hall it says why not, and stays in hand")
	var ore: float = world.players[0].ore
	var at := room("counting_house", home + Vector2(4, -8))
	await click(on(at))
	ok(mine("counting_house").size() == 1 and world.players[0].ore < ore, "a click on free ground and it rises")
	ok(sel.ids.size() == 6 and play.card.page == "build", "the menu stays open, and the same are selected")
	await key(KEY_E)
	await key(KEY_ESCAPE)
	ok(play.orders.aim.is_empty() and play.card.page == "build", "Escape puts away what is in hand")
	await key(KEY_A)
	ok(play.orders.aim.get("k", "") == "archer_range", "A is the Archery Hall, not Attack, while the menu is open")
	await key(KEY_ESCAPE)
	await click(spot("archer_range"))
	ok(play.orders.aim.get("k", "") == "archer_range", "the same with the mouse on the card")
	for i in 2:
		var p := room("archer_range", home + Vector2(-2 + i * 8, 9))
		await click(on(p), "shift")
	ok(mine("archer_range").size() == 3 and not play.orders.aim.is_empty(), "with Shift one after the other")
	await shift(false)
	ok(play.orders.aim.is_empty(), "until the key goes up")
	await key(KEY_ESCAPE)
	ok(play.card.page == "" and sel.ids.size() == 6, "Escape again closes the menu")
	await key(KEY_B)
	await click(hud.build.button().get_center())
	ok(play.card.page == "" and spot("ore_drill").x < 0.0 and sel.ids.size() == 6, "a press on the button closes it too")
	await click(hud.build.button().get_center())
	var grid: Array = play.card.squares()
	ok(play.card.page == "build" and grid[0].id == "ore_drill" and grid[1].id == "oil_pump" and grid[11].k == "Escape" and hud.card_box.has_point(spot("ore_drill")), "and opens it: the houses in the grid, drill and pump first, the way back last")
	var there: Rect2 = hud.build.button()
	ok(there.end.y < hud.card_box.position.y and not hud.map_box.grow(hud.px(60)).intersects(there), "its button stands over the grid and nowhere near the map")
	await click(hud.map_box.get_center())
	ok(play.card.page == "build", "a press on the map leaves it open")
	await look(home + Vector2(5, 0))
	await click(Vector2(hud.view.x * 0.5, 2))
	ok(play.card.page == "", "a press elsewhere closes it")
	await key(KEY_1)
	run(26)
	ok(world.has_built(0, "counting_house"), "it stands, and nobody had to help")

	# drills on ore
	var patches: Array = world._ore_near(home)
	patches.sort_custom(func(x: RefCounted, y: RefCounted) -> bool: return x.pos.y < y.pos.y)
	var three: Array = patches.slice(2, 5)
	for b: RefCounted in mine("ore_drill"):
		if three.any(func(t: RefCounted) -> bool: return t.id == b.patch):
			world.kill(b, null)
	run(0.2)
	world.players[0].ore = 130.0
	await look(three[1].pos)
	await key(KEY_B)
	await key(KEY_D)
	ok(play.orders.drill_in_hand(), "B, D: a drill in hand")
	ok(three.any(func(t: RefCounted) -> bool: return t.pos == play.orders.snap("ore_drill", three[1].pos + Vector2(2.5, 0.4))), "it goes to the nearest free patch")
	await drag(on(three[0].pos), on(three[2].pos))
	ok(world.players[0].plans.size() == 2 and world.players[0].ore < 100.0, "dragged over three patches: one is paid, two wait (%d)" % world.players[0].plans.size())
	ok(play.orders.aim.is_empty(), "and the hand is empty")
	var held_: Array = world.players[0].plans.duplicate()
	hud.stale()
	await frame()
	ok(play.card.by_key("D").badge == "2", "the drill's square says how many wait")
	await right(spot("ore_drill"))
	ok(world.players[0].plans.is_empty() and play.card.page == "build", "the right button on it calls them off")
	world.players[0].plans = held_
	await key(KEY_ESCAPE)
	world.players[0].ore = 900.0
	run(16)
	ok(three.all(func(t: RefCounted) -> bool: return t.tag == "drilled") and world.players[0].plans.is_empty(), "with the ore they come")

	# making units
	await look(range_.pos)
	await click(on(range_.pos))
	ok(sel.ids == [range_.id], "the Archery Hall is selected")
	var college: RefCounted = mine("counting_house")[0]
	college.built = 0.99
	college.stunned = true
	world.recount()
	await frame()
	await key(KEY_G)
	college.built = 1.0
	college.stunned = false
	ok(hud.over.said == "Needs War College" and range_.queue.is_empty(), "what is locked says what it needs")
	await right(on(range_.pos + Vector2(3, 4)))
	ok(range_.rally.distance_to(range_.pos + Vector2(3, 4)) < 0.3, "a right click sets the rally point")
	await key(KEY_A)
	ok(range_.queue.size() == 1, "A: one Archer in the queue")
	await key(KEY_A)
	run(18.5)
	ok(mine("archer").size() == 8 and range_.queue.is_empty(), "two stand, and no more are made than were ordered")
	ok(mine("archer")[7].pos.distance_to(range_.rally) < 3.0, "at the rally point")
	await key(KEY_D, "shift")
	ok(range_.queue.size() == 5 and range_.queue[4].k == "sapper", "Shift+D: five Sappers")
	await key(KEY_A)
	ok(hud.over.said == "Queue is full" and range_.queue.size() == 5, "a sixth finds no room")
	await key(KEY_ESCAPE)
	ok(range_.queue.size() == 4, "Escape takes out the last")
	var oil: float = world.players[0].gas
	await click(spot("q%d_3" % range_.id))
	ok(range_.queue.size() == 4, "a press on the queue does nothing")
	await click(spot("cancel"))
	ok(range_.queue.size() == 3 and world.players[0].gas > oil, "one on the last cell of the grid takes the next one out, paid back")
	await key(KEY_ESCAPE)
	ok(range_.queue.size() == 2, "and so on")
	await right(body(mine("archer")[7]))
	ok(range_.rally_u == mine("archer")[7].id, "a right click on a unit: new ones join it")
	var ore_: RefCounted = world.units.filter(func(u: RefCounted) -> bool: return u.d.get("resource", "") == "ore")[0]
	play.orders.smart(ore_, ore_.pos)
	ok(range_.rally_u == 0 and range_.rally == ore_.pos, "on ore: only a place")
	play.orders.smart(range_, range_.pos)
	ok(range_.rally == Vector2.INF, "on the house itself: nowhere")
	var locker: RefCounted = mine("counting_house")[0]
	run(0.5)
	await look(locker.pos)
	await click(on(locker.pos))
	ok(spot("stim").x < 0.0 and spot("h_attack").x > 0.0, "the War College teaches what all have")
	sel.put([mine("archer")[0].id])
	await frame()
	ok(play.card.squares()[8].get("id", "") == "stim" and play.card.squares()[9].get("id", "") == "long_coats", "what only Archers learn is in their bottom row")
	ok(play.card.squares().filter(func(q: Dictionary) -> bool: return q.get("name", "") == "Stim").size() == 1, "and Stim is there once")
	await click(spot("stim"))
	await frame()
	ok(locker.queue.size() == 1 and world.players[0].busy_ups.has("stim"), "a click there and the War College learns it")
	ok(play.card.squares()[8].err == "Being researched" and play.card.squares()[8].has("cd"), "the cell tells how far it is")
	world.players[0].ups["stim"] = 1
	world.command(0, {"c": "cancel", "b": locker.id, "i": -1})
	await frame()
	ok(play.card.squares()[8].get("id", "") != "stim" and play.card.squares().any(func(q: Dictionary) -> bool: return q.get("name", "") == "Stim" and q.has("energy")), "known: the cell goes, and the ability is there")
	world.players[0].ups.erase("stim")

	# a hall's own ability, the powers, the menu
	hall.energy = 100.0
	await key(KEY_BACKSPACE)
	await click(on(home))
	await key(KEY_C)
	await click(hud.minimap.at(Vector2(66, 57)))
	run(0.5)
	ok(hall.energy < 55.0 and world.seen_at(Vector2(66, 57)), "a scan is aimed on the minimap")
	world.players[0].power_at["p_standard"] = world.tick + 400
	await frame()
	await click(spot("p_standard"))
	ok(play.orders.aim.is_empty() and hud.over.said == "Not ready yet", "a power that is not ready says so")
	world.players[0].power_at["p_standard"] = 0
	await frame()
	await click(spot("p_standard"))
	ok(play.orders.aim.get("k", "") == "p_standard", "one that is ready is aimed")
	await click(on(home + Vector2(4, 0)))
	ok(world.players[0].power_at["p_standard"] > world.tick, "and used")
	await key(KEY_F10)
	ok(play.paused and hud.menu.visible, "F10 opens the menu and stops the game")
	await click(spot("resume"))
	ok(not play.paused and not hud.menu.visible, "Resume goes on")
	var mini: Control = hud.minimap
	var seen: Image = mini._ground.texture.get_image()
	var dark := 0
	for y in range(0, seen.get_height(), 4):
		for x in range(0, seen.get_width(), 4):
			dark += 1 if seen.get_pixel(x, y).get_luminance() < 0.12 else 0
	ok(dark == 0, "nothing of the land is black on the minimap")
	ok(hud.map_box.encloses(mini.land) and hud.map_box.size.x == hud.map_box.size.y, "it lies in a square")
	await click(hud.minimap.at(Vector2(80, 50)))
	ok(board.cam.target.distance_to(Vector2(80, 51)) < 1.5, "a press on the minimap looks there")


# --- the marshal's army ---

func as_marshal_army() -> void:
	await start("marshal")
	var home: Vector2 = sel.halls()[0].pos
	for id: int in sel.army():
		world.gone(world.unit(id))
	for u: RefCounted in mine("archer_range") + mine("motor_pool"): # room to walk
		world.kill(u, null)
	run(0.1)
	var at := home + Vector2(8, -2)
	world.players[0].ups["stim"] = 1
	var us := put("archer", 5, at) + put("sapper", 2, at + Vector2(0, 2)) + put("marksman", 2, at + Vector2(5, 2))
	run(0.3)
	await look(at + Vector2(4, 0))
	await key(KEY_F2)
	ok(sel.ids.size() == 9, "F2 takes the army, no workers")
	ok(sel.kind() == "marksman" and spot("nuke").x > 0, "the card is the Marksman's")
	await right(on(at + Vector2(4, -4)))
	ok(us.all(func(u: RefCounted) -> bool: return first(u).get("t", "") == "move"), "a right click on the ground: they walk")
	ok(not play.marks.spots.is_empty(), "with a marker")
	await key(KEY_S)
	ok(us.all(func(u: RefCounted) -> bool: return u.orders.is_empty()), "S stops them")
	await key(KEY_A)
	await click(on(at + Vector2(6, -3)))
	ok(us.all(func(u: RefCounted) -> bool: return first(u).get("t", "") == "amove"), "A and a click: they attack on the way")
	await right(on(at + Vector2(8, 3)), "shift")
	await right(on(at + Vector2(0, 5)), "shift")
	ok(us.all(func(u: RefCounted) -> bool: return u.orders.size() == 3), "Shift queues two more")

	# empty ground lets go of everybody
	var bare := on(at + Vector2(-6, 7))
	ok(sel.at(bare) == null and not hud.solid(bare), "there is bare ground to click")
	await click(bare, "shift")
	ok(sel.ids.size() == 9, "Shift and a click on bare ground keeps them")
	await click(bare)
	ok(sel.ids.is_empty(), "a click alone lets them go")
	sel.put(sel.ids_of(us))
	await drag(bare, bare + Vector2(20, 14) * hud.scale_of)
	ok(sel.ids.is_empty(), "and so does a box round nobody")
	sel.put(sel.ids_of(us))

	# over the lake, where only flyers go
	var lake := Vector2.INF
	for i in board.ground.cells.size():
		var q := Vector2(i % board.ground.size.x + 0.5, i / board.ground.size.x + 0.5)
		if [-3, 0, 3].all(func(d: int) -> bool: return board.ground.height_at(q + Vector2(d, 0)) == board.ground.deep and board.ground.height_at(q + Vector2(0, d)) == board.ground.deep):
			lake = q
			if q.x > 20 and q.y > 20:
				break
	var hawk: RefCounted = put("skyhawk", 1, lake + Vector2(-2, 0))[0]
	run(0.1)
	sel.put([hawk.id])
	await look(lake)
	var wet := Vector3(lake.x, board.ground.over, lake.y)
	await right(board.cam.unproject_position(wet))
	ok(first(hawk).get("t", "") == "move" and hawk.orders[0].p.distance_to(lake) < 0.2, "a flyer is sent where one points on the water, not at its bed")
	var mark: Dictionary = play.marks.spots[-1]
	ok(mark.air and play.marks._at(mark.p).y > wet.y, "and the marker lies on the water, with one in the air")
	world.gone(hawk)
	sel.put(sel.ids_of(us))
	await look(at + Vector2(4, 0))
	await key(KEY_P)
	await click(on(at + Vector2(3, 4)))
	ok(first(us[0]).get("t", "") == "patrol", "P patrols")
	await key(KEY_H)
	ok(first(us[0]).get("t", "") == "hold", "H holds")
	await key(KEY_M)
	await right(on(at))
	ok(play.orders.aim.is_empty() and first(us[0]).get("t", "") == "hold", "a right click drops what was aimed and orders nothing")
	await key(KEY_A)
	await shift(true)
	await click(on(at), "shift")
	await click(on(at + Vector2(3, 0)), "shift")
	ok(not play.orders.aim.is_empty(), "with Shift the target stays")
	await shift(false)
	ok(play.orders.aim.is_empty(), "until the key goes up")
	await right(hud.minimap.at(Vector2(40, 80)))
	ok(first(us[0]).get("t", "") == "move" and first(us[0]).p.distance_to(Vector2(40, 80)) < 5.0, "a right click on the minimap sends them")
	await key(KEY_A)
	await click(hud.minimap.at(Vector2(44, 80)))
	ok(first(us[0]).get("t", "") == "amove" and first(us[0]).p.distance_to(Vector2(44, 80)) < 5.0, "and A with a click there")
	await key(KEY_S)

	# subgroups and abilities
	var hp: float = us[0].hp
	await key(KEY_TAB)
	ok(sel.kind() == "sapper", "Tab: the Sappers")
	await key(KEY_T)
	run(0.2)
	ok(us[0].buff("stim") and us[5].buff("stim") and us[0].hp < hp, "T stims Sappers and Archers")
	await key(KEY_TAB, "shift")
	var foe: RefCounted = put("brute", 1, at + Vector2(12, 0), 2)[0]
	foe.hp_max = 5000.0
	foe.hp = 5000.0
	run(0.4)
	ok(play.card.by_key("F").get("id", "") == "veil" and spot("cloak").x < 0.0, "instead of an ability nobody has learned stands its upgrade")
	await key(KEY_F)
	ok(hud.over.said == "Needs War College", "which says what it lacks")
	await key(KEY_R)
	await click(on(at + Vector2(2, -5)))
	ok(hud.over.said == "Needs a target", "a shot needs a target")
	await click(body(foe))
	run(0.1)
	ok(us.any(func(u: RefCounted) -> bool: return u.kind == "marksman" and (u.channel.get("a", "") == "snipe" or first(u).get("a", "") == "snipe")), "R and a click on him: a Marksman aims")
	await right(body(foe))
	ok(us.slice(0, 7).all(func(u: RefCounted) -> bool: return first(u).get("u", 0) == foe.id), "a right click on an enemy: they attack him")
	sel.put([])
	await click(body(foe))
	ok(sel.ids == [foe.id] and play.card.squares().all(func(s: Dictionary) -> bool: return s.is_empty()), "an enemy can be looked at, not commanded")
	foe.hp = 0.0
	run(0.1)
	await frame()
	ok(sel.ids.is_empty(), "who dies leaves the selection")

	# carrying
	var ship: RefCounted = put("ambulance", 1, at + Vector2(9, 5))[0]
	run(0.1)
	sel.put(sel.ids_of(us.slice(0, 3)))
	await frame()
	await right(body(ship))
	ok(first(us[0]).get("t", "") == "board", "a right click on an Ambulance: they board")
	run(6)
	await frame()
	ok(ship.cargo.size() == 3 and sel.ids.is_empty(), "three are in, and out of the selection")
	await click(body(ship))
	ok(spot("in%d" % ship.cargo[0]).x > 0.0, "the stroke shows who is in")
	await key(KEY_D)
	await click(on(at))
	run(6)
	ok(ship.cargo.is_empty(), "D and a click: all get out")

	ok(spot("load").x < 0.0, "Load has no cell: a right click does it")

	# an attack walk with one among them who has no weapon, though he leads the card; and one of such alone
	sel.put(sel.ids_of(us.slice(0, 3)) + [ship.id])
	await frame()
	ok(sel.kind() == "ambulance" and spot("amove").x > 0.0, "the Ambulance leads the card, and Attack is there for the others")
	await key(KEY_A)
	play.pointer.update(null)
	ok(play.orders.aim.get("t", "") == "amove" and play.pointer.shape == "aim_red", "A aims, in red, as some can shoot")
	await click(on(at + Vector2(-3, 2)))
	ok(first(us[0]).get("t", "") == "amove" and first(ship).get("t", "") == "amove", "all go, the Archers and the Ambulance")
	run(4)
	ok(ship.pos.distance_to(at + Vector2(-3, 2)) < 4.0, "and it comes along")
	sel.put([ship.id])
	await key(KEY_A)
	play.pointer.update(null)
	ok(play.orders.aim.get("t", "") == "amove" and play.pointer.shape == "aim_green", "alone its attack walk is a walk, and green")
	await click(on(at + Vector2(3, 2)))
	ok(first(ship).get("t", "") == "amove" and play.marks.spots[-1].col == play.marks.GO, "and so is the mark on the land")

	# a house that rises has its ring on the land, as every other
	var rising: RefCounted = put("archer_range", 1, at + Vector2(-8, 6))[0]
	rising.built = 0.1
	sel.put([rising.id])
	for i in 4:
		await frame()
	var body_y: float = board.units.by_id[rising.id].n.position.y if board.units.by_id.has(rising.id) else -9.0
	ok(play.marks.ringed_at(rising).y >= board.ground.height_at(rising.pos) and body_y < board.ground.height_at(rising.pos), "a rising house is ringed on the land, though it is still under it")
	rising.hp = 0.0
	run(0.2)

	# alarms
	await look(home + Vector2(50, -40))
	us[8].hit_tick = world.tick + 1
	run(0.5)
	ok(hud.over.news.any(func(n: Dictionary) -> bool: return "under attack" in n.s), "an attack out of sight is called out")
	await key(KEY_SPACE)
	ok(board.cam.target.distance_to(us[8].pos) < 7.0, "Space goes there")

	# the camera
	board.cam.set_process(true)
	var was: Vector2 = board.cam.target
	var e := InputEventKey.new()
	e.keycode = KEY_RIGHT
	e.physical_keycode = KEY_RIGHT
	e.pressed = true
	Input.parse_input_event(e)
	for i in 8:
		await process_frame
	e = e.duplicate()
	e.pressed = false
	Input.parse_input_event(e)
	await frame()
	ok(board.cam.target.x > was.x, "arrows still move the camera")
	var want: float = board.cam.want
	button(on(board.cam.target), MOUSE_BUTTON_WHEEL_UP, true)
	ok(board.cam.want < want, "and the wheel zooms")
	want = board.cam.want
	var two := InputEventPanGesture.new()
	two.position = on(board.cam.target)
	two.delta = Vector2(0, 3)
	root.push_input(two, true)
	ok(board.cam.want > want, "two fingers on a trackpad too")
	want = board.cam.want
	var pinch := InputEventMagnifyGesture.new()
	pinch.position = two.position
	pinch.factor = 1.3
	root.push_input(pinch, true)
	ok(board.cam.want < want, "and a pinch")
	was = board.cam.target
	button(Vector2(300, 200), MOUSE_BUTTON_MIDDLE, true)
	var m := InputEventMouseMotion.new()
	m.position = Vector2(340, 200)
	m.relative = Vector2(40, 0)
	root.push_input(m, true)
	button(Vector2(340, 200), MOUSE_BUTTON_MIDDLE, false)
	ok(board.cam.target.x < was.x, "and a middle drag pulls it")
	board.cam.usual()
	board.cam.set_process(false)


# --- larvae ---

func as_shepherd() -> void:
	await start("shepherd")
	var den: RefCounted = sel.halls()[0]
	for id: int in sel.army():
		world.gone(world.unit(id))
	run(0.5)
	await look(den.pos)
	await click(on(den.pos))
	await key(KEY_S)
	ok(play.card.page == "larvae", "S: the larvae")
	var n: int = den.larvae
	await key(KEY_Z)
	ok(den.larvae == n - 1 and den.queue.size() == 1, "Z: one larva, a pair of wolves")
	await key(KEY_Z, "shift")
	ok(den.larvae == 0 and den.queue.size() == n, "Shift+Z: the other larvae too")
	run(20)
	ok(mine("wolf").size() >= 2, "they hatch")
	await frame()
	await key(KEY_F2)
	ok(sel.kinds() == ["wolf"], "F2 takes the wolves")
	await key(KEY_B)
	await key(KEY_V)
	await click(on(room("bone_altar", den.pos + Vector2(0, 7))))
	await key(KEY_ESCAPE)
	ok(mine("bone_altar").size() == 2, "B, V and a click: a Bone Altar more")


# --- growing plants in a field ---

func as_gardener() -> void:
	await start("gardener")
	var home: Vector2 = sel.halls()[0].pos
	for id: int in sel.army():
		world.gone(world.unit(id))
	var bud: RefCounted = world.spawn("glass_bud", 0, world.near_free(home + Vector2(17, 2)))
	run(2.5)
	await look(bud.pos)
	sel.put([]) # on their card W is the Bulb Ward
	await key(KEY_W)
	ok(sel.ids.size() == 2 and sel.kind() == "bower", "W takes all Bowers")
	await key(KEY_Z)
	ok(play.orders.aim.get("t", "") == "warp", "Z takes a Thornblade in hand")
	await click(on(bud.pos + Vector2(2, -9)), "shift")
	ok(hud.over.said == "Must be in a field", "outside a field it says so")
	await click(on(bud.pos + Vector2(3, 1)), "shift")
	await click(on(bud.pos + Vector2(3, 3)), "shift")
	ok(mine("thornblade").size() == 2, "with Shift two grow")
	await click(on(bud.pos + Vector2(3, 5)), "shift")
	ok(hud.over.said == "No Bower is ready", "the third has to wait")
	await shift(false)
	ok(play.orders.aim.is_empty(), "and the key lets go")
	run(60)
	ok(world.warps_ready(0) == 2, "both are ready again")
