extends SceneTree
## godot --headless --path . -s tests/view3d_check.gd [-- map=<name>]
## Every map of the older kind builds in 3D, its ramps join what they lead to, height_at is the mesh, nothing covers a cell one walks on,
## and the board runs, picks and hides as the sim says.

const Ground := preload("res://view/ground.gd")
const Board := preload("res://view/board3d.gd")
const World := preload("res://sim/world.gd")
const CHUNK := 4.0 # metres of a bucket of triangles
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var board: Board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1600, 900) # the headless window is so small that the HUD covers it
	await process_frame
	var only := board.name_of if OS.get_cmdline_user_args().size() > 0 else ""
	for name: String in ["trains", "nights", "bell"]:
		if only != "" and only != name:
			continue
		if board.name_of != name:
			board.open(name)
		check(name, board)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func check(name: String, board: Board) -> void:
	var g := board.ground
	var w := board.world
	ok(board.terrain.tris > 50000 and board.scenery.count > 200, "%s builds: %d triangles, %d props" % [name, board.terrain.tris, board.scenery.count])

	var same := true
	for y in g.size.y:
		for x in g.size.x:
			same = same and g.cell(x, y) == w.land[x + y * g.size.x]
	ok(same, "its cells are the sim's")

	# flat where it is flat; no step between two neighbours one can walk between
	var slips := {}
	for r in g.steep:
		for y in range(-3, 4):
			for x in range(-3, 4):
				slips[r.position + Vector2i(x, y)] = true
	var off := 0
	var jump := 0.0
	var climb := 0.0
	var ramps := [9.0, -9.0]
	for y in g.size.y:
		for x in g.size.x:
			var c := g.cell(x, y)
			if c == 0:
				continue
			var p := Vector2(x + 0.5, y + 0.5)
			var h := g.height_at(p)
			if c == 3:
				ramps = [minf(ramps[0], h), maxf(ramps[1], h)]
			elif not slips.has(Vector2i(x, y)) and absf(h - (2.0 if c == 2 else 0.0)) > 0.001:
				off += 1
			for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
				if g.cell(x + d.x, y + d.y) == 0:
					continue
				var edge := p + Vector2(d) * 0.5
				for s: float in [-0.45, 0.0, 0.45]:
					var q := edge + Vector2(d.y, d.x) * s
					jump = maxf(jump, absf(g.height_at(q - Vector2(d) * 0.001) - g.height_at(q + Vector2(d) * 0.001)))
				if not slips.has(Vector2i(x, y)):
					climb = maxf(climb, absf(h - g.height_at(p + Vector2(d))))
	ok(off == 0, "low ground lies at 0, high at 2")
	ok(jump < 0.01, "no step at any edge between cells one walks on (%.4f)" % jump)
	ok(ramps[0] < 0.15 and ramps[1] > 1.7 and climb < 1.0, "ramps go from %.2f to %.2f, at most %.2f a cell" % [ramps[0], ramps[1], climb])
	ok(g.steep.is_empty(), "high ground touches low only by ramps %s" % [g.steep.map(func(r: Rect2i) -> Vector2i: return r.position)])
	# a ramp that climbs away from the camera is hardly seen; the northern one of nights has its twin in the south
	var toward := 0
	var away := 0
	for y in g.size.y:
		for x in g.size.x:
			if g.cell(x, y) == 3 and g.cell(x, y - 1) == 3 and g.cell(x, y + 1) == 3:
				var d := g.height_at(Vector2(x + 0.5, y + 1.0)) - g.height_at(Vector2(x + 0.5, y))
				toward += int(d < -0.1)
				away += int(d > 0.1)
	ok(toward >= away, "ramps face the camera: %d cells do, %d do not" % [toward, away])
	for level: String in Board.Light.Quality.LEVELS:
		Board.Light.Quality.level = level
		Board.Light.Quality.apply(board.get_viewport(), Environment.new(), DirectionalLight3D.new())
	Board.Light.Quality.level = "medium"

	# the mesh itself, from straight above
	var tris := {}
	var walls := 0
	for m: MeshInstance3D in board.terrain.node.get_children():
		for s in m.mesh.get_surface_count():
			var a: Array = m.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			if m.mesh.surface_get_material(s) == board.terrain.materials[1]:
				for p in v:
					var x := floori(p.x)
					var y := floori(p.z)
					var inside := g.cell(x, y) != 0
					for d: Vector2 in [Vector2(-0.005, -0.005), Vector2(0.005, -0.005), Vector2(-0.005, 0.005), Vector2(0.005, 0.005)]:
						inside = inside and g.cell(floori(p.x + d.x), floori(p.z + d.y)) != 0
					if inside and p.y > g.height_at(Vector2(p.x, p.z)) + 0.02:
						walls += 1
			for i in range(0, idx.size(), 3):
				var t := [v[idx[i]], v[idx[i + 1]], v[idx[i + 2]]]
				var lo := Vector2(minf(t[0].x, minf(t[1].x, t[2].x)), minf(t[0].z, minf(t[1].z, t[2].z)))
				var hi := Vector2(maxf(t[0].x, maxf(t[1].x, t[2].x)), maxf(t[0].z, maxf(t[1].z, t[2].z)))
				for by in range(floori(lo.y / CHUNK), floori(hi.y / CHUNK) + 1):
					for bx in range(floori(lo.x / CHUNK), floori(hi.x / CHUNK) + 1):
						var key := Vector2i(bx, by)
						if not tris.has(key):
							tris[key] = []
						tris[key].append(t)
	ok(walls == 0, "no cliff stands on a cell one walks on (%d points do)" % walls)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var worst := 0.0
	var seen := 0
	for i in 60000:
		var p := Vector2(rng.randf_range(1, g.size.x - 1), rng.randf_range(1, g.size.y - 1))
		var c := g.cell(int(p.x), int(p.y))
		if c == 0 or (c != 3 and rng.randf() > 0.03):
			continue
		var top := -99.0
		for t: Array in tris.get(Vector2i((p / CHUNK).floor()), []):
			var hit: Variant = Geometry3D.ray_intersects_triangle(Vector3(p.x, 50, p.y), Vector3.DOWN, t[0], t[1], t[2])
			if hit != null:
				top = maxf(top, hit.y)
		worst = maxf(worst, absf(top - g.height_at(p)))
		seen += 1
	ok(worst < 0.02 and seen > 500, "height_at is the mesh at %d places (%.4f off at most)" % [seen, worst])

	# props keep off, but for what is too small to stand in the way
	var over := 0
	for m in board.scenery.node.get_children():
		if m is MultiMeshInstance3D:
			for i in m.multimesh.instance_count:
				var t: Transform3D = m.multimesh.get_instance_transform(i)
				if t.basis.get_scale().x > 0.21 and t.origin.y > -1.0 and m.material_override == board.scenery._stone and g.cell(floori(t.origin.x), floori(t.origin.z)) != 0:
					over += 1
	ok(over == 0, "no rock lies where one walks (%d do)" % over)

	# the camera: a point drawn is the point picked
	var cam := board.cam
	var miss := 0.0
	for q: Array in w.map.starts + w.map.expands:
		cam.look_at_place(Vector2(q[0], q[1]))
		var p: Vector2 = cam.target
		if g.cell(int(p.x), int(p.y)) != 0:
			miss = maxf(miss, cam.pick(cam.unproject_position(Vector3(p.x, g.height_at(p), p.y))).distance_to(p))
	ok(miss < 0.05, "what is clicked is what is meant (%.3f off)" % miss)

	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_RIGHT
	click.pressed = true
	click.position = cam.unproject_position(Vector3(cam.target.x + 2.0, g.height_at(cam.target + Vector2(2, 0)), cam.target.y))
	var mine: Array = w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure and not u.ghost)
	board.play.select.put(board.play.select.ids_of(mine))
	board.play.orders._unhandled_input(click)
	ok(mine.all(func(u: RefCounted) -> bool: return not u.orders.is_empty() and u.orders[0].t == "move" and u.orders[0].p.distance_to(cam.target) < 12.0), "a right click sends %d units there" % mine.size())

	# the sim runs on it, and what is not seen is not shown
	var foe := w.spawn("brute", 2, w.near_free(Vector2(w.map.waves[0].from[0], w.map.waves[0].from[1])))
	for i in 20:
		w.step()
	board.units.show_all(w, 0.5, false, 0.05)
	ok(board.units.by_id.size() > 26 and not board.units.by_id.has(foe.id), "units stand on it, the enemy in the fog does not")
	for i in 40: # a few are put up a frame
		board.units.show_all(w, 0.5, true, 0.05)
	ok(board.units.by_id.has(foe.id), "and does once the fog is off")

	var stress := Board.Stress.new(board, 40)
	board.add_child(stress)
	for i in 200:
		w.step()
		if i % 20 == 0:
			stress.fill()
	stress.fill()
	for i in 40:
		board.units.show_all(w, 1.0, true, 0.05)
	var armies: Array = stress._ids[0] + stress._ids[1]
	ok(armies.size() == 40 and stress._born[0] + stress._born[1] > 40 and armies.all(func(id: int) -> bool: return board.units.by_id[id].play != null), "the endless battle goes on, %d fell, all with models" % (stress._born[0] + stress._born[1] - 40))
	stress.free()
