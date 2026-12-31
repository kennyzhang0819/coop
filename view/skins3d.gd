extends RefCounted
## Pictures packed for the graphics card, to a quarter (BC7) where it can and this build of Godot can pack. Packing takes some
## tenths of a second each, so it is kept in user://skins/. pack=0 leaves them as they are. See docs/speed-maps.md.

const DIR := "user://skins/"

static var bytes := 0 # of all that went through here
static var _textures := {}


static func packs() -> bool:
	return RenderingServer.has_os_feature("bptc") and not "pack=0" in OS.get_cmdline_user_args()


## A .webp or .png with its mipmaps. `normal`: they stay unit vectors.
static func image(path: String, normal := false) -> Image:
	var raw := FileAccess.get_file_as_bytes(path)
	if raw.is_empty():
		return null
	var kept := DIR + "%s_%x%s.bin" % [path.get_file().get_basename(), hash(raw), "n" if normal else ""]
	if packs() and FileAccess.file_exists(kept):
		var f := FileAccess.open(kept, FileAccess.READ)
		var w := f.get_32()
		var h := f.get_32()
		var i := Image.create_from_data(w, h, true, Image.FORMAT_BPTC_RGBA, f.get_buffer(f.get_length() - 8))
		if i != null and not i.is_empty():
			bytes += i.get_data_size()
			return i
	var i := Image.new()
	if (i.load_png_from_buffer(raw) if path.ends_with(".png") else i.load_webp_from_buffer(raw)) != OK:
		return null
	i.convert(Image.FORMAT_RGBA8)
	i.generate_mipmaps(normal)
	if packs() and i.get_width() % 4 == 0 and i.get_height() % 4 == 0 and i.compress(Image.COMPRESS_BPTC) == OK and i.get_format() == Image.FORMAT_BPTC_RGBA:
		DirAccess.make_dir_recursive_absolute(DIR)
		var f := FileAccess.open(kept, FileAccess.WRITE)
		if f != null:
			f.store_32(i.get_width())
			f.store_32(i.get_height())
			f.store_buffer(i.get_data())
	bytes += i.get_data_size()
	return i


static func texture(path: String, normal := false) -> ImageTexture:
	if not _textures.has(path):
		var i := image(path, normal)
		_textures[path] = ImageTexture.create_from_image(i) if i != null else null
	return _textures[path]


## Pictures of one size as layers of one texture.
static func layers(paths: Array, normal := false) -> Texture2DArray:
	var all: Array[Image] = []
	for p: String in paths:
		all.append(image(p, normal))
	var t := Texture2DArray.new()
	t.create_from_images(all)
	return t
