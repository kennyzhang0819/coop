extends "res://tools/fx_shot.gd"
## xvfb-run -a -s "-screen 0 1200x675x24" godot --fixed-fps 20 --resolution 1200x675 --path . -s tools/plants_play.gd -- hd=1 map=bell out=<folder> charge|lenses
## The Plants in a running game. charge: Thornblades run at a foe, a picture every fifth of a second. lenses: Dew Lenses fire in the
## midst of an army, in the red owner's colour and then in the blue one's.


func _charge() -> Dictionary:
	board.units.thrifty = false # nobody is left out before the camera gets there
	w.players[0].ups["charge"] = 1
	var foe := put("hulk", 2, 3.4, 0)
	foe.hp_max = 9000.0
	foe.hp = 9000.0
	foe.cds.fill(99.0)
	var men: Array = []
	for i in 3:
		var u: RefCounted = w.spawn("thornblade", 0, mid + Vector2(-4.0, (i - 1) * 1.8))
		men.append(u)
	w._fill_buckets()
	for i in 6: # until they have seen him
		w.step()
	print("    ordered: ", w.command(0, {"c": "order", "units": men.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": foe.pos}}))
	var sheet := Image.create_empty(300 * 4, 225 * 4, false, Image.FORMAT_RGB8)
	var last: Vector2 = men[1].pos
	board.cam.dist = 17.0
	board.cam.look_at_place(last)
	await process_frame
	for f in 16:
		for i in 4:
			w.step()
			board.fx.take(w)
			board.units.show_all(w, 1.0, true, DT)
			board.fx.show_all(w, 1.0, true, DT)
			await process_frame
		var p: AnimationPlayer = board.units.by_id[men[1].id].play
		print("    %.1f s: %s x%.2f, %.2f cells a second" % [(f + 1) * 0.2, p.current_animation, p.speed_scale, last.distance_to(men[1].pos) / 0.2])
		last = men[1].pos
		board.cam.dist = 17.0
		board.cam.look_at_place(men[1].pos + Vector2(0.6, 0))
		RenderingServer.render_loop_enabled = true
		RenderingServer.force_draw(false)
		RenderingServer.render_loop_enabled = false
		var pic := root.get_texture().get_image()
		pic.convert(Image.FORMAT_RGB8)
		var part := pic.get_region(Rect2i(pic.get_size() / 2 - Vector2i(300, 225), Vector2i(600, 450)))
		part.resize(300, 225, Image.INTERPOLATE_LANCZOS)
		sheet.blit_rect(part, Rect2i(0, 0, 300, 225), Vector2i(f % 4 * 300, f / 4 * 225))
	sheet.save_png(out + "/charge_strip.png")
	return {"at": [0.05], "dist": 34.0, "done": 0.0}


func _lenses() -> Dictionary:
	board.units.thrifty = false
	for owner: int in [2, 0]:
		var x := 7.5 - 7.5 * owner
		for i in 3:
			for q: Array in [["dew_lens", 2.4, 2.6], ["thornblade", 1.6, 0.2], ["ironbark", 3.0, 5.2]]:
				put(q[0], owner, x + (i - 1) * q[1], q[2])
			var foe := put("brute" if owner == 0 else "archer", 2 - owner, x + (i - 1) * 2.0, -3.4)
			foe.hp_max = 9000.0
			foe.hp = 9000.0
			foe.cds.fill(99.0)
	w._fill_buckets()
	return {"at": [0.8], "dist": 34.0}
