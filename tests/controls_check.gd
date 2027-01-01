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
	root.add_child(board)
	await process_frame
	play = board.play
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


# --- the marshal: workers and houses ---

func as_marshal() -> void:
	await start("marshal")
	var hall: RefCounted = sel.halls()[0]
	var home: Vector2 = hall.pos
	ok(sel.ids == [hall.id], "a game starts with the hall selected")
	var man: RefCounted = mine("mechanic")[0]
	for m: RefCounted in mine("mechanic"):
		world.command(0, {"c": "order", "units": [m.id], "o": {"t": "stop"}})
	var row := mine("mechanic")
	for i in row.size():
		row[i].pos = home + Vector2(5 + (i % 6) * 1.6, 2 + i / 6 * 1.8)
		row[i].was = row[i].pos
		row[i].home = row[i].pos
	run(0.3)
	await look(home + Vector2(4, 0))

	# selecting
	await click(body(man))
	ok(sel.ids == [man.id], "a click selects a worker")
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
	ok(sel.ids.size() == 12, "Ctrl+click takes all of a kind on the screen")
	await key(KEY_ESCAPE)
	ok(not hud.menu.visible, "Escape opens no menu in the middle of play")
	await click(on(home))
	OS.delay_msec(360)
	button(body(row[0]), MOUSE_BUTTON_LEFT, true)
	button(body(row[0]), MOUSE_BUTTON_LEFT, false)
	button(body(row[0]), MOUSE_BUTTON_LEFT, true)
	button(body(row[0]), MOUSE_BUTTON_LEFT, false)
	await frame()
	ok(sel.ids.size() == 12, "a double click too")
	move(body(row[5]))
	OS.delay_msec(60)
	await frame()
	ok(sel.hover == row[5].id, "who is under the pointer is known")

	# groups
	await key(KEY_1, "ctrl")
	await click(on(home))
	await key(KEY_2, "ctrl")
	await key(KEY_1)
	ok(sel.ids.size() == 12, "group 1 comes back")
	await click(body(row[0]))
	await key(KEY_2, "shift")
	await key(KEY_2)
	ok(sel.ids.size() == 2 and sel.kinds() == ["mechanic", "citadel"], "Shift+2 adds to group 2")
	await key(KEY_TAB)
	ok(sel.kind() == "citadel", "Tab goes to the next kind")
	await click(spot("group1"))
	ok(sel.ids.size() == 12, "a group's tab selects it")
	await look(home + Vector2(30, -10))
	OS.delay_msec(420)
	await key(KEY_1)
	await key(KEY_1)
	ok(board.cam.target.distance_to(sel.middle(sel.ids)) < 8.0, "its key twice goes there")
	await look(home + Vector2(4, 0))

	# idle workers, the hall
	await key(KEY_F1)
	var one: int = sel.ids[0]
	await key(KEY_F1)
	ok(sel.ids.size() == 1 and sel.ids[0] != one, "F1 goes through idle workers")
	await look(home + Vector2(30, -10))
	await key(KEY_BACKSPACE)
	ok(board.cam.target.distance_to(home) < 6.0, "Backspace goes to the hall")

	# gathering
	await key(KEY_1)
	var ore: RefCounted = world.nearest_ore(home, 0)
	await look(home)
	await right(on(ore.pos) - Vector2(0, 4) * hud.scale_of)
	ok(row.all(func(u: RefCounted) -> bool: return first(u).get("t", "") == "gather"), "a right click on ore: all gather")

	# building
	await look(home + Vector2(5, 0))
	await click(body(row[0]))
	if not row[0].id in sel.ids:
		sel.put([row[0].id])
	await key(KEY_B)
	ok(play.card.page == "basic", "B opens the houses")
	await key(KEY_S)
	ok(play.orders.aim.get("k", "") == "cellar", "S takes a cellar in hand")
	move(on(home))
	await frame()
	await click(on(home))
	ok(hud.over.said == "Cannot build there" and not play.orders.aim.is_empty(), "on the hall it says why not, and stays in hand")
	var at := room("cellar", home + Vector2(9, 2))
	await click(on(at))
	ok(play.orders.aim.is_empty() and first(row[0]).get("t", "") == "build", "a click on free ground orders it")
	run(35)
	await frame()
	ok(mine("cellar").size() == 1 and world.has_built(0, "cellar"), "and it stands")
	sel.put([row[0].id])
	await frame()
	await click(spot("basic"))
	await click(spot("archer_range"))
	ok(play.orders.aim.get("k", "") == "archer_range", "the same with the mouse on the card")
	await key(KEY_ESCAPE)
	ok(play.orders.aim.is_empty(), "Escape puts it away")
	await key(KEY_B)
	shift_click_houses(home)
	await frame()
	ok(row[0].orders.filter(func(o: Dictionary) -> bool: return o.t == "build").size() == 2, "with Shift two are ordered one after the other")
	run(2)
	world.command(0, {"c": "order", "units": [row[0].id], "o": {"t": "stop"}})

	# training
	var range_: RefCounted = world.spawn("archer_range", 0, room("archer_range", home + Vector2(10, -2)))
	run(0.5)
	await look(range_.pos)
	await click(on(range_.pos))
	ok(sel.ids == [range_.id], "the Archery Hall is selected")
	await key(KEY_G)
	ok(hud.over.said == "Needs Gun Locker" and range_.queue.is_empty(), "what is locked says what it needs")
	await right(on(range_.pos + Vector2(3, 4)))
	ok(range_.rally.distance_to(range_.pos + Vector2(3, 4)) < 0.3, "a right click sets the rally point")
	for i in 3:
		await key(KEY_A)
	await key(KEY_D)
	ok(range_.queue.size() == 4, "A A A D fills the queue")
	var oil: float = world.players[0].gas
	await click(spot("q%d_3" % range_.id))
	ok(range_.queue.size() == 3 and world.players[0].gas > oil, "a press on the queue takes one out, paid back")
	await key(KEY_ESCAPE)
	ok(range_.queue.size() == 2, "Escape takes out the last")
	run(19)
	ok(mine("archer").size() == 2 and mine("archer")[0].pos.distance_to(range_.rally) < 3.0, "two archers stand at the rally point")
	var locker: RefCounted = world.spawn("gun_locker", 0, room("gun_locker", range_.pos + Vector2(-1, 6)))
	run(0.5)
	await look(locker.pos)
	await click(on(locker.pos))
	await key(KEY_Q)
	ok(locker.queue.size() == 1 and world.players[0].busy_ups.has("stim"), "Q researches Stim")

	# a hall's own ability, the powers, the menu
	hall.energy = 100.0
	await key(KEY_BACKSPACE)
	await click(on(home))
	await key(KEY_E)
	ok(mine("mechanic").filter(func(u: RefCounted) -> bool: return u.tag == "loader").size() == 2, "E calls Loaders")
	await key(KEY_C)
	await click(hud.minimap.at(Vector2(66, 57)))
	run(0.5)
	ok(hall.energy < 5.0 and world.seen_at(Vector2(66, 57)), "a scan is aimed on the minimap")
	await click(spot("p_repair"))
	ok(play.orders.aim.is_empty() and hud.over.said == "Not ready yet", "a power that is not ready says so")
	world.players[0].power_at["p_repair"] = 0
	await frame()
	await click(spot("p_repair"))
	ok(play.orders.aim.get("k", "") == "p_repair", "one that is ready is aimed")
	await click(on(home + Vector2(4, 0)))
	ok(world.players[0].power_at["p_repair"] > world.tick, "and used")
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
	ok(dark == 0, "nothing on the minimap is black")
	var full: bool = absf(mini.shown.size.x - mini.shown.size.y) < 2.0 if not "walls" in hud else mini.shown.is_equal_approx(hud.map_box) # the ideas' maps need not be square
	ok(mini.shown.encloses(mini.land) and full, "the land fills the minimap to its frame")
	await click(hud.minimap.at(Vector2(80, 50)))
	ok(board.cam.target.distance_to(Vector2(80, 53)) < 1.5, "a press on the minimap looks there")


func shift_click_houses(home: Vector2) -> void:
	for i in 2:
		var e := InputEventKey.new()
		e.keycode = KEY_S
		e.pressed = true
		e.shift_pressed = true
		if i == 0:
			root.push_input(e, true)
		var p := room("cellar", home + Vector2(9, -4 + i * 9))
		move(on(p))
		button(on(p), MOUSE_BUTTON_LEFT, true, "shift")
		button(on(p), MOUSE_BUTTON_LEFT, false, "shift")
	var up := InputEventKey.new()
	up.keycode = KEY_SHIFT
	root.push_input(up, true)


# --- the marshal's army ---

func as_marshal_army() -> void:
	await start("marshal")
	var home: Vector2 = sel.halls()[0].pos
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
	await key(KEY_C)
	ok(hud.over.said == "Needs Veil", "a locked ability says why")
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
	await click(spot("in%d" % ship.cargo[0]))
	ok(ship.cargo.size() == 2 and us.filter(func(u: RefCounted) -> bool: return u.inside != 0).size() == 2, "a press on a passenger lets one out")
	await key(KEY_D)
	await click(on(at))
	run(6)
	ok(ship.cargo.is_empty(), "D and a click: the rest")

	await key(KEY_E)
	ok(not world.auto_of(ship).heal, "E switches its healing off")
	var man: RefCounted = mine("mechanic")[0]
	sel.put([man.id])
	await frame()
	await right(spot("repair"))
	ok(world.auto_of(man).repair and play.orders.aim.is_empty(), "a right click on Repair: it repairs by itself")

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
	world.spawn("brood_pit", 0, den.pos + Vector2(8, 0))
	run(0.5)
	await look(den.pos)
	await click(on(den.pos))
	await key(KEY_S)
	ok(play.card.page == "larvae", "S: the larvae")
	var n: int = den.larvae
	await key(KEY_Z)
	await key(KEY_D)
	ok(den.queue.size() == 2 and den.larvae == n - 2, "Z and D: two larvae grow")
	run(20)
	ok(mine("wolf").size() == 2 and mine("ore_beetle").size() == 13, "a pair of Dire Wolves and a worker hatch")
	await frame()
	await key(KEY_F2)
	ok(sel.kinds() == ["wolf"], "F2 leaves the Blowfly at home")
	var man: RefCounted = mine("ore_beetle")[0]
	sel.put([man.id])
	await key(KEY_B)
	await key(KEY_V)
	await click(on(den.pos + Vector2(0, 5)))
	ok(first(man).get("t", "") == "build" or hud.over.said != "", "a Bone Altar is placed on moss, or it says why not")


# --- growing plants in a field ---

func as_gardener() -> void:
	await start("gardener")
	var home: Vector2 = sel.halls()[0].pos
	var bud: RefCounted = world.spawn("glass_bud", 0, home + Vector2(9, 2))
	world.spawn("bower", 0, home + Vector2(12.5, 0.5))
	world.spawn("bower", 0, home + Vector2(12.5, 4.5))
	run(2.5)
	await look(bud.pos)
	await key(KEY_W)
	ok(sel.ids.size() == 2 and sel.kind() == "bower", "W takes all Bowers")
	await key(KEY_Z)
	ok(play.orders.aim.get("t", "") == "warp", "Z takes a Thornblade in hand")
	await click(on(bud.pos + Vector2(-2, -9)))
	ok(hud.over.said == "Must be in a field", "outside a field it says so")
	await click(on(bud.pos + Vector2(-3, 1)), "shift")
	await click(on(bud.pos + Vector2(-3, 3)), "shift")
	ok(mine("thornblade").size() == 2, "with Shift two grow")
	await click(on(bud.pos + Vector2(-3, 5)), "shift")
	ok(hud.over.said == "No Bower is ready", "the third has to wait")
	await shift(false)
	ok(play.orders.aim.is_empty(), "and the key lets go")
	run(60)
	ok(world.warps_ready(0) == 2, "both are ready again")
