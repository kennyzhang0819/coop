extends SceneTree
## godot --headless --path . -s tests/art_map_check.gd [-- map=moor]
## Every map with a plan in data/land/, or one.
## In both looks the art map builds from its cells, nothing large stands where one walks, the ground is where units stand, and it keeps
## to its budget.

const LOW := 0.35 # metres over the ground: what is lower one walks over
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var scene: Node = load("res://scenes/art_map.tscn").instantiate()
	scene.Kit.at_once = true # what is shown unpacked on a first start is not what it is held to
	root.add_child(scene)
	await process_frame
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("map="):
			only = a.substr(4)
	for file in DirAccess.get_files_at("res://data/land"):
		var name := file.get_basename()
		if only != "" and only != name:
			continue
		for smooth: bool in ([true, false] if name == "yard" else [false]):
			print("-- ", name, ", smooth" if smooth else "")
			scene.Kit.smooth = smooth
			if name != scene.name_of or name == "yard":
				scene.name_of = name
				scene.begin()
			check(scene)
		if FileAccess.file_exists("res://data/maps/%s.json" % name):
			sinks(name)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


## What a map calls chasm or water lies low, seen through the board itself, as the game opens it.
func sinks(name: String) -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.name_of = name
	board.Units.hd = true
	root.add_child(board)
	var g: RefCounted = board.ground
	if g == null or board.dresser == null:
		ok(false, "the board opens with it")
		board.free()
		return
	var filled := 0
	var low := 0
	for s: Dictionary in board.world.map.scenery:
		if s.kind in ["chasm", "water"]:
			for y in range(int(s.box[1]) + 3, int(s.box[3]) - 3, 2):
				for x in range(int(s.box[0]) + 3, int(s.box[2]) - 3, 2):
					var p := Vector2(x + 0.5, y + 0.5)
					if g.sample(g.open, p) > 2.5:
						low += 1
						filled += int(g.sample(g.rim, p) > 0.0)
	ok(board.dresser != null and low > 50 and filled == 0, "on the board its chasms and waters are open, %d places of %d are filled" % [filled, low])
	board.free()


func check(scene: Node) -> void:
	if scene.builder == null or scene.land == null: # a script error does not stop Godot
		ok(false, "its land is built at all")
		return
	var g: RefCounted = scene.ground
	var placed: Array = scene.builder.placed
	ok(placed.size() > 300 and scene.land.tris > 5000, "it builds: %d pieces, land of %d triangles" % [placed.size(), scene.land.tris])

	var over := {}
	var shapes := {}
	var ours := {} # ore and vents are the sim's, and stand on their own cells
	for q: Array in scene.map.ore:
		for x in [-1, 0]:
			ours[Vector2i(floori(q[0] + x + 0.01), floori(q[1]))] = true
	for q: Array in scene.map.vents:
		for y in range(-1, 2):
			for x in range(-1, 2):
				ours[Vector2i(floori(q[0]) + x, floori(q[1]) + y)] = true
	for p: Dictionary in placed:
		if p.piece in scene.dress.theme.get("growth", []): # growth does not hinder
			continue
		var room: float = 1.6 if p.piece in scene.dress.theme.get("overhead", []) else 999.0 # one walks under branches
		if not shapes.has(p.piece):
			shapes[p.piece] = scene.Kit.mesh(p.piece).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for v: Vector3 in shapes[p.piece]:
			var at: Vector3 = p.at * v
			var c := Vector2i(floori(at.x), floori(at.z))
			if g.cell(c.x, c.y) != 0 and not ours.has(c) and at.y > g.height_at(Vector2(at.x, at.z)) + LOW and at.y < g.height_at(Vector2(at.x, at.z)) + room:
				var deep := minf(minf(at.x - c.x, c.x + 1 - at.x), minf(at.z - c.y, c.y + 1 - at.z))
				if g.sample(g.open, Vector2(at.x, at.z)) <= 0.0 and deep > 0.12:
					over["%s at %d, %d" % [p.piece, p.at.origin.x, p.at.origin.z]] = true
	ok(over.is_empty(), "nothing large stands on a cell one walks on %s" % [over.keys()])

	var off := 0.0
	for y in g.size.y:
		for x in g.size.x:
			var c: int = g.cell(x, y)
			if c != 0 and not scene.ground.steep.any(func(q: Rect2i) -> bool: return Vector2(q.position).distance_to(Vector2(x, y)) < 5.0):
				var h: float = g.height_at(Vector2(x + 0.5, y + 0.5))
				off = maxf(off, 0.0 if c == 3 else absf(h - (2.0 if c == 2 else 0.0)))
	ok(off < 0.001, "low ground lies at 0, high at 2 (%.3f off)" % off)

	ok(scene.dress.builder.missing.is_empty(), "every piece of its plan is made %s" % [scene.dress.builder.missing.keys()])
	var small: bool = scene.name_of == "yard"
	var tris := 0
	var draws := 0
	for m in scene.find_children("*", "GeometryInstance3D", true, false):
		if m is MultiMeshInstance3D:
			tris += m.multimesh.mesh.get_faces().size() / 3 * m.multimesh.instance_count
			draws += 1
		elif m is MeshInstance3D and m.mesh != null and m.get_parent() == scene.land.node:
			tris += m.mesh.get_faces().size() / 3
			draws += m.mesh.get_surface_count()
	ok(tris < (700000 if small else 9000000) and draws < (420 if small else 4000), "the whole land: %d draws, %d triangles, without shadows" % [draws, tris])
	ok(scene.air.lights <= (40 if small else 400), "%d lights without shadows" % scene.air.lights)
	# all that is held at a time, however many maps were open before
	ok(scene.Kit.bytes < 250 * 1048576, "%d MB of textures held, packed, in %d sheets" % [scene.Kit.bytes / 1048576, scene.Kit._sizes.size()])
	ok(scene.Kit._textures.size() < 60, "%d textures of its own and none of the maps before" % scene.Kit._textures.size())
	for name: String in scene.Kit._textures:
		if "/" in name and not name.begins_with("smooth/") and name.get_slice("/", 0) != scene.name_of:
			ok(false, "still holds " + name)
