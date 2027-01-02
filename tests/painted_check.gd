extends SceneTree
## godot --headless --path . -s tests/painted_check.gd [-- map=moor]
## The painted maps: same cells as the sim's, nothing in the way of who walks.

const World := preload("res://sim/world.gd")
const Looks := preload("res://view/looks3d.gd")
const Dresser := preload("res://view/hd/dresser.gd")
const Ground := preload("res://view/ground.gd")
const HIDES := 0.5 # cells
const Land := preload("res://view/hd_painted/land.gd")
const Kit := preload("res://view/hd/kit.gd")
const LOOK_AT := {"mesa": [Vector2(123.5, 176.5), Vector2(52.5, 92.5), 0], "moor": [Vector2(64.5, 66.5), Vector2(122.5, 104.0), 300], "foundry": [Vector2(217.5, 33.5), Vector2(92.5, 82.5), 0]} # a place in shade, one in the sun, crowns at least
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _ramp(m: RefCounted) -> Vector2:
	for y in m.ground.size.y:
		for x in m.ground.size.x:
			if m.ground.cell(x, y) == 3:
				return Vector2(x, y) + Vector2(0.5, 0.5)
	return m.dens[0].at


## Strongholds of all sizes and skins can be laid, and their ground lies on the land: never under it, never over where it breaks off.
func _blight(m: RefCounted) -> void:
	var b: RefCounted = m._blight
	var at: Vector2 = m.dens[0].at
	for i in 4:
		if i == 3: # on a ramp
			at = _ramp(m)
		m.node.add_child(b.add([at.x, at.y, i, i], null))
		var mesh: ArrayMesh = b.all[-1].node.get_child(0).mesh
		var v: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var off := 0
		for p in v:
			if m.ground.cell(floori(p.x), floori(p.z)) != 0 and absf(m.ground.height_at(Vector2(p.x, p.z)) + 0.058 - p.y) > 0.15:
				off += 1
		ok(v.size() > 300 and off == 0 and v.size() < 20000, "ground of the Blight, %s, %d corners, %d off the ground" % [["small", "middle", "large", "on a ramp"][i], v.size(), off])


func _init() -> void:
	ok(Land.box_of(Vector2i(176, 160)) == Vector4(-8, -16, 192, 2016.0 / 2048.0) and Land.box_of(Vector2i(240, 240)) == Vector4(-8, -8, 256, 1984.0 / 2048.0), "the pictures of a land follow its size")
	for name: String in LOOK_AT:
		if Array(OS.get_cmdline_user_args()).any(func(a: String) -> bool: return a.begins_with("map=") and a != "map=" + name):
			continue
		var w := World.new()
		w.begin({"mission": name, "commanders": ["marshal", "gardener"], "seed": 1})
		var m := Dresser.of(w.map, name, Looks.of(name))
		ok(m.get_script().resource_path.contains("hd_painted"), "the %s is painted, %s ms" % [name, m.took])
		_painted(m, w, LOOK_AT[name])
		m.show_dens([], 1.0)
		ok(m.dens.size() == 2 and not m.dens[0].node.visible, "no ground of the Blight where no den stands")
		m.show_dens([m.dens[0].at], 0.1)
		ok(m.dens[0].node.visible and not m.dens[1].node.visible, "where one stands it lies")
		for i in 130:
			m.show_dens([], 0.1)
		ok(not m.dens[0].node.visible, "and it withers when he has fallen")
		_blight(m)
		if name == "foundry":
			ok(m.signals.keys() == ["north_in", "north_out", "south_in", "south_out"], "a signal at each end of its tracks")
			m.signal_on("north_in", true)
			ok(m.signals.north_in.pool.visible and not m.signals.north_out.pool.visible, "and one is lit by itself")
		m.node.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _painted(m: RefCounted, w: World, at_: Array) -> void:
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
	var dark: float = sun.call(at_[0].x, at_[0].y)
	var lit: float = sun.call(at_[1].x, at_[1].y)
	ok(dark < 0.4 and lit > 0.9, "shade at the cliff's foot (%.2f of the sun), none in the open (%.2f)" % [dark, lit])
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
	ok((m.look.trees.size() > 2 or m.theme.has("layers")) and roots == 0, "%d trees, %d rooted where one walks" % [m.look.trees.size(), roots])
	ok(low == 0, "%d leaves hang lower than 1.4 m over ground one walks on" % low)
	var over := 0
	for q: Array in m.look.forest:
		var p := Vector2(q[1], q[2])
		var at := Transform3D(Basis(Vector3.UP, deg_to_rad(q[4])).scaled(Vector3.ONE * float(q[3])), Vector3(p.x, m.land.top_at(p) - 0.35, p.y))
		for v: Vector3 in Kit.mesh("painted/leaves/" + String(q[0])).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			var c := at * v
			over += int(g.cell(floori(c.x), floori(c.z)) != 0 and c.y < g.height_at(Vector2(c.x, c.z)) + 1.4)
	ok(m.look.forest.size() >= at_[2] and over == 0, "%d crowns of the forest, %d leaves low over ground one walks on" % [m.look.forest.size(), over])
	var late := 0
	for ore: bool in [true, false]:
		var n: Node3D = m.resource(ore, 3, Vector2(138.5, 72.0))
		for i: Node in n.get_children():
			late += int(i is GeometryInstance3D and not i.material_override in m.materials)
		n.free()
	ok(late == 0, "fog reaches ore and seeps, which come later: %d without" % late)
	_hides(m)
	var in_way: Array[String] = []
	for q: Dictionary in m.look.listed:
		if not Kit.has(q.piece): # of iron alone: tests/land_check.gd measures every piece that is set
			continue
		var at := Transform3D(Basis.from_euler(Vector3(deg_to_rad(q.tip), deg_to_rad(q.turn), 0.0)).scaled_local(Vector3(q.size[0], q.size[1], q.size[2]) if q.size is Array else Vector3.ONE * float(q.size)), Vector3(q.at[0], m.builder._foot(q.at[2], q.at[0], q.at[1]), q.at[1]))
		if g.cell(floori(at.origin.x), floori(at.origin.z)) != 0 and Kit.mesh(q.piece).get_aabb().size.y * at.basis.y.length() > 1.0:
			in_way.append("%s at %s" % [q.piece.get_file(), q.at])
	ok(in_way.is_empty(), "nothing tall among %d listed pieces stands where one walks %s" % [m.look.listed.size(), in_way])


const TAN := 0.6745 # how far north of itself a metre of height is seen: 1 / tan of the camera's PITCH
const GRID := 4 # dots a cell
const BREAST := 0.8 # of a soldier, which has to be seen

## Nobody disappears behind a piece of the land: looks along the camera at breast height of whoever stands on walkable ground.
func _hides(m: RefCounted) -> void:
	var g: RefCounted = m.ground
	var shapes := {}
	var behind: Array[String] = []
	var all := 0
	for q: Dictionary in m.builder.placed:
		var piece: String = q.piece
		if piece.get_file().begins_with("wall_") or piece.get_base_dir() in ["painted/turf", "painted/green", "painted/rocks", "painted_mesa/rocks", "painted_foundry/rocks"]: # low, or the cliff itself
			continue
		if not shapes.has(piece):
			shapes[piece] = _dots(Kit.mesh(piece))
		var at: Transform3D = q.at
		var seen := {}
		for v: Vector3 in shapes[piece]:
			var c := at * v
			if c.y < BREAST:
				continue
			for high: float in [0.0, Ground.HIGH]: # low ground and high
				if c.y > high + BREAST:
					var z := c.z - (c.y - high - BREAST) * TAN
					if g.cell(floori(c.x), floori(z)) != 0 and absf(g.height_at(Vector2(c.x, z)) - high) < 0.7:
						seen[Vector2i(floori(c.x * GRID), floori(z * GRID))] = true
		var n := 0
		for k: Vector2i in seen: # only where a whole soldier fits behind, 0.75 wide
			n += int(seen.has(k + Vector2i(1, 0)) and seen.has(k + Vector2i(-1, 0)) and seen.has(k + Vector2i(0, 1)) and seen.has(k + Vector2i(0, -1)) and seen.has(k + Vector2i(1, 1)) and seen.has(k + Vector2i(-1, 1)))
		var cells := n / float(GRID * GRID)
		all += int(cells > 0.0)
		if cells > HIDES:
			behind.append("%s at %.0f,%.0f: %.1f" % [piece.get_file(), at.origin.x, at.origin.z, cells])
	behind.sort()
	ok(behind.is_empty(), "nothing hides who stands behind it, by more than %.1f cells: %d do %s" % [HIDES, behind.size(), behind])


## Its surface as dots, near enough to each other to leave no holes in the grid.
func _dots(mesh: Mesh) -> PackedVector3Array:
	var out := PackedVector3Array()
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var i: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for t in range(0, i.size(), 3):
			var p := v[i[t]]
			var q := v[i[t + 1]] - p
			var r := v[i[t + 2]] - p
			var n := clampi(ceili(maxf(q.length(), r.length()) / 0.2), 1, 12)
			for j in n + 1:
				for k in n + 1 - j:
					out.append(p + q * j / n + r * k / n)
	return out
