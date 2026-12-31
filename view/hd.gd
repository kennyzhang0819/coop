extends RefCounted
## Loads the units of tools/models_hd from their bytes: art3d/units_hd/<name>.glb and its three pictures.

const SHADER := preload("res://view/shaders3d/unit_hd.gdshader")

static var DIR := "res://art3d/units_hd/"
static var facts := {} # index.json
static var _models := {}
static var _maps := {}
static var _paints := {}


static func has(name: String) -> bool:
	if facts.is_empty() and FileAccess.file_exists(DIR + "index.json"):
		facts = JSON.parse_string(FileAccess.get_file_as_string(DIR + "index.json"))
	return facts.has(name)


## A new one, in its owner's colour.
static func make(name: String, owner: Color, tone := 1.0) -> Node3D:
	if not _models.has(name):
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		_models[name] = doc.generate_scene(state) if doc.append_from_buffer(FileAccess.get_file_as_bytes(DIR + name + ".glb"), "", state) == OK else null
		if _models[name] != null:
			_steps(_models[name])
	if _models[name] == null:
		return null
	var node: Node3D = _models[name].duplicate()
	var mat := paint(name, owner, tone)
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		m.set_surface_override_material(0, mat) # not material_override: that is what cloaks and stasis put over it
	return node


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
		if i.load_webp_from_buffer(FileAccess.get_file_as_bytes(DIR + file + ".webp")) != OK:
			return null
		i.generate_mipmaps(file.ends_with("_n"))
		_maps[file] = ImageTexture.create_from_image(i)
	return _maps[file]
