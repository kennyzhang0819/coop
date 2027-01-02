extends SceneTree
## godot --headless --path . -s tests/layouts_check.gd
## The three large maps, 240x240 (tools/maps_large.py): whole, all of it walked to, ways as long as promised, room at home, and a game runs on them.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func at(q: Array) -> Vector2:
	return Vector2(q[0], q[1])


func _init() -> void:
	for name: String in ["moor", "foundry", "mesa", "foundry_push", "moor_push", "mesa_push"]:
		var push := name.ends_with("_push") # of tools/maps_push.py
		var w := World.new()
		w.begin({"mission": name, "commanders": ["marshal"], "seed": 7})
		var m := w.map
		var n := w.size.x
		ok(w.size == Vector2i(240, 240) and m.rows.all(func(r: String) -> bool: return r.length() == 240), name + " is 240x240")
		var start := at(m.starts[0])
		var home: int = w._part_of(1, Vector2i(w.near_free(start + Vector2(0, 5)))) # as large bodies walk
		var lost: Array = []
		for q: Array in m.expands + m.objectives + m.camps + m.enemy.halls + m.enemy.spines + m.enemy.spores + m.waves.map(func(v: Dictionary) -> Array: return v.from):
			if w.land_at(at(q)) == World.VOID or w._part_of(1, w._nearest_in(1, -1, at(q))) != home or w._spot(1, w._nearest_in(1, -1, at(q))).distance_to(at(q)) > 2.0:
				lost.append(q)
		ok(lost.is_empty(), "large units get to every place %s" % [lost])
		ok(m.starts.size() == 1 and m.expands.size() == 2 and m.ore.size() == 24 and m.vents.size() == 6, "one start and two expansions, eight patches and two vents each")
		var steep := 0
		for y in range(1, n - 1):
			for x in range(1, n - 1):
				if w.land[x + y * n] == World.HIGH:
					for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
						steep += int(w.land[x + d.x + (y + d.y) * n] in [World.LOW, World.RAIL])
		ok(steep == 0, "high ground touches low only by ramps")
		ok(w.camps.size() >= (6 if push else 12) and w.camps.size() <= 14, "%d camps" % w.camps.size())
		for c: Dictionary in w.camps:
			for id: int in c.ids:
				if not w.free_at(w.unit(id).pos):
					ok(false, "a guard stands in rock at %s" % c.at)
		var off := 0
		for l: Dictionary in m.lanes:
			for q: Array in l.line:
				off += int(w.land_at(at(q)) == World.VOID)
		var odd: Array = m.islands.filter(func(b: Array) -> bool:
			for y in range(int(b[1]), int(b[3])):
				for x in range(int(b[0]), int(b[2])):
					if w.land[x + y * n] != World.VOID:
						return true
			return b[2] - b[0] < 5 or b[3] - b[1] < 5)
		ok(off == 0 and odd.is_empty() and m.lanes.size() >= 7 and m.places.all(func(q: Dictionary) -> bool: return q.what != ""), "%d lanes over open land, %d places told of, %d islands of rock" % [m.lanes.size(), m.places.size(), m.islands.size()])
		var empty: Array = []
		for q: Dictionary in m.scenery:
			var rock := 0
			for y in range(maxi(0, int(q.box[1])), mini(n, int(q.box[3]))):
				for x in range(maxi(0, int(q.box[0])), mini(n, int(q.box[2]))):
					rock += int(w.land[x + y * n] == World.VOID)
			if rock < 12 or not q.kind in ["chasm", "water", "rock", "ruin"] or q.what == "":
				empty.append(q.name)
		ok(empty.is_empty() and m.scenery.size() >= 20, "%d places for scenery, each with rock to stand on %s" % [m.scenery.size(), empty])
		ok(m.sights.size() >= 8 and m.sights.size() <= 12 and m.sights.filter(func(q: Dictionary) -> bool: return q.shot).size() == 3 and m.sights.all(func(q: Dictionary) -> bool: return w.land_at(at(q.cell)) != World.VOID), "%d sights, three of them for a battle" % m.sights.size())
		var bare := 0 # cells a house of 3x3 could stand on, within a screen or two of the hall
		for y in range(int(start.y) - 34, int(start.y) + 34):
			for x in range(int(start.x) - 34, int(start.x) + 34):
				bare += int(w.place_error(0, "archer_range", Vector2(x + 0.5, y + 0.5), false) == "")
		ok(bare > 1900, "room for houses at home: %d places" % bare)
		if push:
			_push(w, m, start)
		for c: Dictionary in w.camps: # out of the way: this is about the length of it
			for id: int in c.ids:
				w.gone(w.unit(id))
		var a := w.spawn("archer", 0, w.near_free(start + Vector2(4, 4)))
		w.command(0, {"c": "order", "units": [a.id], "o": {"t": "move", "p": at(m.enemy.halls[0])}})
		var s := 0
		while s < 20 * 120 and not a.orders.is_empty():
			w.step()
			s += 1
		ok(a.pos.distance_to(at(m.enemy.halls[0])) < 6.0 and s > 20 * (40 if push else 70) and s < 20 * 100, "an Archer walks to the Blight's heart in %d s" % (s / 20))
		ok(w.players[0].mined > 500, "the base earns: %d" % w.players[0].mined)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


## Strongholds stand on one level with room to walk, the base is shut by its gates, and the roads of the waves go through one each.
func _push(w: World, m: Dictionary, start: Vector2) -> void:
	var n := w.size.x
	var wrong: Array = []
	for h: Dictionary in m.strongholds:
		var levels := {}
		var all := 0
		for y in range(int(h.at[1] - h.r), int(h.at[1] + h.r) + 1):
			for x in range(int(h.at[0] - h.r), int(h.at[0] + h.r) + 1):
				if Vector2(x + 0.5, y + 0.5).distance_to(at(h.at)) < h.r:
					all += 1
					var l := w.land[x + y * n]
					l = World.LOW if l == World.RAIL else l
					levels[l] = levels.get(l, 0) + 1
		if levels.get(World.VOID, 0) > all * 0.1 or levels.get(World.RAMP, 0) > all * 0.06 or mini(levels.get(World.LOW, 0), levels.get(World.HIGH, 0)) > 0:
			wrong.append([h.name, levels])
	ok(wrong.is_empty() and m.strongholds.size() >= 12 and m.strongholds.size() <= 18, "%d strongholds, each on one level of open ground %s" % [m.strongholds.size(), wrong])
	var gates: Array = m.gates.map(func(g: Dictionary) -> Vector2: return at(g.at))
	ok(m.roads.all(func(r: Dictionary) -> bool: return m.strongholds.any(func(h: Dictionary) -> bool: return h.road == r.name)), "every road has a stronghold on it")
	ok(gates.size() >= 2 and m.gates.all(func(g: Dictionary) -> bool: return g.wide >= 10 and g.wide <= 18), "%d gates, 10 to 18 wide" % gates.size())
	var odd: Array = m.roads.filter(func(r: Dictionary) -> bool: return not gates.any(func(g: Vector2) -> bool: return range(1, r.line.size()).any(func(i: int) -> bool: return Geometry2D.get_closest_point_to_segment(g, at(r.line[i - 1]), at(r.line[i])).distance_to(g) < 8.0)) or at(r.line[-1]).distance_to(start) > 45.0)
	ok(m.roads.size() >= 3 and odd.is_empty(), "%d roads, each to the base through a gate %s" % [m.roads.size(), odd.map(func(r: Dictionary) -> String: return r.name)])
