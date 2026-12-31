extends RefCounted
## Baked pieces of the land: Kit.mesh("walls", "wall_fan"). Files of art3d/hd/ are read as bytes. See docs/art-maps.md.

const DIR := "res://art3d/hd/"

static var _sets := {}
static var bytes := 0 # of textures


static func image(name: String) -> Image:
	var i := Image.new()
	var err := i.load_webp_from_buffer(FileAccess.get_file_as_bytes(DIR + name + ".webp"))
	assert(err == OK, "no texture " + name)
	i.convert(Image.FORMAT_RGBA8)
	i.generate_mipmaps()
	bytes += i.get_data().size()
	return i


static func texture(name: String) -> ImageTexture:
	return ImageTexture.create_from_image(image(name))


static func pieces(set_name: String) -> Dictionary:
	if not _sets.has(set_name):
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		var err := doc.append_from_buffer(FileAccess.get_file_as_bytes(DIR + set_name + ".glb"), "", state)
		assert(err == OK, "no pieces " + set_name)
		var root := doc.generate_scene(state)
		var all := {}
		for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
			all[String(m.name)] = m.mesh
		root.free()
		_sets[set_name] = all
	return _sets[set_name]


static func mesh(set_name: String, piece: String) -> Mesh:
	assert(pieces(set_name).has(piece), "no piece %s in %s" % [piece, set_name])
	return pieces(set_name)[piece]


static func material(set_name: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/hd_piece.gdshader")
	m.set_shader_parameter("skin", texture(set_name))
	m.set_shader_parameter("bump", texture(set_name + "_n"))
	return m
