extends SceneTree
## A foe with a name among a few of ours, as the game shows it: xvfb-run -a -s "-screen 0 1280x720x24" godot --fixed-fps 20 --resolution 1280x720
## --path . -s tools/boss_shot.gd -- pack=0 map=mesa who=bellbreaker out=<folder> [at=88,60] [act=0: only this one, -1 none] [walk=1] [kill=2.0]
## [from=0] [to=100] [every=1] [distance=34] [foes=8] [away=6: cells between them] [kinds=archer,skyhawk] [ahead=2: how far before him the picture's middle is]. A tick a frame.

const Bosses := preload("res://sim/missions/bosses.gd")


func _init() -> void:
	var said := {"who": "bellbreaker", "out": "/tmp/boss", "at": "", "act": "", "walk": "0", "kill": "", "from": "0", "to": "100", "every": "1", "distance": "34", "foes": "8", "away": "6", "kinds": "archer,archer,marksman", "ahead": "2", "face": "0.6"}
	for a in OS.get_cmdline_user_args():
		if said.has(a.get_slice("=", 0)):
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	var w: RefCounted = board.world
	w.knows.fill(255)
	var mid: Vector2 = Vector2(float(said.at.get_slice(",", 0)), float(said.at.get_slice(",", 1))) if said.at != "" else Vector2(w.size) * 0.5
	for u: RefCounted in w.units.duplicate():
		if u.pos.distance_to(mid) < 24.0 and not u.d.has("resource"):
			w.gone(u)
	var bosses := Bosses.new()
	var way := Vector2.from_angle(float(said.face))
	var boss: RefCounted = w.spawn(said.who, 2, mid)
	boss.face = way.angle()
	var b: Dictionary = bosses.add(w, boss)
	if said.act != "":
		for i in b.next.size():
			b.next[i] = w.tick + 20 if i == int(said.act) else 1 << 40
	if said.walk == "1":
		boss.orders = [{"t": "move", "p": mid + way * 30.0}]
	for i in int(said.foes):
		var f: RefCounted = w.spawn(said.kinds.split(",")[i % said.kinds.split(",").size()], 0, mid + way * (float(said.away) + 1.4 * (i / 4)) + way.orthogonal() * (1.5 * (i % 4) - 2.2))
		f.hp_max = 9000.0
		f.hp = 9000.0
		f.face = way.angle() + PI
		f.orders = [{"t": "hold"}]
		f.cds.fill(99999.0)
	board.cam.look_at_place(mid + way * float(said.ahead))
	board.look_now()
	board.look_now()
	board.cam.dist = float(said.distance)
	board.cam.look_at_place(mid + way * float(said.ahead))
	DirAccess.make_dir_recursive_absolute(said.out)
	for i in int(said.to):
		w.sees.fill(255)
		if said.kill != "" and i == int(float(said.kill) * 20.0):
			bosses.fell(w, boss)
			w.kill(boss, null)
		w.step()
		bosses.step(w)
		if said.walk == "1":
			board.cam.look_at_place(boss.pos)
		board.cam._process(0.0)
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		await process_frame
		if i >= int(said.from) and i % int(said.every) == 0:
			RenderingServer.render_loop_enabled = true
			RenderingServer.force_draw(false)
			RenderingServer.render_loop_enabled = false
			root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [said.out, i], 0.92)
	quit()
