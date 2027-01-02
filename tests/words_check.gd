extends SceneTree
## One word for each thing in every text a player reads (docs/wording.md): unit, enemy, ally, air unit. Names of things and pictures' notes are left out.

const NEVER := "(?i)\\b(foes?|flyers?|troops?|soldiers?|whom|somebody|nobody|everybody|anybody|slain)\\b"
const LOOSE: Array[String] = ["name", "title", "who", "portrait", "picture", "what", "src", "blurb", "notes_for_us"] # a name, a tale, or for us alone
var bad := 0
var seen := 0
var never := RegEx.create_from_string(NEVER)


func _init() -> void:
	for dir: String in ["res://data", "res://data/missions"]:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".json"):
				_walk(JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(f))), dir.path_join(f))
	var said := RegEx.create_from_string("\"((?:[^\"\\\\]|\\\\.)* (?:[^\"\\\\]|\\\\.)*)\"")
	for dir: String in ["res://sim", "res://sim/missions", "res://view", "res://view/hud", "res://view/hunt"]:
		for f in DirAccess.get_files_at(dir) if DirAccess.dir_exists_absolute(dir) else PackedStringArray():
			if not f.ends_with(".gd"):
				continue
			for line in FileAccess.get_file_as_string(dir.path_join(f)).split("\n"):
				if not line.strip_edges().begins_with("#"):
					for m in said.search_all(line.get_slice(" # ", 0).get_slice(" ## ", 0)):
						_text(m.get_string(1), f)
	print("%d texts" % seen)
	print("all good" if bad == 0 and seen > 500 else "%d failed" % bad)
	quit(0 if bad == 0 and seen > 500 else 1)


func _walk(v: Variant, at: String) -> void:
	if v is Dictionary:
		for k: String in v:
			if not k in LOOSE:
				_walk(v[k], at + "/" + k)
	elif v is Array:
		for x: Variant in v:
			_walk(x, at)
	elif v is String and " " in v:
		_text(v, at)


func _text(t: String, at: String) -> void:
	if t[0] in " :,.)":
		return # code between two texts
	seen += 1
	var m := never.search(t)
	if m != null:
		bad += 1
		print("FAIL  %s: '%s' in: %s" % [at, m.get_string(), t])
