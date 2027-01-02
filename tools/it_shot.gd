extends SceneTree
## The Hunger on the field, doing what it is told, a row of frames a deed: xvfb-run -a -s "-screen 0 1600x900x24" godot --fixed-fps 20
## --resolution 1600x900 --path . -s tools/it_shot.gd -- pack=0 mission=yard out=<png> [level=1] [foes=9] [cut=520: pixels round it] [each=3: ticks between two frames]
## [many=7] do=run,walk,bite,chase,q,w,e,r,grow,home,die,born,idle    whole=1: the whole window of the last frame of each, as <out>_<deed>.png

var said := {"out": "/tmp/it.png", "level": "1", "foes": "9", "cut": "520", "each": "3", "many": "7", "do": "run,bite,q", "whole": "0"}
var board: Node


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		said[a.get_slice("=", 0)] = a.trim_prefix(a.get_slice("=", 0) + "=")
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.reveal = true
	var w: RefCounted = board.world
	var m: RefCounted = w.mission
	await _run(5)
	w.players[0].hero_level = int(said.level)
	w._grown(w.players[0], 1)
	var deeds: PackedStringArray = said.do.split(",")
	var cut := int(said.cut)
	var many := int(said.many)
	var sheet := Image.create_empty(cut * many, cut * deeds.size(), false, Image.FORMAT_RGB8)
	var at := Vector2(44, 62) if said.get("mode", "") == "hunt" else Vector2(w.size) / 2.0 + Vector2(0, -12)
	for row in deeds.size():
		var h: RefCounted = m.it(w)
		if h == null:
			break
		w.put_at(h, at)
		h.orders.clear()
		h.face = -0.5 if row % 2 else 0.6
		for k: String in ["q", "w", "e", "r"]:
			if m.get("have") != null:
				m.have[k] = m.charges(k)
			else:
				m.ready_at[k] = 0
		for u: RefCounted in w.units:
			if u.owner == 2 and u.pos.distance_to(at) < 14.0:
				w.kill(u, null)
		var deed: String = deeds[row]
		var to: Vector2 = at + Vector2.from_angle(h.face) * 7.0
		var foes: Array = []
		if deed in ["bite", "w", "e", "r", "q"]:
			for i in int(said.foes):
				var far: float = {"bite": 2.2, "e": 3.0, "q": 7.0}.get(deed, 4.0)
				foes.append(w.spawn("shambler", 2, at + Vector2.from_angle(h.face + (i - int(said.foes) / 2) * 0.22) * (far + 0.7 * (i % 3))))
		await _run(30 if deed in ["idle", "die", "run", "walk"] else 3)
		match deed:
			"run":
				w.command(0, {"c": "order", "units": [h.id], "o": {"t": "move", "p": at + Vector2.from_angle(h.face) * 12.0}})
			"walk":
				w.add_buff(h, "slow", 2.5, 0.5)
				w.command(0, {"c": "order", "units": [h.id], "o": {"t": "move", "p": at + Vector2.from_angle(h.face) * 12.0}})
			"bite":
				w.command(0, {"c": "order", "units": [h.id], "o": {"t": "amove", "p": to}})
			"chase": # bites while it walks on
				w.command(0, {"c": "order", "units": [h.id], "o": {"t": "move", "p": at + Vector2.from_angle(h.face) * 12.0}})
			"grow":
				w.players[0].hero_level += 1
			"q", "w", "e", "r":
				var err: String = w.command(0, {"c": "skill", "k": deed, "p": to})
				if err != "":
					print(deed, ": ", err)
			"home":
				w.command(0, {"c": "home"})
			"die":
				w.kill(h, null)
			"born":
				board.units.by_id[h.id].n.queue_free()
				board.units.by_id.erase(h.id)
				h.born = w.tick
		if deed == "chase":
			h.fire_tick = w.tick + 12
		if deed in ["run", "walk", "home", "chase"]:
			await _run(12)
		for i in many:
			await _run(int(said.each))
			var p: Vector2 = h.pos
			board.cam.look_at_place(p)
			board.show_all(1.0, 0.0001)
			for n in 2: # no frame passes, or its clips would run ahead
				RenderingServer.force_draw()
			var img := root.get_texture().get_image()
			var mid: Vector2 = board.cam.unproject_position(Vector3(p.x, board.units.ground.height_at(p) + 0.8, p.y))
			if said.whole == "1" and i == many - 1:
				img.save_png("%s_%s.png" % [said.out.trim_suffix(".png"), deed])
			img.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(img, Rect2i(Vector2i(mid) - Vector2i(cut, cut) / 2, Vector2i(cut, cut)), Vector2i(i * cut, row * cut))
		if deed == "die":
			await _run(20 * 17)
	sheet.save_png(said.out)
	RenderingServer.render_loop_enabled = true
	quit()


func _run(n: int) -> void:
	for i in n:
		board.world.step()
		board.fx.take(board.world)
		board.play.heard()
		board.look_now()
		board.show_all(1.0, 0.05)
		await process_frame
