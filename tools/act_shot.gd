extends SceneTree
## Units doing things in the running game, for judging clips where they are seen: xvfb-run -a -s "-screen 0 1600x900x24" godot
## --fixed-fps 20 --resolution 800x600 --path . -s tools/act_shot.gd -- pack=0 map=moor at=66,51 out=<folder> <unit> ... <order> ...
## unit:  <kind>,<owner>,<dx>,<dy>[,<degrees it looks: 0 right, 90 down>]     they are numbered from 0
## order: <seconds>!<unit>!<t>[,<ability>][,u<unit> | ,<dx>,<dy>]      t: move, amove, attack, hold, cast, gather (the nearest ore), repair, kill (its death: ,blast or ,burn), train,<kind> (free), built,<0..1> (a house as far as that), energy or shield,<0..1>
## frames=40 from=0 (frames before it are played but not drawn) every=1 (draw each n-th) distance=34 follow=<unit>
## peace=1: nobody fights, whatever colour they wear. units=<folder>: painted drafts from there. Every frame is one tick. Undrawn frames cost next to nothing.

const Hd := preload("res://view/hd.gd")

func _init() -> void:
	var said := {"at": "66,51", "out": "/tmp/act", "frames": "40", "from": "0", "every": "1", "distance": "34", "follow": "-1", "units": ""}
	var who: Array = []
	var what: Array = []
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
		elif "!" in a:
			what.append(a.split("!"))
		elif "," in a:
			who.append(a.split(","))
	if said.units != "": # drafts go before what is in the repo, the rest stays
		Hd.drafts = said.units.trim_suffix("/") + "/"
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	var w: RefCounted = board.world
	for up: String in load("res://sim/defs.gd").UPGRADES:
		w.players[0].ups[up] = 1
	var at := Vector2(float(said.at.get_slice(",", 0)), float(said.at.get_slice(",", 1)))
	var ids: Array = []
	for q: PackedStringArray in who:
		var u: RefCounted = w.spawn(q[0], int(q[1]), at + Vector2(float(q[2]), float(q[3])))
		u.face = deg_to_rad(float(q[4])) if q.size() > 4 else 0.0
		u.energy = u.energy_max
		u.orders = [{"t": "hold"}]
		if said.has("peace"):
			u.team = 0
		ids.append(u.id)
	board.cam.loose = true
	board.cam.dist = float(said.distance)
	board.cam.want = board.cam.dist
	DirAccess.make_dir_recursive_absolute(said.out)
	RenderingServer.render_loop_enabled = false # software drawing is slow: only what is saved is drawn
	var n := 0
	for i in int(said.frames):
		for q: PackedStringArray in what:
			if int(float(q[0]) * 20.0) == i:
				_order(board, w, ids, int(q[1]), q[2].split(","), at)
		var f := int(said.follow)
		if f >= 0 and w.unit(ids[f]) != null:
			board.cam.look_at_place(w.unit(ids[f]).pos)
		else:
			board.cam.look_at_place(at)
		var drawn := i >= int(said.from) and (i - int(said.from)) % int(said.every) == 0
		RenderingServer.render_loop_enabled = drawn
		await process_frame
		if drawn:
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("%s/%03d.jpg" % [said.out, n], 0.94)
			n += 1
	RenderingServer.render_loop_enabled = true
	quit()

func _order(board: Node, w: RefCounted, ids: Array, n: int, q: PackedStringArray, at: Vector2) -> void:
	var u: RefCounted = w.unit(ids[n])
	if u == null:
		return
	if q[0] == "kill":
		if q.size() > 1:
			board.units.how[u.id] = q[1]
			board.fx._cause[u.id] = [q[1], Vector3(1, 0, 0), board.fx.now]
		w.hurt(u, 99999.0, null)
		return
	if q[0] == "train":
		u.queue.append({"k": q[1], "t": 0.0, "total": float(w.Defs.UNITS[q[1]].time), "cost": [0, 0], "supply": 0})
		return
	if q[0] in ["energy", "shield"]:
		u.set(q[0], float(q[1]) * float(u.get(q[0] + "_max")))
		return
	if q[0] == "built":
		u.built = float(q[1])
		return
	var o := {"t": q[0]}
	var rest := Array(q).slice(1)
	if q[0] == "cast":
		o["a"] = rest.pop_front()
	if rest.size() == 1:
		o["u"] = ids[int(rest[0].substr(1))]
	elif rest.size() == 2:
		o["p"] = at + Vector2(float(rest[0]), float(rest[1]))
	if q[0] == "gather":
		o["u"] = w.nearest_ore(u.pos, u.owner).id
	var why: String = w.command(u.owner, {"c": "order", "units": [u.id], "o": o})
	if why != "":
		print("no: ", q, " ", why)
