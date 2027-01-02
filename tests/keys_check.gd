extends SceneTree
## godot --headless --path . -s tests/keys_check.gd
## Keys that can be changed: no clash on any card in any of the four sets, W A S D for the view alone, swapping, saving and loading, the page.

const Keys := preload("res://view/keys.gd")
const Settings := preload("res://view/settings.gd")
const SETS := [[false, false], [false, true], [true, false], [true, true]]

var bad := 0
var board: Node
var play: Node
var hud: CanvasLayer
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
	hud = play.hud
	_classic("without a settings file")
	_binding()
	_keeping()
	for me: String in ["marshal", "shepherd", "gardener", "humans", "beasts", "plants"]:
		_cards(me)
	await _wasd()
	await _page()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _binding() -> void:
	for q: Array in SETS:
		Keys.use(q[0], q[1])
		var seen := {}
		for key: String in Keys.usual().values():
			seen[key] = true
		ok(seen.size() == Keys.usual().size() and (not q[0] or Keys.VIEW.all(func(k: String) -> bool: return not seen.has(k))), "%s: nobody has the key of another" % Keys.which())
	Keys.use(false, false)
	ok(Keys.bind("amove", "F2") == "Whole army had F2, and has A now" and Keys.of("amove") == "F2" and Keys.of("army") == "A", "a key that is taken is swapped, and it says so")
	ok(Keys.bind("amove", "Alt+X") == "" and Keys.who("F2") == "", "a free one is just taken")
	for k: String in ["Escape", "5", "Left", "Shift"]:
		if Keys.why_not(k) == "" or Keys.bind("stop", k) == "" or Keys.of("stop") != "S":
			ok(false, k + " cannot be given away")
	Keys.use(true, false)
	ok(Keys.of("amove") == "F" and Keys.bind("amove", "W") == "W moves the view" and Keys.of("amove") == "F", "with WASD the W is not to be had, and the other set has keys of its own")
	Keys.use(false, false)
	ok(Keys.of("army") == "A", "which are still there on the way back")
	Keys.reset()
	ok(Keys.of("amove") == "A" and Keys.of("army") == "F2", "and all go back at once")


## The owner of the game wants it so: "default should be edge scroll with classic rts controls".
func _classic(when: String) -> void:
	ok(Settings.edges and not Settings.wasd and not Keys.wasd and not Settings.by_place and not Keys.by_place and not Settings.quick and Settings.camera == 1.0, "%s: arrows and the screen's edge, keys by letter" % when)
	ok(["amove", "stop", "hold", "patrol", "move"].map(Keys.of) == ["A", "S", "H", "P", "M"], "%s: A S H P M" % when)


func _keeping() -> void:
	Settings.file = "user://keys_check.cfg"
	Settings._keeps = true
	DirAccess.remove_absolute(Settings.file)
	Settings.load_all()
	_classic("a first start")
	for k: String in ["wasd", "by_place", "quick"]:
		Settings.set_to(k, true)
	Settings.set_to("edges", false)
	Settings.set_to("camera", 2.0)
	Keys.bind("place1", "L")
	Keys.use(false, false)
	Keys.bind("amove", "L")
	Settings.usual_controls()
	_classic("All defaults")
	Settings.load_all()
	_classic("and at the next start")
	Settings.set_to("wasd", true)
	Settings.set_to("quality", "low")
	Keys.bind("stop", "B")
	Settings.keep_keys()
	Keys.take({})
	Settings.wasd = false
	Keys.use(false, false)
	Settings.quality = "medium"
	Settings.load_all()
	ok(Settings.wasd and Keys.wasd and Settings.quality == "low" and Keys.of("stop") == "B" and Keys.of("build") == "X", "kept, and there again at the next start")
	var c := ConfigFile.new()
	c.load(Settings.file)
	c.set_value("play", "keys", {"wasd": {"stop": "F", "amove": "F", "nonsense": "Q"}, "arrows": 7})
	c.set_value("play", "quality", "splendid")
	c.save(Settings.file)
	Settings.load_all()
	ok(Keys.of("stop") == "X" and Keys.of("amove") == "F" and Settings.quality == "medium", "a broken file is not believed")
	DirAccess.remove_absolute(Settings.file)
	Settings.load_all()
	Settings._keeps = false
	for k: String in ["wasd", "by_place"]:
		Settings.set_to(k, false)
	Keys.take({})


## Every kind of the commander, every page, all four sets.
func _cards(me: String) -> void:
	board.setup.me = me
	board.open("moor")
	board.set_process(false)
	world = board.world
	var race: String = world.players[0].c.race
	var wrong: Array = []
	var n := 0
	for kind: String in world.Defs.UNITS:
		var d: Dictionary = world.Defs.UNITS[kind]
		if d.race != race or d.has("ghost") or d.has("resource"):
			continue
		var u: RefCounted = world.spawn(kind, 0, Vector2(60, 60))
		if u == null:
			continue
		play.select.put([u.id])
		for page: String in (["", "larvae"] if d.get("hall", false) else ["", "build", "late"] if d.has("worker") else [""]):
			for q: Array in SETS:
				Keys.use(q[0], q[1])
				play.card.page = page
				var seen := {}
				for s: Dictionary in play.card.squares():
					if s.is_empty():
						continue
					n += 1
					if s.k == "" or seen.has(s.k) or q[0] and s.k in Keys.VIEW or Keys.who(s.k) in Keys.ACTIONS and not Keys.who(s.k) in Keys.SOFT + Keys.ON_CARD:
						wrong.append("%s %s: %s on %s" % [Keys.which(), kind, s.k, s.id])
					seen[s.k] = true
		world.gone(u)
	play.card.page = ""
	Keys.use(false, false)
	ok(wrong.is_empty() and n > 200, "%s: %d squares, each with a key of its own %s" % [me, n, ", ".join(wrong.slice(0, 6))])


func _key(code: Key, down := true, alt := false) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = down
	e.alt_pressed = alt
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func _frames() -> void:
	hud.stale()
	for i in 4:
		await process_frame


func _wasd() -> void:
	board.setup.me = "marshal"
	board.open("moor")
	board.set_process(false)
	world = board.world
	Settings.set_to("wasd", true)
	play.select.put(play.select.army())
	await _frames()
	var from: Vector2 = board.cam.target
	_key(KEY_D)
	_key(KEY_S)
	ok(Keys.way() == Vector2(1, 1), "S and D push the view")
	for i in 5:
		await process_frame
	ok(board.cam.target.x > from.x and board.cam.target.y > from.y and play.orders.aim.is_empty() and play.select.mine().all(func(u: RefCounted) -> bool: return u.orders.is_empty()), "and do nothing else")
	_key(KEY_D, false)
	_key(KEY_S, false)
	_key(KEY_F)
	_key(KEY_F, false)
	ok(play.orders.aim.get("t", "") == "amove", "attack is one key: F")
	_key(KEY_ESCAPE)
	_key(KEY_A)
	ok(play.orders.aim.is_empty(), "A is not it any more")
	_key(KEY_A, false)
	world.players[0].power_at = {}
	world.players[0].c.powers = world.Defs.COMMANDERS[world.players[0].commander].powers # a new player has but the first
	_key(KEY_F, true, true)
	_key(KEY_F, false, true)
	ok(play.orders.aim.get("t", "") == "power" or not world.players[0].power_at.is_empty(), "Alt and F is the second power")
	play.orders.quit_aim()
	Settings.set_to("by_place", true)
	_key(KEY_F)
	_key(KEY_F, false)
	ok(play.orders.aim.get("t", "") == "amove" and Keys.of_command("amove") == "F", "with the grid it is F as well")
	play.orders.quit_aim()
	Settings.set_to("by_place", false)
	# the house with nothing to do, and the ping
	play.select.put([])
	_key(KEY_F3)
	ok(play.select.ids.size() == 1 and hud.work_of(play.select.them()[0]).idle, "F3: an idle house")
	# workers who stand about
	var folk: Array = world.units.filter(func(u: RefCounted) -> bool: return u.worker and u.owner == 0)
	ok(hud.helpers().all(func(h: Dictionary) -> bool: return h.id != "idlers"), "no entry for idle workers while all are at work")
	world.command(0, {"c": "order", "units": [folk[0].id], "o": {"t": "stop"}})
	for i in 10:
		world.step()
	var entry: Array = hud.helpers().filter(func(h: Dictionary) -> bool: return h.id == "idlers")
	ok(entry.size() == 1 and entry[0].text == "1", "one stands about: it is there")
	play.select.put([])
	_key(KEY_F4)
	ok(play.select.ids == [folk[0].id], "F4 takes him")
	play.orders.mouse = Vector2(800, 400)
	var n: int = world.events.size()
	_key(KEY_G, true, true)
	ok(play.words.held(), "Alt and G held: the wheel of pings")
	_key(KEY_G, false, true)
	ok(not play.words.held() and world.events.size() == n + 1 and world.events[-1].k == "look", "let go: look here")
	Settings.set_to("wasd", false)


func _spot(id: String) -> Dictionary:
	for s: Dictionary in hud.menu.spots:
		if s.id == id:
			return s
	return {}


func _page() -> void:
	play.select.put(play.select.army())
	hud.menu.open(true)
	await _frames()
	ok(hud.menu.spots.map(func(s: Dictionary) -> String: return s.id) == ["resume", "settings", "restart", "leave", "quit"], "the pause menu is five lines")
	_spot("settings").act.call()
	await _frames()
	ok(not _spot("full").is_empty() and not _spot("quality+").is_empty(), "full screen and quality are in the settings")
	_spot("quality+").act.call()
	ok(board.Light.Quality.level == "high", "quality changes at once")
	Settings.set_to("quality", "medium")
	hud.menu._take_up("quality")
	_spot("tab_keys").act.call()
	await _frames()
	_spot("key_amove").act.call()
	_key(KEY_ALT, true, true)
	ok(hud.menu.waits == "amove", "Alt alone is not yet a key")
	_key(KEY_5)
	ok(hud.menu.waits == "amove" and hud.menu.said != "", "a digit is refused, and it goes on waiting")
	_key(KEY_S)
	ok(Keys.of("amove") == "S" and Keys.of("stop") == "A" and hud.menu.waits == "" and "Stop" in hud.menu.said, "S: swapped with Stop, and said")
	var names := {}
	for s: Dictionary in play.card.squares():
		if not s.is_empty():
			names[s.id] = s.k
	ok(names.amove == "S" and names.stop == "A", "the letters on the card follow")
	await _frames()
	_spot("key_hold").act.call()
	_key(KEY_ESCAPE)
	ok(hud.menu.visible and hud.menu.waits == "" and Keys.of("hold") == "H", "Escape leaves it as it was")
	_spot("usual").act.call()
	ok(Keys.of("amove") == "A", "All defaults")
	_key(KEY_ESCAPE)
	_key(KEY_ESCAPE)
	ok(not hud.menu.visible and not play.paused, "and back to the game")
