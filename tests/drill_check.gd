extends SceneTree
## Houses that are built in a clip of their own (`rise`) and the drills on the ore: work while they dig, still without a hall.

const Defs := preload("res://sim/defs.gd")
const Units := preload("res://view/units3d.gd")

var bad := 0


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	board.cam.look_at_place(Vector2(66, 51)) # what is out of the picture does not move
	var w: RefCounted = board.world
	for kind: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[kind]
		if not d.has("b") or not Units.facts_of(d.art).get("clips", {}).has("rise"):
			continue
		var u: RefCounted = w.spawn(kind, 0, Vector2(66, 51))
		u.built = 0.5
		board.units.show_all(w, 1.0, true, 0.05)
		var o: Dictionary = board.units.by_id[u.id]
		var half: float = o.play.get_animation("rise").length * 0.5
		ok(o.play.assigned_animation == "rise" and absf(o.play.current_animation_position - half) < 0.05, kind + ": half built it is half way through its rise")
		u.built = 1.0
		board.units.show_all(w, 1.0, true, 0.05)
		ok(o.play.assigned_animation != "rise" and o.play.speed_scale > 0.0, kind + ": then it lives")
		if u.get("digging") != null and o.play.has_animation("still"):
			for digs: bool in [true, false]:
				u.set("digging", digs)
				board.units.show_all(w, 1.0, true, 0.05)
				ok(o.play.assigned_animation == ("work" if digs else "still"), "%s: digging %s, it shows %s" % [kind, digs, o.play.assigned_animation])
		w.gone(u)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1
