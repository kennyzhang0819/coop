extends SceneTree
## Units in the colours of a commander beside each other on a real map (docs/schemes.md): xvfb-run -a -s "-screen 0 1920x1080x24" godot --path .
## --resolution 1920x1080 -s tools/scheme_shot.gd -- pack=0 map=moor masks=<folder> hand=<folder> out=<folder> [at=58,66] [near=5] [swap=1: each in the colours of the other]
## Writes <map>.png as the game sees it and <map>_<unit>_<0 to 3>.png of each from near. From left: now, A bare, A with variation
## and marks, B if there is one.

const Hd := preload("res://view/hd.gd")
const Schemes := preload("res://view/schemes.gd")
const GOLD := Color("e0a82e")
const ARMY := [["wolf", "hunger", "wolf_hunger"], ["mothling", "regard", "mothling_regard"]]
const APART := 2.1


func _init() -> void:
	var said := {"masks": "", "hand": "", "out": "/tmp", "at": "", "near": "9", "tone": "1", "map": "moor", "dist": "", "swap": "0"}
	for a in OS.get_cmdline_user_args():
		if said.has(a.get_slice("=", 0)):
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	var w: RefCounted = board.world
	w.knows.fill(255)
	w.sees.fill(255)
	var mid: Vector2 = Vector2(float(said.at.get_slice(",", 0)), float(said.at.get_slice(",", 1))) if said.at != "" else Vector2(w.size) * 0.5
	for u: RefCounted in w.units.duplicate():
		if u.pos.distance_to(mid) < 24.0 and not u.d.has("resource"):
			w.gone(u)
	if said.at == "":
		mid = _clear(w, board, mid)
		print("at ", mid)
	w.step()
	var stands := []
	for row in ARMY.size():
		var art: String = ARMY[row][0]
		var s: Dictionary = Schemes.OF[ARMY[1 - row if said.swap == "1" else row][1]]
		var masks := [ImageTexture.create_from_image(_mips(said.masks + "/" + art + "_s.png")), ImageTexture.create_from_image(_mips(said.masks + "/" + art + "_marked_s.png"))]
		for i in 4:
			Hd.drafts = said.hand.trim_suffix("/") + "/" if said.hand != "" else ""
			if i == 3 and not Hd.has(ARMY[row][2]):
				continue
			var n := Hd.make(ARMY[row][2] if i == 3 else art, s.light if i == 3 else GOLD)
			if i in [1, 2]:
				Schemes.wear(n, masks[i - 1], s, s.light, 0.0 if i == 1 else 1.0, float(said.tone))
			var at := mid + Vector2((i - 1.5) * APART, (row - 0.5) * APART * 1.15)
			board.add_child(n)
			n.position = Vector3(at.x, board.units.ground.height_at(at), at.y)
			n.rotation.y = deg_to_rad(-38)
			stands.append(["_%s_%d" % [art, i], at])
			var p: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
			p.play("idle")
			p.seek(0.0, true)
			p.pause()
	board.cam.loose = true
	RenderingServer.render_loop_enabled = true # the land comes out of the dark
	for i in 50:
		board.units.show_all(w, 1.0, true, 0.05)
		board._process(0.05)
		await process_frame
	RenderingServer.render_loop_enabled = false
	var shots := [["", mid, board.cam.dist if said.dist == "" else float(said.dist)]]
	for x: Array in stands:
		shots.append([x[0], x[1], float(said.near)])
	for shot: Array in shots:
		board.cam.dist = shot[2]
		board.cam.want = shot[2]
		board.cam.look_at_place(shot[1])
		board.look_now()
		for i in 3:
			board.cam._process(0.0)
			board.units.show_all(w, 1.0, true, 0.05)
			await process_frame
		RenderingServer.render_loop_enabled = true
		RenderingServer.force_draw(false)
		RenderingServer.force_draw(false)
		RenderingServer.render_loop_enabled = false
		root.get_texture().get_image().save_png("%s/%s%s.png" % [said.out, said.map, shot[0]])
	quit()


## The nearest place with level ground and nothing on it.
func _clear(w: RefCounted, board: Node, from: Vector2) -> Vector2:
	for r in 40:
		for a in 24:
			var at := from + Vector2.from_angle(TAU * a / 24.0) * r * 1.5
			var h: float = board.units.ground.height_at(at)
			var ok := h > -0.2
			for x in range(-6, 7):
				for y in range(-4, 5):
					var c := at + Vector2(x, y)
					ok = ok and w.free_at(c) and absf(board.units.ground.height_at(c) - h) < 0.12
			if ok:
				return at
	return from


func _mips(path: String) -> Image:
	var i := Image.load_from_file(path)
	i.generate_mipmaps()
	return i
