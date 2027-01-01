extends "res://view/hd_moor/land.gd"
## The land of the painted moor: cut as the night moor's, covered with 4 x 4 pictures painted as one (tools/hd_map/painted/ground.py).

var _tiles: Texture2DArray


func paint() -> void:
	var m := ground_mat
	m.shader = load("res://view/shaders3d/painted_ground.gdshader")
	m.set_shader_parameter("tiles", tiles())
	shore = ImageTexture.create_from_image(shore_image)
	materials = [m]
	dress(m)
	for i: MeshInstance3D in node.get_children(): # its shade is in the picture
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The pictures of the ground in one array, made once a map. Packed they take 90 MB of the card; until they are, each goes in at
## half its size.
func tiles() -> Texture2DArray:
	if _tiles != null:
		return _tiles
	var all: Array[Image] = []
	for n in 16:
		var i := Kit.image("painted/ground_%d%d" % [n / 4, n % 4])
		if Kit._can_pack() and not i.is_compressed():
			i = i.duplicate()
			i.clear_mipmaps()
			i.resize(1024, 1024, Image.INTERPOLATE_BILINEAR)
			i.generate_mipmaps()
		all.append(i)
	_tiles = Texture2DArray.new()
	_tiles.create_from_images(all)
	return _tiles
