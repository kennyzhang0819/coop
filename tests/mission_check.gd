extends SceneTree
## godot --headless --path . -s tests/mission_check.gd -- part=rules | part=idle | part=won
## Night Freight: what stands where it should, trains that roll, are stopped and get away, waves that keep together, guards that answer
## together; that who does nothing loses on every difficulty, that a scripted player wins on Normal, and that the same seed is the same game.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
const Foe := preload("res://sim/missions/foe.gd")
var bad := 0
var part := "rules"


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func game(difficulty := "normal", seed_ := 1, me := "marshal") -> World:
	var w := World.new()
	w.begin({"game": "freight", "commanders": [me], "seed": seed_, "difficulty": difficulty})
	return w


func run(w: World, seconds: float) -> Array:
	var heard: Array = []
	for i in int(seconds * 20):
		w.step()
		heard.append_array(w.events)
	return heard


func said(heard: Array, k: String) -> Array:
	return heard.filter(func(e: Dictionary) -> bool: return e.e == "say" and e.k == k)


func _init() -> void:
	await process_frame
	for a in OS.get_cmdline_user_args():
		part = a.trim_prefix("part=")
	match part:
		"rules": rules()
		"idle": idle()
		"won": won()
		"push": push()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func rules() -> void:
	var usual := game()
	ok(usual.cap == 200 and usual.players[0].supply_max == 200 and usual.waves == 1.0, "nothing is switched on by itself")
	var odd := World.new()
	odd.begin({"game": "freight", "commanders": ["marshal"], "seed": 1, "cap": 150, "waves": 1.5})
	ok(odd.players[0].supply_max == 150 and absf(odd.mission.foe.budget(odd, 8.0) - usual.mission.foe.budget(usual, 8.0) * 1.5) < 0.1, "but an army of 150 and half as many foes again can be")
	ok(World.Defs.DIFF.normal.budget == game().diff.budget, "and the next game is as ever")
	var w := game()
	ok(not w.units.any(func(u: RefCounted) -> bool: return u.owner == 1), "one plays alone: the other base is free land")
	ok(w.units.filter(func(u: RefCounted) -> bool: return u.kind == "blight_hall").size() == 2 and w.mission.foe.halls == 2, "two bases of the Blight")
	for q: Array in w.mission.d.houses:
		var h: RefCounted = w._houses.filter(func(u: RefCounted) -> bool: return u.kind == q[0] and u.pos.distance_to(Vector2(q[1], q[2])) < 1.0)[0]
		var r: Rect2i = w.plot(q[0], h.pos)
		var good := true
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				good = good and w.land[x + y * w.size.x] in [1, 2]
		ok(good, "%s at %s stands on firm ground, not on rails" % [q[0], h.pos])
	var g: Array = w.mission.goals(w)
	ok(g[0].size() == 3 and g[1].size() == 1 and g[1][0].seconds == 240.0, "three objectives and a clock")
	# the trains, without anybody to stop them
	var heard := run(w, 245)
	ok(said(heard, "train").size() == 1 and said(heard, "rolling").size() == 1 and w.mission.rolling.size() == 1, "announced, and rolling at 4:00")
	var t: Dictionary = w.mission.rolling[0]
	var u: RefCounted = w.unit(t.id)
	var was: Vector2 = u.pos
	run(w, 20)
	ok(absf(was.x - u.pos.x - 241.5 / 180.0 * 20.0) < 1.5 and u.pos.y == was.y, "it will need three minutes to cross: %.1f cells in 20 seconds" % (was.x - u.pos.x))
	ok(t.cars.size() == 2 and absf(w.unit(t.cars[1]).pos.x - u.pos.x - 10.2) < 0.3, "two cars behind it")
	var ore: float = w.players[0].ore
	w.kill(w.unit(t.cars[1]), null)
	ok(w.players[0].ore - ore == 40.0, "a car broken by itself pays")
	w.kill(u, null)
	ok(w.players[0].ore - ore == 190.0 and w.mission.stopped == 1, "the train pays, and what is still coupled does not")
	run(w, 1)
	ok(w.unit(t.cars[0]) == null, "but burns with it")
	# a wave keeps together
	var group: Dictionary = w.mission.foe.wave(w, 2000.0, 12.0, Vector2(14, 188))
	run(w, 15)
	var us: Array = group.ids.map(w.unit).filter(func(x: RefCounted) -> bool: return x != null)
	var mid: Vector2 = us.reduce(func(a: Vector2, x: RefCounted) -> Vector2: return a + x.pos, Vector2.ZERO) / us.size()
	var far: float = us.reduce(func(a: float, x: RefCounted) -> float: return maxf(a, x.pos.distance_to(mid)), 0.0)
	ok(us.size() > 5 and mid.distance_to(Vector2(14, 188)) > 8.0 and far < 9.0, "a wave of %d walks together: the last is %.1f from its middle" % [us.size(), far])
	# on easier games most of a wave goes beside the tracks and along with the next train
	w = game("normal")
	w.nearest_hall(Vector2.ZERO, 0).hp = 1000000.0
	heard = run(w, 285)
	var wait: Dictionary = w.mission.foe.groups.filter(func(x: Dictionary) -> bool: return x.get("waits", false))[0]
	ok(said(heard, "wave").any(func(e: Dictionary) -> bool: return "gathers" in e.text), "the raid gathers at a track, and it is said")
	var there := false
	var along := false
	for i in 330:
		run(w, 1)
		there = there or wait.ids.any(func(id: int) -> bool: return w.unit(id) != null and w.unit(id).pos.distance_to(wait.at) < 9.0)
		along = along or there and wait.k == Foe.ESCORT
	ok(there, "it goes there")
	ok(along, "and goes along with the train that comes by")
	w = game("hard")
	var near := INF
	for i in 20 * 300:
		w.step()
		for x: RefCounted in w.units:
			if x.owner == 2 and not x.camp and not x.structure:
				for h: RefCounted in w._houses:
					if h.owner == 0 and h.pos.distance_to(x.pos) < 10.0:
						near = minf(near, w.tick / 20.0)
		if near < INF:
			break
	ok(near > 180.0 and near < 260.0, "the first raid is at a house after %.0f s, as the mission says: not before 3:00" % near)
	# guards answer together
	w = game("hard")
	var post: Dictionary = w.mission.foe.groups.filter(func(x: Dictionary) -> bool: return x.k == Foe.GUARD)[2]
	var guard: RefCounted = w.unit(post.ids[0])
	var a := w.spawn("howitzer", 0, guard.pos + Vector2(0, 11))
	w.step()
	a.hp = 9000.0
	a.hp_max = 9000.0
	w.command(0, {"c": "order", "units": [a.id], "o": {"t": "hold"}})
	w.hurt(guard, 5.0, a)
	run(w, 2)
	var awake: int = post.ids.map(w.unit).filter(func(x: RefCounted) -> bool: return x != null and (x.tgt != 0 or not x.orders.is_empty())).size()
	ok(awake == post.ids.size(), "one is hit and all of them come: %d of %d" % [awake, post.ids.size()])
	w.gone(a)
	post.sleeps = false
	run(w, 25)
	ok(post.ids.map(w.unit).filter(func(x: RefCounted) -> bool: return x != null).all(func(x: RefCounted) -> bool: return x.pos.distance_to(post.posts[x.id]) < 2.5), "and go home again")
	# the budget
	var foe: Foe = w.mission.foe
	var full := foe.budget(w, 10.0)
	var bought: float = foe.buy(w, full, 10.0).reduce(func(s: float, k: String) -> float: return s + Defs.UNITS[k].cost[0], 0.0)
	ok(bought <= full and bought > full * 0.8, "it spends %d of %d and no more" % [bought, full])
	var den: RefCounted = w._houses.filter(func(x: RefCounted) -> bool: return x.kind == "blight_hall")[0]
	w.kill(den, null)
	w.step()
	ok(is_equal_approx(foe.budget(w, 10.0), full * 0.75), "a base less, a quarter less in every wave")
	# the hall
	w = game()
	for h: RefCounted in w.units.filter(func(x: RefCounted) -> bool: return x.owner == 0 and x.d.get("hall", false)):
		w.kill(h, null)
	run(w, 2)
	ok(w.state == "lost" and w.mission.score.mission == "Night Freight", "without a hall it is lost")
	# the same again
	var one := game("normal", 7)
	var two := game("normal", 7)
	run(one, 200)
	run(two, 200)
	ok(one.print_of() == two.print_of(), "the same seed, the same game")
	var mixes := {}
	for i in 12:
		mixes[game("normal", i).mission.foe.mix] = true
	ok(mixes.size() == 3, "three mixes of foes, drawn by the seed")


func idle() -> void:
	for difficulty: String in Defs.DIFF:
		var w := game(difficulty)
		while w.state == "playing" and w.tick < 30 * 60 * 20:
			w.step()
		ok(w.state == "lost", "%s: who does nothing has lost after %d:%02d" % [difficulty, w.tick / 1200, w.tick / 20 % 60])


func won() -> void:
	var out: Array = []
	OS.execute(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "tools/play_mission.gd", "--", "me=gardener", "difficulty=normal"], out)
	ok("WON" in out[0], "a scripted Gardener wins on Normal")
	ok(not "SCRIPT ERROR" in out[0], "without errors")


## On the land to push into (data/maps/foundry_push.json): nothing of the Blight in our base, later lines behind strongholds, a road that
## grows weaker.
func push() -> void:
	var w := World.new()
	w.begin({"game": "freight", "land": "foundry_push", "commanders": ["marshal"], "seed": 1, "difficulty": "normal"})
	var m: RefCounted = w.mission
	var home := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	ok(w.map.tracks.size() == 3 and m.holds.all.size() == 15 and home.x > 120.0 and home.y > 120.0, "three lines, 15 strongholds, and one starts at the lower right")
	ok(not w.units.any(func(u: RefCounted) -> bool: return u.owner == 2 and not u.camp and u.pos.distance_to(home) < 40.0), "no foe in the base")
	var heard := run(w, 131)
	ok(said(heard, "wave").size() == 1 and "south west" in said(heard, "wave")[0].text, "the first raid names its road")
	ok(m.holds.road_left("along line 1") == 1.0, "roads are whole")
	heard = run(w, 130)
	ok(said(heard, "rolling").size() == 1 and "near line" in said(heard, "rolling")[0].text, "the first train rolls on the near line")
