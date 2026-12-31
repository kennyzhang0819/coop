extends SceneTree
## godot --path . -s tools/shot_art_map.gd -- <out.png>:<x>,<y>[,<distance>[,<pitch>]] ... [plain=1] [crowd=200] [pack=0]
## Without a graphics card always say pack=0, or a picture takes minutes.
## reads=1 also counts how often a pixel of ground reads a texture, all pieces taken away. look=, quality= as in the scene.
## Pictures of the art map; "all" for x,y takes it all in, a pitch frees the camera. Prints what each frame costs.

func _init() -> void:
	var scene: Node = load("res://scenes/art_map.tscn").instantiate()
	var t0 := Time.get_ticks_msec()
	root.add_child(scene)
	await process_frame
	if scene.dress != null:
		print("  ", scene.dress.took)
	print("built in %d ms, %d pieces, %d lights, %d MB of textures" % [Time.get_ticks_msec() - t0, scene.builder.placed.size() if scene.builder else 0, scene.air.lights if scene.air else 0, scene.Kit.bytes / 1048576])
	var cam: Camera3D = scene.cam
	cam.set_process(false)
	var v := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(v, true)
	for a in OS.get_cmdline_user_args():
		if not ".png:" in a:
			continue
		var at := a.find(".png:") + 4
		var q := a.substr(at + 1).split(",")
		cam.loose = q[0] == "all"
		if q[0] == "all":
			cam.dist = maxf(scene.ground.size.x * 1.46, scene.ground.size.y * 2.1)
			cam.far = 900.0
			cam.look_at_place(Vector2(scene.ground.size) / 2.0)
		else:
			cam.dist = float(q[2]) if q.size() > 2 and float(q[2]) > 0.0 else cam.DIST
			cam.loose = q.size() > 3
			cam.look_at_place(Vector2(float(q[0]), float(q[1])))
			if q.size() > 3:
				var p := deg_to_rad(float(q[3]))
				cam.position = Vector3(cam.target.x, cam.height, cam.target.y) + Vector3(0, sin(p), cos(p)) * cam.dist
				cam.rotation = Vector3(-p, 0, 0)
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		print("  %s: %d draws, %d triangles, shadows included, drawn in %d ms" % [a.substr(0, at).get_file(), scene.load_draws(root.get_viewport_rid()), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.viewport_get_measured_render_time_gpu(v)])
		root.get_texture().get_image().save_png(a.substr(0, at))
		if "reads=1" in OS.get_cmdline_user_args():
			await _reads(scene)
	quit()


func _reads(scene: Node) -> void:
	var m: ShaderMaterial = scene.land.materials[0]
	var env: Environment = scene.air.light.env
	var was := m.shader
	var count := Shader.new()
	count.code = was.code.replace("shader_type spatial;", "shader_type spatial;\n#define COUNT").replace("\"fog.gdshaderinc", "\"res://view/shaders3d/fog.gdshaderinc")
	var keep := [env.tonemap_mode, env.tonemap_exposure, env.glow_enabled, env.ssao_enabled]
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 1.0
	env.glow_enabled = false
	env.ssao_enabled = false
	scene.builder.node.visible = false
	scene.air.visible = false
	m.shader = count
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var p := root.get_texture().get_image()
	var all := PackedFloat32Array()
	for y in range(0, p.get_height(), 7):
		for x in range(0, p.get_width(), 7):
			var c := p.get_pixel(x, y)
			if absf(c.r - c.b) < 0.02 and c.r > 0.3: # the units are left out by their colour
				all.append(c.srgb_to_linear().r * 64.0)
	all.sort()
	var sum := 0.0
	for r in all:
		sum += r
	print("    ground reads a texture %.1f times a pixel on average, %.0f at most" % [sum / maxi(1, all.size()), all[int(all.size() * 0.99)]])
	m.shader = was
	scene.builder.node.visible = true
	scene.air.visible = true
	env.tonemap_mode = keep[0]
	env.tonemap_exposure = keep[1]
	env.glow_enabled = keep[2]
	env.ssao_enabled = keep[3]
