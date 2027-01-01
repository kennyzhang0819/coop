extends SceneTree
## godot --headless --path . -s tests/land_check.gd
## Every map with a plan in data/land/: it builds from its cells, nothing large stands where one walks, the ground is where units
## stand, chasms and water are open, and it keeps to its budget.

const LOW := 0.35 # metres over the ground: what is lower one walks over
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	load("res://view/hd/kit.gd").at_once = true # what is shown unpacked on a first start is not what it is held to
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	board.name_of = "foundry"
	for name: String in ["foundry", "mesa", "moor"]:
		if board.is_inside_tree():
			board.open(name)
		else:
			root.add_child(board)
			await process_frame
		print("-- ", name)
		if board.dresser == null or board.ground == null: # a script error does not stop Godot
			ok(false, "its land is built at all")
			continue
		check(name, board)
		sinks(board)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


## What a map calls chasm or water lies low, seen through the board itself, as the game opens it.
func sinks(board: Node) -> void:
	var g: RefCounted = board.ground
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
	ok(low > 50 and filled == 0, "on the board its chasms and waters are open, %d places of %d are filled" % [filled, low])


func check(name_of: String, board: Node) -> void:
	var scene: RefCounted = board.dresser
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
		if p.piece in scene.theme.get("growth", []): # growth does not hinder
			continue
		var room: float = 1.6 if p.piece in scene.theme.get("overhead", []) else 999.0 # one walks under branches
		if not shapes.has(p.piece):
			shapes[p.piece] = scene.Kit.mesh(p.piece).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var low: float = LOW
		for q: Array in scene.look.get("camps", []): # bones and reeds lie about a camp
			if Vector2(q[1], q[2]).distance_to(Vector2(p.at.origin.x, p.at.origin.z)) < 6.0:
				low = 1.0
		for v: Vector3 in shapes[p.piece]:
			var at: Vector3 = p.at * v
			var c := Vector2i(floori(at.x), floori(at.z))
			if g.cell(c.x, c.y) != 0 and not ours.has(c) and at.y > g.height_at(Vector2(at.x, at.z)) + low and at.y < g.height_at(Vector2(at.x, at.z)) + room:
				var deep := minf(minf(at.x - c.x, c.x + 1 - at.x), minf(at.z - c.y, c.y + 1 - at.z))
				if g.sample(g.open, Vector2(at.x, at.z)) <= 0.0 and deep > 0.12:
					over["%s at %d, %d" % [p.piece, p.at.origin.x, p.at.origin.z]] = true
	if name_of != "moor": # reeds and crowns reach over its ways; tests/painted_check.gd knows what may
		ok(over.is_empty(), "nothing large stands on a cell one walks on %s" % [over.keys()])

	var off := 0.0
	for y in g.size.y:
		for x in g.size.x:
			var c: int = g.cell(x, y)
			if c != 0 and not scene.ground.steep.any(func(q: Rect2i) -> bool: return Vector2(q.position).distance_to(Vector2(x, y)) < 5.0):
				var h: float = g.height_at(Vector2(x + 0.5, y + 0.5))
				off = maxf(off, 0.0 if c == 3 else absf(h - (2.0 if c == 2 else 0.0)))
	ok(off < 0.001, "low ground lies at 0, high at 2 (%.3f off)" % off)

	ok(scene.builder.missing.is_empty(), "every piece of its plan is made %s" % [scene.builder.missing.keys()])
	var tris := 0
	var draws := 0
	for m in scene.node.find_children("*", "GeometryInstance3D", true, false):
		if m is MultiMeshInstance3D:
			tris += m.multimesh.mesh.get_faces().size() / 3 * m.multimesh.instance_count
			draws += 1
		elif m is MeshInstance3D and m.mesh != null and m.get_parent() == scene.land.node:
			tris += m.mesh.get_faces().size() / 3
			draws += m.mesh.get_surface_count()
	ok(tris < 9000000 and draws < 4000, "the whole land: %d draws, %d triangles, without shadows" % [draws, tris])
	ok(scene.air.lights <= 400, "%d lights without shadows" % scene.air.lights)
	# all that is held at a time, however many maps were open before
	ok(scene.Kit.bytes < 250 * 1048576, "%d MB of textures held, packed, in %d sheets" % [scene.Kit.bytes / 1048576, scene.Kit._sizes.size()])
	var old: Array = scene.Kit._textures.keys().filter(func(n: String) -> bool: return not scene.Kit._used.has(n))
	ok(scene.Kit._textures.size() < 70 and old.is_empty(), "%d textures of its own and none of the maps before %s" % [scene.Kit._textures.size(), old])
	var plan := FileAccess.get_file_as_string("res://data/land/painted/%s.json" % name_of)
	plan += FileAccess.get_file_as_string("res://data/land/themes/%s.json" % JSON.parse_string(plan).theme)
	for name: String in scene.Kit._textures:
		if "/" in name and name.get_slice("/", 0) != "near" and not name.get_slice("/", 0) in plan: # only from folders its plan or theme names
			ok(false, "still holds " + name)
