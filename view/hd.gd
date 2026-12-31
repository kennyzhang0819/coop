extends RefCounted
## Loads the units of tools/models_hd from their bytes: art3d/units_hd/<name>.glb, .json, .lod and three pictures.

const SHADER := preload("res://view/shaders3d/unit_hd.gdshader")

static var DIR := "res://art3d/units_hd/"
static var facts := {} # name -> what its .json says
static var _models := {}
static var _looks := {} # name -> [names]
static var _maps := {}
static var _paints := {}


static func has(name: String) -> bool:
	if not facts.has(name):
		var path := DIR + name + ".json"
		facts[name] = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else {}
	return not facts[name].is_empty()


## A new one, in its owner's colour.
static func make(name: String, owner: Color, tone := 1.0) -> Node3D:
	if not _models.has(name):
		_models[name] = load_plain(name)
		if _models[name] != null:
			_steps(_models[name])
			_lods(name, _models[name])
	if _models[name] == null:
		return null
	var node: Node3D = _models[name].duplicate()
	var mat := paint(name, owner, tone)
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		m.set_surface_override_material(0, mat) # not material_override: that is what cloaks and stasis put over it
	return node


## Some come in several looks: <name>, <name>_2, <name>_3. Which one the n-th of them has.
static func pick(name: String, n: int) -> String:
	if not _looks.has(name):
		_looks[name] = [name, name + "_2", name + "_3"].filter(has)
	return _looks[name][n % _looks[name].size()]


## As it is in its file, without levels of detail and paint.
static func load_plain(name: String) -> Node3D:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_buffer(FileAccess.get_file_as_bytes(DIR + name + ".glb"), "", state) != OK:
		return null
	return doc.generate_scene(state)


## The coarser meshes share the points of the full one; Godot takes them by itself once a pixel is large enough.
static func _lods(name: String, model: Node3D) -> void:
	if not FileAccess.file_exists(DIR + name + ".lod"):
		return
	var d: Dictionary = bytes_to_var(FileAccess.get_file_as_bytes(DIR + name + ".lod").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP))
	var m: MeshInstance3D = model.find_children("*", "MeshInstance3D", true, false)[0]
	var old: ArrayMesh = m.mesh
	var arrays := old.surface_get_arrays(0)
	if arrays[Mesh.ARRAY_VERTEX].size() != int(d.points):
		push_warning(name + ": .lod belongs to another mesh")
		return
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], d.lods)
	mesh.surface_set_material(0, old.surface_get_material(0))
	m.mesh = mesh


## Treads go one link and start again: between the last picture of a link and the first they must not run back.
static func _steps(model: Node3D) -> void:
	for p: AnimationPlayer in model.find_children("*", "AnimationPlayer", true, false):
		for clip in p.get_animation_list():
			var a := p.get_animation(clip)
			for t in a.get_track_count():
				if str(a.track_get_path(t).get_concatenated_subnames()).begins_with("tread"):
					a.track_set_interpolation_type(t, Animation.INTERPOLATION_NEAREST)


static func paint(name: String, owner: Color, tone := 1.0) -> ShaderMaterial:
	var key := "%s|%s|%.2f" % [name, owner.to_html(), tone]
	if not _paints.has(key):
		var mat := ShaderMaterial.new()
		mat.shader = SHADER
		mat.set_shader_parameter("skin", _map(name + "_a"))
		mat.set_shader_parameter("bumps", _map(name + "_n"))
		mat.set_shader_parameter("stuff", _map(name + "_m"))
		mat.set_shader_parameter("owner", owner)
		mat.set_shader_parameter("tone", tone)
		_paints[key] = mat
	return _paints[key]


static func _map(file: String) -> ImageTexture:
	if not _maps.has(file):
		var i := Image.new()
		if i.load_dds_from_buffer(FileAccess.get_file_as_bytes(DIR + file + ".dds")) != OK:
			return null
		_maps[file] = ImageTexture.create_from_image(i)
	return _maps[file]
