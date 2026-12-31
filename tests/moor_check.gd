extends SceneTree
## godot --headless --path . -s tests/moor_check.gd
## The moor in its detailed look: it builds from the sim's cells, nothing large stands where one walks, the ground is where
## units stand, what is by the water is mirrored in it, and all of it keeps to a budget.

const World := preload("res://sim/world.gd")
const Looks := preload("res://view/looks3d.gd")
const Ground := preload("res://view/ground.gd")
const Moor := preload("res://view/hd_moor/moor.gd")
const Kit := preload("res://view/hd/kit.gd")
const LOW := 0.35 # metres over the ground: what is lower one walks over
const SOFT := ["reeds", "tuft_a", "tuft_b", "rush", "heather", "fern", "shrooms", "pads", "ivy", "beard", "lip"] # leaves that give way
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var w := World.new()
	w.begin({"mission": "moor", "commanders": ["marshal", "gardener"], "seed": 1})
	var look: Dictionary = Looks.ALL.moor.duplicate()
	look["sunk"] = Looks.sunk(look, w.map)
	look["pads"] = []
	look["worn"] = []
	Moor.dress(look, w.map)
	var g := Ground.new(w.map, look)
	var m := Moor.new(g, look, w.map)
	ok(m.count > 5000 and m.land.tris > 100000, "it builds: %d pieces, land of %d triangles, %s ms" % [m.count, m.land.tris, m.times])

	var same := true
	for y in g.size.y:
		for x in g.size.x:
			same = same and g.cell(x, y) == w.land[x + y * g.size.x]
	ok(same, "its cells are the sim's")

	var ours := {} # stones round ore and vents lie on cells the sim keeps for them
	for q: Array in w.map.ore:
		for x in range(-2, 2):
			for y in range(-1, 2):
				ours[Vector2i(floori(q[0] + x + 0.01), floori(q[1]) + y)] = true
	for q: Array in w.map.vents:
		for y in range(-2, 3):
			for x in range(-2, 3):
				ours[Vector2i(floori(q[0]) + x, floori(q[1]) + y)] = true
	var over := {}
	var crowns := 0
	var shapes := {}
	for p: Dictionary in m.builder.placed:
		if p.piece in SOFT:
			continue
		if not shapes.has(p.piece):
			shapes[p.piece] = Kit.mesh(p.set, p.piece).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var tree: bool = p.piece.begins_with("crown") or p.piece.begins_with("twigs") or p.set == "moor_trees"
		for v: Vector3 in shapes[p.piece]:
			var at: Vector3 = p.at * v
			var c := Vector2i(floori(at.x), floori(at.z))
			if g.cell(c.x, c.y) == 0 or ours.has(c):
				continue
			var h := at.y - g.height_at(Vector2(at.x, at.z))
			if h < LOW or (tree and h > 1.6): # one walks under branches
				crowns += int(tree and h > 1.6)
				continue
			if minf(minf(at.x - c.x, c.x + 1 - at.x), minf(at.z - c.y, c.y + 1 - at.z)) > 0.14 and g.sample(g.open, Vector2(at.x, at.z)) <= 0.0:
				over["%s at %.1f, %.1f" % [p.piece, p.at.origin.x, p.at.origin.z]] = true
	ok(over.is_empty(), "nothing large stands on a cell one walks on %s" % [over.keys()])

	var off := 0.0
	for y in g.size.y:
		for x in g.size.x:
			var c := g.cell(x, y)
			if c in [1, 2]:
				off = maxf(off, absf(g.height_at(Vector2(x + 0.5, y + 0.5)) - (2.0 if c == 2 else 0.0)))
	ok(off < 0.001, "low ground lies at 0, high at 2 (%.3f off)" % off)

	ok(m.builder.mirrored.get_child_count() > 20, "%d groups of pieces are mirrored in the water" % m.builder.mirrored.get_child_count())
	var tris := 0
	var draws := 0
	for n in m.node.find_children("*", "GeometryInstance3D", true, false):
		if n is MultiMeshInstance3D:
			tris += n.multimesh.mesh.get_faces().size() / 3 * n.multimesh.instance_count
			draws += 1
		elif n is MeshInstance3D and n.mesh != null:
			tris += n.mesh.get_faces().size() / 3
			draws += n.mesh.get_surface_count()
	ok(tris < 6000000 and draws < 2600, "the whole map: %d draws, %d thousand triangles, of which a screen shows a tenth" % [draws, tris / 1000])
	ok(m.node.find_children("*", "Light3D", true, false).size() <= 42, "%d lights" % m.node.find_children("*", "Light3D", true, false).size())
	ok(Kit.bytes < 460 * 1048576, "%d MB of textures, a quarter once packed" % (Kit.bytes / 1048576))
	ok(m.materials.all(func(k: ShaderMaterial) -> bool: return k.shader.code.contains("fog.gdshaderinc")), "fog lies on all %d materials" % m.materials.size())
	m.node.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
