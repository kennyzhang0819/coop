extends SceneTree
## Houses that live: each kind in a row, whole, at work, hurt and nearly lost. xvfb-run -a -s "-screen 0 1600x900x24" godot --resolution 1600x900
## --path . -s tools/house_shot.gd -- pack=0 map=moor out=<png> [frames=<folder>, a tick each, for ffmpeg] [distance=34] [gap=6] [at=70,51] <kind> ...; units too, as what stands on the Beasts' moss

const STATES := [1.0, 1.0, 0.5, 0.2] # health; the second works


func _init() -> void:
	var said := {"out": "/tmp/houses.png", "frames": "", "distance": "34", "gap": "6", "after": "90", "at": "70,51"}
	var kinds: Array[String] = []
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
		else:
			kinds.append(a)
	var mid := Vector2(float(said.at.get_slice(",", 0)), float(said.at.get_slice(",", 1)))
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
	for u: RefCounted in w.units.duplicate():
		if u.d.race == "wild": # a camp would mind
			w.kill(u, null)
	w.knows.fill(255)
	w.step()
	board.look_now()
	board.look_now()
	var gap := float(said.gap)
	var all: Array = []
	for r in kinds.size():
		for c in STATES.size():
			var u: RefCounted = w.spawn(kinds[r], 2 if w.Defs.UNITS[kinds[r]].race == "blight" else 0, mid + Vector2((c - 1.5) * gap, (r - (kinds.size() - 1) / 2.0) * gap))
			u.built = 1.0
			all.append([u, STATES[c], c == 1])
	board.cam.dist = float(said.distance)
	board.cam.look_at_place(mid)
	var n := 0
	for i in int(said.after) + (60 if said.frames != "" else 1):
		for q: Array in all:
			q[0].hp = q[0].hp_max * q[1]
			q[0].queue = [{"k": "archer", "t": 0.0, "total": 9999.0, "cost": [0, 0], "supply": 0}] if q[2] else []
		w.sees.fill(255)
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		await process_frame
		if i >= int(said.after):
			RenderingServer.render_loop_enabled = true
			RenderingServer.force_draw(false)
			RenderingServer.render_loop_enabled = false
			var im: Image = root.get_texture().get_image()
			if said.frames == "":
				im.save_png(said.out)
			else:
				DirAccess.make_dir_recursive_absolute(said.frames)
				im.save_jpg("%s/%03d.jpg" % [said.frames, n], 0.92)
			n += 1
	quit()
