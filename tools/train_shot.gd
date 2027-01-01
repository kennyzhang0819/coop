extends SceneTree
## A train on the foundry, rolling, hurt or dying, as pictures: xvfb-run -a -s "-screen 0 1200x675x24" godot --fixed-fps 20 --resolution 1200x675 --path .
## -s tools/train_shot.gd -- pack=0 map=foundry out=<folder> [cars=5] [mail=1] [life=1.0] [kill=2.0: seconds until the engine falls]
## [car=2.0: until the second car is shot off] [from=0] [to=60] [every=1] [distance=34] [cost=1: milliseconds a frame, no pictures]. A tick a frame.

const Z := 78.5


func _init() -> void:
	var said := {"out": "/tmp/train", "cars": "5", "mail": "0", "life": "1.0", "kill": "", "car": "", "from": "0", "to": "60", "every": "1", "distance": "34", "x": "100", "cost": "0"}
	for a in OS.get_cmdline_user_args():
		if said.has(a.get_slice("=", 0)):
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	var w: RefCounted = board.world
	w.knows.fill(255)
	var of: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/missions/freight.json"))
	var gap: float = of.gap
	var more: float = of.hitch - of.gap # the first car keeps further off
	var fast := 1.9 if said.mail == "1" else 0.95
	var all: Array = []
	for i in int(said.cars) + 1:
		var u: RefCounted = w.spawn("train_car" if i > 0 else "night_mail" if said.mail == "1" else "tank_train", 2, Vector2(60, 60))
		u.pos = Vector2(float(said.x) + i * gap + (more if i > 0 else 0.0), Z)
		u.was = u.pos
		u.face = PI
		u.hp = u.hp_max * float(said.life)
		u.tag = "car" if i > 0 else "mail" if said.mail == "1" else "train"
		u.orders = [{"t": "rail", "p": Vector2(1, Z), "v": fast} if i == 0 else {"t": "rail", "p": Vector2(1, Z), "v": fast, "lead": all[0].id, "gap": gap * i + more}]
		all.append(u)
	board.look_now()
	board.look_now()
	board.cam.dist = float(said.distance)
	DirAccess.make_dir_recursive_absolute(said.out)
	var at := Vector2.ZERO
	var spent := 0.0
	var most := 0.0
	var worst := 0
	for i in int(said.to):
		w.sees.fill(255)
		if said.kill != "" and i == int(float(said.kill) * 20.0):
			for u: RefCounted in all:
				if u.hp > 0.0:
					w.kill(u, null)
		if said.car != "" and i == int(float(said.car) * 20.0):
			w.kill(all[2], null)
		w.step()
		if all[0].hp > 0.0:
			at = all[0].pos + Vector2(minf(all.size() - 1, 3) * gap * 0.5, 0)
		board.cam.look_at_place(at)
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		var t: int = board.fx.trains.took
		spent += t / 1000.0
		if t / 1000.0 > most:
			most = t / 1000.0
			worst = i
		await process_frame
		if said.cost == "0" and i >= int(said.from) and i % int(said.every) == 0:
			RenderingServer.render_loop_enabled = true
			RenderingServer.force_draw(false)
			RenderingServer.render_loop_enabled = false
			root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [said.out, i], 0.92)
	print("trains: %.3f ms a frame, at most %.3f in tick %d" % [spent / int(said.to), most, worst])
	quit()
