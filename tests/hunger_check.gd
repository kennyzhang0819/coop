extends SceneTree
## godot --headless --path . -s tests/hunger_check.gd : the blows of the Long Hunger are drawn, bodies that give way or climb are themselves
## again afterwards, nothing is left, the sim is not touched, and what it costs

const Defs := preload("res://sim/defs.gd")
const Hunger := preload("res://view/spells/hunger.gd")
const MID := Vector2(62, 58)

var failed := 0
var board: Node
var w: RefCounted
var worst := 0.0


func ok(yes: bool, what: String) -> void:
	print("%s  %s" % ["ok  " if yes else "FAIL", what])
	failed += int(not yes)


func _init() -> void:
	Defs.load_all()
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.open("bell")
	w = board.world
	board.reveal = true
	board.cam.look_at_place(MID)
	var fx: Node3D = board.fx
	var s: RefCounted = fx.spells
	var me := put("rhino", 0, MID)
	var foes: Array = []
	for i in 8:
		foes.append(put("shambler", 2, MID + Vector2.from_angle(i * 0.8) * 1.9))
	run(4)
	var n: Node3D = board.units.by_id[me.id].n
	var size := n.scale
	var places := foes.map(func(u: RefCounted) -> Vector2: return u.pos)
	Hunger.lands(s, me, MID, 2.5)
	run(1)
	ok(s.flying.size() >= 6, "who stands near is lifted: %d" % s.flying.size())
	run(1)
	ok(n.scale != size and fx.pressed.has(me.id), "the body gives way")
	var took := run(20)
	print("note  a landing takes %.2f ms a frame, at most %.2f" % [took, worst])
	ok(n.scale.is_equal_approx(size) and fx.pressed.is_empty(), "and is itself again")
	ok(foes.map(func(u: RefCounted) -> Vector2: return u.pos) == places, "nobody was moved in the sim")
	var who: Array = []
	for i in 12:
		who.append(put("wolf", 0, MID + Vector2(0, 6) + Vector2.from_angle(i * 2.4) * sqrt(i) * 1.3))
	run(1)
	worst = 0.0
	Hunger.calls(s, MID + Vector2(0, 6), who, 4.0)
	run(1)
	run(9) # all horns and plates are up
	ok(s.bodies.values().all(func(p: MultiMeshInstance3D) -> bool: return p.dropped == 0), "all of it finds room")
	ok(who.any(func(u: RefCounted) -> bool: return board.units.by_id[u.id].n.position.y < board.ground.face_at(u.pos) - 0.3), "who is called begins under the land")
	took = run(30)
	print("note  twelve that climb out take %.2f ms a frame, at most %.2f" % [took, worst])
	ok(who.all(func(u: RefCounted) -> bool: return board.units.by_id[u.id].n.position.y > board.ground.face_at(u.pos) - 0.05 and is_zero_approx(board.units.by_id[u.id].n.rotation.z)), "and stands on it, upright")
	run(80)
	ok(fx.count().during == 0 and fx.count().flying == 0 and fx.pressed.is_empty(), "nothing is left")
	hunt()
	print("all good" if failed == 0 else "%d failed" % failed)
	quit(1 if failed > 0 else 0)


## The real thing: each skill, a call, a level, the way home, as the sim tells of them.
func hunt() -> void:
	board.setup.mode = "hunt"
	board.setup.mission = "hunt"
	board.setup.me = "hunger"
	board.open("foundry")
	w = board.world
	board.reveal = true
	w.knows.fill(255)
	w.mission.next_wave = 1 << 30
	play(3)
	var h: RefCounted = w.mission.it(w)
	board.cam.look_at_place(h.pos)
	var fx: Node3D = board.fx
	for k: String in ["q", "w", "e", "r"]:
		for i in 6:
			put("shambler", 2, h.pos + Vector2(3, 0) + Vector2.from_angle(i) * 1.2)
		play(2)
		var was := drawn(fx)
		var err: String = w.mission.skill(w, k, h.pos + Vector2(3, 0))
		play(16)
		ok(err == "" and drawn(fx) - was > 12, "%s is drawn: %d pieces %s" % [k, drawn(fx) - was, err])
		play(20)
	worst = 0.0
	var took := play(20)
	print("note  Famine among %d takes %.2f ms a frame, at most %.2f" % [w.units.size(), took, worst])
	play(20 * 8)
	w.players[0].ore = 1000.0
	var n: int = fx.count().during
	w.mission.summon(w, "hunger_pack", h.pos + Vector2(0, 4))
	play(4)
	ok(fx.count().during > n, "the land opens over who is called")
	play(60)
	ok(w.mission.rising.is_empty() and w.mission.army(w).size() > 3, "and they are out")
	w._hero_fed(w.players[0], w.players[0].hero_needs())
	play(2)
	ok(fx.pressed.has(h.id), "a level is felt")
	play(40)
	var foe := put("shambler", 2, h.pos + Vector2(4, 0))
	w.add_buff(foe, "soft", 6.0)
	w.add_buff(foe, "slow", 6.0, 0.5)
	ok(fx.leaders.holds(foe) == "spittle", "who is soft shows one sign, not two")
	w.put_at(h, w.mission.hall_of(w).pos + Vector2(30, 30))
	var err: String = w.mission.go_home(w)
	play(20 * 7)
	ok(err == "" and h.pos.distance_to(w.mission.hall_of(w).pos) < 16.0, "it has dug itself home %s" % err)
	h.orders = [{"t": "hold"}]
	play(20 * 7)
	var body: Node3D = board.units.by_id[h.id].n
	ok(absf(body.position.y - board.ground.face_at(h.pos)) < 0.3 and fx.pressed.is_empty(), "and stands on the land")


func drawn(fx: Node3D) -> int:
	return fx.spells.pools().reduce(func(a: int, p: Variant) -> int: return a + (p.ever if not p.held else 0), 0)


func play(ticks: int) -> float:
	var all := 0.0
	for i in ticks:
		w.sees.fill(255)
		w.step()
		board.fx.take(w)
		board.play.hunt.heard()
		board.units.show_all(w, 1.0, true, 0.05)
		var then := Time.get_ticks_usec()
		board.fx.show_all(w, 1.0, true, 0.05)
		var t := (Time.get_ticks_usec() - then) / 1000.0
		all += t
		worst = maxf(worst, t)
	return all / ticks


func put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, w.near_free(at))
	u.orders = [{"t": "hold"}]
	u.cds.fill(99.0)
	u.born = -100
	return u


func run(ticks: int) -> float:
	var all := 0.0
	for i in ticks:
		w.sees.fill(255)
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		var then := Time.get_ticks_usec()
		board.fx.show_all(w, 1.0, true, 0.05)
		var t := (Time.get_ticks_usec() - then) / 1000.0
		all += t
		worst = maxf(worst, t)
		w.events.clear()
	return all / ticks
