extends RefCounted
## The sprites of the pixel look, written by tools/pixel3d/atlas.py: `sheets` has [x, y, width, height, left, top] of each
## frame, in texels, left and top from the middle of its cell. "archer*1", "fx/boom_s", "prop/rock".

const DIR := "res://art3d/pixel3d/"
static var sheets := {}
static var info := {} # art/kinds.json
static var views := {} # kind -> view -> what kinds.json says of a sheet: art/views.json, read by atlas.py too
static var fx := {} # art/fx.json
static var color: ImageTexture
static var normal: ImageTexture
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
	if FileAccess.file_exists("res://art/views.json"):
		views = JSON.parse_string(FileAccess.get_file_as_string("res://art/views.json"))
	color = ImageTexture.create_from_image(image("color"))
	normal = ImageTexture.create_from_image(image("normal"))


static func image(name: String) -> Image:
	var i := Image.new()
	var err := i.load_webp_from_buffer(FileAccess.get_file_as_bytes(DIR + name + ".webp"))
	assert(err == OK, "no picture " + name)
	i.convert(Image.FORMAT_RGBA8)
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
