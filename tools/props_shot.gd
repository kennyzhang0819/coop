extends SceneTree
## Props of a map on its real ground and in its light, beside units, before a plan places them: xvfb-run -a -s "-screen 0 1600x900x24"
## godot --path . --resolution 1600x900 -s tools/props_shot.gd -- pack=0 map=foundry at=61,113 distance=12 out=<png> sets=painted_props/things,painted_props/lit <piece>,<x>,<y>[,<turn>[,<size>[,<height>]]] ... unit:<kind>,<x>,<y>
## shadows=0: as the game draws them, whose shadows lie in the ground's picture; for the count of triangles it prints.
## x and y from `at`, y to the south, as foundry_groups.placed gives them.

const Kit := preload("res://view/hd/kit.gd")


func _init() -> void:
	var said := {"at": "61,113", "distance": "12", "out": "/tmp/props.png", "sets": "painted_props/things,painted_props/lit", "shadows": "1"}
	var all: Array[PackedStringArray] = []
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
		else:
			all.append(a.split(","))
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	var at := Vector2(float(said.at.get_slice(",", 0)), float(said.at.get_slice(",", 1)))
	var node := Node3D.new()
	board.add_child(node)
	var skins := {}
	for q in all:
		var p := at + Vector2(float(q[1]), float(q[2]))
		if q[0].begins_with("unit:"):
			var u: RefCounted = board.world.spawn(q[0].trim_prefix("unit:"), 0, p)
			u.face = deg_to_rad(60.0)
			u.orders = [{"t": "hold"}]
			continue
		var found := false
		for s: String in said.sets.split(","):
			if not Kit.has(s + "/" + q[0]):
				continue
			found = true
			if not skins.has(s):
				skins[s] = board.dresser.builder.material(s)
				for k in ["fog_was", "fog_now", "land", "fog_size"]: # as all else on the land has it
					var v: Variant = board._of_land[0].get_shader_parameter(k)
					if v != null:
						skins[s].set_shader_parameter(k, v)
			var m := MeshInstance3D.new()
			m.mesh = Kit.pieces(s)[q[0]]
			m.material_override = skins[s]
			var size := float(q[4]) if q.size() > 4 else 1.0
			var turn := deg_to_rad(float(q[3])) if q.size() > 3 else 0.0
			m.transform = Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), Vector3(p.x, board.ground.height_at(p) + (float(q[5]) if q.size() > 5 else 0.0), p.y))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if said.shadows == "1" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			node.add_child(m)
		if not found:
			print("no piece ", q[0])
	board.cam.loose = true
	board.cam.dist = float(said.distance)
	board.cam.want = board.cam.dist
	board.cam.look_at_place(at)
	for i in 24:
		await process_frame
	await RenderingServer.frame_post_draw
	print("%d triangles and %d draws in the frame" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	root.get_texture().get_image().save_png(said.out)
	quit()
