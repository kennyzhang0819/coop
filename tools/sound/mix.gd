extends SceneTree
## godot --headless --path . -s tools/sound/mix.gd -- <out.wav> [foes=250]: records what a fight sounds like, as it leaves for the loudspeaker, for
## tools/sound/hear.py to measure. In real time: 6 s of quiet, 30 enemies, then all of them, skills of the three heroes in turn, a gate that bursts, won.

var board: Node
var s: Node
var cap := AudioEffectCapture.new()
var got := PackedVector2Array()
var marks: Array = [] # [second, what]


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var many := 250
	for a in args:
		if a.begins_with("foes="):
			many = int(a.substr(5))
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	s = board.play.sound
	board.cam.set_process(false)
	var w: RefCounted = board.world
	var mid: Vector2 = w.near_free(Vector2(62, 56))
	board.play.look(mid)
	board.cam.target = mid
	cap.buffer_length = 2.0
	AudioServer.add_bus_effect(0, cap)
	cap.clear_buffer()
	note("quiet")
	await wait(6)
	for i in 34:
		w.spawn(["archer", "archer", "archer", "sapper", "howitzer"][i % 5], 0, w.near_free(mid + Vector2(-8 + i % 17, 5 + i / 17 * 1.5))).hp = 4000.0
	foes(w, mid, 30)
	note("30 enemies")
	await wait(12)
	note("%d enemies" % many)
	for i in 8:
		foes(w, mid, many / 8)
		await wait(1.5)
	for who: String in s.Cues.SKILLS:
		for k: String in ["q", "w", "e", "r"]:
			var cue: String = s.Cues.SKILLS[who][k]
			note(cue)
			s.at(cue, mid, 2.0)
			await wait(3.0 if k == "r" else 1.6)
	note("gate")
	s._told("bell_lost")
	s.at("gate_burst", mid + Vector2(0, -12), 3.0)
	await wait(4)
	note("boss")
	s._told("horn")
	s.at("roar", mid + Vector2(0, -8), 3.0, 1.0, 2.0)
	s.at("warn", mid, 2.0, 1.0, 3.5)
	s.at("slam", mid, 0.0, 1.0, 4.8)
	await wait(6)
	note("won")
	s._told("won")
	await wait(7)
	keep(args[0], got, marks)
	print("played: ", s.counts, " found no voice: ", s.refused)
	quit()


func foes(w: RefCounted, mid: Vector2, n: int) -> void:
	for i in n:
		w.spawn(["shambler", "shambler", "runner", "shambler", "slinger", "brute"][i % 6], 2, w.near_free(mid + Vector2(-12 + i % 25, -13 - i / 25))).orders = [{"t": "amove", "p": mid + Vector2(0, 4)}]


func note(what: String) -> void:
	marks.append([got.size() / AudioServer.get_mix_rate(), what])


func wait(seconds: float) -> void:
	var to := got.size() + int(seconds * AudioServer.get_mix_rate())
	while got.size() < to:
		await process_frame
		got.append_array(cap.get_buffer(cap.get_frames_available()))


static func keep(path: String, sound: PackedVector2Array, notes: Array) -> void:
	var b := PackedByteArray()
	b.resize(sound.size() * 4)
	for i in sound.size():
		b.encode_s16(i * 4, int(clampf(sound[i].x, -1, 1) * 32767))
		b.encode_s16(i * 4 + 2, int(clampf(sound[i].y, -1, 1) * 32767))
	var v := AudioStreamWAV.new()
	v.format = AudioStreamWAV.FORMAT_16_BITS
	v.stereo = true
	v.mix_rate = int(AudioServer.get_mix_rate())
	v.data = b
	v.save_to_wav(path)
	FileAccess.open(path.get_basename() + ".json", FileAccess.WRITE).store_string(JSON.stringify(notes))
