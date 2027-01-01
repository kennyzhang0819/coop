extends SceneTree
## godot --headless --path . -s tests/arms_check.gd : the weapons of view/fx_arms.gd are drawn and end by themselves

const Spells := preload("res://view/fx_spells.gd")
const MID := Vector2(76, 51)

var failed := 0


func ok(yes: bool, what: String) -> void:
	print("%s  %s" % ["ok  " if yes else "FAIL", what])
	failed += int(not yes)


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	board.cam.look_at_place(MID)
	var w: RefCounted = board.world
	for q: Array in [["flamer", "during", 2.0], ["buggy", "during", 4.0], ["croc_set", "stands", 6.0], ["storm_lotus", "during", 8.0], ["nurse", "during", 4.0], ["pollen_mother", "during", 6.0]]:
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
	for k: String in board.fx.zones.PAINT:
		ok(not board.fx.zones.paint_of({"k": k, "team": 0}) in [Spells.FIRE, Spells.BLOOD], "our %s is not painted as a danger" % k)
	var text := FileAccess.get_file_as_string("res://view/shaders3d/spell_tones.gdshaderinc")
	var of_paint := 0
	var violet: Array[String] = []
	for line in text.get_slice("vec3[](", 1).get_slice(");", 0).split("\n", false):
		var c := line.split("vec3(", false)
		if c.size() > 2: # its body, the second of four tones; a hue between blue and magenta, and not grey
			var v := c[2].split_floats(",")
			var body := Color(v[0], v[1], v[2])
			if body.h > 0.66 and body.h < 0.90 and body.s > 0.25:
				violet.append(Spells.PAINTS[of_paint])
			of_paint += 1
	ok(of_paint == Spells.PAINTS.size(), "%d paints, as many as names" % of_paint)
	ok(violet == ["rot"], "violet is the Blight's alone: %s" % [violet])
	print("all good" if failed == 0 else "%d failed" % failed)
	quit(failed)


func show(board: Node, w: RefCounted) -> void:
	w.step()
	board.fx.take(w)
	board.units.show_all(w, 1.0, true, 0.05)
	board.fx.show_all(w, 1.0, true, 0.05)
