extends SceneTree
## godot --headless --path . -s tests/moor_check.gd
## What the moor has beyond other maps' land (for that: tests/art_map_check.gd -- map=moor): reflections, water, night.

const World := preload("res://sim/world.gd")
const Looks := preload("res://view/looks3d.gd")
const Dresser := preload("res://view/hd/dresser.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var w := World.new()
	w.begin({"mission": "moor", "commanders": ["marshal", "gardener"], "seed": 1})
	var look: Dictionary = Looks.ALL.moor.duplicate()
	var m := Dresser.of(w.map, "moor", look)
	var g: RefCounted = m.ground
	ok(m.get_script().resource_path.contains("hd_moor"), "the theme names its own dresser, %s ms" % m.took)
	var same := true
	for y in g.size.y:
		for x in g.size.x:
			same = same and g.cell(x, y) == w.land[x + y * g.size.x]
	ok(same, "its cells are the sim's")
	ok(m.materials.all(func(k: ShaderMaterial) -> bool: return k.shader.code.contains("fog.gdshaderinc")), "fog lies on all %d materials" % m.materials.size())

	var wet := 0
	for q: Array in [[108, 86], [72, 72], [142, 116], [38, 127], [60, 157]]:
		wet += int(g.sample(g.rim, Vector2(q[0], q[1])) < 0.0)
	ok(wet == 5, "water stands in all lakes, the pool, the bog and the mere (%d of 5)" % wet)
	var up := 0
	var dry := 0
	for at: Transform3D in m.builder.under:
		up += int(at.basis.determinant() > 0.0)
		var near := false
		for d in 7:
			near = near or g.sample(g.rim, Vector2(at.origin.x, at.origin.z + d)) < 0.0
		dry += int(not near)
	ok(m.builder.under.size() > 300 and up == 0 and dry == 0, "%d pieces stand upside down under the water, %d of them the right way up, %d far from any" % [m.builder.under.size(), up, dry])

	var dark := 0
	var lamps: Array = m.builder.lamps
	for p: Vector3 in lamps:
		dark += int(g.sample(g.open, Vector2(p.x, p.z)) < -0.9)
	ok(lamps.size() > 15 and dark == 0, "%d lamps, none in the way" % lamps.size())
	for ore: bool in [true, false]:
		var n: Node3D = m.resource(ore, 3, Vector2(30, 34))
		ok(n.get_child_count() > 0, "ore stands" if ore else "a vent stands")
		n.free()
	m.node.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
