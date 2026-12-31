extends SceneTree
## godot --path . -s tools/hd_sheet.gd -- <out.png> <set> [piece,piece,...] [turn in degrees] [columns]
## Shows baked pieces side by side in the light of the art map.

const Kit := preload("res://view/hd/kit.gd")

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var all := Kit.pieces(a[1])
	var names: Array = Array(a[2].split(",")) if a.size() > 2 and a[2] != "all" else all.keys()
	var turn := deg_to_rad(float(a[3])) if a.size() > 3 else 0.0
	var cols := int(a[4]) if a.size() > 4 else ceili(sqrt(names.size() * 1.6))
	var mat := Kit.material(a[1])
	var white := Image.create(4, 4, false, Image.FORMAT_RG8)
	white.fill(Color.WHITE)
	for k in ["fog_was", "fog_now"]:
		mat.set_shader_parameter(k, ImageTexture.create_from_image(white))
	mat.set_shader_parameter("land", Vector2(9999, 9999))
	mat.set_shader_parameter("sinks_from", -90.0)
	mat.set_shader_parameter("sinks_to", -99.0)
	root.msaa_3d = Viewport.MSAA_4X
	var big := 0.0
	for n: String in names:
		big = maxf(big, maxf(all[n].get_aabb().size.x, maxf(all[n].get_aabb().size.y, all[n].get_aabb().size.z)))
	big = big * 1.15 + 0.2
	for i in names.size():
		var m := MeshInstance3D.new()
		m.mesh = all[names[i]]
		m.material_override = mat
		m.rotation.y = turn
		m.position = Vector3(500 + (i % cols) * big, 0, 500 + (i / cols) * big * 1.1) - Vector3(0, m.mesh.get_aabb().position.y, 0)
		root.add_child(m)
		print(names[i], " ", m.mesh.get_faces().size() / 3, " ", m.mesh.get_aabb())
	var floor_ := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(300, 300)
	floor_.mesh = p
	var g := StandardMaterial3D.new()
	g.albedo_color = Color("6a5648")
	floor_.material_override = g
	floor_.position = Vector3(500, 0, 500)
	root.add_child(floor_)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("ffd9ac")
	sun.light_energy = 2.2
	sun.shadow_enabled = true
	root.add_child(sun)
	sun.look_at_from_position(Vector3(-0.72, 0.85, 0.5), Vector3.ZERO)
	var w := WorldEnvironment.new()
	w.environment = Environment.new()
	w.environment.background_mode = Environment.BG_COLOR
	w.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	w.environment.ambient_light_color = Color("8c90c8")
	w.environment.ambient_light_energy = 0.6
	w.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	w.environment.ssao_enabled = true
	root.add_child(w)
	var cam := Camera3D.new()
	var rows := ceili(names.size() / float(cols))
	var wide := maxf(cols * big, rows * big * 1.6)
	cam.fov = 28
	root.add_child(cam)
	var mid := Vector3(500 + (cols - 1) * big / 2.0, big * 0.25, 500 + (rows - 1) * big * 0.55)
	cam.look_at_from_position(mid + Vector3(0, 0.75, 0.66) * wide * 1.35, mid)
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(a[0])
	quit()
