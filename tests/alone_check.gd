extends SceneTree
## godot --headless --path . -s tests/alone_check.gd
## One plays alone unless an ally is named: nothing of a second player in the sim or on the screen, his place is free land.

const World := preload("res://sim/world.gd")

var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func game(o: Dictionary) -> World:
	var w := World.new()
	w.begin(o.merged({"seed": 7}))
	return w


func his(w: World) -> int:
	return w.units.filter(func(u: RefCounted) -> bool: return u.owner == 1).size()


func _init() -> void:
	for m: String in ["moor", "foundry", "mesa"]:
		var w := game({"mission": m, "commanders": ["marshal"]})
		for i in 20 * 30:
			w.step()
		ok(his(w) == 0 and w.players[1].ore == 0.0 and w.players[1].supply == 0.0 and w.state == "playing", "%s: nobody in the second place" % m)
		ok(w.map.starts.size() == 1, "%s has one start" % m)
		var at := Vector2(w.map.expands[0][0], w.map.expands[0][1])
		var near := func(what: String) -> int: return w.units.filter(func(u: RefCounted) -> bool: return u.d.get("resource", "") == what and u.pos.distance_to(at) < w.MINES).size()
		w.players[0].ore = 5000.0
		ok(near.call("ore") >= 8 and near.call("gas") >= 2 and w.place_error(0, "citadel", at, false) == "", "%s: a free expansion there, %d ore and %d vents %s" % [m, near.call("ore"), near.call("gas"), w.place_error(0, "citadel", at, false)])
		for c: Dictionary in w.camps:
			if c.k == "bull":
				var had: float = w.players[0].mined
				for id: int in c.ids.duplicate():
					w.kill(w.unit(id), null)
				w._cleared(c)
				ok(w.players[0].mined - had >= c.d.pays[0] and w.players[1].ore == 0.0 and w.players[1].mined == 0.0, "%s: a camp pays the player and nobody else" % m)
				break
	ok(his(game({"mission": "trains", "commanders": ["marshal", "gardener"]})) > 10, "with an ally he has his base, on a map with a place for him")
	ok(his(game({"game": "freight", "commanders": ["marshal", "gardener"]})) == 0, "but the large maps have no place for him")

	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	for ally: String in ["", "gardener"]:
		board.setup.ally = ally
		for mission: String in ["", "freight"]:
			board.setup.mission = mission
			board.open("trains")
			var there := ally != "" and mission == ""
			ok((his(board.world) > 0) == there and board.play.hud.ally().is_empty() != there and ("bloomwood" in board._who_may_come()) == (ally != ""), "%s, %s: on the land, on the HUD and loaded" % ["freight" if mission != "" else "sandbox", "with him" if there else "without him nothing of him"])
	board.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
