extends SceneTree
## godot --headless --path . -s tests/bigmap_check.gd
## What makes large maps cheap changes nothing one sees: kept land is the built land, the quick fog is the slow one, coarser forms
## keep skins and materials, and who is out of the picture comes back as he should be.

const Cache := preload("res://view/cache3d.gd")
const Fog := preload("res://view/fog3d.gd")
const Lod := preload("res://view/lod3d.gd")
const Ground := preload("res://view/ground.gd")
const Looks := preload("res://view/looks3d.gd")
const Dresser := preload("res://view/hd/dresser.gd")
const Units := preload("res://view/units3d.gd")
const Defs := preload("res://sim/defs.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	# keeping
	var made := [0]
	var tag := "check%d" % OS.get_process_id()
	var make := func() -> Dictionary:
		made[0] += 1
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, BoxMesh.new().get_mesh_arrays())
		return {"a": PackedFloat32Array([1.5, 2.5]), "m": m, "i": Image.create_empty(4, 4, false, Image.FORMAT_RGBA8)}
	Cache.keep(tag, [1, "x"], make)
	var again := Cache.keep(tag, [1, "x"], make)
	ok(made[0] == 1 and again.a == PackedFloat32Array([1.5, 2.5]) and again.m.get_surface_count() == 1 and again.i.get_width() == 4, "what was built once is not built again")
	Cache.keep(tag, [2, "x"], make)
	ok(made[0] == 2, "unless what it hangs on changed")
	ok(Cache.key(["res://view/ground.gd"]) != Cache.key(["res://view/lod3d.gd"]), "files count by their contents")
	for f in DirAccess.get_files_at(Cache.DIR):
		if f.begins_with(tag):
			DirAccess.remove_absolute(Cache.DIR + f)

	var map := Defs.read("res://data/maps/bell.json")
	var look: Dictionary = Looks.ALL.bell
	var a := Ground.new(map, look)
	var b := Ground.new(map, look)
	b._build(look) # by hand, on top of what was kept
	ok(a.walk == b.walk and a.open == b.open and a.rim == b.rim and a.key == b.key, "kept ground is the built ground")

	# a whole map in the detailed look
	var works := Defs.read("res://data/maps/foundry.json")
	Cache.never = true
	var one: RefCounted = Dresser.of(works, "foundry", Looks.ALL.foundry)
	Cache.never = false
	Dresser.of(works, "foundry", Looks.ALL.foundry).node.free() # so that it is kept
	var hits := Cache.hits
	var two: RefCounted = Dresser.of(works, "foundry", Looks.ALL.foundry)
	ok(Cache.hits > hits and one.builder.placed.size() == two.builder.placed.size() and one.builder.placed.hash() == two.builder.placed.hash(), "a kept map has the same %d pieces in the same places" % two.builder.placed.size())
	ok(one.land.weights.size() == two.land.weights.size() and range(one.land.weights.size()).all(func(i: int) -> bool: return one.land.weights[i].get_data() == two.land.weights[i].get_data()) and one.land.meshes.keys() == two.land.meshes.keys(), "and the same ground")
	ok(one.node.find_children("*", "", true, false).size() == two.node.find_children("*", "", true, false).size() and one.materials.size() == two.materials.size(), "in as many nodes and materials")
	one.node.free()
	two.node.free()

	# fog
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var same := true
	for turn in 20:
		var n := 176 * 160
		var sees := PackedByteArray()
		var knows := PackedByteArray()
		sees.resize(n)
		knows.resize(n)
		for k in 12:
			var from := rng.randi_range(0, n - 1)
			for i in range(from, mini(n, from + rng.randi_range(1, 3000))):
				knows[i] = 255
				if k % 3 == turn % 3:
					sees[i] = 255
		var slow := PackedByteArray()
		slow.resize(n * 2)
		for i in n:
			slow[i * 2] = sees[i]
			slow[i * 2 + 1] = knows[i]
		same = same and Fog.bytes(sees, knows) == slow
	ok(same, "the quick fog is the slow one")

	# coarser forms
	var u := Units.new(a)
	var fine := 0
	var simple: Array = JSON.parse_string(FileAccess.get_file_as_string("res://art3d/units/index.json")).keys() # fewer with every unit that is painted
	for art: String in [simple[0], simple[simple.size() / 2], simple[-1]]:
		var node: Node3D = Units._model(art)
		for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
			var bones := true
			for s in m.mesh.get_surface_count():
				bones = bones and (m.mesh.surface_get_format(s) & Mesh.ARRAY_FORMAT_BONES) != 0 and m.mesh.surface_get_material(s) != null
			fine += int(bones)
	ok(fine == 3 and Lod.after < Lod.before / 2, "models keep bones and materials, and come down from %d triangles to %d" % [Lod.before, Lod.after])

	# out of the picture
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.open("mesa")
	var w: RefCounted = board.world
	var man: RefCounted = w.spawn("archer", 0, w.near_free(Vector2(64, 34)))
	board.cam.look_at_place(Vector2(64, 30))
	board.units.show_all(w, 1.0, true, 0.05)
	var o: Dictionary = board.units.by_id[man.id]
	ok(o.n.visible and o.play.active, "who is in the picture moves")
	board.cam.look_at_place(Vector2(140, 130))
	board.units.show_all(w, 1.0, true, 0.05)
	ok(not o.n.visible and not o.play.active, "who is not does not")
	board.cam.look_at_place(Vector2(64, 30))
	board.units.show_all(w, 1.0, true, 0.05)
	ok(o.n.visible and o.play.active, "and does again")
	u.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
