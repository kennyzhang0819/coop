extends RefCounted
## Keeps what is slow to build in user://built/: Cache.keep("land", [map.rows, "res://view/ground.gd"], func() -> Dictionary: ...)
## What it hangs on is the key: values, and files (strings that begin with res://) by their contents. Change one and it is built anew.
## The Dictionary may hold numbers, arrays, images, textures and meshes (without materials). cache=no builds always. See docs/speed-maps.md.

const DIR := "user://built/"
const MOST := 40 # files; the oldest go

static var hits := 0
static var misses := 0


static var never := false # for tests


static func on() -> bool:
	return not never and not "cache=no" in OS.get_cmdline_user_args()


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


## What an object of a script holds that can be kept: its variables that are numbers, arrays, images, meshes. For builders that
## gather for a while: keep `state` after the slow part, and `restore` it into a new one instead of doing that part.
static func state(o: Object, but: Array[String] = []) -> Dictionary:
	var out := {}
	for v: Dictionary in o.get_property_list():
		if v.usage & PROPERTY_USAGE_SCRIPT_VARIABLE and not v.name in but and _plain(o.get(v.name)):
			out[v.name] = o.get(v.name)
	return out


static func restore(o: Object, from: Dictionary) -> void:
	for name: String in from:
		var now: Variant = o.get(name)
		if now is Array and now.is_typed():
			now.assign(from[name]) # a kept array may have lost its type
		else:
			o.set(name, from[name])


static func _plain(v: Variant) -> bool:
	if v is Array:
		return v.is_empty() or v.all(_plain) if v.size() < 64 else _plain(v[0]) and _plain(v[-1])
	if v is Dictionary:
		return v.values().all(_plain) and v.keys().all(_plain)
	if v is Object:
		return v is Image or v is ArrayMesh
	return not (v is Callable or v is Signal or v is RID or v is NodePath)


## Every file of a folder with one of these endings, to hang something on all of it.
static func files(dir: String, ends: Array[String]) -> Array:
	var out: Array = []
	for f in DirAccess.get_files_at(dir):
		if ends.any(func(e: String) -> bool: return f.ends_with(e)):
			out.append(dir.path_join(f))
	out.sort()
	return out


static func _tidy() -> void:
	var all: Array = []
	for f in DirAccess.get_files_at(DIR):
		all.append([FileAccess.get_modified_time(DIR + f), f])
	if all.size() > MOST:
		all.sort()
		for i in all.size() - MOST:
			DirAccess.remove_absolute(DIR + all[i][1])
