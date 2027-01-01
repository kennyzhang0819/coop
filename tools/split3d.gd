extends SceneTree
## Where a frame's time goes on a real card: land, units, ink and the rest, in one run of about a minute.
##   godot --path . -s tools/split3d.gd -- map=moor [units=60] [at=61,52] [short=1]
## Fills the screen, lets go of the frame limit and takes one part away at a time, in turns with the whole picture, so that a
## machine that grows warm does not blame one of them. Whole frames by the clock: what a card says of itself is not to be had
## everywhere. Parts overlap (who hides units hides their ink too), so they do not add up to the whole.
## Hands off mouse and keyboard meanwhile. The first run also packs new pictures, which takes longer.

const KINDS: Array[String] = ["archer", "archer", "howitzer", "thornblade", "archer", "shambler", "brute", "shambler"]
const Hd := preload("res://view/hd.gd")
const Quality := preload("res://view/quality3d.gd")

var _hold := 0.55 # seconds a look
var _rounds := 4


## The middle frame time in ms while nothing changes.
func _look() -> float:
	for i in 4:
		await process_frame
	var all: Array[float] = []
	var from := Time.get_ticks_usec()
	var last := from
	while last - from < _hold * 1000000.0 or all.size() < 3:
		await process_frame
		var now := Time.get_ticks_usec()
		all.append((now - last) / 1000.0)
		last = now
	all.sort()
	return all[all.size() / 2]


func _middle(all: Array) -> float:
	all.sort()
	return all[all.size() / 2]


func _init() -> void:
	var o := {"units": "60", "at": "61,52", "short": ""}
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	if o.short != "":
		_hold = 0.0
		_rounds = 1
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	load("res://view/hd/kit.gd").at_once = true
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	var at := Vector2(float(o.at.get_slice(",", 0)), float(o.at.get_slice(",", 1)))
	for i in int(o.units):
		board.world.spawn(KINDS[i % KINDS.size()], i % 2 * 2, board.world.near_free(at + Vector2((i % 10 - 4.5) * 1.8, (i / 10 - 2.5) * 1.8)))
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	board.cam.look_at_place(at)
	for i in 20:
		await process_frame
	var live: float = await _look()
	board.set_process(false) # from here on a still picture
	var land := {"ground": [], "leaves": [], "stones, wood, water": []}
	for n: GeometryInstance3D in board.land.find_children("*", "GeometryInstance3D", true, false):
		if board.units.is_ancestor_of(n) or board.fx.is_ancestor_of(n):
			continue
		var name := String(n.name)
		land["ground" if name.begins_with("land_") else "leaves" if "leaves" in name else "stones, wood, water"].append(n)
	var show := func(all: Array, on: bool) -> void:
		for n: Variant in all:
			if is_instance_valid(n):
				n.visible = on
	var inks := {}
	for m: Variant in Hd._paints.values():
		if m is ShaderMaterial and m.next_pass != null:
			inks[m] = m.next_pass
	var sun: DirectionalLight3D = board.find_children("*", "DirectionalLight3D", true, false).filter(func(l: DirectionalLight3D) -> bool: return l.shadow_enabled)[0]
	var env: Environment = root.get_camera_3d().get_world_3d().environment
	var msaa := root.msaa_3d
	var size := root.scaling_3d_scale
	var parts: Array = [
		["all of the land", func(on: bool) -> void: board.dresser.node.visible = on] if board.dresser != null else ["the land", func(on: bool) -> void: board.land.visible = on],
		["  ground", func(on: bool) -> void: show.call(land.ground, on)], ["  leaves", func(on: bool) -> void: show.call(land.leaves, on)], ["  stones, wood, water", func(on: bool) -> void: show.call(land["stones, wood, water"], on)],
		["units with their ink", func(on: bool) -> void: board.units.visible = on],
		["  ink alone", func(on: bool) -> void:
			for m: ShaderMaterial in inks:
				m.next_pass = inks[m] if on else null],
		["bars and effects", func(on: bool) -> void: board.fx.visible = on],
		["the sun's shadow", func(on: bool) -> void: sun.shadow_enabled = on],
		["smoothing (MSAA)", func(on: bool) -> void: root.msaa_3d = msaa if on else Viewport.MSAA_DISABLED],
		["glow", func(on: bool) -> void: env.glow_enabled = on],
		["half as many dots", func(on: bool) -> void: root.scaling_3d_scale = size if on else size * 0.707],
	]
	var whole: Array = []
	var less := {}
	for r in _rounds:
		for p: Array in parts:
			var full: float = await _look()
			whole.append(full)
			p[1].call(false)
			var without: float = await _look()
			p[1].call(true)
			if not less.has(p[0]):
				less[p[0]] = []
			less[p[0]].append(full - without)
	var all_ := _middle(whole.duplicate())
	print("\n----- split3d, please send all of this -----")
	print("%s, %s, Godot %s" % [RenderingServer.get_video_adapter_name(), OS.get_name(), Engine.get_version_info().string])
	print("window %s, %s" % [root.size, Quality.says(root)])
	print("%s units, %d painted materials with ink, %d draws, %d thousand triangles, textures %d MB" % [o.units, inks.size(), board.draws(root.get_viewport_rid()), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576])
	print("the game running    %6.2f ms  (%.0f fps)" % [live, 1000.0 / live])
	print("a still picture     %6.2f ms  (%.0f fps), between %.2f and %.2f" % [all_, 1000.0 / all_, whole.min(), whole.max()])
	print("what it gains to leave out:")
	for p: Array in parts:
		print("  %-24s %6.2f ms" % [p[0], _middle(less[p[0]])])
	if absf(all_ * 60.0 / 1000.0 - 1.0) < 0.03 or absf(all_ * 120.0 / 1000.0 - 1.0) < 0.03:
		print("(close to 60 or 120 fps: the screen may still hold it back, then the parts say nothing)")
	quit()
