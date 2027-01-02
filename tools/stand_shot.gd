extends SceneTree
## Last Stand's screen over the hunt, with tools/hud/some_stand.gd in place of its mission: taskset -c 0 xvfb-run -a -s "-screen 0 1280x720x24" godot
## --fixed-fps 20 --resolution 1280x720 --path . -s tools/stand_shot.gd -- pack=0 mode=hunt some=1 out=<dir> at=20,30:q,40:low,45:tip,50:arrow

const Bot := preload("res://tools/hunt_bot.gd")
const Some := preload("res://tools/hud/some_stand.gd")
var said := {"out": "/tmp/stand", "at": "20"}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		said[a.get_slice("=", 0)] = a.trim_prefix(a.get_slice("=", 0) + "=")
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	DirAccess.make_dir_recursive_absolute(said.out)
	var w: RefCounted = board.world
	var play: Node = board.play
	var bot := Bot.new()
	var hunt: RefCounted = w.mission
	if said.has("some"):
		Some.over(w)
		play.begin()
		w.players[0].ore = 150.0
	for q: String in said.at.split(","):
		var till := int(float(q.get_slice(":", 0)) * 20.0)
		while w.tick < till and w.state == "playing":
			if w.tick % 10 == 0 and said.has("some"):
				var ore: float = w.players[0].ore
				w.mission = hunt
				bot.think(w)
				w.mission = play.hunt.m
				w.players[0].ore = ore
			w.step()
			if till - w.tick < 24:
				board.fx.take(w)
				play.heard()
				board.look_now()
				board.show_all(1.0, 0.05)
				play.hunt._process(0.05)
				play._process(0.05)
				await process_frame
		var what := q.get_slice(":", 1) if ":" in q else ""
		var h: RefCounted = play.hunt.m.it(w)
		play.orders.mouse = Vector2(-9, -9)
		play.hunt.arm = {}
		if what in ["q", "w", "e", "r"] and h != null:
			play.hunt.arm = {"skill": what}
			play.orders.mouse = board.cam.unproject_position(Vector3(h.pos.x + 5.0, board.cam.height, h.pos.y - 2.0))
		elif what == "low" and h != null:
			h.hp = h.hp_max * 0.16
		elif what == "tip":
			var s: Array = play.hunt.tree.spots.filter(func(o: Dictionary) -> bool: return o.id.begins_with("node_"))
			play.orders.mouse = s[mini(6, s.size() - 1)].r.get_center()
		elif what == "arrow":
			play.hunt.top.struck(1, false, Vector2(w.size) * Vector2(0.1, 0.9))
			print("arrow ", play.words.on_screen(Vector2(w.size) * Vector2(0.1, 0.9)), play.words.edge(play.words.toward(Vector2(w.size) * Vector2(0.1, 0.9)), 40.0))
		elif what in ["won", "lost"]:
			w.mission.finish(w, what)
			play.heard()
		play.marks.draw(0.05)
		play.hud.stale()
		for i in 3:
			play.hunt._process(0.0)
			play.hud.update(0.05)
			await process_frame
			RenderingServer.force_draw()
		root.get_texture().get_image().save_png("%s/%s.png" % [said.out, q.replace(":", "_")])
		print(q, " ", w.state)
	RenderingServer.render_loop_enabled = true
	quit()
