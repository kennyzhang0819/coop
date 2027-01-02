extends SceneTree
## The heroes' skills on their bodies (view/stand/skills.gd): the clip of each, whole while he stands, over his steps while he walks.

const Skills := preload("res://view/stand/skills.gd")
const Hd := preload("res://view/hd.gd")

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
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/heroes.json")).heroes
	for art: String in Skills.BODIES:
		var u: RefCounted = w.spawn(art, 0, Vector2(66, 51))
		board.units.show_all(w, 1.0, true, 0.05)
		var o: Dictionary = board.units.by_id[u.id]
		ok(o.has("it"), art + " has his skills on")
		for k: String in Skills.BODIES[art].clips:
			var clip: String = Skills.BODIES[art].clips[k]
			var facts: Dictionary = Hd.facts[art].clips.get(clip, {})
			ok(not facts.is_empty() and absf(float(facts.hit) - float(data[art].skills[k].wait)) < 0.03, "%s: %s falls when its blow does" % [art, clip])
			for walks: bool in [false, true]:
				u.was = u.pos - (Vector2(0.2, 0) if walks else Vector2.ZERO)
				u.moving = walks
				w.events = [{"e": "skill", "u": u.id, "k": k, "pos": u.pos}]
				Skills.heard(board.units, w)
				w.events = []
				board.units.show_all(w, 1.0, true, 0.05)
				var whole: bool = o.play.current_animation == clip
				var laid: bool = o.get("layer") != null and o.layer.clip == o.play.get_animation(clip)
				ok(laid if walks else whole, "%s: %s as he %s" % [art, clip, "walks" if walks else "stands"])
				w.tick += 100
				board.units.show_all(w, 1.0, true, 0.05)
				ok(o.it.did == "", "%s: %s is over" % [art, clip])
		w.gone(u)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1
