extends SceneTree
## What the HUD costs on the CPU with many units, all of them selected: godot --headless --path . -s tools/hud_cost.gd -- map=moor [many=200]
## Milliseconds: each part drawn once, and all the HUD does in a frame on average as the game paces it.

func _init() -> void:
	var many := 200
	for a in OS.get_cmdline_user_args():
		if a.begins_with("many="):
			many = int(a.substr(5))
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	var play: Node = board.play
	var hud: CanvasLayer = play.hud
	board.set_process(false)
	play.set_process(false)
	root.size = Vector2i(1920, 1080)
	var ids: Array = []
	var home: Vector2 = play.select.halls()[0].pos
	for i in many:
		ids.append(board.world.spawn(["archer", "sapper", "howitzer", "marksman", "ambulance", "raider", "skyhawk", "thunderer"][i % 8], 0, board.world.near_free(home + Vector2(12 + i % 20, i / 20))).id)
	for picked: int in [0, 1, 12, many]:
		play.select.put(ids.slice(0, picked))
		for i in 5:
			hud.stale()
			hud.update(0.016)
			await process_frame
		var line := "%3d selected: " % picked
		# the signal draw comes before _draw, so a part's time ends with the signal of the one after it
		var end := Control.new()
		hud.add_child(end)
		await process_frame
		var t := [0, 0]
		end.draw.connect(func() -> void: t[1] += Time.get_ticks_usec() - t[0])
		for n: String in ["panel", "card", "top", "minimap"]:
			var part: Control = hud.get(n)
			var begin := func() -> void: t[0] = Time.get_ticks_usec()
			part.draw.connect(begin)
			t[1] = 0
			for i in 40:
				part.queue_redraw()
				end.queue_redraw()
				await process_frame
			part.draw.disconnect(begin)
			line += "%s %.2f  " % [n, t[1] / 40000.0]
		end.queue_free()
		# as the game paces it: update() and whatever it has drawn, with the sim going on
		var all := 0
		for i in 120:
			if i % 6 == 0: # 120 frames and 20 ticks a second
				board.world.step()
				play.heard()
			var t0 := Time.get_ticks_usec()
			hud.update(1.0 / 120.0)
			all += Time.get_ticks_usec() - t0
			await process_frame
		print(line, "update alone %.3f a frame" % (all / 120000.0))
	quit()
