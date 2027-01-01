extends SceneTree
## godot --headless --path . -s tests/paths_check.gd [-- part=open|narrow|fight|maps|view] [only=<scene>]
## How units walk (docs/sim.md, How units move): the scenes of tools/path_scenes.gd with limits a little over what they came to when
## they were set. tools/paths_bench.gd shows the numbers; lower a limit when the sim has got better.

const Scenes := preload("res://tools/path_scenes.gd")
const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
## Seconds until 95 % are there, mean way against the shortest, jumps of direction a second.
const WALKS := {
	"open": {
		"open1": [17.5, 1.03, 0.2, 0], "open12": [22.5, 1.07, 0.4, 0], "open40": [17.1, 1.07, 0.6, 0], "open100": [16.7, 1.07, 0.6, 0], "big12": [18.6, 1.08, 0.6, 0],
		"near40": [1.0, 1.06, 0.5, 0], "corner40": [27.6, 1.10, 0.5, 0], "again": [17.8, 1.10, 0.7, 0], "flyers": [13.8, 1.08, 0.6, 0], "free": [12.0, 1.09, 0.6, 0],
		"built": [15.4, 1.06, 0.4, 0],
	},
	"narrow": {
		"huge9": [30.2, 1.08, 0.6, 0], "tight6": [5.7, 1.23, 1.2, 0], "gap1": [14.0, 1.03, 0.2, 0], "gap12": [14.3, 1.04, 0.4, 0], "gap40": [16.4, 1.09, 1.1, 0],
		"twogaps": [23.0, 1.04, 0.4, 0], "bridge40": [19.2, 1.13, 1.1, 0], "headon": [19.4, 1.09, 0.9, 0], "lane10": [12.0, 1.05, 0.7, 0], "lake1": [19.7, 1.04, 0.3, 0],
		"lake40": [20.7, 1.15, 0.7, 0], "base30": [29.6, 1.17, 1.2, 0], "pocket12": [9.0, 1.04, 0.3, 0], "inrock12": [5.7, 1.04, 0.5, 0], "wall12": [23.4, 1.09, 0.5, 0],
		"shut": [22.0, 1.19, 0.5, 0], "gate": [17.0, 1.21, 0.5, 0],
	},
	"maps": {
		"foundry_1": [82.0, 1.04, 0.3, 0], "foundry_40": [85.0, 1.10, 0.6, 0], "moor_1": [87.0, 1.01, 0.2, 0], "moor_40": [92.0, 1.07, 0.4, 0], "mesa_1": [84.0, 1.03, 0.3, 0],
		"mesa_40": [87.0, 1.08, 0.5, 0], "trains_1": [38.2, 1.03, 0.2, 0], "trains_40": [39.4, 1.07, 0.5, 0], "nights_1": [16.1, 1.03, 0.3, 0], "nights_40": [19.3, 1.20, 1.4, 0],
		"bell_1": [40.1, 1.03, 0.3, 0], "bell_40": [46.4, 1.10, 0.7, 0], "mesa_100": [88.0, 1.12, 1.2, 2], "nights_100": [22.2, 1.42, 2.6, 2],
	},
}
## How many bite in the last three seconds at least, when the eighth begins at most.
const BITES := {"melee": [10, 7.0], "blades": [8, 11.0], "house": [12, 6.8]}
const DEEP: Array[String] = ["built", "free"] # a house is put up on somebody
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var part := ""
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("part="):
			part = a.substr(5)
		elif a.begins_with("only="):
			only = a.substr(5)
	for p: String in WALKS:
		for name: String in WALKS[p]:
			if part in ["", p] and only in ["", name]:
				walk(name, WALKS[p][name])
	if part in ["", "fight"] and only == "":
		fight()
		friends()
	if part in ["", "view"] and only == "":
		await view()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func walk(name: String, most: Array) -> void:
	var s := Scenes.new(name)
	var r := s.play()
	var said: Array = []
	if r.lost > most[3]:
		said.append("%d never came" % r.lost)
	if r.t95 > most[0]:
		said.append("95 %% there after %.1f s, not %.1f" % [r.t95, most[0]])
	if r.way > most[1]:
		said.append("%.2f times the shortest way, not %.2f" % [r.way, most[1]])
	if r.jumps > most[2]:
		said.append("%.2f jumps of direction a second, not %.2f" % [r.jumps, most[2]])
	if r.rock > (3.5 if name == "tight6" else 0.5) or (r.deep > 0.75 and not name in DEEP):
		said.append("in rock %.1f %% of the time, %.2f deep" % [r.rock, r.deep])
	if r.lap_end > 4.0 and not s.who[0].air:
		said.append("they stand in one another by %.1f %%" % r.lap_end)
	if r.tremble > 0.15:
		said.append("they tremble: %.2f cells a second" % r.tremble)
	ok(said.is_empty(), "%s: %s" % [name, ", ".join(said) if not said.is_empty() else "%.1f s, way %.2f, %.2f jumps" % [r.t95, r.way, r.jumps]])


func fight() -> void:
	for name: String in BITES:
		var r := Scenes.new(name).play()
		ok(r.bite >= BITES[name][0] and r.get("eight", 99.0) <= BITES[name][1], "%s: %d bite, eight after %.1f s" % [name, r.bite, r.get("eight", 99.0)])
		ok(r.jumps < 3.2 and r.spins < 1.1, "  and do not dance: %.1f jumps and %.1f turns a second" % [r.jumps, r.spins])
	var r := Scenes.new("chase").play()
	ok(r.bites >= 8, "chase: %d bites at one who runs" % r.bites)
	r = Scenes.new("follow").play()
	ok(r.behind < 4.0 and r.jumps < 0.6, "follow: %.1f cells behind, %.2f jumps" % [r.behind, r.jumps])
	r = Scenes.new("workers").play()
	ok(r.ore >= 640, "workers: %d ore in half a minute" % r.ore)


func friends() -> void:
	var r := Scenes.new("hold20").play()
	ok(r.shoved < 0.25, "who holds is not shoved: %.2f cells" % r.shoved)
	r = Scenes.new("idle20").play()
	ok(r.shoved < 1.5, "who stands idle steps aside and comes back: %.2f cells off" % r.shoved)

	# a large body does not take a hole one cell wide, a small one does
	var w := World.new()
	var s := Scenes.new("open1")
	s.land(60, 30, [Rect2(28, 0, 2, 14), Rect2(28, 15, 2, 15)])
	w = s.w
	var big := w.spawn("rhino", 0, Vector2(20, 14))
	var small := w.spawn("wolf", 0, Vector2(20, 18))
	for u: RefCounted in [big, small]:
		w.command(0, {"c": "order", "units": [u.id], "o": {"t": "move", "p": Vector2(40, 14.5)}})
	for i in Defs.ticks(8.0):
		w.step()
	ok(small.pos.distance_to(Vector2(40, 14.5)) < 0.5, "a Wolf slips through a hole one cell wide")
	ok(big.pos.x < 28.0 and big.pos.distance_to(Vector2(28, 14.5)) < 4.0 and big.orders.is_empty(), "a Rhino waits before it at %s" % big.pos)

	# ways are found anew: the wall falls, and the next order leads through
	w.block(Rect2i(28, 10, 2, 8), false)
	for y in range(10, 18):
		for x in [28, 29]:
			w.blocked[x + y * 60] = 0
			w.astar.set_point_solid(Vector2i(x, y), false)
	w._remake(Rect2i(28, 10, 2, 8), false)
	w.command(0, {"c": "order", "units": [big.id], "o": {"t": "move", "p": Vector2(40, 19.5)}})
	for i in Defs.ticks(8.0):
		w.step()
	ok(big.pos.distance_to(Vector2(40, 19.5)) < 0.5, "and goes through when the wall is gone")

	# the nets of all girths say the same as the cells
	w = World.new()
	w.begin({"mission": "moor", "commanders": ["marshal", "gardener"], "seed": 3})
	w.spawn("cellar", 0, Vector2(60, 40))
	var gone := w.spawn("cellar", 0, Vector2(64, 40))
	gone.hp = 0.0
	w.step()
	var off := 0
	for y in range(1, w.size.y - 1):
		for x in range(1, w.size.x - 1):
			for k in 3:
				var free := true
				for dy in range(-1 if k > 0 else 0, 2 if k == 2 else 1):
					for dx in range(-1 if k > 0 else 0, 2 if k == 2 else 1):
						free = free and w.blocked[x + dx + (y + dy) * w.size.x] == 0
				off += int(w._nets[k].is_point_solid(Vector2i(x, y)) == free)
				off += int((w._part_of(k, Vector2i(x, y)) >= 0) != free)
	ok(off == 0, "the three nets fit the cells (%d do not)" % off)


## Forty across nights, drawn sixty times a second: bodies glide and turn without a jerk, and feet keep to the ground.
func view() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	if board.name_of != "nights":
		board.open("nights")
	var w: World = board.world
	board.clock.take(w)
	var kinds: Array[String] = Scenes.MIX
	var us: Array = []
	for i in 40:
		us.append(w.spawn(kinds[i % kinds.size()], 0, w.near_free(Scenes.MAPS.nights[0] + Vector2(i % 7 - 3, i / 7 - 3) * 1.3)))
	w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "move", "p": Scenes.MAPS.nights[1]}})
	var units: Node3D = board.units
	units.thrifty = false
	var was := {}
	var leap := 0.0
	var jerk := 0
	var slide := 0.0
	var steps := 0
	var spin := 0.0
	var many := 0
	for t in Defs.ticks(14.0):
		w.step()
		for f in 3:
			units.show_all(w, (f + 1) / 3.0, true, 1.0 / 60.0)
			for u: RefCounted in us:
				var o: Dictionary = units.by_id[u.id]
				var now := [o.n.position, o.n.rotation.y]
				if was.has(u.id) and t > 2:
					var step := Vector2(now[0].x - was[u.id][0].x, now[0].z - was[u.id][0].z).length()
					leap = maxf(leap, step * 60.0 / u.pace)
					jerk += int(step * 60.0 > u.pace * 2.0)
					spin = maxf(spin, absf(angle_difference(now[1], was[u.id][1])))
					many += 1
					var facts: Dictionary = units.facts_of(u.d.art)
					if o.play != null and o.play.current_animation == "walk" and facts.has("stride"):
						var legs: float = o.play.speed_scale * float(facts.stride) / o.play.get_animation("walk").length
						slide += absf(legs - u.was.distance_to(u.pos) * 20.0) / u.pace
						steps += 1
				was[u.id] = now
	ok(leap < 3.5 and jerk < many * 0.01, "no body leaps: %.1f times its pace at most, %.2f %% of the pictures over twice" % [leap, 100.0 * jerk / many])
	ok(spin < 0.8, "none turns more than %.2f in a picture" % spin)
	ok(steps > 1000 and slide / steps < 0.12, "feet slide by %.1f %% of the pace" % (slide / maxi(steps, 1) * 100.0))
	board.queue_free()
