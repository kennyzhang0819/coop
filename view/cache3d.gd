extends RefCounted
## Keeps what is slow to build in user://built/: Cache.keep("land", [map.rows, "res://view/ground.gd"], func() -> Dictionary: ...)
## What it hangs on is the key: values, and files (strings that begin with res://) by their contents. Change one and it is built anew.
## The Dictionary may hold numbers, arrays, images, textures and meshes (without materials). cache=no builds always. See docs/speed-maps.md.

const DIR := "user://built/"
const MOST := 40 # files; the oldest go

static var hits := 0
static var misses := 0


static func on() -> bool:
	return not "cache=no" in OS.get_cmdline_user_args()


static func key(of: Array) -> String:
	var parts: PackedStringArray = [Engine.get_version_info().hash]
	for v: Variant in of:
		parts.append(FileAccess.get_md5(v) if v is String and v.begins_with("res://") else _sum(v))
	return "|".join(parts).md5_text()


static func _sum(v: Variant) -> String:
	var h := HashingContext.new()
	h.start(HashingContext.HASH_MD5)
	h.update(var_to_bytes(v))
	return h.finish().hex_encode()


static func keep(what: String, of: Array, make: Callable) -> Dictionary:
	if not on():
		return make.call()
	var path := "%s%s-%s.res" % [DIR, what, key(of)]
	if FileAccess.file_exists(path):
		var r := ResourceLoader.load(path, "Resource", ResourceLoader.CACHE_MODE_IGNORE)
		if r != null and r.has_meta("v"):
			hits += 1
			return r.get_meta("v")
	misses += 1
	var v: Dictionary = make.call()
	DirAccess.make_dir_recursive_absolute(DIR)
	var box := Resource.new()
	box.set_meta("v", v)
	# under another name first: two games may build at once, and one may be stopped half way
	var half := "%s%s-%d.tmp.res" % [DIR, what, OS.get_process_id()]
	if ResourceSaver.save(box, half, ResourceSaver.FLAG_COMPRESS) == OK:
		DirAccess.rename_absolute(half, path)
		_tidy()
	return v


static func _tidy() -> void:
	var all: Array = []
	for f in DirAccess.get_files_at(DIR):
		all.append([FileAccess.get_modified_time(DIR + f), f])
	if all.size() > MOST:
		all.sort()
		for i in all.size() - MOST:
			DirAccess.remove_absolute(DIR + all[i][1])
