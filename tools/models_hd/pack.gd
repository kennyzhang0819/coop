extends SceneTree
## The last step of build.py: godot --headless --path . -s tools/models_hd/pack.gd -- <folder> <name> ...
## Pictures as the graphics card reads them (BC7, BC5 for normals, with mipmaps), and two coarser meshes in <name>.lod.

const Hd := preload("res://view/hd.gd")
const Defs := preload("res://sim/defs.gd")
const KEEP := [0.45, 0.16] # how many triangles are left in the coarser two
const FAR := 1500 # triangles of the coarsest: what is over goes by its smallest parts. Not of houses, trains and foes with a name: they would stand there without roof or head
const FROM := [0.011, 0.03] # how large a pixel must be, in cells, for each to be shown

func _init() -> void:
	Defs.load_all()
	var args := OS.get_cmdline_user_args()
	Hd.DIR = args[0].trim_suffix("/") + "/"
	Hd.PAINTED_DIR = Hd.DIR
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
			if FileAccess.file_exists(Hd.DIR + "%s_%s.dds" % [name, t]): # the painted look has no normals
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
		var house := Defs.UNITS.values().any(func(d: Dictionary) -> bool: return d.get("art", "") == name and (d.has("b") or d.has("rail") or _named(d)))
		var keep: Array = [KEEP[0], 0.28] if Defs.UNITS.values().any(func(d: Dictionary) -> bool: return d.get("art", "") == name and (d.has("rail") or _named(d))) else KEEP # a train is six at most, and all long thin things
		for k in 0 if Hd.has(name) and Hd.facts[name].has("stays") else 2: # a fortress loses teeth and banners in a coarser mesh, and has few triangles
			var best := PackedInt32Array()
			for l in im.get_surface_lod_count(0):
				var got := im.get_surface_lod_indices(0, l)
				if best.is_empty() or absf(got.size() - full * keep[k]) < absf(best.size() - full * keep[k]):
					best = got
			if k == 1 and best.size() > FAR * 3 and not house:
				best = _largest(arrays[Mesh.ARRAY_VERTEX], best, FAR)
			if not best.is_empty() and best.size() < said[-1] * 3:
				out.lods[FROM[k]] = best
				said.append(best.size() / 3)
		var f := FileAccess.open(Hd.DIR + name + ".lod", FileAccess.WRITE)
		f.store_buffer(var_to_bytes(out).compress(FileAccess.COMPRESSION_GZIP))
		f.close()
		model.free()
		print("  %s: triangles %s, pictures %.1f MB on the card" % [name, said, bytes / 1048576.0])
	quit()

## A foe with a name: there is one of him.
func _named(d: Dictionary) -> bool:
	return d.get("src", "-") == "" and d.has("like") and int(d.get("supply", 0)) >= 8


## Only the largest loose parts of a mesh, as many as so many triangles allow.
func _largest(points: PackedVector3Array, index: PackedInt32Array, most: int) -> PackedInt32Array:
	var up := {} # place -> a place of the same part
	var find := func(x: Vector3) -> Vector3:
		while up[x] != x:
			up[x] = up[up[x]]
			x = up[x]
		return x
	for i in index:
		up[points[i]] = points[i]
	for t in range(0, index.size(), 3):
		for j in 2:
			up[find.call(points[index[t + j]])] = find.call(points[index[t + j + 1]])
	var parts := {}
	for t in range(0, index.size(), 3):
		var a := points[index[t]]
		var part: Dictionary = parts.get_or_add(find.call(a), {"area": 0.0, "index": PackedInt32Array()})
		part.area += (points[index[t + 1]] - a).cross(points[index[t + 2]] - a).length()
		part.index.append_array(index.slice(t, t + 3))
	var all: Array = parts.values()
	all.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.area > b.area)
	var out := PackedInt32Array()
	for part: Dictionary in all:
		if out.size() + part.index.size() <= most * 3:
			out.append_array(part.index)
	return out


func _fail(what: String) -> void:
	printerr("FAIL ", what)
	quit(1)
