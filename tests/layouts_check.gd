extends SceneTree
## godot --headless --path . -s tests/layouts_check.gd [-- map=<name>]
## The three large maps: whole, fair, everything on them can be reached by walking as the sim walks, and their named places are what they say.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
const NAMES: Array[String] = ["foundry", "moor", "mesa"]
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("map="):
			only = a.substr(4)
	for name in NAMES:
		if only in ["", name]:
			check(name)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func at(q: Array) -> Vector2:
	return Vector2(q[0], q[1])


func length(w: World, a: Vector2, b: Vector2) -> float:
	var p := w.astar.get_point_path(Vector2i(w.near_free(a).floor()), Vector2i(w.near_free(b).floor()))
	var far := 0.0
	for i in p.size() - 1:
		far += p[i].distance_to(p[i + 1])
	return far


func check(name: String) -> void:
	var w := World.new()
	w.begin({"mission": name, "commanders": ["marshal", "gardener"], "seed": 7})
	var m := w.map
	ok(m.size[0] == 176 and m.size[1] == 160 and m.rows.size() == 160 and m.rows.all(func(r: String) -> bool: return r.length() == 176), name + " is 176x160")
	ok(m.starts.size() == 2 and m.expands.size() == 3 and m.ore.size() == 40 and m.vents.size() == 10, "two starts, three expansions, each with its ore and vents")

	var lost: Array = []
	var places: Array = m.expands + m.objectives + m.camps + m.enemy.halls + m.enemy.spines + m.enemy.spores + m.waves.map(func(v: Dictionary) -> Array: return v.from) + m.ore + m.vents
	for q: Array in places:
		if w.land_at(at(q)) == World.VOID or length(w, at(m.starts[0]), at(q)) <= 0.0:
			lost.append(q)
	ok(lost.is_empty(), "all %d places are on ground one can walk to %s" % [places.size(), lost])
	var steep := 0
	for y in range(1, 159):
		for x in range(1, 175):
			if w.land[x + y * 176] == World.HIGH:
				for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
					steep += int(w.land[x + d.x + (y + d.y) * 176] in [World.LOW, World.RAIL])
	ok(steep == 0, "high ground touches low only by ramps")

	var own := [length(w, at(m.starts[0]), at(m.expands[0])), length(w, at(m.starts[1]), at(m.expands[1]))]
	ok(maxf(own[0], own[1]) / minf(own[0], own[1]) < 1.2, "each has it as far to its expansion: %.0f and %.0f" % own)
	ok(at(m.starts[0]).distance_to(at(m.starts[1])) < 60.0 and w.land_at(at(m.starts[0])) == World.HIGH and w.land_at(at(m.starts[1])) == World.HIGH, "the starts are neighbours on high ground")
	var foe := INF
	for s: Array in m.starts:
		for h: Array in m.enemy.halls:
			foe = minf(foe, length(w, at(s), at(h)))
	ok(foe > 90.0, "the enemy is far off: %.0f cells" % foe)

	# a tank's width of main lane from each start to each enemy hall
	var thin := AStarGrid2D.new()
	thin.region = w.astar.region
	thin.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	thin.update()
	for y in 160:
		for x in 176:
			for d: Vector2i in [Vector2i(0, 0), Vector2i(2, 0), Vector2i(-2, 0), Vector2i(0, 2), Vector2i(0, -2)]:
				var c := Vector2i(x, y) + d
				if not w.inside_map(c) or w.land[c.x + c.y * 176] == World.VOID:
					thin.set_point_solid(Vector2i(x, y), true)
	var wide := true
	for s: Array in m.starts:
		for h: Array in m.enemy.halls:
			wide = wide and not thin.get_id_path(Vector2i(at(s)), Vector2i(at(h))).is_empty()
	ok(wide, "an army gets from each start to each enemy hall by ways at least five cells wide")

	var kinds: Array = ["chasm", "water", "rock", "ruin"]
	var empty: Array = []
	for s: Dictionary in m.scenery:
		var n := 0
		for y in range(int(s.box[1]), int(s.box[3])):
			for x in range(int(s.box[0]), int(s.box[2])):
				n += int(w.land[x + y * 176] == World.VOID)
		if n < 25 or not s.kind in kinds or s.what == "":
			empty.append(s.name)
	ok(empty.is_empty() and m.scenery.size() >= 6, "%d places for scenery, each with rock to stand on %s" % [m.scenery.size(), empty])
	var shots: Array = m.sights.filter(func(s: Dictionary) -> bool: return s.shot)
	ok(m.sights.size() >= 8 and m.sights.size() <= 12 and shots.size() == 3 and shots.all(func(s: Dictionary) -> bool: return w.land_at(at(s.cell)) != World.VOID), "%d sights, three of them for a battle" % m.sights.size())

	for i in 20 * 20:
		w.step()
	ok(w.players[0].mined > 100 and w.players[1].mined > 100, "both bases earn: %d and %d ore in twenty seconds" % [w.players[0].mined, w.players[1].mined])
