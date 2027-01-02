extends SceneTree
## godot --path . -s tools/shot3d.gd -- map=trains <out.png>:<x>,<y>[,<distance>[,fog]] ...  [play=<seconds>] [army=<x>,<y>] [walk=<x>,<y>] [battle=<x>,<y>] [train=<x>,<y>] [signal=<name>] [night=<0 to 1>] [humans=<x>,<y>] [all=<x>,<y>]
## Pictures of the 3D board, each looking at a cell from a distance in metres; "all" for x,y takes the whole map in.
## The HUD is left out unless "hud" is among the arguments; for pictures of it see tools/hud_shot.gd.
## Prints what each frame costs. A distance of 0 is the game's own.

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	var t0 := Time.get_ticks_msec()
	root.add_child(board)
	await process_frame
	if board.dresser != null:
		print("%s: built in %d ms %s, %d pieces" % [board.name_of, Time.get_ticks_msec() - t0, board.dresser.took, board.dresser.builder.placed.size()])
	else:
		print("%s: built in %d ms, land %d triangles, cliffs %d m, %d props" % [board.name_of, Time.get_ticks_msec() - t0, board.terrain.tris, board.terrain.cliffs, board.scenery.count])
	RenderingServer.render_loop_enabled = false
	for a in args:
		if a.begins_with("army="): # some of everybody, and a few enemies to the right
			var at := Vector2(float(a.substr(5).split(",")[0]), float(a.split(",")[1]))
			var i := 0
			for k: String in ["howitzer", "howitzer", "rhino", "ironbark", "quillback", "wolf", "wolf", "wolf", "wolf", "thornblade", "archer", "archer", "archer", "archer", "thornblade", "archer", "archer", "archer", "skyhawk", "dew_lens"]:
				board.world.spawn(k, i % 5 / 4, board.world.near_free(at + Vector2(i % 5, i / 5) * 1.9))
				i += 1
			for k: String in ["hulk", "brute", "brute", "shambler", "shambler", "shambler", "shambler", "slinger", "slinger", "runner"]:
				board.world.spawn(k, 2, board.world.near_free(at + Vector2(14 + i % 3 * 1.6, (i - 20) / 3 * 1.8)))
				i += 1
		if a.begins_with("battle="): # ours come from the south, the enemy from the north
			var mid := Vector2(float(a.substr(7).split(",")[0]), float(a.split(",")[1]))
			for side in 2:
				var ids: Array = []
				for i in 26:
					var k: String = board.Stress.KINDS[(i * 5 + side * 3) % 16]
					ids.append(board.world.spawn(k, side * 2, board.world.near_free(mid + Vector2((i % 7 - 3) * 1.5, (1 if side == 0 else -1) * (5.5 + i / 7 * 1.6)))).id)
				board.world.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": mid}})
		if a.begins_with("train="): # an engine and three cars, its front at a cell of a track, bound west
			var x := float(a.substr(6).split(",")[0])
			for i in 4:
				var w: RefCounted = board.world
				var t: RefCounted = w.spawn("tank_train" if i == 0 else "train_car", 2, Vector2(x + [2.8, 8.0, 12.8, 17.6][i], float(a.split(",")[1])))
				t.face = PI
		if a.begins_with("signal="): # signal=north_in lights it
			board.dresser.signal_on(a.substr(7), true)
		if a.begins_with("all="): # of every faction and the Blight some, in rows, a few cells each; nobody fights
			var at := Vector2(float(a.substr(4).split(",")[0]), float(a.split(",")[1]))
			var rows := [["howitzer", "archer", "thunderer", "marksman", "mechanic", "sapper", "raider", "flamer"], ["rhino", "quillback", "wolf", "croc", "snapper", "toad", "puffer", "moth"],
				["ironbark", "thornblade", "dew_lens", "glaive_fern", "sun_reed", "storm_lotus", "watchpod", "elder_bloom"], ["hulk", "brute", "slinger", "runner", "bloater", "shambler", "warlord", "ghoul"]]
			for r in rows.size():
				for i in 8:
					board.world.spawn(rows[r][i], 2 if r == 3 else 0, board.world.near_free(at + Vector2(i * 2.9 - 10.0, r * 3.7 - 6.5))).face = PI * 0.35
			board.world.spawn("kennel", 0, at + Vector2(-14.5, -3.0))
			board.world.spawn("bower", 0, at + Vector2(-14.5, 3.5))
		if a.begins_with("humans="): # archers and howitzers, half of these dug in: who there is in HD
			var at := Vector2(float(a.substr(7).split(",")[0]), float(a.split(",")[1]))
			for i in 16:
				board.world.spawn(["archer", "archer", "howitzer", "archer", "howitzer_set", "archer", "archer", "howitzer_set"][i % 8], i / 8 % 2 * 2, board.world.near_free(at + Vector2(i % 8 * 2.0, i / 8 * 5.0 + i % 3)))
		if a.begins_with("walk="):
			var q := a.substr(5).split(",")
			var us: Array = board.world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure and not u.kind in ["mechanic"]).map(func(u: RefCounted) -> int: return u.id)
			board.world.command(0, {"c": "order", "units": us, "o": {"t": "move", "p": Vector2(float(q[0]), float(q[1]))}})
		if a.begins_with("play="):
			for i in int(float(a.substr(5)) * 20):
				board.world.step()
				board.fx.take(board.world)
				board.units.show_all(board.world, 1.0, false, 0.05)
				board.fx.show_all(board.world, 1.0, false, 0.05)
	RenderingServer.render_loop_enabled = true
	board.play.show_all("hud" in args)
	for a in args:
		if a.begins_with("night="): # 0 to 1
			board.play.set_process(false) # it would ask the mission
			await process_frame
			load("res://view/daylight.gd").show(self, float(a.substr(6)))
	for a in args:
		if not ".png:" in a:
			continue
		var at := a.find(".png:") + 4
		var q := a.substr(at + 1).split(",")
		board.reveal = not "fog" in q
		board.look_now()
		board.look_now()
		var cam: Camera3D = board.cam
		cam.set_process(false)
		if q[0] == "all":
			cam.loose = true
			cam.dist = maxf(board.ground.size.x * 1.13, board.ground.size.y * 1.72)
			cam.look_at_place(Vector2(board.ground.size) / 2.0 + Vector2(0, 2))
		else:
			cam.loose = false
			cam.dist = float(q[2]) if q.size() > 2 and float(q[2]) > 0.0 else cam.DIST
			cam.look_at_place(Vector2(float(q[0]), float(q[1])))
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		print("  %s: %d draws, %d triangles, shadows included" % [a.get_file(), board.draws(root.get_viewport_rid()), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		root.get_texture().get_image().save_png(a.substr(0, at))
	quit()
