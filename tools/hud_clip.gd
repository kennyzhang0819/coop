extends SceneTree
## Ten seconds of playing as numbered pictures, with real mouse and key events: select, attack, one of many, a power, build.
## xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720 -s tools/hud_clip.gd -- pack=0 map=moor hd=1 paint=1 out=<folder> [part=0/3]
## Every picture takes a second or two in software, so part=0/3 draws every third and three can work side by side. Then:
## ffmpeg -framerate 15 -i <folder>/%03d.png -c:v libx264 -pix_fmt yuv420p -crf 23 clip.mp4

const FPS := 15
const MID := Vector2(62, 56)

var board: Node
var play: Node
var world: RefCounted
var at := Vector2(700, 300)
var arrow := TextureRect.new()
var time := 0.0
var held := false
var todo: Array = [] # [second, Callable], in order
var path: Array = [] # [from second, till second, from, to]


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var out := "."
	var part := [0, 1]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out = a.substr(4)
		elif a.begins_with("part="):
			part = [int(a.substr(5).get_slice("/", 0)), int(a.get_slice("/", 1))]
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	play = board.play
	world = board.world
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	board.reveal = true
	_set_up()
	var top := CanvasLayer.new()
	top.layer = 9
	root.add_child(top)
	top.add_child(arrow)
	arrow.texture = play.pointer.picture("arrow", 34)
	arrow.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_plan()
	var tick := 0.0
	for n in 10 * FPS:
		time = float(n) / FPS
		play.hud.film = 100000 + int(time * 1000.0)
		while tick + 0.05 <= time:
			tick += 0.05
			world.step()
			board.fx.take(world)
			play.heard()
		var share := (time - tick) / 0.05
		while not todo.is_empty() and todo[0][0] <= time:
			todo.pop_front()[1].call()
		for p: Array in path:
			if time >= p[0] and time <= p[1] + 1.0 / FPS:
				var to: Vector2 = p[2].call() if p[2] is Callable else p[2]
				if p.size() == 3:
					p.append(at)
				_go(p[3].lerp(to, smoothstep(0.0, 1.0, clampf((time - p[0]) / (p[1] - p[0]), 0.0, 1.0))))
		board.look_now()
		board.units.show_all(world, share, true, 1.0 / FPS)
		for o: Dictionary in board.units.by_id.values():
			if o.get("play") != null and o.play.active:
				o.play.advance(1.0 / FPS)
		board.fx.bars.selected = play.select.has
		board.fx.show_all(world, share, true, 1.0 / FPS)
		play._looked = 0
		play.hud.stale()
		await process_frame
		if n % part[1] != part[0]:
			await process_frame # as many as for one that is drawn, so that all parts play the same game
			continue
		play.pointer.update(play.select.at(at) if play.orders.aim.is_empty() and not play.hud.solid(at) else null)
		var shape: String = play.pointer._now.get_slice(":", 0)
		if shape != "":
			arrow.texture = play.pointer.picture(shape if shape != "none" else "aim_green", 34)
		arrow.position = at - 34.0 * (play.pointer.TIP if shape.begins_with("arrow") else Vector2(0.5, 0.5))
		RenderingServer.render_loop_enabled = true
		await process_frame
		await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png("%s/%03d.png" % [out, n])
	quit()


func _put(kind: String, n: int, p: Vector2, owner: int, wide := 4) -> Array:
	var all: Array = []
	for i in n:
		all.append(world.spawn(kind, owner, world.near_free(p + Vector2(i / wide * -1.6, (i % wide) * 1.7))).id)
	return all


func _set_up() -> void:
	for i in 8:
		world.spawn("cellar", 0, Vector2(18 + i % 4 * 3, 44 + i / 4 * 3))
	_put("archer", 12, MID + Vector2(-5, -3), 0)
	_put("howitzer", 3, MID + Vector2(-10, -3), 0, 3)
	_put("sapper", 4, MID + Vector2(-3, -5), 0, 2)
	_put("marksman", 2, MID + Vector2(-7.5, 4), 0, 2)
	_put("mechanic", 1, MID + Vector2(0, 7.6), 0)
	_put("brute", 5, MID + Vector2(16, -3), 2)
	_put("shambler", 14, MID + Vector2(14, -5), 2, 7)
	for i in 20:
		world.step()
	world.command(2, {"c": "order", "units": world.units.filter(func(u: RefCounted) -> bool: return u.owner == 2 and not u.structure and u.pos.distance_to(MID) < 30.0).map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": MID + Vector2(-5, 0)}})
	world.players[0].ore = 685.0
	world.players[0].gas = 240.0
	world.players[0].power_at = {"p_gunships": world.tick + 20 * 4, "p_repair": world.tick + 20 * 42, "p_barrage": 0, "p_daybreak": world.tick + 20 * 133}
	play.select.put([])
	play.look(MID)
	play.hud.film = 100000


func _plan() -> void:
	path = [[0.3, 0.7, Vector2(300, 70)], [0.8, 1.5, Vector2(700, 450)], [2.1, 2.5, func() -> Vector2: return _land(MID + Vector2(7, 0))],
		[2.9, 3.4, func() -> Vector2: return _spot("k_archer")], [3.8, 4.2, func() -> Vector2: return _first_archer()],
		[4.8, 5.3, func() -> Vector2: return _spot("p_barrage")], [5.5, 6.0, func() -> Vector2: return _land(MID + Vector2(2, 0))],
		[6.8, 7.2, func() -> Vector2: return _man()], [7.9, 8.5, func() -> Vector2: return _land(MID + Vector2(5, 6))], [9.0, 9.5, Vector2(760, 330)]]
	todo = [[0.75, _button.bind(true)], [1.55, _button.bind(false)], [2.0, _key.bind(KEY_A)], [2.6, _click], [4.35, _click], [5.4, _click], [6.1, _click],
		[7.3, _click], [7.6, _key.bind(KEY_B)], [7.85, _key.bind(KEY_S)], [8.65, _click]]


func _land(p: Vector2) -> Vector2:
	return board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))


func _man() -> Vector2:
	var all: Array = world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.kind == "mechanic" and u.pos.distance_to(MID) < 20.0)
	var b: Vector3 = play.select.body(all[0])
	return Vector2(b.x, b.y)


func _spot(id: String) -> Vector2:
	for p: Control in play.hud._parts:
		for s: Dictionary in p.spots:
			if s.id == id:
				return s.r.get_center()
	return at


func _first_archer() -> Vector2:
	for s: Dictionary in play.hud.panel.spots:
		if s.id.begins_with("u") and world.unit(int(s.id.substr(1))).kind == "archer":
			return s.r.get_center()
	return at


func _go(p: Vector2) -> void:
	at = p
	var e := InputEventMouseMotion.new()
	e.position = p
	e.global_position = p
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if held else 0
	root.push_input(e, true)


func _button(down: bool) -> void:
	held = down
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	e.position = at
	e.global_position = at
	root.push_input(e, true)


func _click() -> void:
	_button(true)
	_button(false)


func _key(code: Key) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.pressed = down
		root.push_input(e, true)
