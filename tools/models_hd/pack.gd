extends SceneTree
## The last step of build.py: godot --headless --path . -s tools/models_hd/pack.gd -- <folder> <name> ...
## Pictures as the graphics card reads them (BC7, BC5 for normals, with mipmaps), and two coarser meshes in <name>.lod.

const Hd := preload("res://view/hd.gd")
const KEEP := [0.45, 0.16] # how many triangles are left in the coarser two
const FROM := [0.011, 0.03] # how large a pixel must be, in cells, for each to be shown

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	Hd.DIR = args[0].trim_suffix("/") + "/"
	for name in args.slice(1):
		var bytes := 0
		for t: String in ["a", "n", "m"]:
			var raw: String = Hd.DIR + "raw/%s_%s.png" % [name, t]
			if FileAccess.file_exists(raw):
				var i := Image.new()
				if i.load_png_from_buffer(FileAccess.get_file_as_bytes(raw)) != OK:
					_fail(name + ": cannot read " + raw)
					return
				i.convert(Image.FORMAT_RGBA8)
				i.generate_mipmaps(t == "n")
				var err := i.compress_from_channels(Image.COMPRESS_S3TC, Image.USED_CHANNELS_RG) if t == "n" else i.compress_from_channels(Image.COMPRESS_BPTC, Image.USED_CHANNELS_RGBA)
				if err != OK or i.save_dds(Hd.DIR + "%s_%s.dds" % [name, t]) != OK:
					_fail(name + ": cannot compress " + t)
					return
				DirAccess.remove_absolute(raw)
			bytes += FileAccess.get_file_as_bytes(Hd.DIR + "%s_%s.dds" % [name, t]).size()
		var model := Hd.load_plain(name)
		if model == null:
			_fail(name + ": does not load")
			return
		var mesh: ArrayMesh = (model.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		var arrays := mesh.surface_get_arrays(0)
		var im := ImporterMesh.from_mesh(mesh)
		im.generate_lods(60.0, 25.0, [])
		var full: int = arrays[Mesh.ARRAY_INDEX].size()
		var out := {"points": arrays[Mesh.ARRAY_VERTEX].size(), "lods": {}}
		var said: Array[int] = [full / 3]
		for k in 2:
			var best := PackedInt32Array()
			for l in im.get_surface_lod_count(0):
				var got := im.get_surface_lod_indices(0, l)
				if best.is_empty() or absf(got.size() - full * KEEP[k]) < absf(best.size() - full * KEEP[k]):
					best = got
			if not best.is_empty() and best.size() < said[-1] * 3:
				out.lods[FROM[k]] = best
				said.append(best.size() / 3)
		var f := FileAccess.open(Hd.DIR + name + ".lod", FileAccess.WRITE)
		f.store_buffer(var_to_bytes(out).compress(FileAccess.COMPRESSION_GZIP))
		f.close()
		model.free()
		print("  %s: triangles %s, pictures %.1f MB on the card" % [name, said, bytes / 1048576.0])
	quit()

func _fail(what: String) -> void:
	printerr("FAIL ", what)
	quit(1)
