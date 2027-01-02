extends "res://view/hd/land.gd"
## The land of the painted moor: its turf ends where nobody walks, so that a cliff has room to come down; covered with 4 x 4 pictures painted as one (tools/hd_map/painted/ground.py).

var ground_mat := ShaderMaterial.new()
var shore: ImageTexture
var _tiles: Texture2DArray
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


func _heap() -> void:
	if look.get("tiers", false): # rock far from water rises a second time
		for i in ground.rim.size():
			if ground.rim[i] > 2.95:
				ground.rim[i] = 99.0
	super()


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


## Folder of the pictures of this land's ground: its plan's own, or its theme's.
func ground_art() -> String:
	return look.get("ground", theme.get("art", "painted/"))


## Where the pictures of a land of this size lie: first cell, how many cells they cover, how much of each is its own. `fit` in
## tools/hd_map/painted/ground.py.
static func box_of(size: Vector2i) -> Vector4:
	var side := ceili((maxi(size.x, size.y) + 16) / 4.0 / 8.0) * 8
	return Vector4(floori((size.x - 4 * side) / 2.0), floori((size.y - 4 * side) / 2.0), 4 * side, side * floorf(2016.0 / side) / 2048.0)


var _day: ImageTexture
var _day_image: Image


## The light of the day on this land (tools/hd_map/painted/light.py): c2, or what one starts the game with, `light=c1` or `light=a`. Never
## packed: it is small, and blocks would show in it.
func day() -> ImageTexture:
	if _day == null:
		var which := "c2"
		for a in OS.get_cmdline_user_args():
			if a in ["light=c1", "light=c2", "light=a"]:
				which = a.substr(6)
		_day_image = Image.new()
		_day_image.load_webp_from_buffer(FileAccess.get_file_as_bytes(Kit.DIR + ground_art() + "light/%s.webp" % which))
		_day = ImageTexture.create_from_image(_day_image)
	return _day


## All that is painted and takes this light.
func lit(m: ShaderMaterial) -> void:
	m.set_shader_parameter("day", day())
	m.set_shader_parameter("has_day", 1.0)


var _dust: Image


## What dust has for a colour here; alpha 1 where the ground is iron or cut stone (`open_` in tools/hd_map/painted/ground.py).
func dust(p: Vector2) -> Color:
	if _dust == null:
		_dust = Kit.image(ground_art() + "dust").duplicate() as Image
		if _dust.is_compressed():
			_dust.decompress()
	var box := box_of(ground.size)
	var at := Vector2i(clampi(int(p.x - box.x), 0, _dust.get_width() - 1), clampi(int(p.y - box.y), 0, _dust.get_height() - 1))
	var c := _dust.get_pixelv(at)
	day()
	var l := _day_image.get_pixelv(at) * 2.0
	return Color(minf(c.r * l.r, 1.0), minf(c.g * l.g, 1.0), minf(c.b * l.b, 1.0), c.a)


func paint() -> void:
	var m := ground_mat
	m.shader = load("res://view/shaders3d/painted_ground.gdshader")
	m.set_shader_parameter("tiles", tiles())
	if theme.has("day"):
		lit(m)
		m.set_shader_parameter("soil", Kit.texture("near/soil"))
		m.set_shader_parameter("near", 1.0)
	if theme.has("steep"): # where the land drops behind the pieces
		m.set_shader_parameter("rock", Color(String(theme.steep)))
	shore = ImageTexture.create_from_image(shore_image)
	materials = [m]
	m.set_shader_parameter("melt", float(not look.get("molten", []).is_empty()))
	hang(m)
	for i: MeshInstance3D in node.get_children(): # its shade is in the picture
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The pictures of the ground in one array, made once a map. Packed they take 90 MB of the card; until they are, each goes in at
## half its size.
func tiles() -> Texture2DArray:
	if _tiles != null:
		return _tiles
	var all: Array[Image] = []
	for n in 16:
		var i := Kit.image(ground_art() + "ground_%d%d" % [n / 4, n % 4])
		if Kit._can_pack() and not i.is_compressed():
			i = i.duplicate()
			i.clear_mipmaps()
			i.resize(1024, 1024, Image.INTERPOLATE_BILINEAR)
			i.generate_mipmaps()
		all.append(i)
	_tiles = Texture2DArray.new()
	_tiles.create_from_images(all)
	return _tiles
