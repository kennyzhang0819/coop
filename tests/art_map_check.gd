extends SceneTree
## godot --headless --path . -s tests/art_map_check.gd
## In both looks the art map builds from its cells, nothing large stands where one walks, the ground is where units stand, and it keeps
## to its budget.

const LOW := 0.35 # metres over the ground: what is lower one walks over
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var scene: Node = load("res://scenes/art_map.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	for smooth: bool in [true, false]:
		print("-- ", "smooth" if smooth else "detailed")
		scene.Kit.smooth = smooth
		scene.begin()
		check(scene)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func check(scene: Node) -> void:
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
		if p.piece.begins_with("tuft") or p.set == "ore": # growth does not hinder
			continue
		if not shapes.has(p.piece):
			shapes[p.piece] = scene.Kit.mesh(p.set, p.piece).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for v: Vector3 in shapes[p.piece]:
			var at: Vector3 = p.at * v
			var c := Vector2i(floori(at.x), floori(at.z))
			if g.cell(c.x, c.y) != 0 and not ours.has(c) and at.y > g.height_at(Vector2(at.x, at.z)) + LOW:
				var deep := minf(minf(at.x - c.x, c.x + 1 - at.x), minf(at.z - c.y, c.y + 1 - at.z))
				if g.sample(g.open, Vector2(at.x, at.z)) <= 0.0 and deep > 0.12:
					over["%s at %d, %d" % [p.piece, p.at.origin.x, p.at.origin.z]] = true
	ok(over.is_empty(), "nothing large stands on a cell one walks on %s" % [over.keys()])

	var off := 0.0
	for y in g.size.y:
		for x in g.size.x:
			var c: int = g.cell(x, y)
			if c != 0:
				var h: float = g.height_at(Vector2(x + 0.5, y + 0.5))
				off = maxf(off, 0.0 if c == 3 else absf(h - (2.0 if c == 2 else 0.0)))
	ok(off < 0.001, "low ground lies at 0, high at 2 (%.3f off)" % off)

	var tris := 0
	var draws := 0
	for m in scene.find_children("*", "GeometryInstance3D", true, false):
		if m is MultiMeshInstance3D:
			tris += m.multimesh.mesh.get_faces().size() / 3 * m.multimesh.instance_count
			draws += 1
		elif m is MeshInstance3D and m.mesh != null and m.get_parent() == scene.land.node:
			tris += m.mesh.get_faces().size() / 3
			draws += m.mesh.get_surface_count()
	ok(tris < 700000 and draws < 420, "the whole land: %d draws, %d triangles, without shadows" % [draws, tris])
	ok(scene.air.lights <= 40, "%d lights without shadows" % scene.air.lights)
	ok(scene.Kit.bytes < 180 * 1048576, "%d MB of textures read so far, packed" % (scene.Kit.bytes / 1048576))
