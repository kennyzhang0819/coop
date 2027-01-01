extends "res://view/hd_moor/land.gd"
## The land of the painted moor: cut as the night moor's, covered with two pictures painted as a whole (tools/hd_map/painted/ground.py).


func paint() -> void:
	var m := ground_mat
	m.shader = load("res://view/shaders3d/painted_ground.gdshader")
	for k: String in ["corner", "land"]:
		var q: Array = look[k]
		m.set_shader_parameter("pic_" + k, Kit.texture("painted/ground_" + k))
		m.set_shader_parameter("box_" + k, Vector4(q[0], q[1], q[2], q[3]))
	shore = ImageTexture.create_from_image(shore_image)
	materials = [m]
	dress(m)
	for i: MeshInstance3D in node.get_children(): # its shade is in the picture
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
