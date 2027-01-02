extends SceneTree
## godot --headless --path . -s tools/sound/heroes.gd -- <out.wav> [me=regard] [seconds=45] [mission=stand] [at=300]: one hero in his yard or in Last Stand from
## second `at` on (up to there as fast as it goes), his four skills cast whenever they are ready, recorded for hear.py; prints which sounds were played.

const Mix := preload("res://tools/sound/mix.gd")


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var who := "hunger"
	var seconds := 45.0
	var mission := "yard"
	var at := 0.0
	for a in args:
		if a.begins_with("me="):
			who = a.substr(3)
		elif a.begins_with("mission="):
			mission = a.substr(8)
		elif a.begins_with("at="):
			at = float(a.substr(3))
		elif a.begins_with("seconds="):
			seconds = float(a.substr(8))
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.merge({"mission": mission, "me": who}, true)
	root.add_child(board)
	await process_frame
	var w: RefCounted = board.world
	var s: Node = board.play.sound
	while w.tick < at * w.TICK and w.state == "playing":
		w.step()
	var cap := AudioEffectCapture.new()
	cap.buffer_length = 3.0
	AudioServer.add_bus_effect(0, cap)
	board.cam.set_process(false)
	var got := PackedVector2Array()
	var marks: Array = [[0.0, who]]
	var next := 2.0
	var i := 0
	while got.size() < seconds * AudioServer.get_mix_rate():
		await process_frame
		got.append_array(cap.get_buffer(cap.get_frames_available()))
		var now := got.size() / AudioServer.get_mix_rate()
		var h: Array = w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and s.Cues.hero(u.kind) != "")
		if h.is_empty():
			continue
		board.cam.target = h[0].pos
		if now > next:
			next = now + 1.0
			h[0].hp = h[0].hp_max # he is to be heard, not to win
			var near: Array = w.near(h[0].pos, 12.0, 1)
			if near.is_empty():
				w.command(0, {"c": "order", "units": [h[0].id], "o": {"t": "amove", "p": w.units.filter(func(u: RefCounted) -> bool: return u.team == 1).reduce(func(a: RefCounted, b: RefCounted) -> RefCounted: return a if a != null and a.pos.distance_to(h[0].pos) < b.pos.distance_to(h[0].pos) else b, null).pos if w.units.any(func(u: RefCounted) -> bool: return u.team == 1) else h[0].pos}})
			var k: String = ["q", "w", "e", "r"][i % 4]
			i += 1
			if not near.is_empty() and w.command(0, {"c": "skill", "k": k, "p": near[0].pos}) == "":
				marks.append([now, k])
	Mix.keep(args[0], got, marks)
	print("played: ", s.counts, " no voice: ", s.refused)
	quit()
