extends SceneTree
## godot --headless --path . -s tests/painted_check.gd -- paint=1
## The moor by day: same cells as the sim's, nothing in the way of who walks, and the night moor as it was without paint=1.

const World := preload("res://sim/world.gd")
const Looks := preload("res://view/looks3d.gd")
const Dresser := preload("res://view/hd/dresser.gd")
const Kit := preload("res://view/hd/kit.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var w := World.new()
	w.begin({"mission": "moor", "commanders": ["marshal", "gardener"], "seed": 1})
	var painted := "paint=1" in OS.get_cmdline_user_args()
	var m := Dresser.of(w.map, "moor", Looks.ALL.moor.duplicate())
	ok(m.get_script().resource_path.contains("hd_painted") == painted, "paint=1 %s, %s ms" % ["gives the painted moor" if painted else "is not asked for: the night moor", m.took])
	if painted:
		_painted(m, w)
	m.node.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _painted(m: RefCounted, w: World) -> void:
	var g: RefCounted = m.ground
	var same := true
	for y in g.size.y:
		for x in g.size.x:
			same = same and g.cell(x, y) == w.land[x + y * g.size.x]
	ok(same, "its cells are the sim's")
	ok(m.materials.all(func(k: ShaderMaterial) -> bool: return k.shader.code.contains("painted_mist.gdshaderinc") or k.shader.code.contains("fog.gdshaderinc")), "fog lies on all %d materials" % m.materials.size())
	var open: Image = m.look.open_map.get_image()
	var box: Vector4 = m.look.open_box
	var sun := func(x: float, y: float) -> float: return open.get_pixelv(Vector2i((Vector2(x, y) - Vector2(box.x, box.y)) / Vector2(box.z - box.x, box.w - box.y) * Vector2(open.get_size()))).r
	ok(sun.call(53.2, 60.0) < 0.4 and sun.call(70.0, 53.0) > 0.9, "shade at the cliff's foot (%.2f of the sun), none on the meadow (%.2f)" % [sun.call(53.2, 60.0), sun.call(70.0, 53.0)])
	var roots := 0
	var low := 0
	for q: Dictionary in m.look.trees:
		var p := Vector2(q.at[0], q.at[1])
		roots += int(g.cell(floori(p.x), floori(p.y)) != 0)
		var before := low
		var at := Transform3D(Basis(Vector3.UP, deg_to_rad(q.turn)).scaled(Vector3.ONE * float(q.size)), Vector3(p.x, m.builder._foot(q.foot, p.x, p.y), p.y))
		for v: Vector3 in Kit.mesh("painted/leaves/" + String(q.piece).get_file()).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			var c := at * v
			low += int(g.cell(floori(c.x), floori(c.z)) != 0 and c.y < g.height_at(Vector2(c.x, c.z)) + 1.4)
		if low > before:
			print("      %s at %s: %d" % [q.piece.get_file(), q.at, low - before])
	ok(m.look.trees.size() > 6 and roots == 0, "%d trees, %d rooted where one walks" % [m.look.trees.size(), roots])
	ok(low == 0, "%d leaves hang lower than 1.4 m over ground one walks on" % low)
	var over := 0
	for q: Array in m.look.forest:
		var p := Vector2(q[1], q[2])
		var at := Transform3D(Basis(Vector3.UP, deg_to_rad(q[4])).scaled(Vector3.ONE * float(q[3])), Vector3(p.x, m.land.top_at(p) - 0.35, p.y))
		for v: Vector3 in Kit.mesh("painted/leaves/" + String(q[0])).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			var c := at * v
			over += int(g.cell(floori(c.x), floori(c.z)) != 0 and c.y < g.height_at(Vector2(c.x, c.z)) + 1.4)
	ok(m.look.forest.size() > 300 and over == 0, "%d crowns of the forest, %d leaves low over ground one walks on" % [m.look.forest.size(), over])
	var in_way: Array[String] = []
	for q: Dictionary in m.look.listed:
		var at := Transform3D(Basis.from_euler(Vector3(deg_to_rad(q.tip), deg_to_rad(q.turn), 0.0)).scaled_local(Vector3.ONE * float(q.size)), Vector3(q.at[0], m.builder._foot(q.at[2], q.at[0], q.at[1]), q.at[1]))
		if g.cell(floori(at.origin.x), floori(at.origin.z)) != 0 and Kit.mesh(q.piece).get_aabb().size.y * float(q.size) > 1.0:
			in_way.append("%s at %s" % [q.piece.get_file(), q.at])
	ok(in_way.is_empty(), "nothing tall among %d listed pieces stands where one walks %s" % [m.look.listed.size(), in_way])
