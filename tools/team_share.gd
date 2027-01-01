extends SceneTree
## Share of what the game's camera sees of each painted unit that takes the owner's colour, in percent; the goal is 8 to 12, 15 at most (docs/painted.md):
## xvfb-run -a -s "-screen 0 640x480x24" godot --path . --resolution 320x240 -s tools/team_share.gd -- pack=0 [only=wolf,ghoul] [units=<folder of drafts>/]
const Hd := preload("res://view/hd.gd")
func _init() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(256, 256); vp.transparent_bg = true; vp.own_world_3d = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vp.mesh_lod_threshold = 0.0 # so small a picture would get the coarsest body, without flowers
	root.add_child(vp)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; vp.add_child(cam)
	var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode unshaded, cull_disabled; uniform sampler2D skin; void fragment(){ float a = texture(skin, UV).a; ALBEDO = vec3(a > 0.5 ? 1.0 : 0.0, 0.0, 1.0); }"
	await process_frame
	var names: Array[String] = []
	var only: PackedStringArray = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="):
			only = a.substr(5).split(",")
		if a.begins_with("units="):
			Hd.drafts = a.substr(6)
	for f in DirAccess.get_files_at("res://art3d/units_painted/"):
		if f.ends_with(".json") and (only.is_empty() or f.trim_suffix(".json") in only):
			names.append(f.trim_suffix(".json"))
	if not Hd.drafts.is_empty() and not only.is_empty():
		names.assign(only)
	for n in names:
		var m: Node3D = Hd.make(n, Color.BLUE)
		vp.add_child(m)
		var box := AABB(); var first := true
		for g: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
			for i in g.mesh.get_surface_count():
				var old: Material = g.get_active_material(i)
				var t: Variant = old.get_shader_parameter("skin") if old is ShaderMaterial else null
				if t == null: continue
				var w := ShaderMaterial.new(); w.shader = sh; w.set_shader_parameter("skin", t)
				g.set_surface_override_material(i, w)
			if g.material_override != null:
				var w2 := ShaderMaterial.new(); w2.shader = sh; w2.set_shader_parameter("skin", g.material_override.get_shader_parameter("skin")); g.material_override = w2
			var b := g.global_transform * g.get_aabb()
			box = b if first else box.merge(b); first = false
		var p: Array = m.find_children("*", "AnimationPlayer", true, false)
		if not p.is_empty() and p[0].has_animation("idle"):
			p[0].play("idle"); p[0].seek(0.2, true); p[0].pause()
		cam.size = maxf(box.size.length(), 1.0) * 1.1
		var mid := box.get_center()
		cam.look_at_from_position(mid + Vector3(0, sin(deg_to_rad(56.0)), cos(deg_to_rad(56.0))) * 30.0, mid)
		var own := 0; var all := 0
		for y in 6:
			m.rotation.y = y * TAU / 6.0
			await process_frame
			await RenderingServer.frame_post_draw
			var im := vp.get_texture().get_image()
			for py in range(0, 256, 2):
				for px in range(0, 256, 2):
					var c := im.get_pixel(px, py)
					if c.a > 0.5 and c.b > 0.3:
						all += 1
						if c.r > 0.5: own += 1
		print("SHARE %s %.1f %d" % [n, 100.0 * own / maxi(all, 1), all])
		m.free()
	quit()
