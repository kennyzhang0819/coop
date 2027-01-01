extends SceneTree
## Who dies cloaked lies there in his own colours: under the veil he would neither wither nor burn. A mirage keeps its own.

var bad := 0


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	board.cam.look_at_place(Vector2(66, 51))
	var w: RefCounted = board.world
	for kind: String in ["nightthorn", "watchpod", "thornblade"]:
		var u: RefCounted = w.spawn(kind, 0, Vector2(66, 51))
		u.mirage = kind == "thornblade"
		await _ticks(w, 8)
		var body: MeshInstance3D = board.units.by_id[u.id].meshes[0]
		_ok(body.material_override != null, kind + " is veiled while it lives")
		w.kill(u, null)
		await _ticks(w, 4)
		_ok(is_instance_valid(body) and (body.material_override != null) == u.mirage, kind + (": the mirage stays one" if u.mirage else " lies there without a veil"))
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _ticks(w: RefCounted, n: int) -> void:
	var to: int = w.tick + n
	for i in 2000:
		if w.tick >= to:
			return
		await process_frame
