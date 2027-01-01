extends SceneTree
## godot --headless --path . -s tests/trains_check.gd : a train trails smoke, its whole death is drawn and cleared away, a car alone too,
## the night mail is told from a freight, and what five cars cost

const Z := 78.5

var failed := 0
var board: Node
var w: RefCounted


func ok(yes: bool, what: String) -> void:
	print("%s  %s" % ["ok  " if yes else "FAIL", what])
	failed += int(not yes)


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.open("foundry")
	board.reveal = true
	w = board.world
	var fx: Node3D = board.fx
	var train := put(5, false)
	var was := ever()
	var took := run(60)
	ok(ever() - was > 100, "a train rolls in smoke and sparks: %d pieces" % (ever() - was))
	print("note  a train of five cars takes %.3f ms a frame" % took)
	var nodes: Array = train.map(func(u: RefCounted) -> Node3D: return board.units.by_id[u.id].n)
	w.kill(train[2], null)
	run(2)
	ok(fx.trains.count() == 1 and fx.trains._wrecks[0].nth == -1, "a car falls alone")
	run(20 * 8)
	await process_frame
	ok(fx.trains.count() == 0 and not is_instance_valid(nodes[2]), "and is cleared away")
	for u: RefCounted in train:
		if u.hp > 0.0:
			w.kill(u, null)
	run(2)
	var order: Array = fx.trains._wrecks.filter(func(q: Dictionary) -> bool: return not q.engine).map(func(q: Dictionary) -> float: return q.begins)
	var sorted := order.duplicate()
	sorted.sort()
	ok(fx.trains.count() == 5 and order == sorted and order[0] > 0.3 and order[-1] < 2.0, "the engine first, then its cars one after the other: %s" % [order])
	ok(train.all(func(u: RefCounted) -> bool: return not board.units.by_id.has(u.id)), "and nobody else plays their deaths")
	took = run(80)
	print("note  its death takes %.3f ms a frame, at most %.2f" % [took, worst])
	ok(fx.trains.count() == 5, "the wreck lies")
	run(20 * 12)
	await process_frame
	ok(fx.trains.count() == 0 and nodes.all(func(n: Variant) -> bool: return not is_instance_valid(n)), "and sinks")
	var mail := put(0, true)
	run(20)
	ok(fx.trains._near.size() == 1 and fx.trains._near[0][3], "the night mail is known")
	w.kill(mail[0], null)
	run(20 * 14)
	ok(fx.count().during == 0 and fx.count().wrecks == 0, "nothing is left")
	print("all good" if failed == 0 else "%d failed" % failed)
	quit(failed)


func put(cars: int, mail: bool) -> Array:
	var all: Array = []
	for i in cars + 1:
		var u: RefCounted = w.spawn("train_car" if i > 0 else "night_mail" if mail else "tank_train", 2, Vector2(60, 60))
		u.pos = Vector2(100 + i * 4.4, Z)
		u.was = u.pos
		u.face = PI
		u.tag = "car" if i > 0 else "mail" if mail else "train"
		u.orders = [{"t": "rail", "p": Vector2(1, Z), "v": 0.95} if i == 0 else {"t": "rail", "p": Vector2(1, Z), "v": 0.95, "lead": all[0].id, "gap": 4.4 * i}]
		all.append(u)
	board.cam.look_at_place(Vector2(106, Z))
	return all


var worst := 0.0

func run(ticks: int) -> float:
	var spent := 0.0
	worst = 0.0
	for i in ticks:
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		spent += board.fx.trains.took / 1000.0
		worst = maxf(worst, board.fx.trains.took / 1000.0)
	return spent / ticks


func ever() -> int:
	var n := 0
	for p: Node in board.fx.get_children():
		if p.get("ever") != null and not p.mat.shader.resource_path.ends_with("fx_bar.gdshader"):
			n += p.ever
	return n
