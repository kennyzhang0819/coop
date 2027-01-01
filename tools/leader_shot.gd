extends SceneTree
## What is a commander's own, in one picture: the Standard and stripes, the pack round its Alphas, a field in a fight. Under xvfb-run, as tools/hud_shot.gd:
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 -s tools/leader_shot.gd -- pack=0 map=moor me=marshal [all_nodes=1] out.png

const WITH := {"marshal": ["archer", "archer", "archer", "sapper", "sapper", "howitzer", "howitzer", "ambulance"], "shepherd": ["wolf", "wolf", "wolf", "wolf", "snapper", "snapper", "rhino", "nurse"],
	"gardener": ["thornblade", "thornblade", "bramble", "bramble", "ironbark", "sporecaller"]}


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	var w: RefCounted = board.world
	var play: Node = board.play
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	play.orders.mouse = Vector2(-50, -50)
	var me: String = w.players[0].commander
	var mid: Vector2 = play.select.middle(play.select.army())
	w.players[0].hero_back = 0
	w.players[0].mate_back = 0
	for i in WITH[me].size():
		var u: RefCounted = w.spawn(WITH[me][i], 0, w.near_free(mid + Vector2.from_angle(i * 2.4) * (1.5 + sqrt(i))))
		if me == "marshal":
			w._stripe(u, 1 + i % 3)
	for i in 14:
		w.spawn("shambler" if i % 3 else "brute", 2, w.near_free(mid + Vector2(9 + i % 3, i * 0.9 - 6)))
	for i in 6:
		w.step()
	for id: int in [w.players[0].hero, w.players[0].mate]:
		if w.unit(id) != null:
			w.put_at(w.unit(id), w.near_free(mid + Vector2(2, 1)))
	w._look()
	var k: String = {"marshal": "p_standard", "shepherd": "p_honey", "gardener": "p_field"}[me]
	w.players[0].power_at[k] = 0
	print(k, ": ", w.command(0, {"c": "power", "k": k, "p": mid}))
	for i in 50:
		w.step()
		board._heard()
		board.units.show_all(w, 1.0, false, 0.05)
		board.fx.show_all(w, 1.0, false, 0.05)
	play.select.put(play.select.army().slice(0, 12))
	play.look(mid)
	for i in 3:
		board.look_now()
		board.units.show_all(w, 1.0, false, 0.05)
		board.fx.show_all(w, 1.0, false, 0.05)
		play._process(0.05)
		await process_frame
	RenderingServer.render_loop_enabled = true
	await process_frame
	await RenderingServer.frame_post_draw
	for a in OS.get_cmdline_user_args():
		if a.ends_with(".png"):
			root.get_texture().get_image().save_png(a)
	quit()
