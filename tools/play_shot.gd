extends SceneTree
## The first minutes of a game as a person would play them: godot --path . --resolution 1600x900 -s tools/play_shot.gd -- pack=0 map=moor me=marshal 3:start.png 11:fight.png 30:later.png
## clip=dir fps=10 to=40: a picture for every frame of the first 40 s instead, for ffmpeg.
## Seconds and a file each, in order. The houses go on making units, the squad clears one camp after the other. Under xvfb-run, as tools/hud_shot.gd.

var board: Node
var play: Node
var world: RefCounted
var next := 0


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" if "ready=1" in OS.get_cmdline_user_args() else ""
	root.add_child(board)
	await process_frame
	play = board.play
	world = board.world
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	play.orders.mouse = Vector2(root.size) * Vector2(0.62, 0.30)
	var houses: Array = play.select.makers()
	_order_units()
	if not play.select.army().is_empty():
		play.tell({"c": "rally", "b": houses, "p": world.unit(play.select.army()[0]).pos, "u": 0})
	for a in OS.get_cmdline_user_args():
		if a.begins_with("clip="):
			await _clip(a.substr(5))
		if not a.ends_with(".png"):
			continue
		var till := float(a.get_slice(":", 0))
		while world.tick < till * 20:
			_go()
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


## What a person would press now and then.
func _order_units() -> void:
	for id: int in play.select.makers():
		var b: RefCounted = world.unit(id)
		for k: String in b.d.makes:
			if k in ["archer", "sapper", "howitzer", "wolf", "snapper"] and b.queue.size() < 4:
				world.command(0, {"c": "train", "b": [id], "k": k})
			elif k == "thornblade" and b.warp_t <= 0.0:
				world.command(0, {"c": "warp", "k": k, "p": world.near_free(b.pos + Vector2(world.tick / 20 % 5 - 2, b.r + 1.5))})


func _go() -> void:
	world.step()
	play.heard()
	if world.tick % 20 == 0:
		_lead()
	if world.tick % 100 == 0:
		_order_units()
	_dodge()


func _clip(dir: String) -> void:
	var o := {"fps": "10", "to": "40"}
	for a in OS.get_cmdline_user_args():
		if o.has(a.get_slice("=", 0)):
			o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	var every := 20 / int(o.fps)
	var at: Vector2 = board.cam.target
	var n := 0
	while world.tick < float(o.to) * 20:
		for i in every:
			_go()
		if world.tick > 50:
			var us: Array = play.select.army()
			var to: Vector2 = play.select.middle(us) if not us.is_empty() else at
			at = at.lerp(to + Vector2(0, 3), 0.12)
			board.cam.look_at_place(at)
		if world.tick % 6 < every:
			board.look_now()
		board.units.show_all(world, 1.0, board.reveal, every * 0.05)
		board.fx.show_all(world, 1.0, board.reveal, every * 0.05)
		play._process(every * 0.05)
		RenderingServer.render_loop_enabled = true
		await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [dir, n], 0.9)
		n += 1


## Out of the circle of a guard who is about to strike, and back into the fight.
func _dodge() -> void:
	for z: Dictionary in world.zones:
		if z.k != "slam" or world.tick - z.from != 6:
			continue
		for id: int in play.select.army():
			var u: RefCounted = world.unit(id)
			if u.pos.distance_to(z.pos) < z.r + u.r + 0.2:
				var way: Vector2 = (u.pos - z.pos).normalized() if u.pos != z.pos else Vector2.UP
				play.tell({"c": "order", "units": [id], "o": {"t": "move", "p": z.pos + way * (z.r + u.r + 0.6)}})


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
