extends SceneTree
## godot --headless --path . -s tests/pages_check.gd
## A mission as the player meets it: chosen on the start page, its goals, its announcements with their marks, the last page, and back.

var bad := 0
var board: Node
var play: Node
var hud: CanvasLayer


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1280, 720)
	play = board.play
	hud = play.hud
	board.set_process(false)
	hud.menu.leave()
	await _frames()
	for id: String in ["game_freight", "me_marshal", "level_hard"]:
		_spot(id).act.call()
		await _frames()
	_spot("start").act.call()
	await _frames()
	var w: RefCounted = board.world
	ok(w.mission != null and w.difficulty == "hard" and board.name_of == w.mission.d.map and not hud.menu.visible and hud.top.visible, "Start: Night Freight, hard, on its own map")
	ok(hud.goals.goals.size() == 3 and hud.goals.timers.size() == 1, "its goals and the clock of the next train")
	_run(5.0)
	hud.over.announce("", "", "") # away with the greeting
	var warned: float = w.mission.d.trains[0].at - w.mission.d.warn
	_run(warned - w.tick * w.DT + 1.1)
	ok(hud.over.loud.get("s", "").begins_with("A train in") and hud.over.loud.more.begins_with("On the"), "the train is announced: %s / %s" % [hud.over.loud.get("s", ""), hud.over.loud.get("more", "")])
	ok(play.pings.any(func(p: Dictionary) -> bool: return p.k == "train") and w.mission.marks(w).any(func(m: Dictionary) -> bool: return m.what == "gate"), "with a mark where it comes in")
	var n: int = hud.over.news.size()
	play.mission.heard({"e": "say", "k": "wave", "bad": true, "pos": Vector2(40, 40), "text": "An attack is on its way"})
	ok(hud.over.loud.s.begins_with("A train in") and hud.over.news.size() == n + 1, "a wave is small news")
	await _frames()
	w.mission.finish(w, "won")
	play.heard()
	await _frames()
	ok(hud.menu.visible and hud.menu.over == "won" and play.mission.named() == "Night Freight, Hard", "the last page")
	ok(play.mission.score().size() == 6 and not _spot("restart").is_empty() and not _spot("leave").is_empty(), "with its numbers, Again and Back")
	_spot("restart").act.call()
	await _frames()
	ok(board.world != w and board.world.mission != null and board.world.difficulty == "hard" and not hud.menu.visible, "Again: the same once more")
	hud.menu.leave()
	await _frames()
	_spot("game_").act.call()
	await _frames()
	_spot("start").act.call()
	await _frames()
	ok(board.world.mission == null and hud.goals.goals.is_empty() and hud.over.loud.is_empty() and play.mission.score().is_empty(), "the sandbox has no goals")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _run(seconds: float) -> void:
	for i in ceili(seconds * 20):
		board.world.step()
		play.heard()


func _frames() -> void:
	board.set_process(false)
	hud.stale()
	for i in 4:
		await process_frame


func _spot(id: String) -> Dictionary:
	for s: Dictionary in hud.menu.spots:
		if s.id == id:
			return s
	return {}
