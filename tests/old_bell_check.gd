extends SceneTree
## godot --headless --path . -s tests/old_bell_check.gd -- part=rules | part=idle | part=won | part=push
## The Old Bell: what stands where, assaults that are announced and go for the bell, the three tolls and what they cost, feeders; who does
## nothing loses, and the same seed is the same game.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func game(difficulty := "normal", seed_ := 1) -> World:
	var w := World.new()
	w.begin({"game": "old_bell", "commanders": ["marshal"], "seed": seed_, "difficulty": difficulty})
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


func toll(w: World, a: String) -> String:
	return w.command(0, {"c": "order", "units": [w.mission.bell], "o": {"t": "cast", "a": a}})


func rules() -> void:
	var w := game()
	var m: RefCounted = w.mission
	var b: RefCounted = w.unit(m.bell)
	ok(b.owner == 0 and b.hp == 4000.0 and m.feeders.size() == 3, "the bell is ours, and three feeders stand")
	ok(m.goals(w)[0].size() == 3 and m.strongholds(w).size() == 3, "three objectives, three strong points")
	ok(range(8).all(func(i: int) -> bool: return m._sides[i].size() == int(m.d.assaults[i].sides)), "sides are drawn for each assault")
	# what a newcomer is told
	var told := run(w, 12)
	ok(said(told, "note").size() == 1 and said(told, "toll").is_empty(), "a first note says where the bell stands")
	var guest: RefCounted = w.spawn("archer", 0, w.near_free(b.pos + Vector2(10, 0)))
	ok(said(run(w, 2), "toll").size() == 1, "who comes near is told that he can ring, once")
	w.gone(guest)
	# the tolls
	var near_: RefCounted = w.spawn("brute", 2, w.near_free(b.pos + Vector2(8, 0)))
	var great: RefCounted = w.spawn("hulk", 2, w.near_free(b.pos + Vector2(-9, 0)))
	var far: RefCounted = w.spawn("brute", 2, w.near_free(b.pos + Vector2(0, 24)))
	run(w, 1)
	var life: float = b.hp
	ok(toll(w, "toll_stone") == "" and b.hp <= life - 479.0, "a toll cracks the bell by 480")
	ok(toll(w, "toll_mend") != "", "and then the rope rests")
	run(w, 1)
	ok(near_.stunned and great.stunned and not far.stunned, "foes near it stand still, those far off do not")
	run(w, 2)
	ok(near_.stunned and not great.stunned, "the great ones only for 2 s")
	for u: RefCounted in [near_, great, far]:
		w.gone(u)
	run(w, 18)
	var one: RefCounted = w.spawn("thunderer", 0, w.near_free(b.pos + Vector2(6, 2)))
	one.hp = one.hp_max * 0.3
	ok(toll(w, "toll_mend") == "", "twenty seconds later it can be rung again")
	run(w, 9)
	ok(absf(one.hp / one.hp_max - 0.7) < 0.03, "40%% of his life are back: %.2f" % (one.hp / one.hp_max))
	run(w, 12)
	var away: RefCounted = w.spawn("archer", 0, w.near_free(Vector2(40, 40)))
	ok(toll(w, "toll_call") == "", "called")
	run(w, 2)
	ok(away.pos.distance_to(b.pos) > 50.0, "not at once")
	run(w, 2)
	ok(away.pos.distance_to(b.pos) < 14.0, "then the army stands by the bell")
	b.hp = 400.0
	b.ab_cd.clear()
	ok(toll(w, "toll_stone") != "" and toll(w, "toll_call") == "", "what it cannot bear any more is refused")
	# an assault
	w = game()
	m = w.mission
	b = w.unit(m.bell)
	w.tick = 211 * 20 - 1
	var heard := run(w, 1)
	ok(said(heard, "assault").size() == 1 and m.attacks(w).size() == 1, "announced 60 s ahead")
	var id: int = m.attacks(w)[0].id
	w.tick = 270 * 20 - 1
	run(w, 2)
	ok(m.attacks(w).any(func(a: Dictionary) -> bool: return a.id == id and a.when == 0.0 and a.to.distance_to(b.pos) < 1.0), "the same one is on its way to the bell")
	var q: Dictionary = m.sent[0]
	for i: int in q.groups[0].ids.duplicate():
		w.kill(w.unit(i), null)
	run(w, 2)
	ok(m.beaten == 1, "all of it dead: beaten")
	# room to dodge
	var boss: RefCounted = w.spawn("bellbreaker", 2, w.near_free(b.pos + Vector2(30, 0)))
	w.mission.bosses.add(w, boss)
	w.add_buff(boss, "stun", 30.0)
	var at: Vector2 = b.pos + Vector2(-2, 12)
	var crowd: Array = []
	for i in 24:
		crowd.append(w.spawn(["howitzer", "archer", "sapper", "thunderer"][i % 4], 0, w.near_free(at + Vector2.from_angle(i * 2.4) * 0.95 * sqrt(i))))
	run(w, 1)
	w.mission.bosses.mark(w, boss, at, w.mission.bosses.all[0].d.acts[0])
	for u: RefCounted in crowd:
		w.command(0, {"c": "order", "units": [u.id], "o": {"t": "move", "p": at + (u.pos - at).normalized() * 8.0}})
	run(w, 2.5)
	ok(crowd.all(func(u: RefCounted) -> bool: return u.hit_tick < 0), "a crowd with Howitzers that steps out at once is not hit by the Bellbreaker")
	ok(m.strongholds(w).any(func(x: Dictionary) -> bool: return x.kind == "boss" and x.hp == boss.hp and not x.fights), "his health is told")
	for u: RefCounted in crowd + [boss]:
		w.gone(u)
	w.mission.bosses.all.clear()
	# a feeder
	b.hp = 2000.0
	w.kill(w.unit(m.feeders[1].id), null)
	ok(m.bonus == 1 and b.hp == 2600.0, "a feeder destroyed mends the bell")
	run(w, 1)
	ok(m.feeders[1].towers.all(func(i: int) -> bool: return w.unit(i) == null) and m.strongholds(w).size() == 2, "and its towers fall")
	# the end
	m.next = 7
	m.beaten = 7
	w.tick = 1005 * 20 - 1
	heard = run(w, 1)
	ok(said(heard, "boss").size() == 1 and w.unit(m.sent[0].boss).kind == "bellbreaker", "the Bellbreaker comes")
	for g: Dictionary in m.sent[0].groups:
		for i: int in g.ids.duplicate():
			w.kill(w.unit(i), null)
	run(w, 2)
	ok(w.state == "won", "without him the bell is safe")
	w = game()
	w.kill(w.unit(w.mission.bell), null)
	run(w, 1)
	ok(w.state == "lost", "a broken bell: lost")
	var x := game("hard", 7)
	var y := game("hard", 7)
	run(x, 340)
	run(y, 340)
	ok(x.print_of() == y.print_of(), "the same seed, the same game")


func idle() -> void:
	for difficulty: String in Defs.DIFF:
		var w := game(difficulty)
		while w.state == "playing" and w.tick < 26 * 60 * 20:
			w.step()
		ok(w.state == "lost", "%s: who does nothing has lost after %d:%02d" % [difficulty, w.tick / 1200, w.tick / 20 % 60])


func won() -> void:
	var out: Array = []
	OS.execute(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "tools/play_mission.gd", "--", "game=old_bell", "me=shepherd", "difficulty=normal"], out)
	ok("WON" in out[0], "a scripted player wins on Normal")
	ok(not "SCRIPT ERROR" in out[0], "without errors")


## On the plateau with its three canyons (data/maps/mesa_push.json): a feeder is a stronghold, and each stronghold taken thins its road.
func push() -> void:
	var w := World.new()
	w.begin({"game": "old_bell", "land": "mesa_push", "commanders": ["marshal"], "seed": 1, "difficulty": "normal"})
	var m: RefCounted = w.mission
	var home := Vector2(w.map.starts[0][0], w.map.starts[0][1])
	ok(m.feeders.size() == 3 and m.feeders.all(func(f: Dictionary) -> bool: return f.has("hold")) and m.bonus_of == 3, "three feeders, each a stronghold")
	ok(w.unit(m.bell).pos.distance_to(home) < 100.0 and not w.units.any(func(u: RefCounted) -> bool: return u.owner == 2 and not u.camp and u.pos.distance_to(home) < 30.0), "the bell near the base, no foe in it")
	ok(["west", "north", "east"].all(func(r: String) -> bool: return m.holds.road_left(r) == 1.0), "roads are whole")
	var heard: Array = []
	for name: String in ["the slot", "the north feeder"]:
		for h: Dictionary in m.holds.all:
			if h.name == name:
				w.unit(m.bell).hp = w.unit(m.bell).hp_max * 0.5
				m.holds._take(w, h)
		heard.append_array(run(w, 7))
	var texts: Array = heard.filter(func(e: Dictionary) -> bool: return e.e == "say").map(func(e: Dictionary) -> String: return e.text)
	ok(m.holds.road_left("north") < 0.7 and m.holds.road_left("west") == 1.0, "the north sends fewer, the west as many")
	ok(texts.any(func(t: String) -> bool: return t.begins_with("Fewer enemies come from the north")), "and it is said")
	ok(m.bonus == 1 and not m._standing(w, 1) and w.unit(m.bell).hp > w.unit(m.bell).hp_max * 0.5, "a feeder taken is a bonus and mends the bell")
	ok(m.marks(w).filter(func(q: Dictionary) -> bool: return q.what == "feeder").size() == 2, "two feeders left on the map")
