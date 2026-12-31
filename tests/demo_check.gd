extends SceneTree
## godot --headless --path . -s tests/demo_check.gd [-- part=styles|scenes|tools|maps|measure]   All side by side: sh tests/demo.sh
## The showcase with real mouse and key events: styles are switched in one battle, every scene runs, units are placed,
## time and camera obey, and a look that is missing never stops it.

const Roster := preload("res://view/demo/roster.gd")
var bad := 0
var board: Node
var stage: RefCounted
var panel: Node


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	board = load("res://scenes/demo.tscn").instantiate()
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1600, 900)
	await process_frame
	stage = board.stage
	panel = board.panel
	var parts := {"styles": styles, "scenes": scenes, "tools": tools, "maps": maps, "measure": measure}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("part="):
			parts = {a.substr(5): parts[a.substr(5)]}
	for p: String in parts:
		await fresh()
		await parts[p].call()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


## As the demo opens, whatever the part before left behind.
func fresh() -> void:
	board.set_bare(false)
	board.play.hud.menu.open(false)
	panel.units_open = false
	board.set_speed(1.0)
	board.placing = {}
	stage.scene = "battle"
	stage.place = "Open ground"
	stage.one = "humans"
	stage.two = "blight"
	stage.many = 60
	stage.endless = true
	stage.shooter = "archer"
	stage.target = "brute"
	board.style = "hd"
	board.open(board.maps()[0])
	await frames()


# --- hands ---

func frames(n := 3) -> void:
	for i in n:
		await process_frame


## Runs the sim on by hand, far faster than the clock would.
func run(seconds: float) -> void:
	for i in int(seconds * 20):
		stage.step(board.play.select.has)
		board.world.step()
		board._heard()
		if i % 4 == 0:
			board.now().show_all(board.world, 1.0, false, 0.05)
	await frames(1)


func button(at: Vector2, which: MouseButton, down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = which
	e.pressed = down
	e.position = at
	e.global_position = at
	root.push_input(e, true)


func move(at: Vector2, by := Vector2.ZERO, mask := 0) -> void:
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	e.relative = by
	e.button_mask = mask
	root.push_input(e, true)


func click(at: Vector2, which := MOUSE_BUTTON_LEFT) -> void:
	move(at)
	button(at, which, true)
	button(at, which, false)
	await frames()


func press(id: String) -> void:
	await frames(2)
	for s: Dictionary in panel.spots:
		if s.id == id:
			await click(s.r.get_center())
			return
	ok(false, "there is a button " + id)


func key(code: Key) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.pressed = down
		root.push_input(e, true)
	await frames()


func on(p: Vector2) -> Vector2:
	return board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))


# --- parts ---

func styles() -> void:
	await press("scene_battle")
	await run(3)
	board.frozen = true
	await frames()
	var tick: int = board.world.tick
	var alive: int = board.world.units.size()
	for s: String in ["pixel", "plain", "hd"]:
		var at: Vector2 = board.cam.target
		var seen: float = board.now().span()
		await press("style_" + s)
		ok(board.style == s and board.world.tick == tick and board.world.units.size() == alive, "%s shows the same battle, not a tick later" % s)
		ok(board.cam.target.distance_to(at) < 1.5 and absf(board.now().span() / seen - 1.0) < 0.35, "from the same place, as near as its pixels allow (%.1f m, %.1f m)" % [seen, board.now().span()])
		var shown: Array = board.looks.values().filter(func(l: Variant) -> bool: return l != null and l.bodies.visible)
		ok(shown.size() == 1 and board.cam.current, "one look shows, through its own camera")
	var span: float = board.now().span()
	var place: Vector2 = board.cam.target
	for i in board.styles().size() * 2:
		await key(KEY_QUOTELEFT)
	ok(board.style == "hd" and absf(board.now().span() - span) < 0.05 and board.cam.target.distance_to(place) < 0.05, "the key goes round the styles, and nothing drifts")
	await key(KEY_F6)
	ok(board.style == "pixel", "F6 is Pixel")
	board.frozen = false
	await run(2)
	ok(board.units.count > 40, "sprites are drawn: %d" % board.units.count)
	await key(KEY_F5)
	await run(1)
	ok(board.units.by_id.size() > 40, "models are drawn: %d" % board.units.by_id.size())
	board.set_process(false)
	var before: int = board.units.by_id.size()
	for i in 24:
		board.world.spawn("sapper", 0, stage.mid + Vector2(i % 6, i / 6))
	var most := 0
	var all := 0
	for i in 60:
		board.units.show_all(board.world, 1.0, false, 0.02)
		most = maxi(most, board.units.by_id.size() - before)
		all += maxi(0, board.units.by_id.size() - before)
		before = board.units.by_id.size()
	ok(most <= board.Units.FEW and all >= 24 and board.world.units.all(func(u: RefCounted) -> bool: return board.units.by_id.has(u.id) or u.inside != 0), "many who come at once are put up %d a frame, all %d of them" % [most, all])
	board.set_process(true)
	for s: String in ["hd", "pixel"]:
		board.show_style(s)
		await frames()
		var far: float = board.cam.want
		for i in 6:
			var pinch := InputEventMagnifyGesture.new()
			pinch.factor = 1.1
			pinch.position = Vector2(640, 300)
			root.push_input(pinch, true)
		await frames()
		ok(board.cam.want < far * 0.95, "%s: a pinch on a trackpad goes nearer (%.1f to %.1f)" % [s, far, board.cam.want])
	board.show_style("hd")
	var had: Variant = board.looks["pixel"]
	board.looks["pixel"] = null
	board.faults["pixel"] = "a test took it away"
	await key(KEY_F6)
	ok(board.style == "plain" and board.fault()[0] == "bad" and "Pixel" in board.fault()[1], "a look that cannot be shown gives way to the plain one, and the screen says so: " + board.fault()[1])
	board.looks["pixel"] = had


func scenes() -> void:
	for s: String in ["pixel", "hd"]:
		board.show_style(s)
		stage.one = "humans"
		stage.two = "beasts"
		await press("scene_battle")
		await run(12)
		ok(stage.score()[0] + stage.score()[1] > 40 and stage._born[0] + stage._born[1] > stage.many, "%s: the battle goes on, %d were sent" % [s, stage._born[0] + stage._born[1]])
		ok(board.world.units.any(func(u: RefCounted) -> bool: return u.kind == "howitzer_set"), "howitzers dig in")
		await press("once")
		await press("again")
		var n: int = stage._born[0] + stage._born[1]
		await run(20)
		ok(stage._born[0] + stage._born[1] == n and stage.score()[0] + stage.score()[1] < n, "once: nobody is sent after them")
		stage.endless = true
		await press("scene_base")
		var ore: float = board.world.players[0].ore
		await run(12)
		ok(board.world.players[0].ore > ore, "a base earns")
		for f: String in ["beasts", "plants", "humans"]:
			stage.one = f
			await press("scene_base")
			ok(board.play.select.ids == [stage.hall()] and board.world.unit(stage.hall()).kind == Roster.BASE[f][0], "the console shows the hall of the %s" % f)
			var men: Array = board.world.units.filter(func(u: RefCounted) -> bool: return not u.structure and not u.air and not u.d.has("resource") and not u.d.has("worker"))
			ok(not men.any(func(u: RefCounted) -> bool: return board.world.units.any(func(v: RefCounted) -> bool: return v.d.has("resource") and v.pos.distance_to(u.pos) < v.r + u.r)), "and nobody of its army stands in ore or a vent")
		await press("scene_march")
		var from: Vector2 = stage._middle(stage.column)
		var eye: Vector2 = board.cam.target
		await run(8)
		await frames(10)
		ok(stage._middle(stage.column).distance_to(from) > 6.0, "an army marches")
		ok(board.cam.target.distance_to(eye) > 1.0, "and the camera goes with it")
		for f: String in Roster.FACTIONS:
			stage.one = f
			await press("scene_parade")
			var killed := {}
			for i in 30:
				await run(0.4)
				for o: Dictionary in stage._dying:
					if o.u == 0:
						killed[o.k] = true
			var kinds: Array = Roster.KINDS[f]
			var fired: int = stage._pairs.filter(func(o: Dictionary) -> bool: return board.world.unit(o.u) != null and board.world.unit(o.u).fire_tick > 0).size()
			if f == "beasts":
				var stands: RefCounted = board.world.unit(stage._stands[0])
				var face: float = stands.face
				await run(3)
				ok(absf(angle_difference(face, stands.face)) > 1.0, "who stands turns round slowly")
			ok(stage._pairs.size() == kinds.size() and fired == kinds.size() and killed.size() == kinds.size(), "%s: %s on parade, %d of %d shoot, %d die" % [s, f, fired, kinds.size(), killed.size()])
		stage.one = "humans"
	await press("scene_range")
	for k: String in ["howitzer_set", "moth", "skyhawk"]:
		stage.shooter = k
		stage.target = "wolf"
		board.restart()
		await run(5)
		ok(board.world.units.any(func(u: RefCounted) -> bool: return u.kind == k and u.fire_tick > 0), "%s shoots on the range" % k)
	var was: String = stage.shooter
	await press("shooter>")
	ok(stage.shooter != was, "an arrow takes the next one")


func tools() -> void:
	await press("scene_base")
	await press("clear")
	ok(not board.world.units.any(func(u: RefCounted) -> bool: return u.kind == "archer" and u.hp > 0.0), "cleared")
	await press("units")
	await press("put_howitzer")
	board.view_at(stage.mid, 17.0)
	await frames()
	await click(on(stage.mid))
	await click(on(stage.mid + Vector2(3, 1)))
	var mine: Array = board.world.units.filter(func(u: RefCounted) -> bool: return u.kind == "howitzer" and u.owner == 0)
	ok(mine.size() == 2 and mine[0].pos.distance_to(stage.mid) < 1.5, "two howitzers are placed")
	await press("side2")
	await press("put_brute")
	await click(on(stage.mid + Vector2(5, -1)))
	ok(board.world.units.any(func(u: RefCounted) -> bool: return u.kind == "brute" and u.owner == 2), "and an enemy")
	await click(on(stage.mid + Vector2(1, 3)), MOUSE_BUTTON_RIGHT)
	ok(board.placing.is_empty(), "a right click puts them away")
	await press("clear")
	await run(0.2)
	board.stage.put("archer", 0, stage.mid)
	await run(0.3)
	await frames()
	var a: RefCounted = board.world.units.filter(func(u: RefCounted) -> bool: return u.kind == "archer" and u.hp > 0.0)[0]
	for s: String in ["plain", "pixel", "hd"]:
		board.show_style(s)
		await frames()
		board.play.select.put([])
		var b: Vector3 = board.play.select.body(a)
		await click(Vector2(b.x, b.y))
		ok(board.play.select.ids == [a.id], "%s: a click selects" % s)
		await click(on(stage.mid + Vector2(4, 2)), MOUSE_BUTTON_RIGHT)
		ok(not a.orders.is_empty() and a.orders[0].t == "move" and a.orders[0].p.distance_to(stage.mid + Vector2(4, 2)) < 0.4, "%s: and a right click sends" % s)
		await run(2)
		board.world.command(0, {"c": "order", "units": [a.id], "o": {"t": "move", "p": stage.mid}})
		await run(3)

	# time
	await key(KEY_SLASH)
	var t: int = board.world.tick
	await frames(12)
	ok(board.frozen and board.world.tick == t and Engine.time_scale == 0.0, "/ stops time")
	await key(KEY_SLASH)
	await key(KEY_COMMA)
	await key(KEY_COMMA)
	await frames()
	ok(is_equal_approx(Engine.time_scale, 0.25), "two commas make it a quarter")
	await press("s100")
	await frames()
	ok(is_equal_approx(Engine.time_scale, 1.0), "and 1 the whole again")

	# the camera
	for s: String in ["hd", "pixel"]:
		board.show_style(s)
		board.view_at(stage.mid, 17.0)
		await frames()
		var at: Vector2 = board.cam.target
		await key(KEY_F8)
		var yaw: float = board.eye.yaw
		move(Vector2(900, 400), Vector2(60, 20), MOUSE_BUTTON_MASK_LEFT)
		button(Vector2(900, 400), MOUSE_BUTTON_WHEEL_UP, true)
		await frames()
		ok(board.eye.on and board.eye.yaw != yaw and board.eye.span < 17.1 and board.cam.current, "%s: F8 frees the camera" % s)
		await key(KEY_F8)
		ok(not board.eye.on and board.cam.target.distance_to(at) < 0.6, "%s: and back" % s)
		await key(KEY_F3)
		for i in 60:
			board.eye.step(0.1, board.ground)
		await frames()
		ok(board.eye.name_now != "" and board.cam.target.distance_to(at) > 1.0, "%s: the tour is at %s" % [s, board.eye.name_now])
		await key(KEY_ESCAPE)
		ok(not board.eye.on, "Escape ends it")
	await key(KEY_F9)
	ok(not board.play.hud.visible and not panel.visible_now(), "F9 hides everything")
	await key(KEY_F9)
	ok(board.play.hud.visible and panel.visible_now(), "and brings it back")


func maps() -> void:
	for m: String in board.maps():
		for s: String in ["hd", "pixel", "plain"]:
			board.show_style(s)
			await press("map_" + m)
			await run(1)
			ok(board.name_of == m and board.style == s and (board.fault().is_empty() or board.fault()[0] == "note") and board.world.units.size() > 60 and board.ground.size == board.world.size, "%s opens in %s%s" % [m, s, "" if board.now().missing.is_empty() else ", not made yet: " + ", ".join(board.now().missing)])
		if board.styles().size() > 3:
			await press("style_smooth")
			await run(1)
			ok(board.style == "smooth" and board.units.by_id.size() > 40 and not board.Units.hd, "%s has the smooth land, with today's units" % m)
		else:
			await press("no_smooth")
			ok("no Smooth" in board.panel.said and board.fault()[0] == "note" and "Smooth" in board.fault()[1], "%s has no Smooth, and says so: %s" % [m, board.panel.said])
			board.show_style("smooth")
			ok(board.style == "plain" and board.fault()[0] == "note", "asked for all the same: " + board.fault()[1])
	board.open("mesa" if board.name_of != "mesa" else "foundry")
	var steps: Array[String] = board.Loading.steps
	ok(steps.size() > 5 and "Units" in steps and not is_instance_valid(board._wait), "a map says what it is loading: " + ", ".join(steps))
	board.show_style("pixel")
	board.style = "plain"
	board.open(board.maps()[0])
	await frames()
	ok(board.play.marks.get_script() == load("res://view/marks3d.gd"), "a map opened in another style leaves no marks of the pixel style")
	var quality: GDScript = load("res://view/quality3d.gd")
	var had: String = quality.level
	quality.level = "medium"
	for q: Array in [["hd", false], ["plain", true]]:
		board.show_style(q[0])
		ok(board.now().env.ssao_enabled == q[1], "%s at medium: SSAO is %s" % [q[0], "on" if q[1] else "off, its land is painted"])
	quality.level = had
	board.show_style("plain")
	board.open("nowhere")
	await frames()
	ok(board.name_of == board.maps()[0], "a map that is not there opens the first")


func measure() -> void:
	var m: Node = board.Meter.new(board)
	m.seconds = 0.3
	board.meter = m
	board.add_child(m)
	for i in 30000:
		await process_frame
		if m.file != "":
			break
	ok(m.rows.size() == board.maps().size() * 3 + board._smooth.values().count(true) and m.table().count("\n") >= m.rows.size() + 4 and FileAccess.file_exists(m.file), "measure=1 makes one table")
	print(m.table())
	m.queue_free()
	board.meter = null
