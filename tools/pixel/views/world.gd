extends SceneTree
## The views in the pixel world, in motion: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . -s tools/pixel/views/world.gd -- scene=circle kinds=archer,wolf out=<folder> secs=6 [map=bell] [zoom=3]
## Writes a picture every other tick (10 a second). scene: circle (each walks round), turn (a group shoots at one mark after
## another round it), crowd (an army marches up the screen and one down), all (everybody stands in every view), fall (all die).
## Run tools/pixel3d/atlas.py first.

const Defs := preload("res://sim/defs.gd")


func _init() -> void:
	var opt := {"scene": "circle", "kinds": "archer", "out": "/tmp/views", "secs": "6", "zoom": "3", "map": "bell"}
	for a in OS.get_cmdline_user_args():
		opt[a.get_slice("=", 0)] = a.get_slice("=", 1)
	DirAccess.make_dir_recursive_absolute(opt.out)
	var kinds: PackedStringArray = opt.kinds.split(",")
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.pixel = true
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.cam.nearest()
	board.reveal = true
	var w: RefCounted = board.world
	var mid: Vector2 = board.Stress.SPOTS.get(board.name_of, Vector2(w.map.starts[0][0], w.map.starts[0][1]))
	if opt.has("at"):
		mid = Vector2(float(opt.at.get_slice(",", 0)), float(opt.at.get_slice(",", 1)))
	for u: RefCounted in w.units: # nobody else in the picture
		if not u.d.has("resource") and u.pos.distance_to(mid) < 30.0:
			u.hp = 0.0
	w.units = w.units.filter(func(u: RefCounted) -> bool: return u.hp > 0.0 or u.d.has("resource"))
	var put := func(k: String, owner: int, at: Vector2) -> RefCounted: return w.spawn(k, owner, at)
	var us: Array[RefCounted] = []
	var homes: Array[Vector2] = []
	var marks: Array[RefCounted] = []
	var many := kinds.size()
	match opt.scene:
		"circle":
			for i in many:
				homes.append(mid + Vector2((i % 4 - (mini(many, 4) - 1) / 2.0) * 5.4, (i / 4 - (ceili(many / 4.0) - 1) / 2.0) * 5.4))
				us.append(put.call(kinds[i], 0, homes[i] + Vector2(1.9, 0)))
		"turn":
			for i in many * 3:
				us.append(put.call(kinds[i % many], 0, mid + Vector2(i % 4 - 1.5, i / 4 - many * 0.4 + 0.5) * 1.5))
			for i in 8:
				var m: RefCounted = put.call("cellar", 2, mid + Vector2.from_angle(i * TAU / 8.0) * float(opt.get("ring", "6")))
				m.hp_max = 90000.0
				m.hp = 90000.0
				marks.append(m)
		"crowd":
			for i in 28:
				us.append(put.call(kinds[i % many], 0, mid + Vector2((i % 7 - 3) * 1.5, 7.0 + i / 7 * 1.5)))
				us.append(put.call(kinds[(i + 1) % many], 2, mid + Vector2((i % 7 - 3) * 1.5, -7.0 - i / 7 * 1.5)))
		"all":
			for i in many:
				for v in 8:
					var u: RefCounted = put.call(kinds[i], 0, mid + Vector2((v - 3.5) * float(opt.get("gap", "2.2")), (i - (many - 1) / 2.0) * float(opt.get("gap", "2.2"))))
					u.face = -v * TAU / 8.0
					us.append(u)
		"fall":
			for i in many:
				us.append(put.call(kinds[i], i % 2 * 2, mid + Vector2(i % 5 - 2, i / 5 - 1) * 2.6))
	RenderingServer.render_loop_enabled = true
	board.cam.set_zoom(float(opt.zoom))
	board.cam.look_at_place(mid)
	board._fog_at = 1.0
	for m: ShaderMaterial in board.fogged:
		m.set_shader_parameter("fog_mix", 1.0)
	var ticks := int(float(opt.secs) * 20)
	for t in ticks:
		match opt.scene:
			"circle":
				if t % 3 == 0:
					for i in many:
						var a: float = (us[i].pos - homes[i]).angle() - 0.75
						w.command(0, {"c": "order", "units": [us[i].id], "o": {"t": "move", "p": homes[i] + Vector2.from_angle(a) * 1.9}})
			"turn":
				if t % 30 == 0:
					w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "attack", "u": marks[(t / 30) % 8].id}})
				for m in marks:
					m.hp = m.hp_max
			"crowd":
				if t == 0:
					for side in [0, 2]:
						w.command(side, {"c": "order", "units": us.filter(func(u: RefCounted) -> bool: return u.owner == side).map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": mid + Vector2(0, -9 if side == 0 else 9)}})
			"fall":
				if t == 8:
					for u in us:
						w.hurt(u, 99999.0)
		if opt.scene != "all":
			w.step()
			board._heard()
		board.look_now()
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		if t % int(opt.get("every", "2")) == 0 and (opt.scene != "all" or t > ticks - 3):
			for i in (3 if t < 2 else 1):
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%04d.png" % [opt.out, t / int(opt.get("every", "2"))])
	quit()
