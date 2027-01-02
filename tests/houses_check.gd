extends SceneTree
## Painted houses in the running game: who has a `work` clip shows it while it trains, and no longer.

const Board := preload("res://view/board3d.gd")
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
	board.cam.look_at_place(Vector2(66, 51)) # what is out of the picture does not move
	var w: RefCounted = board.world
	var seen := 0
	for kind: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[kind]
		if not d.has("b") or not Hd.has(d.art) or not Units.facts_of(d.art).get("clips", {}).has("work"):
			continue
		if Units.facts_of(d.art).clips.has("still"): # a drill: drill_check.gd
			continue
		seen += 1
		var u: RefCounted = w.spawn(kind, 0, Vector2(66, 51))
		await _ticks(w, 12 if not d.has("drill") else 60) # a drill digs itself in first
		var before := _clip(board, u)
		var makes: Array = d.get("makes", [])
		u.digging = d.has("drill")
		u.queue = [] if d.has("drill") else [{"k": makes[0] if not makes.is_empty() else "archer", "t": 0.0, "total": 900.0, "cost": [0, 0], "supply": 0}]
		await _ticks(w, 12)
		var during := _clip(board, u)
		u.queue.clear()
		u.digging = false
		await _ticks(w, 12)
		var after := _clip(board, u)
		ok(before == "idle" and during == "work" and after == "idle", "%s: %s, at work %s, then %s" % [kind, before, during, after])
		w.gone(u)
		await _ticks(w, 4)
	ok(seen >= 2, "%d houses have a clip for their work" % seen)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _clip(board: Node, u: RefCounted) -> String:
	var o: Dictionary = board.units.by_id.get(u.id, {})
	return str(o.play.current_animation) if o.get("play") != null else "-"


func _ticks(w: RefCounted, n: int) -> void:
	var to: int = w.tick + n
	for i in 2000:
		if w.tick >= to:
			return
		await process_frame
