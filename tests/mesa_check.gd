extends SceneTree
## godot --headless --path . -s tests/mesa_check.gd
## The mesa builds from its cells; nothing large stands on a cell one walks on, or on another thing's
## place in the list; what is listed hides little of the ground behind it; and it keeps to its budget of triangles (land_check.gd weighs the textures).

const Dresser := preload("res://view/hd/dresser.gd")
const Looks := preload("res://view/looks3d.gd")
const LOW := 0.35 # metres over the ground: what is lower one walks over
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/mesa.json"))
	var t0 := Time.get_ticks_msec()
	var look: Dictionary = Looks.ALL.mesa.duplicate()
	look["sunk"] = Looks.sunk(look, map)
	var m: RefCounted = Dresser.of(map, "mesa", look)
	root.add_child(m.node)
	await process_frame
	var g: RefCounted = m.ground
	ok(m.builder.placed.size() > 800, "it builds: %d pieces in %d ms" % [m.builder.placed.size(), Time.get_ticks_msec() - t0])

	var over := {}
	var hides := {}
	var shapes := {} # each point once, and how far out they reach
	var reach := {}
	var listed: int = m.look.listed.size() + 40
	for n in m.builder.placed.size():
		var p: Dictionary = m.builder.placed[n]
		if p.piece.get_file() == "grass":
			continue
		if not shapes.has(p.piece):
			var once := {}
			reach[p.piece] = 0.0
			for v: Vector3 in m.Kit.mesh(p.piece).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				once[v.snapped(Vector3.ONE * 0.04)] = true
				reach[p.piece] = maxf(reach[p.piece], Vector2(v.x, v.z).length())
			shapes[p.piece] = PackedVector3Array(once.keys())
		var wide: float = reach[p.piece] * maxf(p.at.basis.x.length(), p.at.basis.z.length())
		if n >= listed and g.sample(g.open, Vector2(p.at.origin.x, p.at.origin.z)) > wide:
			continue
		var behind := {}
		var camp: bool = m.look.camps.any(func(q: Array) -> bool: return Vector2(q[1], q[2]).distance_to(Vector2(p.at.origin.x, p.at.origin.z)) < 6.0)
		for at: Vector3 in p.at * shapes[p.piece]:
			var c := Vector2i(floori(at.x), floori(at.z))
			if g.cell(c.x, c.y) != 0:
				if at.y > g.height_at(Vector2(at.x, at.z)) + (1.0 if camp else LOW): # bones and reeds about a camp
					var deep := minf(minf(at.x - c.x, c.x + 1 - at.x), minf(at.z - c.y, c.y + 1 - at.z))
					if g.sample(g.open, Vector2(at.x, at.z)) <= 0.0 and deep > 0.12:
						over["%s at %.1f, %.1f" % [p.piece, p.at.origin.x, p.at.origin.z]] = true
			elif n < listed: # where the line of sight past it meets the ground
				for h in 2:
					var q := Vector2i(floori(at.x), floori(at.z - (at.y - h * 2.0) / 1.48))
					if at.y > h * 2.0 and g.cell(q.x, q.y) == h + 1:
						behind[q] = true
		if behind.size() > 5:
			hides["%s at %.1f, %.1f" % [p.piece, p.at.origin.x, p.at.origin.z]] = behind.size()
	ok(over.is_empty(), "nothing large stands on a cell one walks on: %d %s" % [over.size(), over.keys().slice(0, 30)])
	ok(hides.size() <= 4, "what is listed hides little: %s" % [hides])

	var off := 0.0
	for y in g.size.y:
		for x in g.size.x:
			var c: int = g.cell(x, y)
			if c != 0 and c != 3:
				off = maxf(off, absf(g.height_at(Vector2(x + 0.5, y + 0.5)) - (2.0 if c == 2 else 0.0)))
	ok(off < 0.001, "low ground lies at 0, high at 2 (%.3f off)" % off)

	var tris := {}
	var draws := {}
	for i: GeometryInstance3D in m.node.find_children("*", "GeometryInstance3D", true, false):
		var at: Vector3 = i.get_aabb().get_center()
		var n := 0
		if i is MeshInstance3D and i.mesh is ArrayMesh:
			for s in i.mesh.get_surface_count():
				n += i.mesh.surface_get_array_index_len(s) / 3
		for k: Dictionary in map.sights: # what the camera shows of a sight, and some room round it
			if i.get_aabb().intersects(AABB(Vector3(k.cell[0] - 19, -20, k.cell[1] - 14), Vector3(38, 50, 26))):
				tris[k.name] = tris.get(k.name, 0) + n
				draws[k.name] = draws.get(k.name, 0) + 1
	ok(tris.values().max() < 900000 and draws.values().max() < 160, "at the sights: at most %d draws and %d triangles without shadows, before coarser forms" % [draws.values().max(), tris.values().max()])
	print("      ", tris)
	ok(m.air.lights <= 16, "%d lights without shadows" % m.air.lights)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
