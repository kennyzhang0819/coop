extends SceneTree
## A hero of Last Stand at work, played by tools/hero_bot.gd: xvfb-run -a -s "-screen 0 1600x900x24" godot --fixed-fps 20 --resolution 1600x900 --path .
## -s tools/hero_play_shot.gd -- pack=0 mode=stand me=regard out=<dir> at=20,40:q:0.1,60:r:2 [dist=16] [hud=1]
## at: a second of the game, a skill it casts then at the nearest enemy, how long after that the picture is taken.

const Bot := preload("res://tools/hero_bot.gd")
var said := {"out": "/tmp/hero", "at": "20", "dist": "", "hud": "0"}
var board: Node
var w: RefCounted


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		said[a.get_slice("=", 0)] = a.trim_prefix(a.get_slice("=", 0) + "=")
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	DirAccess.make_dir_recursive_absolute(said.out)
	w = board.world
	var bot := Bot.new()
	for q: String in said.at.split(","):
		var part := q.split(":")
		var till := int(float(part[0]) * 20.0)
		while w.tick < till and w.state == "playing":
			if w.tick % 10 == 0:
				bot.think(w)
			w.step()
			if till - w.tick < 30:
				await _show()
		var h: RefCounted = w.mission.it(w)
		if h == null:
			print(q, ": the hero lies")
			continue
		if part.size() > 1:
			w.mission.have[part[1]] = maxi(1, w.mission.have[part[1]])
			var foe: RefCounted = null
			for u: RefCounted in w.units:
				if u.team == 1 and u.hp > 0.0 and (foe == null or u.pos.distance_to(h.pos) < foe.pos.distance_to(h.pos)):
					foe = u
			var to: Vector2 = foe.pos if foe != null else h.pos + Vector2(5, 0)
			print(part[1], " ", w.command(0, {"c": "skill", "k": part[1], "p": to}))
			for i in maxi(1, int(float(part[2]) * 20.0)):
				w.step()
				await _show()
		if said.hud != "1":
			board.play.show_all(false)
		RenderingServer.force_draw(false)
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png("%s/%s.png" % [said.out, q.replace(":", "_")])
		print(q, " ", w.state)
	quit()


func _show() -> void:
	board.fx.take(w)
	board.play.heard()
	var h: RefCounted = w.mission.it(w)
	if h != null:
		board.cam.look_at_place(h.pos)
	if said.dist != "":
		board.cam.dist = float(said.dist)
		board.cam.want = board.cam.dist
	board.cam._process(0.0)
	board.look_now()
	board.show_all(1.0, 0.05)
	await process_frame
