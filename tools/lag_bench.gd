extends SceneTree
## From a click to the first picture that shows it, for the hero: godot --headless --fixed-fps 60 --path . -s tools/lag_bench.gd -- mode=stand yard=1 me=hunger [times=24]
## Turn: 15 degrees of 120 made. Step: a twentieth of a cell. Skill: its clip runs. Each at another moment of the tick. A click waits
## half a picture on the average until it is read; what the screen takes after that is not in it. docs/heroes.md, How it feels

const FRAME := 1000.0 / 60.0


func _init() -> void:
	var times := 24
	for a in OS.get_cmdline_user_args():
		if a.begins_with("times="):
			times = int(a.substr(6))
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	var w: RefCounted = board.world
	for i in 60:
		await process_frame
	var said := {"turn": [], "step": [], "skill q": [], "skill w": [], "skill e": [], "skill r": []}
	var way := 1.0
	for n in times:
		for what: String in ["walk", "q", "w", "e", "r"]:
			var h: RefCounted = w.mission.it(w)
			if h == null:
				break
			for k: String in w.mission.have:
				w.mission.have[k] = 1
				w.mission.next[k] = w.tick
			board.play.tell({"c": "order", "units": [h.id], "o": {"t": "stop"}})
			for i in 90 + n % 3 + (n / 3) % 2: # each time at another moment of the tick
				await _picture()
			var o: Dictionary = board.units.by_id[h.id]
			var turn: float = o.n.rotation.y
			var at: Vector3 = o.n.position
			way = -way
			var to: Vector2 = h.pos + Vector2.from_angle(-turn + way * 2.1) * 5.0
			if what == "walk":
				board.play.tell({"c": "order", "units": [h.id], "o": {"t": "move", "p": to}})
			elif board.play.tell({"c": "skill", "k": what, "p": to}) != "":
				continue
			var found := {}
			for i in 30:
				await _picture() # the picture that read the click is the first
				if what == "walk":
					if not found.has("turn") and absf(angle_difference(turn, o.n.rotation.y)) > 0.26:
						found["turn"] = i
					if not found.has("step") and Vector2(o.n.position.x - at.x, o.n.position.z - at.z).length() > 0.05:
						found["step"] = i
				elif not found.has("skill " + what) and _plays(o):
					found["skill " + what] = i
			for k: String in found:
				said[k].append((found[k] + 0.5) * FRAME)
	for k: String in said:
		var all: Array = said[k]
		if all.is_empty():
			print("%-8s not seen" % k)
			continue
		all.sort()
		print("%-8s %3.0f ms at best, %3.0f mostly, %3.0f at worst, of %d" % [k, all[0], all[all.size() / 2], all[-1], all.size()])
	print("ticks beside the drawing: %d" % board.clock.aside)
	board.free()
	quit()


## Nothing is drawn without a screen, so the clock is told that it was: it computes a tick beside that, as in the game.
func _picture() -> void:
	await process_frame
	RenderingServer.frame_pre_draw.emit()
	RenderingServer.frame_post_draw.emit()


func _plays(o: Dictionary) -> bool:
	return o.has("it") and o.it != null and o.it.did != "" and (o.play.current_animation in ["leap", "spew", "swallow", "famine", "cast_cap", "take_root", "cap_ring", "fruiting"] or o.get("layer") != null and o.layer.clip != null)
