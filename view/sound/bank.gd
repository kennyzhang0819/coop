extends RefCounted
## The sounds of art/sound as streams. They are read once, all of them in some hundredths of a second.

const DIR := "res://art/sound/"
const RATE := 32000

static var all := {} # cue -> [AudioStreamWAV]


static func open() -> void:
	if not all.is_empty():
		return
	var names := Array(DirAccess.get_files_at(DIR))
	names.sort_custom(func(a: String, b: String) -> bool: return a.naturalnocasecmp_to(b) < 0)
	for f: String in names:
		if f.ends_with(".qoa"):
			var cue := f.get_basename().substr(0, f.get_basename().rfind("_"))
			if not all.has(cue):
				all[cue] = []
			all[cue].append(_stream(DIR + f, cue.begins_with("bed_")))


static func _stream(path: String, round_: bool) -> AudioStreamWAV:
	var s := AudioStreamWAV.new()
	s.data = FileAccess.get_file_as_bytes(path)
	s.format = AudioStreamWAV.FORMAT_QOA
	s.mix_rate = RATE
	if round_:
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = s.data[4] << 24 | s.data[5] << 16 | s.data[6] << 8 | s.data[7] # how many samples, as its head says
	return s
