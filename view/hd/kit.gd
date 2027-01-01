extends RefCounted
## Baked pieces of the land: Kit.mesh("walls/wall_fan"). Files of art3d/hd/ are read as bytes. See docs/art-maps.md.

const Lod := preload("res://view/lod3d.gd")
const DIR := "res://art3d/hd/"
const CACHE := "user://art3d_hd/"
const Packer := preload("res://view/hd/packer.gd")

static var smooth := false # the look that goes with today's models; it has pictures and rocks of its own, the rest is shared
static var _sets := {}
static var _textures := {}
static var _sizes := {} # texture -> bytes, those a land has put together for itself too
static var _used := {} # by the map that is being opened
static var bytes := 0 # of textures the open map holds
static var at_once := _measured() # pack before anything shows: for whoever measures
static var packs := true # for tests
static var _wholes := {} # folder -> whether all of it is packed, as it was when the map was opened
static var _names: Array[String] = [] # read ahead
static var _images: Array[Image] = []
static var _task := -1


## A map stands: what the one before had and it has not is let go.
static func tidy() -> void:
	for all: Dictionary in [_sets, _textures, _sizes]:
		for name: String in all.keys():
			if not _used.has(name):
				all.erase(name)
	bytes = 0
	for name: String in _sizes:
		bytes += _sizes[name]


static func _measured() -> bool:
	for a in OS.get_cmdline_user_args():
		if a == "measure=1" or a == "pack=now" or a.begins_with("stress="):
			return true
	return false


## With its mipmaps, packed to a quarter where the card and this build of Godot can. Packing takes a second a sheet, so it is
## kept in user://. Until all of a folder is there its pictures are shown as they are, and packed meanwhile (packer.gd).
static func image(plain: String) -> Image:
	var name := _own(plain)
	var i: Image
	if _can_pack() and (at_once or _whole(name)):
		i = _packed(name)
	else:
		i = _early(name)
		if i == null:
			i = Packer.plain(_raw(name))
	bytes += i.get_data_size() - int(_sizes.get(name, 0))
	_sizes[name] = i.get_data_size()
	_used[name] = true
	return i


static func _can_pack() -> bool:
	return packs and RenderingServer.has_os_feature("bptc") and not "pack=0" in OS.get_cmdline_user_args() # software rendering unpacks them at a crawl


static func _raw(name: String) -> PackedByteArray:
	var raw := FileAccess.get_file_as_bytes(DIR + name + ".webp")
	assert(not raw.is_empty(), "no texture " + name)
	return raw


static func _kept(name: String) -> String:
	return CACHE + "%s_%x.bin" % [name.replace("/", "_"), hash(_raw(name))]


static func _packed(name: String) -> Image:
	var kept := _kept(name)
	if not FileAccess.file_exists(kept):
		var i := Packer.plain(_raw(name))
		if i.compress(Image.COMPRESS_BPTC) != OK or i.get_format() != Image.FORMAT_BPTC_RGBA:
			return i
		Packer.write(kept, name.replace("/", "_") + "_", i.get_width(), i.get_data())
		return i
	var f := FileAccess.open(kept, FileAccess.READ)
	var size := f.get_32()
	return Image.create_from_data(size, size, true, Image.FORMAT_BPTC_RGBA, f.get_buffer(f.get_length() - 4))


## Whether all pictures that may share an array with this one are packed: one array takes one format. What is not gets packed.
static func _whole(name: String) -> bool:
	var dir := name.get_base_dir()
	if smooth and dir == "smooth":
		dir = ""
	var key := dir + ("|smooth" if smooth and dir == "" else "")
	if not _wholes.has(key):
		_wholes[key] = true
		for d: String in [dir, "smooth"] if key.ends_with("|smooth") else [dir]:
			for f in DirAccess.get_files_at(DIR + d):
				if f.ends_with(".webp"):
					var one := d.path_join(f.get_basename()) if d != "" else f.get_basename()
					if not FileAccess.file_exists(_kept(one)):
						_wholes[key] = false
						Packer.add(DIR + one + ".webp", _kept(one), one.replace("/", "_") + "_")
	return _wholes[key]


## A map is about to be opened: reads the pictures its theme names, or that lie in its own folder, on the idle cores meanwhile.
static func begin(theme: String, text: String) -> void:
	end()
	_used.clear()
	_wholes.clear()
	if _can_pack():
		for name: String in _textures.keys(): # shown as they are before, packed by now
			if _textures[name].get_format() == Image.FORMAT_RGBA8 and (at_once or _whole(name)):
				_textures.erase(name)
	var names := {}
	for f in DirAccess.get_files_at(DIR + theme) if DirAccess.dir_exists_absolute(DIR + theme) else PackedStringArray():
		if f.ends_with(".webp"):
			names[theme + "/" + f.get_basename()] = true
	var r := RegEx.create_from_string("[a-z_0-9]+(/[a-z_0-9]+)*")
	for m in r.search_all(text):
		for name: String in [m.get_string(), m.get_string() + "_n", m.get_string().get_base_dir(), m.get_string().get_base_dir() + "_n"]:
			if name != "" and name != "_n" and not names.has(name) and FileAccess.file_exists(DIR + _own(name) + ".webp"):
				names[_own(name)] = true
	_names.assign(names.keys().filter(func(n: String) -> bool: return not _textures.has(n) and not (_can_pack() and (at_once or _whole(n)))))
	_images.clear()
	_images.resize(_names.size())
	if not _names.is_empty():
		var into := _images
		var from := _names.duplicate()
		_task = WorkerThreadPool.add_group_task(func(n: int) -> void: into[n] = Packer.plain(_raw(from[n])), from.size(), -1, false, "pictures of the land")


static func _early(name: String) -> Image:
	var n := _names.find(name)
	if n < 0:
		return null
	_wait()
	var i := _images[n]
	_names[n] = ""
	_images[n] = null
	return i


static func _wait() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_task)
		_task = -1


## It stands: what was read for nothing goes.
static func end() -> void:
	_wait()
	_names.clear()
	_images.clear()


static func _own(name: String, end := ".webp") -> String:
	return "smooth/" + name if smooth and FileAccess.file_exists(DIR + "smooth/" + name + end) else name


static func texture(plain: String) -> ImageTexture:
	var name := _own(plain)
	_used[name] = true
	if not _textures.has(name):
		_textures[name] = ImageTexture.create_from_image(image(plain))
	return _textures[name]


static func pieces(plain: String) -> Dictionary:
	var set_name := _own(plain, ".glb")
	_used[set_name] = true
	if not _sets.has(set_name):
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		var err := doc.append_from_buffer(FileAccess.get_file_as_bytes(DIR + set_name + ".glb"), "", state)
		assert(err == OK, "no pieces " + set_name)
		var root := doc.generate_scene(state)
		var all := {}
		for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
			all[String(m.name)] = Lod.mesh(m.mesh)
		root.free()
		_sets[set_name] = all
	return _sets[set_name]


## The files of pieces a text of a theme or plan speaks of.
static func sets_of(text: String) -> Array[String]:
	var out: Array[String] = []
	var r := RegEx.create_from_string("[a-z_0-9]+(/[a-z_0-9]+)+")
	for m in r.search_all(text):
		var name := _own(m.get_string().get_base_dir(), ".glb")
		if not name in out and FileAccess.file_exists(DIR + name + ".glb"):
			out.append(name)
	out.sort()
	return out


## "walls/wall_fan": the file art3d/hd/walls.glb, the piece wall_fan in it.
static func has(name: String) -> bool:
	return FileAccess.file_exists(DIR + name.get_base_dir() + ".glb") and pieces(name.get_base_dir()).has(name.get_file())


static func mesh(name: String) -> Mesh:
	assert(has(name), "no piece " + name)
	return pieces(name.get_base_dir())[name.get_file()]


static func material(set_name: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/hd_piece.gdshader")
	m.set_shader_parameter("skin", texture(set_name))
	m.set_shader_parameter("bump", texture(set_name + "_n"))
	m.set_shader_parameter("grain", texture("ground_dirt"))
	m.set_shader_parameter("grainy", 0.0 if smooth else 0.3)
	m.set_shader_parameter("dusty", 0.25 if smooth else 1.0)
	if set_name.get_file() == "rocks" and not smooth:
		m.set_shader_parameter("grain", texture("ground_rock"))
		m.set_shader_parameter("grainy", 0.35)
		m.set_shader_parameter("grain_size", 2.5)
	return m
