extends SceneTree
## The hunt, docs/hunt.md: no houses are built, skills and calls do what they say, kills pay, boons count, home and back, a whole run by
## the script that is won, the same twice; and the keys of the view. godot --headless --path . -s tests/hunt_check.gd [-- part=rules|run|keys]

const World := preload("res://sim/world.gd")
const Bot := preload("res://tools/hunt_bot.gd")
var bad := 0
var w: World
var m: RefCounted
var board_mouse := Vector2(700, 300)


func _init() -> void:
	var part := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("part="):
			part = a.substr(5)
	if part in ["", "rules"]:
		_rules()
		_boons()
	if part in ["", "run"]:
		_run()
	if part in ["", "keys"]:
		await _keys()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += int(not yes)


func begin(seed_ := 1) -> RefCounted:
	w = World.new()
	w.begin({"game": "hunt", "commanders": ["hunger"], "seed": seed_, "difficulty": "normal"})
	m = w.mission
	go(0.5)
	return m.it(w)


func go(seconds: float) -> void:
	for i in roundi(seconds * 20.0):
		w.step()


func foe(kind: String, p: Vector2) -> RefCounted:
	var u := w.spawn(kind, 2, w.near_free(p))
	u.orders = [{"t": "hold"}]
	return u


func say(c: Dictionary) -> String:
	return w.command(0, c)


func _rules() -> void:
	var h := begin()
	var me: RefCounted = w.players[0]
	ok(h != null and w.units.filter(func(u: RefCounted) -> bool: return u.kind == "ore").is_empty(), "it is there from the start, and there is nothing to dig")
	ok(say({"c": "build", "k": "hunger_maw", "p": h.pos}) != "" and me.supply_max == 100, "nobody builds, and 100 is the most")
	ok(m.summon_error(w, m.troop("hunger_horn")).contains("size 7"), "Old Horns wait until it has grown: " + m.summon_error(w, m.troop("hunger_horn")))
	me.ore = 1000.0
	var n: int = m.army(w).size()
	ok(say({"c": "summon", "k": "hunger_pack", "p": h.pos + Vector2(60, 0)}) == "", "called far away")
	ok(m.rising.size() == 4 and m.rising.all(func(q: Dictionary) -> bool: return q.at.distance_to(h.pos) < 16.0), "they come up at the edge of its reach")
	go(1.0)
	ok(m.army(w).size() == n, "not at once")
	go(1.5)
	ok(m.army(w).size() == n + 4 and me.ore < 950.0, "but after 2 s, and they are paid for")
	for i in 2:
		say({"c": "summon", "k": "hunger_pack", "p": h.pos})
	ok(say({"c": "summon", "k": "hunger_pack", "p": h.pos}) == "Not ready yet", "three calls, then one waits")
	# skills
	var at: Vector2 = h.pos
	ok(say({"c": "skill", "k": "q", "p": at + Vector2(8, 8)}) == "", "Pounce")
	go(0.6)
	ok(h.pos.distance_to(at) > 7.0 and say({"c": "skill", "k": "q", "p": at}) == "Not ready yet", "it is there, and waits")
	h.pos = at
	var them: Array = [foe("brute", at + Vector2(3, 0)), foe("brute", at + Vector2(-5, 0))]
	w._fill_buckets()
	ok(say({"c": "skill", "k": "w", "p": at + Vector2(3, 0)}) == "" and them[0].buff("soft") and not them[1].buff("soft"), "Spew hits whom it is sent at, and not who is behind it")
	var ore: float = me.ore
	ok(say({"c": "skill", "k": "e", "p": them[0].pos}) == "" and them[0].hp <= 0.0, "Swallow: one is gone")
	ok(me.ore > ore + 20.0 and me.hero_kills + me.hero_level > 1, "which pays, and feeds it")
	# home and back
	h.pos = Vector2(62, 84)
	go(0.3)
	var from: Vector2 = h.pos
	ok(say({"c": "home"}) == "", "home")
	go(5.2)
	ok(h.pos.distance_to(m.hall_of(w).pos) < 14.0, "after 5 s it is at the Maw")
	say({"c": "home"})
	go(5.2)
	ok(h.pos.distance_to(from) < 8.0, "and back where it was")
	# who stays and who follows
	var some: RefCounted = m.army(w)[0]
	say({"c": "order", "units": [some.id], "o": {"t": "move", "p": some.pos + Vector2(1, 0)}})
	ok(m.posted.has(some.id), "one told to go somewhere stays there")
	say({"c": "heel"})
	ok(not m.posted.has(some.id), "until all are called")
	w.kill(h, null)
	go(1.0)
	ok(m.it(w) == null and say({"c": "skill", "k": "q", "p": at}) == "The Hunger is dead", "it falls")
	go(float(m.d.hero.back))
	ok(m.it(w) != null, "and comes back")


## Each of them can be taken, and what stands in the sim under its name is there.
func _boons() -> void:
	var said := ""
	for f in ["sim/missions/hunt.gd", "sim/combat.gd", "sim/leaders.gd"]:
		said += FileAccess.get_file_as_string("res://" + f)
	begin()
	for k: String in m.BOONS:
		ok(said.contains('"%s"' % k), m.BOONS[k].name + " does something")
		ok(FileAccess.file_exists("res://art/hud/icons/%s.webp" % m.BOONS[k].icon), m.BOONS[k].name + " has a picture")
	m.offer(w)
	m.offer(w)
	ok(m.offers.size() == 2 and m.offers[0].size() == 3 and not m.offers[0].any(func(k: String) -> bool: return k in m.offers[1]), "three at a time, and none twice")
	var k: String = m.offers[0][1]
	ok(say({"c": "boon", "k": "b_none"}) != "" and say({"c": "boon", "k": k}) == "" and w.players[0].up(k) == 1, "one is taken")
	# all at once, in a fight
	for b: String in m.BOONS:
		while w.players[0].up(b) < int(m.BOONS[b].most):
			m.offers.push_front([b])
			say({"c": "boon", "k": b})
	var h: RefCounted = m.it(w)
	w.players[0].ore = 9999.0
	for t: Dictionary in m.d.troops:
		for i in t.n:
			w.spawn(t.kind, 0, w.near_free(h.pos + Vector2(i, 3)))
	for i in 60:
		w.spawn(["shambler", "brute", "slinger"][i % 3], 2, w.near_free(h.pos + Vector2(8, i % 9 - 4))).orders = [{"t": "amove", "p": h.pos}]
	var bot := Bot.new()
	for i in 800:
		if i % 10 == 0:
			bot.think(w)
		w.step()
	w.kill(m.it(w), null)
	go(3.0)
	ok(m.it(w) != null, "with all of them it does not even die")


func _run() -> void:
	var prints: Array = []
	for again in 2:
		begin(3)
		var bot := Bot.new()
		while w.state == "playing" and w.tick < (26 * 1200 if again == 0 else 3 * 1200):
			if w.tick % 10 == 0:
				bot.think(w)
			w.step()
			if w.tick == 3 * 1200:
				prints.append(w.print_of())
		if again == 0:
			ok(w.state == "won", "the script wins it: %s after %d:%02d" % [w.state, w.tick / 1200, w.tick / 20 % 60])
			ok(w.tick > 9 * 1200, "and not in a moment")
			ok(m.taken.size() >= 5, "with %d boons" % m.taken.size())
	ok(prints.size() == 2 and prints[0] == prints[1], "the same game twice")


func _keys() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.mode = "hunt"
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1280, 720)
	board.set_process(false)
	w = board.world
	m = w.mission
	board.play.mission.show_goals()
	var hunt: Node = board.play.hunt
	ok(hunt != null and not board.play.hud.card.visible, "its own bar, and no card")
	go(0.5)
	hunt._process(0.05)
	var hud: CanvasLayer = board.play.hud
	hunt.bar.queue_redraw()
	await process_frame
	await process_frame
	var ids: Array = hunt.bar.spots.map(func(s: Dictionary) -> String: return s.id)
	ok(["q", "w", "e", "r", "hero", "home", "call_hunger_pack", "call_hunger_horn"].all(func(k: String) -> bool: return k in ids), "the monster, four skills, five calls and the way home")
	var mute: Array = hunt.bar.spots.filter(func(s: Dictionary) -> bool: return s.tip == null or s.tip.call().get("name", "") == "")
	ok(mute.is_empty() and hunt.bar.spots.all(func(s: Dictionary) -> bool: return Rect2(Vector2.ZERO, hud.view).encloses(s.r)), "each says what it is, and lies on the screen")
	var clash := 0
	for i in hunt.bar.spots.size():
		for j in i:
			clash += int(hunt.bar.spots[i].r.grow(-1.0).intersects(hunt.bar.spots[j].r))
	ok(clash == 0 and not hunt.bar.spots.any(func(s: Dictionary) -> bool: return s.r.intersects(hud.map_box)), "none on another, nor on the map")
	ok(hud.goals.goals.size() == 1, "one aim: the next")
	var keys: Script = load("res://view/keys.gd")
	keys.use(true, false)
	ok(not keys.pans and keys.way() == Vector2.ZERO, "W A S D never move the view here")
	keys.use(false, false)
	ok(board.play.select.ids == [w.players[0].hero], "one has it in hand from the start")
	board.play.orders.mouse = board_mouse
	_press(hunt, KEY_Q, true)
	_press(hunt, KEY_Q, false)
	ok(hunt.arm.get("skill", "") == "q" and m.ready_at.q == 0, "Q takes it in hand, and letting go casts nothing")
	_click(hunt, MOUSE_BUTTON_RIGHT)
	ok(hunt.arm.is_empty() and m.ready_at.q == 0, "the right button puts it away")
	_press(hunt, KEY_Q, true)
	_press(hunt, KEY_Q, true)
	ok(hunt.arm.is_empty(), "and so does the same key")
	_press(hunt, KEY_W, true)
	_press(hunt, KEY_Q, true)
	ok(hunt.arm.get("skill", "") == "q", "another key changes over")
	_click(hunt, MOUSE_BUTTON_LEFT)
	ok(hunt.arm.is_empty() and m.ready_at.q > w.tick and m.ready_at.w == 0, "a click casts it")
	_press(hunt, KEY_R, true)
	_press(hunt, KEY_R, false)
	ok(m.ready_at.r == 0, "Famine waits for the click as well")
	_press(hunt, KEY_ESCAPE, true)
	ok(hunt.arm.is_empty() and m.ready_at.r == 0, "Escape puts it away")
	go(1.0)
	_press(hunt, KEY_1, true)
	_press(hunt, KEY_1, false)
	ok(m.rising.is_empty(), "1 alone calls nobody")
	_click(hunt, MOUSE_BUTTON_LEFT)
	ok(not m.rising.is_empty(), "1 and a click call the Pack")
	_press(hunt, KEY_D, true)
	ok(board.play.select.ids.size() == m.army(w).size() + 1, "D has all of them in hand")
	m.offer(w)
	_press(hunt, KEY_C, true)
	ok(hunt.open, "C lays out the cards")
	_press(hunt, KEY_2, true)
	ok(m.taken.size() == 1 and not hunt.open, "2 takes the second")
	_press(hunt, KEY_B, true)
	ok(not m.way_home.is_empty() or m.was_at == Vector2.INF, "B is the way home")
	board.queue_free()
	await process_frame
	keys.pans = true


func _click(hunt: Node, button: int) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = button
	e.position = board_mouse
	e.pressed = true
	hunt.takes(e)


func _press(hunt: Node, code: int, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = down
	ok(hunt.takes(e), "%s is taken" % OS.get_keycode_string(code)) if down else hunt.takes(e)
