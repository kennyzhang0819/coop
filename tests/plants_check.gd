extends SceneTree
## godot --headless --path . -s tests/plants_check.gd
## The Plants in HD in a running board: the Thornblade charges in a clip of his own, and goes back to his walk after it.

const Units := preload("res://view/units3d.gd")
const Hd := preload("res://view/hd.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	Units.thrifty = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open("bell")
	var w: RefCounted = board.world
	var u: RefCounted = w.spawn("thornblade", 0, Vector2(62, 58))
	var plays := func() -> String:
		u.fire_tick = -999
		u.moving = true
		u.was = u.pos - Vector2(0.2, 0)
		board.units.show_all(w, 1.0, true, 0.05)
		return board.units.by_id[u.id].play.current_animation
	ok(plays.call() == "walk", "walks")
	w.add_buff(u, "charging", 2.5)
	ok(plays.call() == "charge", "charges in a clip of his own")
	var p: AnimationPlayer = board.units.by_id[u.id].play
	var facts: Dictionary = Hd.facts.thornblade.clips.charge
	ok(absf(p.speed_scale - 4.0 / float(facts.stride) * p.get_animation("charge").length) < 0.01, "as fast as his feet go: %.2f" % p.speed_scale)
	u.buffs.clear()
	ok(plays.call() == "walk", "and walks on after it")
	board.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
