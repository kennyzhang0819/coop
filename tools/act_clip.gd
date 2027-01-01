extends SceneTree
## A few units doing what the sim lets them do, as frames for ffmpeg: xvfb-run -a -s "-screen 0 960x540x24" godot --fixed-fps 20 --resolution 960x540
## --path . -s tools/act_clip.gd -- map=moor pack=0 out=<folder> at=<x>,<y> who=ironbark,ironbark vs=brute,shambler [frames=80] [from=0] [every=1] [dist=14]
## [apart=7: cells between the sides] [do=<second>:<ability>[:<dx>,<dy>] ...: who casts it, on the first enemy, or dx, dy from himself] [move=<dx>,<dy>]
## [born=1: who unfolds as plants do] [kill=<second>:<blast|burn|plain>] [hp=<share of who>] [have=<upgrade>,...] [energy=200] [hold=1: vs does nothing]
## [gather=1: who digs at the ore nearest to `at`, and the camera looks there]
## [fog=1: only what the first player may see] [state=<mirage|stasis>: in which `who` and `vs` are]
## `do` may come several times. Frames before `from` are played, not drawn.

const Defs := preload("res://sim/defs.gd")


func _init() -> void:
	var a := {"at": "62,55", "who": "", "vs": "", "frames": "80", "from": "0", "every": "1", "dist": "14", "apart": "7", "move": "", "born": "", "kill": "", "hp": "1", "have": "", "out": "", "energy": "200", "hold": "", "gather": "", "fog": "", "state": ""}
	var does: Array[PackedStringArray] = []
	for s in OS.get_cmdline_user_args():
		var k := s.get_slice("=", 0)
		if k == "do":
			does.append(s.substr(3).split(":"))
		elif a.has(k):
			a[k] = s.substr(k.length() + 1)
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	RenderingServer.render_loop_enabled = false
	board.play.show_all(false)
	board.reveal = a.fog == ""
	board.cam.set_process(false)
	board.cam.loose = false
	board.cam.dist = float(a.dist)
	var w: RefCounted = board.world
	var at := Vector2(float(a.at.get_slice(",", 0)), float(a.at.get_slice(",", 1)))
	for u: RefCounted in w.units.duplicate():
		if u.pos.distance_to(at) < 30.0 and not u.structure and not u.d.has("resource"):
			u.hp = 0.0
			u.pos = Vector2(4, 4)
	for up in a.have.split(",", false):
		w.players[0].ups[up] = 3
	var ore: RefCounted = null
	if a.gather != "":
		for u: RefCounted in w.units:
			if u.d.get("resource", "") == "ore" and (ore == null or u.pos.distance_to(at) < ore.pos.distance_to(at)):
				ore = u
		at = ore.pos + Vector2(0, 2.5)
	var first: String = a.who.get_slice(",", 0)
	board.cam.look_at_place(at - Vector2(0, 3.6 if Defs.UNITS[first].get("air", false) else 0.0)) # flyers are drawn that much higher up the screen
	var mine: Array = []
	var foes: Array = []
	for side in 2:
		var names: PackedStringArray = (a.who if side == 0 else a.vs).split(",", false)
		for i in names.size():
			var p := at + Vector2((-0.5 if side == 0 else 0.5) * float(a.apart) * (1.0 if a.vs != "" else 0.0), (i - (names.size() - 1) / 2.0) * 2.6)
			var u: RefCounted = w.spawn(names[i], side * 2, p)
			u.face = 0.0 if side == 0 else PI
			if side == 0:
				u.hp *= float(a.hp)
				if Defs.UNITS[names[i]].has("energy"):
					u.energy = float(a.energy)
				if a.born != "":
					w.add_buff(u, "egg", 3.6)
			if a.state == "mirage":
				u.mirage = true
			elif a.state != "":
				w.add_buff(u, a.state, 30.0)
			(mine if side == 0 else foes).append(u)
	var ids := func(l: Array) -> Array: return l.map(func(u: RefCounted) -> int: return u.id)
	if a.vs != "" and does.is_empty():
		w.command(0, {"c": "order", "units": ids.call(mine), "o": {"t": "amove", "p": at + Vector2(float(a.apart), 0)}})
	if a.vs != "" and a.hold == "":
		w.command(2, {"c": "order", "units": ids.call(foes), "o": {"t": "amove", "p": at - Vector2(float(a.apart), 0)}})
	if ore != null:
		w.command(0, {"c": "order", "units": ids.call(mine), "o": {"t": "gather", "u": ore.id}})
	if a.move != "":
		w.command(0, {"c": "order", "units": ids.call(mine), "o": {"t": "move", "p": at + Vector2(float(a.move.get_slice(",", 0)), float(a.move.get_slice(",", 1)))}})
	DirAccess.make_dir_recursive_absolute(a.out)
	var n := 0
	for f in int(a.frames):
		for d in does:
			if f == int(float(d[0]) * 20.0):
				var u: RefCounted = mine[0]
				var c := {"t": "cast", "a": d[1]}
				if d.size() > 2:
					c["p"] = u.pos + Vector2(float(d[2].get_slice(",", 0)), float(d[2].get_slice(",", 1)))
				elif Defs.ABILITIES[d[1]].get("aim", "") == "ally" and mine.size() > 1: # the second of `who`
					c["u"] = mine[1].id
				elif not foes.is_empty():
					c["u"] = foes[0].id
					c["p"] = foes[0].pos
				var why: String = w.command(0, {"c": "order", "units": [u.id] if c.has("u") else ids.call(mine), "o": c})
				print("do ", d, " ", why)
		if a.kill != "" and f == int(float(a.kill.get_slice(":", 0)) * 20.0):
			for u: RefCounted in mine:
				board.fx._note(u, a.kill.get_slice(":", 1), Vector3(1, 0, 0))
				w.hurt(u, 99999.0, foes[0] if not foes.is_empty() else null)
		var drawn: bool = f >= int(a.from) and (f - int(a.from)) % int(a.every) == 0
		RenderingServer.render_loop_enabled = drawn
		await process_frame
		if drawn:
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("%s/%03d.jpg" % [a.out, n], 0.92)
			n += 1
	RenderingServer.render_loop_enabled = true
	quit()
