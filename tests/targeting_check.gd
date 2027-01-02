extends "res://tests/controls_check.gd"
## godot --headless --path . -s tests/targeting_check.gd [-- size=1280x720 part=friends|pick|smart map=moor]
## What lies under the pointer is what one means, and an attack goes where it is clicked: with real mouse and key events.


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	play = board.play
	var size_ := "1280x720"
	var maps := ["moor", "foundry", "mesa"]
	var parts := {"friends": friends, "pick": picking, "smart": smart_casts}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("size="):
			size_ = a.substr(5)
		elif a.begins_with("map="):
			maps = [a.substr(4)]
		elif a.begins_with("part="):
			parts = {a.substr(5): parts[a.substr(5)]}
	root.size = Vector2i(int(size_.get_slice("x", 0)), int(size_.get_slice("x", 1)))
	await process_frame
	for m: String in maps:
		print("-- ", m)
		for p: String in parts:
			await lay(m)
			await parts[p].call()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


var mid := Vector2.ZERO # open flat ground near our base


func lay(map: String) -> void:
	board.setup.merge({"me": "marshal", "ally": "gardener", "ore": "5000", "oil": "5000"}, true)
	board.open(map)
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	world = board.world
	sel = play.select
	hud = play.hud
	for u: RefCounted in world.units.filter(func(u: RefCounted) -> bool: return u.owner == 2 or u.d.has("worker")):
		world.gone(u)
	var home: Vector2 = sel.halls()[0].pos
	mid = home
	for i in 4000:
		var p := home + Vector2.from_angle(i * 2.4) * (8.0 + i * 0.01)
		if flat(p):
			mid = p
			break
	ok(mid != home, "open ground %s" % mid)
	world.zones.append({"k": "eye", "pos": mid, "r": 0.0, "until": 1 << 40, "from": 0, "team": 0, "owner": 0, "src": 0, "sight": 30.0})
	run(0.5)
	await look(mid)


func flat(p: Vector2) -> bool:
	for y in range(-5, 6):
		for x in range(-8, 9):
			var q := p + Vector2(x, y)
			if not world.free_at(q) or world.land_at(q) != world.land_at(p):
				return false
	return true


func calm(u: RefCounted) -> RefCounted:
	world.add_buff(u, "stun", 9999.0)
	return u


func say() -> String:
	return hud.over.said


# --- one's own side ---

func friends() -> void:
	var us := put("archer", 3, mid + Vector2(-5, 1))
	var own := calm(put("howitzer", 1, mid + Vector2(1, 1))[0])
	var ally := calm(put("thornblade", 1, mid + Vector2(4, 1), 1)[0])
	var fly := calm(put("bat", 1, mid + Vector2(1, -3), 1)[0])
	var house: RefCounted = world.spawn("cellar", 0, (mid + Vector2(6, -3)).round())
	run(0.3)
	sel.put(sel.ids_of(us))
	for t: RefCounted in [own, ally, fly]:
		await right(body(t))
		ok(us.all(func(u: RefCounted) -> bool: return first(u).get("t", "") == "follow" and first(u).u == t.id), "a right click on a friend follows: " + t.kind)
		await key(KEY_A)
		move(body(t))
		OS.delay_msec(60)
		await frame()
		ok(play.pointer.shape == "aim_hit" and sel.hover == t.id, "the pointer shows that a click is an attack")
		await click(body(t))
		ok(us.all(func(u: RefCounted) -> bool: return first(u) == {"t": "attack", "u": t.id}), "A and a click on him: they attack " + t.kind)
		ok(play.orders.aim.is_empty() and play.marks.struck[0].u == t.id and play.marks.struck[0].col == play.marks.HIT, "he is marked as a target")
	var news: int = hud.over.news.size()
	run(3)
	ok(fly.hp < fly.hp_max, "and is shot")
	ok(hud.over.news.size() == news, "no alarm for what one does oneself")
	await key(KEY_S)
	await key(KEY_A)
	await click(on(house.pos))
	ok(first(us[0]) == {"t": "attack", "u": house.id}, "a house of one's own")
	await key(KEY_A)
	await shift(true)
	await click(body(own), "shift")
	await click(body(ally), "shift")
	await shift(false)
	ok(us.all(func(u: RefCounted) -> bool: return u.orders.map(func(o: Dictionary) -> int: return o.get("u", 0)) == [house.id, own.id, ally.id]), "Shift queues two more")
	await key(KEY_A)
	await click(body(us[0]))
	ok(us[0].orders.size() == 3 and first(us[1]) == {"t": "attack", "u": us[0].id}, "one of them: the others attack him, he goes on")
	await key(KEY_S)
	sel.put([us[0].id])
	await key(KEY_A)
	await click(body(us[0]))
	ok(first(us[0]).get("t", "") == "amove", "one alone does not mean himself")
	var tank: RefCounted = put("howitzer", 1, mid + Vector2(-3, 4))[0]
	run(0.1)
	sel.put([tank.id])
	await key(KEY_A)
	move(body(fly))
	OS.delay_msec(60)
	await frame()
	ok(play.pointer.shape == "aim_dim", "the pointer is dim over whom they cannot hit")
	await click(body(fly))
	ok(say() == "Cannot hit air units" and tank.orders.is_empty() and not play.orders.aim.is_empty(), "and a click says why")
	await key(KEY_ESCAPE)


# --- who lies under the pointer ---

func show_up() -> void:
	for i in 40: # a few new bodies each time
		board.units.show_all(world, 1.0, false, 0.05)
	await frame()


func clear_away() -> void:
	for u: RefCounted in world.units.duplicate():
		if u.pos.distance_to(mid) < 15.0 and not u.d.has("resource") and not u.d.get("hall", false):
			world.gone(u)
	sel.put([])
	run(0.1)
	await frame()


func picking() -> void:
	# a crowd of all sizes, and points all over it: who is taken is he whose model is seen there
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var kinds := ["archer", "wolf", "rhino", "howitzer", "thornblade", "hulk", "bat", "moth", "skyhawk", "sun_reed", "ironbark", "brute", "runner", "quillback", "cruiser"]
	for i in 45:
		var u: RefCounted = world.spawn(kinds[i % kinds.size()], i % 3, mid + Vector2(rng.randf_range(-8, 8), rng.randf_range(-4, 4)))
		u.face = rng.randf() * TAU
		calm(u)
	for h: String in ["cellar", "archer_range"]:
		world.spawn(h, 0, world.on_grid(h, mid + Vector2(rng.randf_range(-6, 6), rng.randf_range(-4, 4))))
	run(1)
	await show_up()
	var hits := 0
	var right_ := 0
	for i in 700:
		var p: Vector2 = Vector2(rng.randf_range(0.15, 0.85), rng.randf_range(0.14, 0.7)) * hud.view
		var low := INF
		var seen: RefCounted = null
		for u: RefCounted in world.units:
			if not u.d.has("resource") and u.pos.distance_to(mid) < 15.0:
				var d: float = sel.pick._hit(u, board.cam.project_ray_origin(p), board.cam.project_ray_normal(p))
				if d < low:
					low = d
					seen = u
		if seen != null:
			hits += 1
			right_ += int(sel.at(p) == seen)
	ok(hits > 100 and right_ > hits * 0.96, "in a crowd %d of %d points give who is seen there" % [right_, hits])
	await clear_away()

	# each of them alone, at its middle, high and low, turned any way
	var wrong: Array = []
	for k: String in kinds + ["sapper", "cellar", "archer_range", "guard_tower"]:
		for turn in 3:
			var d: Dictionary = Defs.UNITS[k]
			var u: RefCounted = world.spawn(k, 0, world.on_grid(k, mid) if d.has("structure") else mid)
			calm(u)
			u.face = turn * 1.1
			run(0.1)
			await show_up()
			var spots: Array = [body(u)]
			if d.has("structure"):
				spots = [on(u.pos), on(u.pos + Vector2(-u.r, -u.r) * 0.85), on(u.pos + Vector2(u.r, u.r) * 0.85)]
			else:
				var rim: PackedVector2Array = sel.pick.shape(u).rim
				for q in rim:
					spots.append(body(u).lerp(q, 0.45))
			for p: Vector2 in spots:
				if sel.at(p) != u:
					wrong.append([k, turn, p, sel.at(p).kind if sel.at(p) != null else "nobody", board.cam.pick(p) - u.pos, sel.pick._out(sel.pick.shape(u), p)])
			if sel.at(body(u) + Vector2(0, 90) * hud.scale_of * (1.0 + u.r)) == u:
				wrong.append([k, "far below it"])
			world.gone(u)
			run(0.1)
	ok(wrong.is_empty(), "every kind is hit where it is seen, and not beside it %s" % [wrong.slice(0, 5)])

	# a flyer over one on foot, at the same spot of the screen
	var man := calm(world.spawn("archer", 0, mid))
	var ship := calm(world.spawn("cruiser", 0, mid + Vector2(0, 2.0)))
	run(0.1)
	await show_up()
	ok(sel.at(body(ship)) == ship and sel.at(body(man)) == ship, "a flyer covers who is below it")
	# a small one before a big one, and behind it
	await clear_away()
	var big := calm(world.spawn("hulk", 2, mid))
	var small := calm(world.spawn("wolf", 2, mid + Vector2(0.2, 2.0)))
	run(0.1)
	await show_up()
	ok(sel.at(body(small)) == small and sel.at(body(big)) == big, "a small one before a big one")
	small.pos = mid + Vector2(0, -1.9)
	small.was = small.pos
	await show_up()
	ok(sel.at(body(small)) == big, "not the one hidden behind it")
	# behind a house
	await clear_away()
	var house: RefCounted = world.spawn("archer_range", 0, world.on_grid("archer_range", mid))
	man = calm(world.spawn("archer", 0, house.pos + Vector2(0, 2.1)))
	run(0.1)
	await show_up()
	ok(sel.at(body(man)) == man and sel.at(on(house.pos)) == house, "somebody before a house")
	ok(sel.at(on(house.pos + Vector2(1.3, 1.3))) == house, "the house to its corners")
	# the fallen
	var at: Vector2 = body(man)
	world.kill(man, null)
	ok(sel.at(at) != man, "no fallen one")
	await clear_away()

	# box, double click, Ctrl and Shift, among two kinds and the ally's
	var a := put("archer", 4, mid + Vector2(-5, 1))
	var t := put("howitzer", 2, mid + Vector2(-5, -2))
	var ally := put("archer", 1, mid + Vector2(4, -2), 1)
	house = world.spawn("cellar", 0, world.on_grid("cellar", mid + Vector2(5, 2)))
	run(0.2)
	await show_up()
	await drag(body(t[0]) - Vector2(40, 50) * hud.scale_of, on(mid + Vector2(7, 4)))
	ok(sel.ids.size() == 6, "a box takes one's own units, no house and no ally (%d)" % sel.ids.size())
	await drag(body(a[3]) - Vector2(6, 30) * hud.scale_of, body(a[3]) + Vector2(8, 10) * hud.scale_of)
	ok(sel.ids == [a[3].id], "a small box takes the one it touches")
	await click(body(t[0]), "ctrl")
	ok(sel.ids.size() == 2 and sel.kinds() == ["howitzer"], "Ctrl takes all of a kind")
	await click(body(a[0]), "ctrl shift")
	ok(sel.ids.size() == 6, "with Shift besides what there was")
	OS.delay_msec(360)
	await click(body(a[1]), "shift")
	ok(sel.ids.size() == 5 and not a[1].id in sel.ids, "Shift takes one out")
	await click(body(ally[0]), "shift")
	ok(sel.ids.size() == 5, "the ally's do not join")
	OS.delay_msec(360)
	button(body(a[0]), MOUSE_BUTTON_LEFT, true)
	button(body(a[0]), MOUSE_BUTTON_LEFT, false)
	button(body(a[0]), MOUSE_BUTTON_LEFT, true)
	button(body(a[0]), MOUSE_BUTTON_LEFT, false)
	await frame()
	ok(sel.ids.size() == 4 and sel.kinds() == ["archer"], "a double click takes all of a kind")
	# an attack walk through one's own ranks
	await key(KEY_A)
	await click((body(a[0]) + body(a[1])) / 2.0)
	ok(first(a[0]).get("t", "") == "amove", "A between two of one's own is an attack walk")


# --- abilities of a group ---

func smart_casts() -> void:
	world.players[0].ups["storm"] = 1
	var us := put("sporecaller", 3, mid + Vector2(-5, 1))
	var foe := calm(put("hulk", 1, mid + Vector2(4, 1), 2)[0])
	foe.energy = 100.0
	for u: RefCounted in us:
		u.energy = 200.0
	us[2].energy = 10.0
	run(0.2)
	await show_up()
	sel.put(sel.ids_of(us))
	await frame()
	await key(KEY_T)
	await click(on(mid + Vector2(3, 3)))
	run(0.3)
	ok(us.map(func(u: RefCounted) -> bool: return u.cast_tick > 0) == [false, true, false], "one casts, the nearest that has the energy")
	us[0].cast_tick = -1
	us[1].ab_cd.clear()
	await key(KEY_F)
	move(body(foe))
	OS.delay_msec(60)
	await frame()
	ok(play.pointer.shape == "aim_hit", "the pointer shows a target")
	await click(body(foe), "shift")
	await click(body(foe), "shift")
	await shift(false)
	ok(us.filter(func(u: RefCounted) -> bool: return u.orders.any(func(o: Dictionary) -> bool: return o.get("a", "") == "backfire")).size() == 2, "a second cast goes to another")
	await key(KEY_S)
	var tank := calm(put("howitzer", 1, mid + Vector2(0, -2))[0])
	run(0.1)
	await show_up()
	await key(KEY_F)
	await click(body(tank))
	ok(say() == "It has no energy" and not play.orders.aim.is_empty(), "why somebody is no target is said (%s)" % say())
	await key(KEY_ESCAPE)
	var h := put("hacker", 1, mid + Vector2(-2, 3))
	h[0].energy = 200.0
	run(0.1)
	await show_up()
	sel.put([h[0].id])
	await frame()
	await key(KEY_C)
	await click(body(tank))
	ok(say() == "Only on an enemy", "also for a friend (%s)" % say())
	await key(KEY_ESCAPE)
