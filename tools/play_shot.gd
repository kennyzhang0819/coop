extends SceneTree
## The first minutes of a game as a person would play them: godot --path . --resolution 1600x900 -s tools/play_shot.gd -- pack=0 map=moor me=marshal 3:start.png 11:fight.png 30:later.png
## Seconds and a file each, in order. The houses go on making units, the squad clears one camp after the other. Under xvfb-run, as tools/hud_shot.gd.

var board: Node
var play: Node
var world: RefCounted
var next := 0


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	play = board.play
	world = board.world
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	play.orders.mouse = Vector2(root.size) * Vector2(0.62, 0.30)
	var houses: Array = play.select.makers()
	for id: int in houses:
		for k: String in world.unit(id).d.makes:
			if k in ["archer", "sapper", "howitzer", "wolf", "snapper", "thornblade", "glaive_fern"]:
				play.tell({"c": "repeat", "b": [id], "k": k, "on": true})
	play.tell({"c": "rally", "b": houses, "p": world.unit(play.select.army()[0]).pos, "u": 0})
	for a in OS.get_cmdline_user_args():
		if not a.ends_with(".png"):
			continue
		var till := float(a.get_slice(":", 0))
		while world.tick < till * 20:
			world.step()
			play.heard()
			if world.tick % 20 == 0:
				_lead()
			if world.tick % 4 == 0:
				board.units.show_all(world, 1.0, board.reveal, 0.2)
				board.fx.show_all(world, 1.0, board.reveal, 0.2)
		if "look=army" in OS.get_cmdline_user_args() or till > 8.0:
			play.look(play.select.middle(play.select.army()))
		for i in 2:
			board.look_now()
			board.units.show_all(world, 1.0, board.reveal, 0.05)
			board.fx.show_all(world, 1.0, board.reveal, 0.05)
			play._process(0.05)
			await process_frame
		RenderingServer.render_loop_enabled = true
		await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png(a.get_slice(":", 1))
		print(a, "  ore %d, oil %d, army %d of %d" % [world.players[0].ore, world.players[0].gas, world.players[0].supply, world.players[0].supply_max])
	quit()


## On to the nearest camp that is at home, when the last one is done.
func _lead() -> void:
	var us: Array = play.select.army()
	if us.is_empty() or world.tick < 60 or us.any(func(id: int) -> bool: return not world.unit(id).orders.is_empty()) and world.tick % 200 != 0:
		return
	var at: Vector2 = play.select.middle(us)
	var best := {}
	for c: Dictionary in world.camps:
		if c.state != 3 and (best.is_empty() or c.at.distance_to(at) < best.at.distance_to(at)):
			best = c
	if not best.is_empty():
		play.tell({"c": "order", "units": us, "o": {"t": "amove", "p": best.at}})
