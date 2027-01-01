extends RefCounted
## Drawn pictures of units and icons for the HUD, read as bytes from art/ (it has a .gdignore).

static var _tex := {}


static func tex(path: String) -> Texture2D:
	if not _tex.has(path):
		var img := Image.new()
		var ok := FileAccess.file_exists(path) and img.load_png_from_buffer(FileAccess.get_file_as_bytes(path)) == OK
		_tex[path] = ImageTexture.create_from_image(img) if ok else null
	return _tex[path]
