extends SceneTree
## godot --headless --path . -s tests/long_night_check.gd -- part=rules | part=idle | part=won | part=push
## The Long Night: houses on firm ground that can be reached, roads that fall silent, a night that rises, hunts the army and burns at
## daybreak, monsters driven off by night and slain in their lairs; who does nothing loses, and the same seed is the same game.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
const Foe := preload("res://sim/missions/foe.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func game(difficulty := "normal", seed_ := 1) -> World:
	var w := World.new()
	w.begin({"game": "long_night", "commanders": ["marshal"], "seed": seed_, "difficulty": difficulty})
	return w


func run(w: World, seconds: float) -> Array:
	var heard: Array = []
	for i in int(seconds * 20):
		w.step()
		heard.append_array(w.events)
	return heard


func said(heard: Array, k: String) -> Array:
	return heard.filter(func(e: Dictionary) -> bool: return e.e == "say" and e.k == k)


## To just before a second of the game, without playing it: only for what does not depend on what came before.
func leap(w: World, s: int) -> void:
	w.tick = s * 20 - 1


func _init() -> void:
	await process_frame
	if "part=idle" in OS.get_cmdline_user_args():
		idle()
	elif "part=won" in OS.get_cmdline_user_args():
		won()
	elif "part=push" in OS.get_cmdline_user_args():
		push()
	else:
		rules()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func rules() -> void:
	var w := game()
	var m: RefCounted = w.mission
	ok(m.hamlets.size() == 11 and m.houses > 25, "%d houses in %d hamlets" % [m.houses, m.hamlets.size()])
	var start: Vector2 = Vector2(w.map.starts[0][0], w.map.starts[0][1]) + Vector2(8, 0)
	var lost: Array = []
	for v: Dictionary in m.hamlets:
		for id: int in v.ids + v.towers:
			var h: RefCounted = w.unit(id)
			if w.reachable(start, w.near_free(h.pos + Vector2(0, h.r + 1.0))).distance_to(h.pos) > h.r + 4.0 or h.pos.distance_to(v.at) > 14.0:
				lost.append([v.d.name, h.kind])
	ok(lost.is_empty(), "each stands in its hamlet and can be walked to %s" % [lost])
	for x: Dictionary in m.monsters:
		ok(w.unit(x.id) != null and w.unit(x.id).pos.distance_to(x.at) < 2.0 and w.reachable(start, x.at).distance_to(x.at) < 4.0, "%s sleeps in a lair one can get to" % x.k)
	ok(m.goals(w)[0].size() == 3 and m.goals(w)[1][0].seconds == 260.0 and m.dark(w) == 0.0, "three objectives, a clock, and it is day")
	ok(m.strongholds(w).size() == 1, "nobody knows yet where the monsters sleep")
	# night
	leap(w, 200)
	var heard := run(w, 2)
	ok(said(heard, "night").size() == 1 and m.attacks(w).size() == 3, "announced a minute ahead, from three roads")
	leap(w, 258)
	heard = run(w, 30)
	ok(m.is_night and m.dark(w) == 1.0 and said(heard, "night").size() == 1, "it is dark")
	var swarm: Array = m.foe.groups.filter(func(g: Dictionary) -> bool: return g.has("night") and not g.ids.is_empty())
	ok(swarm.size() > 0, "and %d crowds are on their way" % swarm.size())
	ok(m.attacks(w).size() > 0 and m.attacks(w).size() <= swarm.size(), "%d attacks on the map" % m.attacks(w).size())
	# daybreak
	var some: Array = []
	for g: Dictionary in swarm:
		some.append_array(g.ids)
	leap(w, m.until)
	heard = run(w, 9)
	ok(not m.is_night and some.all(func(id: int) -> bool: return w.unit(id) == null), "at daybreak what is left of them burns")
	# monsters
	var x: Dictionary = m.monsters[0]
	leap(w, m.until)
	heard = run(w, 6)
	ok(x.out and w.unit(x.id).pos.distance_to(x.at) > 5.0 and said(heard, "boss").size() == 1, "in the second night the first of them is out")
	ok(m.strongholds(w).any(func(b: Dictionary) -> bool: return b.kind == "boss" and b.active), "and the map shows it")
	w.kill(w.unit(x.id), null)
	ok(not x.slain and m.bonus == 0, "killed by night it is only driven off")
	leap(w, m.until)
	run(w, 2)
	ok(not x.out and w.unit(x.id) != null and absf(w.unit(x.id).hp / w.unit(x.id).hp_max - 0.5) < 0.05, "by day it lies in its lair with its wounds")
	var ore: float = w.players[0].ore
	w.kill(w.unit(x.id), null)
	ok(x.slain and m.bonus == 1 and w.players[0].ore == ore + 200.0, "killed there it is slain, and that pays")
	# where the army is
	w = game()
	m = w.mission
	var at: Vector2 = w.near_free(Vector2(120, 40))
	for i in 8:
		w.spawn("archer", 0, w.near_free(at + Vector2(i, 0)))
	run(w, 2)
	var g: Dictionary = m.foe.muster(w, Foe.WAVE, ["shambler", "shambler"], w.near_free(Vector2(100, 40)))
	g["hunt"] = true
	run(w, 1)
	ok(g.to.distance_to(at) < 8.0, "hunters go where the army is")
	# roads
	ok(m.roads().size() == 3, "three roads are open")
	var half: float = m.worth(w, 3)
	for v: Dictionary in m.hamlets:
		if v.d.road == 0:
			for id: int in v.ids.duplicate():
				w.kill(w.unit(id), null)
	ok(m.roads() == [1, 2] and m.worth(w, 3) < half, "without its hamlets the north falls silent, and the nights are smaller")
	w.step()
	for v: Dictionary in m.hamlets:
		ok(v.d.road != 0 or v.towers.all(func(id: int) -> bool: return w.unit(id) == null), "%s: its towers fall with it" % v.d.name)
		for id: int in v.ids.duplicate():
			w.kill(w.unit(id), null)
	ok(w.state == "won" and m.score.mission == "The Long Night", "all burned: won")
	# the circle
	w = game()
	var tall: RefCounted = w.spawn("tall_one", 2, w.near_free(Vector2(60, 40)))
	w.mission.bosses.add(w, tall)
	var one: RefCounted = w.spawn("thunderer", 0, w.near_free(Vector2(65, 40)))
	var z: Array = []
	for i in 200:
		w.step()
		z = w.zones.filter(func(q: Dictionary) -> bool: return q.k == "doom")
		if not z.is_empty():
			break
	ok(not z.is_empty() and z[0].until - w.tick >= 25, "the Tall One marks a circle and strikes more than a second later")
	var stood: Vector2 = tall.pos
	run(w, 1)
	ok(tall.pos == stood and absf(angle_difference(tall.face, (z[0].pos - stood).angle())) < 0.1, "he stands and looks there while he draws back")
	one.pos = z[0].pos
	var safe: RefCounted = w.spawn("archer", 0, w.near_free(z[0].pos + Vector2(0, 6)))
	w.gone(tall)
	while w.zones.any(func(q: Dictionary) -> bool: return q.k == "doom"):
		w.step()
		one.pos = z[0].pos
	ok(one.hp < one.hp_max and safe.hp == safe.hp_max, "who stands in it is hurt, who steps out is not")
	# the same again
	var a := game("normal", 7)
	var b := game("normal", 7)
	run(a, 300)
	run(b, 300)
	ok(a.print_of() == b.print_of(), "the same seed, the same game")
	var orders := {}
	for i in 8:
		orders[str(game("normal", i).mission.monsters.map(func(q: Dictionary) -> String: return q.k))] = true
	ok(orders.size() > 3, "%d orders of monsters in eight games" % orders.size())


func idle() -> void:
	for difficulty: String in Defs.DIFF:
		var w := game(difficulty)
		while w.state == "playing" and w.tick < 26 * 60 * 20:
			w.step()
		ok(w.state == "lost", "%s: who does nothing has lost after %d:%02d" % [difficulty, w.tick / 1200, w.tick / 20 % 60])


func won() -> void:
	var out: Array = []
	OS.execute(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "tools/play_mission.gd", "--", "game=long_night", "me=gardener", "difficulty=normal"], out)
	ok("WON" in out[0], "a scripted player wins on Normal")
	ok(not "SCRIPT ERROR" in out[0], "without errors")


## On the isle to push out of (data/maps/moor_push.json): houses inside strongholds, four roads, of which one is open in the first night and two in the second.
func push() -> void:
	var w := World.new()
	w.begin({"game": "long_night", "land": "moor_push", "commanders": ["marshal"], "seed": 1, "difficulty": "normal"})
	var m: RefCounted = w.mission
	var home := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	ok(home.distance_to(Vector2(w.size) / 2.0) < 50.0, "one starts near the middle")
	ok(not m.hamlets.is_empty() and m.hamlets.all(func(v: Dictionary) -> bool: return v.has("hold") and v.all > 0) and m.houses == 40, "%d houses, all in strongholds" % m.houses)
	ok(m.d.roads.size() == 4 and m.open_in(1).size() == 1 and m.open_in(2).size() == 2 and m.open_in(3).size() == 4, "one road in the first night, two in the second, then all four")
	ok(not w.units.any(func(u: RefCounted) -> bool: return u.owner == 2 and not u.camp and u.pos.distance_to(home) < 30.0), "no foe in the base")
	var road: int = m.open_in(3)[0]
	for v: Dictionary in m.hamlets:
		if v.d.road == road:
			for id: int in v.ids.duplicate():
				w.kill(w.unit(id), null)
	run(w, 2)
	ok(not road in m.open_in(3) and m.open_in(3).size() == 3, "a road without houses is silent")
