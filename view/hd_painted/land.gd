extends "res://view/hd/land.gd"
## The land of the painted moor: its turf ends where nobody walks, so that a cliff has room to come down; covered with two pictures painted as a whole (tools/hd_map/painted/ground.py).

var ground_mat := ShaderMaterial.new()
var shore: ImageTexture
var shore_image: Image


func shape(behind := true) -> void:
	_draw_back()
	super(behind)
	var g := ground
	var b := PackedByteArray()
	b.resize(g.w * g.h)
	for i in b.size():
		b[i] = int(clampf(-g.rim[i] / 3.0, 0.0, 1.0) * 255.0)
	shore_image = Image.create_from_data(g.w, g.h, false, Image.FORMAT_L8, b)


## Turf of high ground ends where one walks no more, so that a cliff has the whole gap to come down in.
func _draw_back() -> void:
	var g := ground
	var low := PackedByteArray()
	var up := PackedByteArray()
	low.resize(g.w * g.h)
	up.resize(g.w * g.h)
	for y in g.size.y:
		for x in g.size.x:
			var c := g.cell(x, y)
			if c == 0:
				continue
			var i := (x + Ground.PAD) * 2 + (y + Ground.PAD) * 2 * g.w
			for v in 3:
				for u in 3:
					if c == 2 or c == 3:
						up[i + u + v * g.w] = 1
					else:
						low[i + u + v * g.w] = 1
	var dl := g._spread(low)
	var du := g._spread(up)
	for i in dl.size():
		if up[i] == 1 or dl[i] + du[i] > 4.5 or g.rim[i] < 1.0:
			continue
		_f[Ground.UPPER][i] = minf(_f[Ground.UPPER][i], 0.22 - du[i])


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
