extends SceneTree
## godot --headless --path . -s tests/queue_check.gd
## The queues of houses in the stroke: five places, who is idle, the last cell of the grid takes one out, what is missing stands at the ore.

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
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1280, 720)
	play = board.play
	hud = play.hud
	board.open("moor")
	board.set_process(false)
	world = board.world
	world.players[0].ore = 5000.0
	world.players[0].gas = 5000.0
	var halls: Array = world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.kind == "archer_range")
	var a: RefCounted = halls[0]
	var b: RefCounted = halls[1]
	for i in 3:
		world.command(0, {"c": "train", "b": [a.id], "k": "archer"})
	a.queue[0].t = a.queue[0].total * 0.5
	# one alone
	play.select.put([a.id])
	await _frames()
	ok(_spots("q%d_" % a.id).size() == 3, "the three in the queue are shown")
	var rows: Array = hud.rows_of(a)
	ok(rows.size() == 5 and rows[2].live == false and rows[3].has("empty"), "two at work, one waits, two places are free")
	var ore: float = world.players[0].ore
	play.card.squares()[11].act.call()
	ok(a.queue.size() == 2 and world.players[0].ore == ore + 50.0, "the last cell of the grid takes the last out, and all of it comes back")
	# two together
	play.select.put([a.id, b.id])
	await _frames()
	var work: Dictionary = hud.work_of(a)
	ok(work.parts.size() == 2 and is_equal_approx(work.parts[0], 0.5) and not work.idle, "how far those at work are")
	ok(hud.work_of(b).idle, "the other is idle")
	ok(_spots("u%d" % b.id).size() == 1 and _spots("u%d" % b.id)[0].tip.call().text == "Idle", "and says so")
	ok(hud.work_of(world.unit(play.select.army()[0])).is_empty() and hud.work_of(play.select.halls()[0]).get("idle", false) == false, "units and a hall that makes none are not idle")
	# more to learn than there are cells
	var school: RefCounted = world.spawn("counting_house", 0, a.pos + Vector2(0, 9))
	var was: Array = school.d.ups
	play.select.put([school.id])
	var ids := func() -> Array: return play.card.squares().map(func(s: Dictionary) -> String: return s.get("id", ""))
	var first: Array = ids.call()
	ok(was.size() == 12 and first == was, "twelve upgrades in twelve cells")
	var keys: Array = play.card.squares().slice(4, 11).map(func(s: Dictionary) -> String: return s.k)
	var free: Array = was.filter(func(k: String) -> bool: return world.research_error(0, k) == "").slice(0, 4)
	for k: String in free:
		ok(world.command(0, {"c": "research", "b": school.id, "k": k}) == "", "%s is ordered" % k)
	ok(hud.rows_of(school).map(func(r: Dictionary) -> bool: return r.get("live", false)) == [true, true, true, false], "three are studied side by side, the fourth waits")
	var then: Array = ids.call()
	ok(then[11] == "cancel" and then[0] == was[11], "Cancel takes the last cell, and who stood there that of the first on its way")
	ok(was.all(func(k: String) -> bool: return k in then or k in free), "nobody is missing")
	while not school.queue.is_empty():
		world.command(0, {"c": "cancel", "b": school.id, "i": -1})
	world.players[0].ups[first[3]] = 1
	then = ids.call()
	ok(then[3] == was[11] and then.slice(4, 11) == first.slice(4, 11), "one is known: the twelfth takes its cell, the others stay")
	ok(play.card.squares().slice(4, 11).map(func(s: Dictionary) -> String: return s.k) == keys, "and keep their letters")
	world.players[0].ups.erase(first[3])
	world.players[0].ups["h_attack"] = 1
	ok(play.card.squares()[0].id == "h_attack" and play.card.squares()[0].badge == "II", "the next level is in the same cell")
	world.players[0].ups.erase("h_attack")
	play.select.put([a.id, b.id])
	# refused
	world.players[0].ore = 20.0
	play.tell({"c": "train", "b": [b.id], "k": "archer"})
	ok(b.queue.is_empty() and hud.short.get("ore", 0) == 30, "30 ore are missing, said at the ore")
	world.players[0].ore = 500.0
	world.players[0].supply = world.players[0].supply_max
	play.tell({"c": "train", "b": [b.id], "k": "archer"})
	ok(hud.short.has("army") and not hud.short.has("ore"), "or at the army, when it is full")
	await _frames()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _frames() -> void:
	hud.stale()
	for i in 4:
		await process_frame


func _spots(id: String) -> Array:
	return hud.panel.spots.filter(func(s: Dictionary) -> bool: return s.id.begins_with(id))
