extends RefCounted
## Baked pieces of the land: Kit.mesh("walls/wall_fan"). Files of art3d/hd/ are read as bytes. See docs/art-maps.md.

const Lod := preload("res://view/lod3d.gd")
const DIR := "res://art3d/hd/"
const CACHE := "user://art3d_hd/"

static var smooth := false # the look that goes with today's models; it has pictures and rocks of its own, the rest is shared
static var _sets := {}
static var _textures := {}
static var _sizes := {} # texture -> bytes, those a land has put together for itself too
static var _used := {} # by the map that is being opened
static var bytes := 0 # of textures the open map holds


## A map is about to be built; `tidy` when it stands: what the one before had and it has not is let go.
static func begin() -> void:
	_used.clear()


static func tidy() -> void:
	for all: Dictionary in [_sets, _textures, _sizes]:
		for name: String in all.keys():
			if not _used.has(name):
				all.erase(name)
	bytes = 0
	for name: String in _sizes:
		bytes += _sizes[name]


## With its mipmaps, packed to a quarter where the card and this build of Godot can. Packing takes a second a sheet, so it is kept in user://.
static func image(plain: String) -> Image:
	var name := _own(plain)
	var raw := FileAccess.get_file_as_bytes(DIR + name + ".webp")
	assert(not raw.is_empty(), "no texture " + name)
	var pack := RenderingServer.has_os_feature("bptc") and not "pack=0" in OS.get_cmdline_user_args() # software rendering unpacks them at a crawl
	var file := name.replace("/", "_")
	var kept := CACHE + "%s_%x.bin" % [file, hash(raw)]
	var i := Image.new()
	if pack and FileAccess.file_exists(kept):
		var f := FileAccess.open(kept, FileAccess.READ)
		var size := f.get_32()
		var data := f.get_buffer(f.get_length() - 4)
		i = Image.create_from_data(size, size, true, Image.FORMAT_BPTC_RGBA, data)
	else:
		var err := i.load_webp_from_buffer(raw)
		assert(err == OK, "no texture " + name)
		i.convert(Image.FORMAT_RGBA8)
		i.generate_mipmaps()
		if pack and i.compress(Image.COMPRESS_BPTC) == OK and i.get_format() == Image.FORMAT_BPTC_RGBA:
			DirAccess.make_dir_recursive_absolute(CACHE)
			for old in DirAccess.get_files_at(CACHE):
				if old.begins_with(file + "_") and old.trim_prefix(file + "_").trim_suffix(".bin").is_valid_hex_number():
					DirAccess.remove_absolute(CACHE + old)
			var f := FileAccess.open(kept, FileAccess.WRITE)
			if f != null:
				f.store_32(i.get_width())
				f.store_buffer(i.get_data())
	bytes += 0 if _sizes.has(name) else i.get_data().size()
	_sizes[name] = i.get_data().size()
	_used[name] = true
	return i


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
