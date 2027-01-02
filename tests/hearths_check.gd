extends SceneTree
## godot --headless --path . -s tests/hearths_check.gd : houses smoke at their bones, show how badly they are hurt and stop when they are
## mended, show nothing off the screen or in the fog, and a town of them costs little

const MID := Vector2(70, 51)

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
	board.reveal = true
	board.cam.look_at_place(MID)
	w = board.world
	w.camps.clear() # or pumps rise where they stood
	for u: RefCounted in w.units.duplicate():
		if u.d.race == "wild":
			w.kill(u, null)
	ok(drawn(40) == 0, "an empty field shows nothing")
	for kind: String in ["bone_altar", "blight_hut", "smelter"]:
		var u := house(kind)
		ok(drawn(60) > 0, "%s: lives when whole" % kind)
		gone(u)
	for kind: String in ["counting_house", "great_den", "bower", "blight_shop"]: # who smokes by himself cannot show that it stops
		var u := house(kind)
		var whole := drawn(60)
		u.hp = u.hp_max * 0.5
		var hurt := drawn(60)
		u.hp = u.hp_max * 0.2
		var bad := drawn(60)
		ok(hurt > whole and bad > hurt, "%s: %d whole, %d hurt, %d badly" % [kind, whole, hurt, bad])
		u.hp = u.hp_max
		drawn(15)
		var after := drawn(60)
		ok(after <= whole * 1.1 + 2, "%s: and mended it stops (%d)" % [kind, after])
		u.hp = u.hp_max * 0.2
		board.cam.look_at_place(MID + Vector2(80, 9))
		drawn(15)
		ok(board.fx.hearths.count() == 0, "%s: nothing for what is off the screen" % kind)
		board.cam.look_at_place(MID)
		gone(u)
	var all: Array = []
	for i in 24:
		all.append(house(["smelter", "great_den", "bower", "blight_shop"][i % 4], Vector2(i % 6 - 2.5, i / 6 - 1.5) * 4.0))
		all[-1].hp = all[-1].hp_max * (0.2 if i % 2 else 0.5)
	drawn(20)
	ok(board.fx.hearths.count() > 12, "%d burning houses in the picture" % board.fx.hearths.count())
	var took := 0
	for i in 200:
		board.fx._passed = 0.016
		board.fx.show_all(w, 1.0, true, 0.016)
		var t := Time.get_ticks_usec()
		board.fx.hearths.show_all(w, 0.016)
		took += Time.get_ticks_usec() - t
	print("note  a town of them takes %.3f ms a frame" % (took / 200000.0))
	board.reveal = false
	w.sees.fill(0)
	board.fx.reveal = false
	board.fx.hearths._look(w)
	ok(board.fx.hearths.count() == 0, "nothing in the fog")
	print("all good" if failed == 0 else "%d failed" % failed)
	quit(failed)


func house(kind: String, off := Vector2.ZERO) -> RefCounted:
	var u: RefCounted = w.spawn(kind, 0, MID + off)
	u.built = 1.0
	u.hp = u.hp_max
	return u


func gone(u: RefCounted) -> void:
	w.kill(u, null)
	drawn(200)


## What `hearths` itself draws in so many frames of a twentieth, the world standing still.
func drawn(frames: int) -> int:
	var n := 0
	for i in frames:
		w.step()
		for u: RefCounted in w.units:
			if u.structure:
				u.hit_tick = w.tick
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		var was := ever()
		board.fx.hearths.show_all(w, 0.05)
		n += ever() - was
	return n


func ever() -> int:
	var n := 0
	for p: Node in board.fx.get_children():
		if p.get("ever") != null:
			n += p.ever
	return n
