extends SceneTree
## The fortress of the last stand as it stands on last_gate: xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900
## -s tools/fort_shot.gd -- pack=0 map=last_gate [distance=34] [break=0.5: share of health lost by the pieces of the north and west, some more] [hero=x,y: one stands there] [cheer=1: a boss is dead and the keep's bell rings] [wait=20: ticks] <x>,<y>:<out.png> ...

func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var said := {"distance": "34", "break": "0"}
	var shots: Array = []
	for a in OS.get_cmdline_user_args():
		if ":" in a:
			shots.append(a)
		elif "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	var w: RefCounted = board.world
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/last_gate.json"))
	var all: Array = []
	for q: Dictionary in data.walls:
		var at := Vector2(q.at[0], q.at[1])
		var there: Array = w.units.filter(func(u: RefCounted) -> bool: return u.kind == q.k and u.pos.distance_to(at) < 0.6)
		var u: RefCounted = there[0] if not there.is_empty() else w.spawn(q.k, 0, at)
		u.pos = at
		u.face = deg_to_rad(q.face)
		u.built = 1.0
		all.append([u, q])
	for p: Array in all.duplicate(): # some people on the walls
		if p[1].k.begins_with("fort_wall") or p[1].k.begins_with("old_wall"):
			for side: float in [-1.0, 1.0]:
				var run := Vector2.from_angle(p[0].face + PI / 2.0)
				var who: RefCounted = w.spawn("archer" if side < 0.0 or p[0].id % 3 > 0 else "sapper", 0, p[0].pos + run * side)
				who.pos = p[0].pos + run * side * (1.0 if p[0].id % 2 > 0 else 0.7)
				who.was = who.pos
				who.up = 2.4
				who.face = p[0].face
	if said.has("hero"):
		var h: RefCounted = w.spawn("pack_alpha", 0, Vector2(float(said.hero.get_slice(",", 0)), float(said.hero.get_slice(",", 1))))
		h.was = h.pos
	w.tick = 200
	board.cam.dist = float(said.distance)
	board.cam.look_at_place(Vector2(float(shots[0].get_slice(",", 0)), float(shots[0].get_slice(":", 0).get_slice(",", 1))))
	var lost := float(said.break)
	for i in 12 + (30 if lost > 0.0 else 0):
		if i == 10 and lost > 0.0:
			for p: Array in all:
				if p[1].side in ["north", "west"]:
					var k := lost * (0.6 + 0.9 * fmod(p[0].id * 0.618, 1.0))
					p[0].hp = p[0].hp_max * (1.0 - k)
					if k >= 1.0:
						w.kill(p[0], null)
			w.step()
		if i == 11 and said.has("cheer"):
			for u: RefCounted in w.units:
				w.emit("cheer", u.pos, {"u": u.id})
			w.emit("ring_lost", Vector2.ZERO, {"ring": 1})
		w.sees.fill(255)
		w.knows.fill(255)
		board.look_now()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		for o: Dictionary in board.units.by_id.values():
			if o.play != null and o.play.active and i > 9:
				o.play.advance(0.05)
		await process_frame
	for i in int(said.get("wait", "0")): # twentieths of a second
		w.events.clear()
		w.tick += 1
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		for o: Dictionary in board.units.by_id.values():
			if o.play != null and o.play.active:
				o.play.advance(0.05)
	board.cam.dist = float(said.distance)
	for a: String in shots:
		var at := a.get_slice(":", 0).split(",")
		board.cam.look_at_place(Vector2(float(at[0]), float(at[1])))
		board.look_now()
		board.units.show_all(w, 1.0, true, 0.0)
		for k in 3:
			await process_frame
		RenderingServer.render_loop_enabled = true
		RenderingServer.force_draw(false)
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png(a.get_slice(":", 1))
	quit()
