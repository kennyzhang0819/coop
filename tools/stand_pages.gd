extends SceneTree
## The pages before and after Last Stand: taskset -c 0 xvfb-run -a -s "-screen 0 1280x720x24" godot --fixed-fps 20 --resolution 1280x720 --path .
## -s tools/stand_pages.gd -- pack=0 mode=stand out=<dir> show=hunger,regard:tip,random,won,lost

var said := {"out": "/tmp/pages", "show": "hunger"}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		said[a.get_slice("=", 0)] = a.trim_prefix(a.get_slice("=", 0) + "=")
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	DirAccess.make_dir_recursive_absolute(said.out)
	var w: RefCounted = board.world
	var play: Node = board.play
	var menu: Control = play.hud.menu
	for q: String in said.show.split(","):
		var who := q.get_slice(":", 0)
		play.orders.mouse = Vector2(-9, -9)
		if who in ["won", "lost"]:
			menu.turn("")
			var all: Array = w.mission.tree(w)
			for n: Dictionary in all: # most of it, as after a whole run
				w.players[0].ore = 9999.0
				if n.side != 2:
					w.command(0, {"c": "node", "k": n.id})
			w.tick = 20 * 60 * (20 if who == "won" else 14)
			w.mission.stats.bosses = 5 if who == "won" else 2
			w.mission.stats.elites = 41
			w.mission.finish(w, who)
			menu.greeting = false
			play.hud.bare(false)
			menu.end(who)
		else:
			menu.leave()
			menu.stand._pick(who)
		for i in 24:
			play.hud.update(0.05)
			if ":tip" in q and i == 12:
				var s: Array = menu.spots.filter(func(o: Dictionary) -> bool: return o.id in [who + "_2", "node_q2"])
				play.orders.mouse = s[0].r.get_center()
			menu.queue_redraw()
			OS.delay_msec(40) # the figures come one after the other, by the clock
			await process_frame
			if i > 20:
				RenderingServer.force_draw()
		root.get_texture().get_image().save_png("%s/%s.png" % [said.out, q.replace(":", "_")])
	RenderingServer.render_loop_enabled = true
	quit()
