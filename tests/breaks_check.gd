extends SceneTree
## The fortress as it is seen: who cheers, watches and falls back, the keep's bell, the hole round a hero behind it, a piece that is broken.

var bad := 0


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.look_at_place(Vector2(56, 60))
	board.cam.dist = 60.0
	var w: RefCounted = board.world
	var units: Node3D = board.units
	w.tick = 200
	var keep: RefCounted = w.spawn("fort_keep", 0, Vector2(64.5, 70.5))
	var wall: RefCounted = w.spawn("fort_wall", 0, Vector2(52, 52))
	var man: RefCounted = w.spawn("archer", 0, Vector2(52, 52))
	man.up = 2.4
	_show(units, w, 2)
	_want(_clip(units, man) == "watch", "who is on a wall looks about: " + _clip(units, man))
	units.cheer(man.id, w.tick)
	_show(units, w, 26)
	_want(_clip(units, man) == "cheer", "he cheers: " + _clip(units, man))
	_show(units, w, 60)
	_want(_clip(units, man) == "watch", "and looks about again: " + _clip(units, man))
	units.ring(keep.id)
	_show(units, w, 2)
	_want(_clip(units, keep) == "ring", "the bell rings: " + _clip(units, keep))
	wall.hp = wall.hp_max * 0.2
	_show(units, w, 2)
	_want(units.by_id[wall.id].stage == 2 and _clip(units, wall) == "breach", "it is broken")
	_want(units.by_id[keep.id].get("thin", 0.0) == 0.0, "nobody is behind the keep")
	var hero: RefCounted = w.spawn("pack_alpha", 0, Vector2(64.5, 64.0))
	_show(units, w, 20)
	_want(units.by_id[keep.id].get("thin", 0.0) > 0.8, "one sees the hero behind the keep")
	hero.pos = Vector2(64.5, 90.0)
	_show(units, w, 20)
	_want(units.by_id[keep.id].thin == 0.0, "the keep is whole again")
	print("breaks: ", "all good" if bad == 0 else "%d bad" % bad)
	quit(mini(bad, 1))


func _clip(units: Node3D, u: RefCounted) -> String:
	return units.by_id[u.id].play.assigned_animation


func _show(units: Node3D, w: RefCounted, ticks: int) -> void:
	for i in ticks:
		w.tick += 1
		units.show_all(w, 1.0, true, 0.05)
		for o: Dictionary in units.by_id.values():
			if o.play != null:
				o.play.advance(0.05)


func _want(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("  x ", what)
