extends SceneTree
## godot --headless --path . -s tests/place_check.gd
## A building in hand says why it does not fit while one points, in the words of the command that would be refused.

var bad := 0
var board: Node
var play: Node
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
	for me: String in ["marshal", "shepherd", "gardener"]:
		await _all(me)
	await _looks()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _fresh(me: String) -> void:
	board.setup.me = me
	board.open("moor")
	board.set_process(false)
	board.cam.set_process(false)
	world = board.world
	await process_frame


## Over the whole base and beyond: what is shown is what the command says, and every case comes up.
func _all(me: String) -> void:
	await _fresh(me)
	var at: Vector2 = play.select.halls()[0].pos
	var kind: String = {"marshal": "archer_range", "shepherd": "bone_altar", "gardener": "bower"}[me]
	var d: Dictionary = world.Defs.UNITS[kind]
	var seen := {}
	var wrong := 0
	for rich: bool in [false, true]:
		for y in range(-24, 25, 3):
			for x in range(-24, 25, 3):
				var p: Vector2 = play.orders.snap(kind, at + Vector2(x, y))
				world.players[0].ore = 1000.0 if rich else 40.0
				world.players[0].gas = 1000.0
				var q: Dictionary = play.marks.place.look(kind, p)
				seen[q.state] = true
				var n: int = world.units.size()
				var says: String = world.command(0, {"c": "build", "k": kind, "p": p})
				var right: bool = says == q.err and (q.state == "ok") == (says == "") and (q.state == "ground") == not q.bad.is_empty()
				if q.state == "poor":
					right = right and q.ore == int(d.cost[0]) - 40
				wrong += 0 if right else 1
				if world.units.size() > n: # so that the next place is as before
					world.command(0, {"c": "cancel", "b": world.units[-1].id, "i": -1})
					world.step()
	ok(wrong == 0, "%s: it says what the command says" % me)
	ok(["ok", "poor", "ground", "far"].all(func(s: String) -> bool: return seen.has(s)), "%s: %s" % [me, ", ".join(seen.keys())])


func _looks() -> void:
	await _fresh("marshal")
	var at: Vector2 = play.select.halls()[0].pos
	play.look(at + Vector2(8, 3))
	world.players[0].ore = 100.0
	play.orders.take_aim({"t": "build", "k": "archer_range"})
	play.orders.mouse = board.cam.unproject_position(Vector3(at.x + 7, board.ground.height_at(at + Vector2(7, 7)), at.y + 7))
	play.marks.draw(0.0)
	ok(play.marks.place.now.get("state", "") == "poor" and play.marks.place.now.ore == 50 and play.marks.ghost != null, "50 ore are missing, on good ground")
	world.players[0].ore = 500.0
	play.marks.draw(0.0)
	ok(play.marks.place.now.state == "ok", "and with the ore it fits at once")
	play.orders.quit_aim()
	play.marks.draw(0.0)
	ok(play.marks.place.now.is_empty() and play.marks.ghost == null, "put away, nothing is left")
