extends SceneTree
## godot --headless --path . -s tools/sound/heroes.gd -- <out.wav> [me=regard] [seconds=45]: one hero in his yard, his four skills cast whenever they are
## ready, recorded for hear.py; prints which sounds were played. In real time.

const Mix := preload("res://tools/sound/mix.gd")


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var who := "hunger"
	var seconds := 45.0
	for a in args:
		if a.begins_with("me="):
			who = a.substr(3)
		elif a.begins_with("seconds="):
			seconds = float(a.substr(8))
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.merge({"mission": "yard", "me": who}, true)
	root.add_child(board)
	await process_frame
	var w: RefCounted = board.world
	var s: Node = board.play.sound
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
			var near: Array = w.near(h[0].pos, 12.0, 1)
			var k: String = ["q", "w", "e", "r"][i % 4]
			i += 1
			if not near.is_empty() and w.command(0, {"c": "skill", "k": k, "p": near[0].pos}) == "":
				marks.append([now, k])
	Mix.keep(args[0], got, marks)
	print("played: ", s.counts, " no voice: ", s.refused)
	quit()
