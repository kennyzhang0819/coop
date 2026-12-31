extends SceneTree
## Pictures of the HUD with the game as it is played: godot --path . --resolution 1600x900 -s tools/hud_shot.gd -- <scene>:<out.png> ...
## Scenes: base army build warp cast queue larvae cargo menu goals multi hover. me=shepherd and the like go to the board.
## fast leaves out the edge smoothing. Run it under xvfb-run with a screen as big as the resolution, two or three scenes a process and several side by side.

var board: Node
var play: Node
var world: RefCounted
var home := Vector2.ZERO


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	RenderingServer.render_loop_enabled = false # drawing in software is slow: only what is saved is drawn
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	if "fast" in args:
		root.msaa_3d = Viewport.MSAA_DISABLED
	play = board.play
	for a in args:
		if not a.ends_with(".png"):
			continue
		board.open(board.name_of)
		world = board.world
		board.set_process(false)
		board.cam.set_process(false)
		board.cam.usual()
		home = play.select.halls()[0].pos
		play.orders.mouse = Vector2(root.size) * Vector2(0.62, 0.42)
		run(8)
		call(a.get_slice(":", 0))
		board.look_now()
		board.look_now()
		board.units.show_all(world, 1.0, board.reveal, 0.05)
		board.fx.show_all(world, 1.0, board.reveal, 0.05)
		await process_frame
		board.units.show_all(world, 1.0, board.reveal, 0.05)
		board.fx.show_all(world, 1.0, board.reveal, 0.05)
		await process_frame
		RenderingServer.render_loop_enabled = true
		await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png(a.get_slice(":", 1))
		print(a)
	quit()


func run(seconds: float) -> void:
	for i in int(seconds * 20):
		world.step()
		play.heard()


func put(kind: String, n: int, at: Vector2, owner := 0) -> Array:
	var out: Array = []
	for i in n:
		out.append(world.spawn(kind, owner, world.near_free(at + Vector2(i % 6, i / 6) * 1.7)).id)
	return out


func at_land(p: Vector2) -> Vector2:
	return board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))


func key(k: String) -> void:
	play.orders.do(play.card.by_key(k))


func base() -> void:
	world.step()


func multi() -> void:
	army()


func army() -> void:
	var at := home + Vector2(8, -2)
	var all := put("archer", 14, at) + put("sapper", 6, at + Vector2(0, 5)) + put("ambulance", 3, at + Vector2(11, 0)) + put("howitzer", 3, at + Vector2(0, 9)) + put("marksman", 2, at + Vector2(6, 9))
	var foes := put("brute", 3, at + Vector2(16, 0), 2) + put("shambler", 7, at + Vector2(15, 5), 2)
	play.select.put(all.slice(0, 14))
	play.select.set_group(1, false, false)
	play.select.put(all.slice(14))
	play.select.set_group(2, false, false)
	play.select.put([all[0]])
	play.select.put(all)
	play.look(at + Vector2(7, 2))
	run(2.5)
	play.orders.smart(null, at + Vector2(8, 4))
	play.orders.mouse = at_land(world.unit(foes[0]).pos if world.unit(foes[0]) != null else at)
	play.hud.error("Not enough energy")


func hover() -> void:
	play.orders.mouse = play.hud.card.square(0).get_center()


func build() -> void:
	world.players[0].ore = 900.0
	var men: Array = play.select.ids_of(world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.d.has("worker")))
	play.select.put(men.slice(0, 3))
	play.look(home + Vector2(5, 0))
	key("B")
	key({"marshal": "S", "shepherd": "H", "gardener": "E"}[play.me().commander])
	var p := home + Vector2(9, 3)
	play.orders.shift = true
	play.orders.fire(null, p + Vector2(0, -6))
	play.orders.shift = false
	play.orders.take_aim({"t": "build", "k": "archer_range"} if play.me().commander == "marshal" else {"t": "build", "k": "bower"})
	play.orders.mouse = at_land(home + Vector2(4.2, 3))


func warp() -> void:
	for p: Vector2 in [Vector2(9, 2), Vector2(9, -5)]:
		var b: RefCounted = world.spawn("glass_bud", 0, home + p)
		b.born = -999
	put("bower", 2, home + Vector2(12, 0))
	world.players[0].ore = 2000.0
	run(3)
	play.select.put(play.select.warpers())
	play.orders.take_aim({"t": "warp", "k": "thornblade"})
	play.orders.mouse = at_land(home + Vector2(7, 5))
	play.look(home + Vector2(6, 0))


func cast() -> void:
	world.players[0].ups["veil"] = 1
	var us := put("marksman", 4, home + Vector2(8, 0))
	play.look(home + Vector2(9, 0))
	play.select.put(us)
	play.orders.take_aim({"t": "cast", "a": "blackout"})
	play.orders.mouse = at_land(home + Vector2(13, -2))


func queue() -> void:
	world.players[0].ore = 3000.0
	world.players[0].gas = 900.0
	put("cellar", 3, home + Vector2(9, 8))
	var b: RefCounted = world.spawn("archer_range", 0, home + Vector2(10, 0))
	b.rally = home + Vector2(15, 4)
	run(1)
	play.select.put([b.id])
	for k: String in ["A", "A", "D", "A", "R"]:
		key(k)
	run(9)
	play.look(home + Vector2(7, 0))
	play.orders.mouse = play.hud.card.square(3).get_center()


func larvae() -> void:
	world.players[0].ore = 900.0
	world.spawn("brood_pit", 0, home + Vector2(8, 0))
	run(1)
	play.select.put(play.select.ids_of(play.select.halls()))
	key("S")
	key("D")
	key("Z")
	run(4)
	play.orders.mouse = play.hud.card.square(2).get_center()


func cargo() -> void:
	var us := put("ambulance", 1, home + Vector2(8, 0))
	for id: int in put("archer", 5, home + Vector2(8, 2)):
		world.board(world.unit(us[0]), world.unit(id))
	play.select.put(us)


func menu() -> void:
	play.hud.menu.open(true)


func goals() -> void:
	play.hud.goals.put([{"text": "Stop the trains", "progress": "2/5"}, {"text": "Hold the crossing", "progress": 0.4}, {"text": "Burn the taverns", "state": "done", "bonus": true}, {"text": "Save the bell", "state": "failed"}],
		[{"text": "Next train", "seconds": 84.0}])
	play.ping(home + Vector2(40, -20))
	play.hud.tell("Archery Hall finished", play.Kit.kind("archer_range"), play.Kit.TEXT, home)
	play.hud.tell("Your forces are under attack", play.Kit.icon("attack"), play.Kit.BAD, home)
	play.orders.idle_worker()
	world.command(0, {"c": "order", "units": play.select.ids, "o": {"t": "stop"}})
	world.players[0].power_at = {}
	run(1)
