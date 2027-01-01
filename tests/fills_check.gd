extends SceneTree
## Who says in his facts that he shows his energy does so: empty, half, full, and while he gives.

const Defs := preload("res://sim/defs.gd")
const Hd := preload("res://view/hd.gd")
const Units := preload("res://view/units3d.gd")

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
	board.cam.look_at_place(Vector2(70, 56)) # what is out of the picture does not move
	var w: RefCounted = board.world
	var seen := 0
	for kind: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[kind]
		if not Hd.has(d.art) or not Units.facts_of(d.art).has("fills"):
			continue
		seen += 1
		var u: RefCounted = w.spawn(kind, 0, Vector2(70, 56))
		var shown: Array[float] = []
		for k: float in [0.0, 0.5, 1.0]:
			for i in 30:
				u.energy = u.energy_max * k
				await _ticks(w, 1)
			shown.append(board.units.by_id[u.id].fills.full)
		ok(shown[0] < 0.05 and absf(shown[1] - 0.5) < 0.05 and shown[2] > 0.95, "%s shows empty, half and full: %s" % [kind, shown])
		var me: SkeletonModifier3D = board.units.by_id[u.id].fills
		ok(me.turn.size() > 0 and not me.turn.has(-1) and me.all >= 0 and not me.any.has(-1), "%s has the bones its facts name" % kind)
		ok(me.flare < 0.1, "%s is calm while it gives nothing" % kind)
		var mate: RefCounted = w.spawn("thornblade", 0, Vector2(72, 57))
		mate.shield = 0.0
		u.energy = u.energy_max
		var most := 0.0
		for i in 24:
			await _ticks(w, 1)
			most = maxf(most, me.flare)
		ok(most > 0.5 and mate.shield > 0.0, "%s flares as it fills a shield (%.2f)" % [kind, most])
	ok(seen >= 1, "%d of them" % seen)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _ticks(w: RefCounted, n: int) -> void:
	var to: int = w.tick + n
	for i in 2000:
		if w.tick >= to:
			return
		await process_frame
