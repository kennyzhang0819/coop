extends RefCounted
## Pictures of units, read as bytes from art/ (it has a .gdignore), with the clips named in art/kinds.json.

static var info := {}
static var _tex := {}


static func tex(path: String) -> Texture2D:
	if not _tex.has(path):
		var img := Image.new()
		var ok := FileAccess.file_exists(path) and img.load_png_from_buffer(FileAccess.get_file_as_bytes(path)) == OK
		_tex[path] = ImageTexture.create_from_image(img) if ok else null
	return _tex[path]


static func draw(ci: CanvasItem, kind: String, clip: String, frame: int, at: Vector2, size: float, left: bool, tint := Color.WHITE) -> void:
	if info.is_empty():
		info = JSON.parse_string(FileAccess.get_file_as_string("res://art/kinds.json"))
	var i: Dictionary = info[kind]
	var a: Array = i.anims[clip] if i.anims.has(clip) else i.anims.values()[0]
	var cell := float(i.cell)
	var n := int(a[0]) + frame % int(a[1])
	var s := Vector2(cell, cell) * size
	ci.draw_texture_rect_region(tex("res://art/kinds/%s_sheet.png" % kind), Rect2(at - s / 2.0, Vector2(-s.x if left else s.x, s.y)), Rect2(n * cell, 0, cell, cell), tint)
