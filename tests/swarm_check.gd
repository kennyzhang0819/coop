extends SceneTree
## godot --headless --path . -s tests/swarm_check.gd [-- part=gates|hero|time|view|answer]
## Hundreds before a fortress: each road goes to its own gate and hits it, all pour through when it falls, nobody is left or
## shakes; the hero answers at once, passes friends and is not walled in by small ones; a tick stays quick. docs/sim.md, A swarm.

const Scene := preload("res://tools/stand_scene.gd")
const Unit := preload("res://sim/unit.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var part := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("part="):
			part = a.substr(5)
	for p: String in ["gates", "hero", "time", "view", "answer"]:
		if part == "" or part == p:
			await call("_" + p)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _in(u: Unit) -> bool:
	var d := (u.pos - Scene.MID).abs()
	return maxf(d.x, d.y) < Scene.OUT - 0.5


func _gates() -> void:
	var s := Scene.new(1, 0, 0) # nobody defends it
	var w := s.w
	var packs: Array = [[], [], []]
	for g in 3:
		for i in 60:
			packs[g].append(w.spawn(Scene.SWARM[i % Scene.SWARM.size()], 2, w.near_free(s.road(g))))
		w.command(2, {"c": "order", "units": packs[g].map(func(u: Unit) -> int: return u.id), "o": {"t": "amove", "p": Scene.MID}})
	var full: Array = s.gates.map(func(g: Array) -> float: return g.reduce(func(sum: float, b: Unit) -> float: return sum + b.hp, 0.0))
	for i in 500:
		w.step()
	for g in 3:
		var left: float = s.gates[g].reduce(func(sum: float, b: Unit) -> float: return sum + b.hp, 0.0)
		var at: Vector2 = Scene.MID + Scene.DOORS[g] * (Scene.OUT + 4)
		var near: int = packs[g].filter(func(u: Unit) -> bool: return u.pos.distance_to(at) < 14.0).size()
		ok(left < full[g] - 300.0, "gate %d is hit: %d" % [g, full[g] - left])
		ok(near >= 55, "%d of 60 are before the gate of their road" % near)
	for i in 200:
		w.step()
	var walked := 0.0
	var was := {}
	for i in 60:
		w.step()
		for p: Array in packs:
			for u: Unit in p:
				walked += u.pos.distance_to(was.get(u.id, u.pos))
				was[u.id] = u.pos
	ok(walked / 180.0 / 3.0 < 0.6, "while the gates hold they stand: %.2f cells a second each" % (walked / 180.0 / 3.0))
	for b: Unit in s.gates[1]:
		w.kill(b, null)
	for i in 300:
		w.step()
	var inside: int = packs[1].filter(_in).size()
	ok(inside >= 52, "%d of 60 are through the broken gate in 15 s" % inside)
	for g: int in [0, 2]:
		for b: Unit in s.gates[g]:
			w.kill(b, null)
	for i in 400:
		w.step()
	var out := 0
	for p: Array in packs:
		out += p.filter(func(u: Unit) -> bool: return u.hp > 0.0 and not _in(u)).size()
	ok(out <= 3, "%d of 180 are left outside after the last" % out)


func _hero() -> void:
	var s := Scene.new(2, 200, 0)
	var w := s.w
	for u: Unit in s.w.units:
		if u.breach > 0.0:
			w.kill(u, null)
	w.step()
	# a ring of small ones round him, friends before him
	var ids: Array = []
	for i in 70:
		var at := s.hero.pos + Vector2.from_angle(i * 0.7) * (1.5 + i * 0.07)
		ids.append(w.spawn("shambler", 2, at).id)
	w.command(2, {"c": "order", "units": ids, "o": {"t": "amove", "p": s.hero.pos}})
	for i in 30:
		w.step()
	var from := s.hero.pos
	var to := from + Vector2(14, 0)
	for i in 12:
		w.spawn("archer", 1, from + Vector2(7 + i % 3, i / 3 - 1.5))
	w.command(0, {"c": "order", "units": [s.hero.id], "o": {"t": "move", "p": to}})
	w.step()
	ok(s.hero.pos.x > from.x + 0.02, "he goes in the tick he is told")
	var t := 1
	while s.hero.pos.distance_to(to) > 1.0 and t < 400:
		w.step()
		t += 1
	var free := 13.0 / w.speed_of(s.hero) * 20.0
	ok(t < free * 1.5, "out of a ring of 70 and through 12 friends in %.1f s, %.1f on free ground" % [t / 20.0, free / 20.0])


## The same game three times, each tick by its quickest run: that tells of the code and not of what else the machine does.
func _time() -> void:
	var ms := PackedFloat64Array()
	ms.resize(500)
	ms.fill(INF)
	for run in 3:
		var s := Scene.new(1, 350, 80)
		for i in ms.size():
			s.drive()
			var t0 := Time.get_ticks_usec()
			s.w.step()
			ms[i] = minf(ms[i], (Time.get_ticks_usec() - t0) / 1000.0)
	ms.sort()
	ok(ms[475] < 25.0, "350 against 80 before the walls: half the ticks under %.1f ms, 19 of 20 under %.1f, the worst %.1f" % [ms[250], ms[475], ms[-1]])


## In a crowd small bodies move their limbs in some frames only; they still walk, strike, and die.
func _view() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open("bell")
	var w: RefCounted = board.world
	var mid := Vector2(62, 58)
	board.reveal = true
	board.units.thrifty = false
	var them: Array = []
	for i in 260:
		var u: RefCounted = w.spawn("shambler", 2, w.near_free(mid + Vector2.from_angle(i * 2.4) * sqrt(i) * 0.7))
		u.born = -99
		them.append(u)
	w.command(2, {"c": "order", "units": them.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "move", "p": mid + Vector2(20, 0)}})
	var poses: Array = []
	var took := 0
	for i in 60:
		if i % 3 == 0:
			w.step()
		board.units.show_all(w, (i % 3 + 1) / 3.0, true, 1.0 / 60.0)
		if i >= 50:
			var b: Skeleton3D = board.units.by_id[them[0].id].n.find_children("*", "Skeleton3D", true, false)[0]
			var now := range(b.get_bone_count()).map(func(k: int) -> Quaternion: return b.get_bone_pose_rotation(k))
			took += int(not poses.is_empty() and now != poses)
			poses = now
	ok(took in [3, 4], "limbs move in %d of 9 frames of a crowd of 260" % took)
	var right := them.filter(func(u: RefCounted) -> bool: return board.units.by_id[u.id].play.current_animation == ("walk" if board.units.by_id[u.id].walks else "idle")).size()
	ok(right >= 250, "%d of 260 walk or stand as they should" % right)
	var it: RefCounted = them[0]
	it.fire_tick = w.tick
	for i in 4:
		board.units.show_all(w, 1.0, true, 1.0 / 60.0)
	ok(str(board.units.by_id[it.id].play.current_animation).begins_with("attack") or it.moving, "who strikes is seen to")
	for u: RefCounted in them.slice(20):
		w.kill(u, null)
	w.step()
	for i in 4:
		board.units.show_all(w, 1.0, true, 1.0 / 60.0)
	ok(not board.units.by_id[it.id].get("sparse", true), "twenty are shown in every frame again")
	board.free()


## A skill is on his body in the very picture that read the click, and once only; a body shoved to and fro is drawn at rest.
func _answer() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.mode = "stand"
	board.setup.yard = "1"
	board.setup.me = "hunger"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	var w: RefCounted = board.world
	board.units.thrifty = false
	for i in 80: # until he has risen
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
	board.units.show_all(w, 1.0, true, 0.05)
	var h: RefCounted = w.mission.it(w)
	w.mission.have["w"] = 1
	var err: String = board.play.tell({"c": "skill", "k": "w", "p": h.pos + Vector2(4, 0)})
	var o: Dictionary = board.units.by_id[h.id]
	board.units.show_all(w, 1.0, true, 1.0 / 60.0)
	ok(o.it.did == "w" and o.play.current_animation == "spew", "a skill shows before the next tick%s" % err)
	w.step()
	o.it.begun = true
	board.fx.take(w)
	ok(o.it.begun, "and does not begin again with it")
	var u: RefCounted = w.spawn("shambler", 2, w.near_free(h.pos + Vector2(6, 0)))
	var at: Vector2 = u.pos
	var far := 0.0
	board.units.show_all(w, 1.0, true, 1.0 / 60.0)
	for i in 120:
		u.was = u.pos
		u.pos = at + Vector2(0.1 if i & 1 else -0.1, 0)
		u.moving = true
		board.units.show_all(w, 1.0, true, 0.05)
		var n: Vector3 = board.units.by_id[u.id].n.position
		if i > 40:
			far = maxf(far, absf(n.x - at.x))
	ok(far < 0.03 and not board.units.by_id[u.id].walks, "shoved 0.1 to and fro, it is drawn %.3f off and stands" % far)
	board.free()
