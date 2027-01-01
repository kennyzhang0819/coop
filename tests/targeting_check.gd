extends "res://tests/controls_check.gd"
## godot --headless --path . -s tests/targeting_check.gd [-- size=1280x720 part=friends|pick|smart map=moor]
## What lies under the pointer is what one means, and an attack goes where it is clicked: with real mouse and key events.


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	play = board.play
	var size_ := "1280x720"
	var maps := ["moor", "foundry", "mesa"]
	var parts := {"friends": friends}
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
	ok(say() == "Cannot hit flyers" and tank.orders.is_empty() and not play.orders.aim.is_empty(), "and a click says why")
	await key(KEY_ESCAPE)
