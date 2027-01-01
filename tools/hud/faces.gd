extends SceneTree
## Portraits for the HUDs of docs/hud-ideas.md, drawn from the units' own models into art/hud/faces/<art>.webp:
## xvfb-run -a godot --path . -s tools/hud/faces.gd -- pack=0 map=moor out=<dir> [only=archer,brute] [part=0/3]

const SIZE := 192
## Who would look like another at 30 pixels from where all are seen: yaw, pitch.
const VIEWS := {"skyhawk": [-40.0, 62.0]}
const LOW := {"orc_warlord": [3.0, 0.95]} # pitch and moment of the idle, where a crown would hide the face


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var out := "res://art/hud/faces"
	var only: PackedStringArray = []
	var part := [0, 1]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out = a.substr(4)
		elif a.begins_with("only="):
			only = a.substr(5).split(",")
		elif a.begins_with("part="):
			part = [int(a.substr(5).get_slice("/", 0)), int(a.get_slice("/", 1))]
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.play.show_all(false)
	root.disable_3d = true
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.size = Vector2i(SIZE, SIZE) * 3
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var sun := DirectionalLight3D.new()
	vp.add_child(sun)
	var way: Vector3 = (board.dresser.look.sun_way as Vector3).normalized()
	var eye := Camera3D.new()
	eye.fov = 20.0
	vp.add_child(eye)
	sun.light_energy = 1.0
	sun.look_at_from_position(way, Vector3.ZERO)
	var env := Environment.new()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("a9b4e6")
	env.ambient_light_energy = 0.55
	env.background_mode = Environment.BG_CLEAR_COLOR
	eye.environment = env
	var w: RefCounted = board.world
	var done := {}
	var n := 0
	for k: String in w.Defs.UNITS:
		var d: Dictionary = w.Defs.UNITS[k]
		if done.has(d.art) or d.has("resource") or d.has("ghost") or not only.is_empty() and not d.art in only:
			continue
		done[d.art] = true
		n += 1
		if n % part[1] != part[0]:
			continue
		var u: RefCounted = w.spawn(k, {"blight": 2, "neutral": 3}.get(d.race, 0), Vector2(30, 30))
		if u == null:
			continue
		u.id = 0 # the first of its looks
		var o: Dictionary = board.units._stand(u)
		var node: Node3D = o.n
		node.get_parent().remove_child(node)
		vp.add_child(node)
		node.position = Vector3(0, 20, 0)
		node.rotation = Vector3.ZERO
		if o.play != null:
			for c: String in [d.pre + "idle", "idle", "walk"]:
				if o.play.has_animation(c):
					o.play.play(c)
					o.play.advance(LOW.get(d.art, [0, 0.3])[1])
					break
		for m: MeshInstance3D in o.meshes:
			m.set_instance_shader_parameter("life", 1.0)
		# first from far, to see how big it is, then as near as it may come
		var house: bool = d.has("structure")
		var yaw := deg_to_rad(-52.0 if not house else -35.0)
		var pitch := deg_to_rad(LOW.get(d.art, [24.0])[0] if not house else 32.0)
		if VIEWS.has(d.art):
			yaw = deg_to_rad(VIEWS[d.art][0])
			pitch = deg_to_rad(VIEWS[d.art][1])
		var away := Vector3(sin(-yaw) * cos(pitch), sin(pitch), cos(-yaw) * cos(pitch))
		var mid := Vector3(0, 21, 0)
		var far := 60.0
		var box := Rect2()
		for turn in 3:
			eye.fov = 20.0 if turn == 0 else eye.fov
			eye.look_at_from_position(mid + away * far, mid)
			sun.look_at_from_position(eye.global_basis * Vector3(-0.55, 0.65, 0.6), Vector3.ZERO)
			RenderingServer.global_shader_parameter_set("paint_sun", eye.global_basis * Vector3(-0.55, 0.65, 0.6).normalized())
			RenderingServer.render_loop_enabled = true
			await process_frame
			await process_frame
			await RenderingServer.frame_post_draw
			RenderingServer.render_loop_enabled = false
			var img := vp.get_texture().get_image()
			if turn == 2:
				img.resize(SIZE, SIZE, Image.INTERPOLATE_LANCZOS)
				img.save_webp("%s/%s.webp" % [out, d.art], true, 0.86)
				break
			var used := img.get_used_rect()
			if not used.has_area():
				print("nothing of ", k)
				break
			box = Rect2(used)
			# who stands upright is shown from the hips up
			if not house and box.size.y > box.size.x * 1.05:
				box.size.y = maxf(box.size.x * 1.02, box.size.y * 0.72)
			var at := box.get_center() / vp.size.x - Vector2(0.5, 0.5)
			var half := tan(deg_to_rad(eye.fov / 2.0)) * far
			mid += eye.global_basis * Vector3(at.x * 2.0 * half, -at.y * 2.0 * half, 0)
			eye.fov = rad_to_deg(2.0 * atan(half * maxf(box.size.x, box.size.y) / vp.size.x * 1.03 / far))
		node.queue_free()
		await process_frame
	print("%d portraits" % done.size())
	quit()
