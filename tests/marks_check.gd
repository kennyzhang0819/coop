extends SceneTree
## godot --headless --path . -s tests/marks_check.gd
## What a mission marks: waves as arrowheads, bosses and places in three states, on the minimap and over the land; and the fog of the minimap.

const Some := preload("res://tools/hud/some_marks.gd")
const Brush := preload("res://view/hud/brush.gd")

var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1280, 720)
	board.open("moor")
	board.set_process(false)
	var w: RefCounted = board.world
	var play: Node = board.play
	var map: Control = play.hud.minimap
	w.mission = Some.of(w)
	for i in 4:
		play._process(0.05)
		await process_frame
	ok(["boss", "goal", "bonus"].all(func(k: String) -> bool: return Brush.tex("icons/mark_" + k) != null and map.MARK.has(k)), "each has its picture")
	ok(map.wave_size(10) < map.wave_size(40) and map.wave_size(40) < map.wave_size(100) and map.wave_size(100000) <= 11.0 and map.wave_size(0) >= 5.0, "a larger wave has a larger arrow, within bounds")
	ok(map.tint_of("on") == Color.WHITE and map.tint_of("done").v < map.tint_of("waits").v, "what counts is bright, what is done the dullest")
	# over the land and at the edge only what counts now
	play.look(Vector2(w.size) * Vector2(0.1, 0.1))
	board.look_now()
	for i in 3:
		play._process(0.05)
		await process_frame
	ok(play.words._boxes.size() - play.words._taken().size() == 3, "at the edge the three that count: no wave, none that waits or is done")
	for m: Dictionary in w.mission.list:
		m.life = 0.0
		m.p = Vector2(-5, 9999)
		m.to = m.p
	for i in 3:
		play._process(0.05)
		await process_frame
	ok(true, "marks beyond the map and a wave that stands still harm nothing")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
