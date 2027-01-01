extends SceneTree
## godot --headless --path . -s tests/arms_check.gd : the weapons of view/fx_arms.gd are drawn and end by themselves

const MID := Vector2(76, 51)

var failed := 0


func ok(yes: bool, what: String) -> void:
	print("%s  %s" % ["ok  " if yes else "FAIL", what])
	failed += int(not yes)


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	board.cam.look_at_place(MID)
	var w: RefCounted = board.world
	for q: Array in [["flamer", "during", 2.0], ["buggy", "during", 4.0], ["croc_set", "stands", 6.0], ["storm_lotus", "during", 8.0], ["nurse", "during", 4.0]]:
		var u: RefCounted = w.spawn(q[0], 0, MID)
		var t: RefCounted = w.spawn("rhino", 0 if q[0] == "nurse" else 2, MID + Vector2(q[2], 0))
		u.orders = [{"t": "hold"}]
		t.orders = [{"t": "hold"}]
		if q[0] == "nurse":
			u.energy = 200.0
			t.hp = 50.0
			ok(w.command(0, {"c": "order", "units": [u.id], "o": {"t": "cast", "a": "transfuse", "u": t.id}}) == "", "she may heal him")
		var most := 0
		for i in 60:
			show(board, w)
			most = maxi(most, board.fx.count()[q[1]])
		ok(most > 0, "%s: %d of %s" % [q[0], most, q[1]])
		for o: RefCounted in [u, t]:
			o.orders.clear()
			w.kill(o, null)
		for i in 60:
			show(board, w)
		ok(board.fx.count()[q[1]] == 0, "%s: and it is over" % q[0])
	print("all good" if failed == 0 else "%d failed" % failed)
	quit(failed)


func show(board: Node, w: RefCounted) -> void:
	w.step()
	board.fx.take(w)
	board.units.show_all(w, 1.0, true, 0.05)
	board.fx.show_all(w, 1.0, true, 0.05)
