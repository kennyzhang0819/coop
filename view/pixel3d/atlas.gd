extends RefCounted
## The sprites of the pixel look, written by tools/pixel3d/atlas.py: `sheets` has [x, y, width, height, left, top] of each
## frame, in texels, left and top from the middle of its cell, all 0 for a frame nobody plays. "archer*1", "fx/boom_s", "prop/rock".

const DIR := "res://art3d/pixel3d/"
static var sheets := {}
static var info := {} # art/kinds.json
static var fx := {} # art/fx.json
static var maps := {} # the textures by their names in sprite.gdshaderinc
static var _foot := {}


static func open() -> void:
	if not sheets.is_empty():
		return
	sheets = JSON.parse_string(FileAccess.get_file_as_string(DIR + "atlas.json"))
	for k: String in sheets:
		for f: Array in sheets[k]:
			for i in f.size():
				f[i] = float(f[i])
	info = JSON.parse_string(FileAccess.get_file_as_string("res://art/kinds.json"))
	fx = JSON.parse_string(FileAccess.get_file_as_string("res://art/fx.json"))
	maps = {"index_map": _map("index", Image.FORMAT_RG8), "bump_map": _map("bump", Image.FORMAT_R8), "palette": _map("palette", Image.FORMAT_RGBA8)}


static func _map(name: String, format: Image.Format) -> ImageTexture:
	return ImageTexture.create_from_image(image(name, format))


static func image(name: String, format := Image.FORMAT_RGBA8) -> Image:
	var i := Image.new()
	var err := i.load_webp_from_buffer(FileAccess.get_file_as_bytes(DIR + name + ".webp"))
	assert(err == OK, "no picture " + name)
	i.convert(format)
	return i


static func sheet(d: Dictionary) -> String:
	return "%s*%s" % [d.art, String.num(float(d.scale), 3).trim_suffix(".0")]


## How far under the middle of its cell a kind stands, in texels: the lowest of its idle frames.
static func foot(name: String, pre := "") -> float:
	var key := name + pre
	if not _foot.has(key):
		var a: Dictionary = info[name.get_slice("*", 0)].anims
		var c: Array = a.get(pre + "idle", a.idle)
		var low := -1e9
		for i in int(c[1]):
			var f: Array = sheets[name][int(c[0]) + i]
			low = maxf(low, f[5] + f[3])
		_foot[key] = low
	return _foot[key]
