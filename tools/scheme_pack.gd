extends SceneTree
## The last step of tools/scheme_masks.py: <folder> <art> ... -> art3d/units_painted/<art>_s.dds (BC7, with mipmaps).


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	for art in args.slice(1):
		var i := Image.load_from_file("%s/%s_s.png" % [args[0], art])
		i.convert(Image.FORMAT_RGBA8)
		i.generate_mipmaps()
		if i.compress_from_channels(Image.COMPRESS_BPTC, Image.USED_CHANNELS_RGBA) != OK or i.save_dds("res://art3d/units_painted/%s_s.dds" % art) != OK:
			printerr("FAIL ", art)
			quit(1)
			return
	quit()
