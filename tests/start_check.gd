extends SceneTree
## godot --headless --path . -s tests/start_check.gd
## What keeps the start short and the game after it smooth: pictures packed before it and read ahead, units loaded before they come, coarser forms on all cores, effects read once.

const Packer := preload("res://view/hd/packer.gd")
const Kit := preload("res://view/hd/kit.gd")
const Units := preload("res://view/units3d.gd")
const Lod := preload("res://view/lod3d.gd")
const Spells := preload("res://view/fx_spells.gd")
const TO := "user://start_check/"

var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	await process_frame
	var from := "res://art3d/hd/painted/clouds.webp"
	var i := Packer.plain(FileAccess.get_file_as_bytes(from))
	var bands := Packer.pack(i, func() -> bool: return false)
	var whole: Image = i.duplicate()
	whole.compress(Image.COMPRESS_BPTC)
	var fine := i.get_mipmap_offset(6) / 4 # in packed bytes; only the smallest levels are padded otherwise
	ok(bands.size() == whole.get_data().size() and bands.slice(0, fine) == whole.get_data().slice(0, fine), "packed in bands it is as packed whole")
	ok(Packer.pack(i, func() -> bool: return true).is_empty(), "and it stops when told to")

	DirAccess.make_dir_recursive_absolute(TO)
	FileAccess.open(TO + "clouds_abc123.bin", FileAccess.WRITE).store_8(1)
	Packer.add(from, TO + "clouds_ffff.bin", "clouds_")
	Packer.add(from, TO + "clouds_ffff.bin", "clouds_")
	ok(Packer.left() == 1, "asked for twice it is done once")
	var t := Time.get_ticks_msec()
	while Packer.left() > 0 and Time.get_ticks_msec() - t < 20000:
		await process_frame
	var f := FileAccess.open(TO + "clouds_ffff.bin", FileAccess.READ)
	ok(f != null and f.get_32() == i.get_width() and f.get_length() == bands.size() + 4, "it is written behind the game")
	ok(DirAccess.get_files_at(TO).size() == 1, "and the one before it is gone")
	f = null
	for n in DirAccess.get_files_at(TO):
		DirAccess.remove_absolute(TO + n)

	var field := Packer.plain(FileAccess.get_file_as_bytes("res://art3d/hd/painted_mesa_ground/ground_11.webp"))
	Kit.packs = false
	Kit.begin("painted_mesa", FileAccess.get_file_as_string("res://data/land/themes/painted_mesa.json"), "painted_mesa_ground/")
	ok("painted_mesa_ground/ground_11" in Kit._names and "painted_mesa/rocks_n" in Kit._names, "the pictures of a map are read ahead: %d" % Kit._names.size())
	ok(Kit.image("painted_mesa_ground/ground_11").get_data() == field.get_data() and not "painted_mesa_ground/ground_11" in Kit._names, "and are what is asked for")
	Kit.end()
	ok(Kit._names.is_empty() and Kit._images.is_empty() and Kit.image("painted_mesa_ground/ground_11").get_data() == field.get_data(), "afterwards they are read as ever")

	var some := {}
	for n: String in Kit.pieces("painted_mesa/stones"):
		some[n] = Kit.pieces("painted_mesa/stones")[n]
	var all := Lod.all(some)
	ok(all.keys() == some.keys() and some.keys().all(func(n: String) -> bool: return all[n].surface_get_arrays(0) == Lod.bare(some[n]).surface_get_arrays(0)), "coarser forms made side by side are those made one by one")
	ok(Spells.films() == Spells.films() and Spells.films().get_layers() == Spells.FILMS.size(), "the pictures of effects are read once")
	ok(Kit.at_once, "pictures are packed before the game, not behind it")
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.mission = "freight"
	root.add_child(board)
	await process_frame
	var late := []
	for d: Dictionary in board.World.Defs.UNITS.values():
		if d.race in ["humans", "blight"] and not d.has("resource") and not Units.Hd._models.has(d.art) and not Units._models.has(d.art):
			late.append(d.art)
	ok(late.is_empty(), "who may come to a mission is loaded before it starts: %s" % [late])
	board.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
