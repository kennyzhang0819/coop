extends SceneTree
## Everything of a commander in his colours on a real map (docs/schemes.md): xvfb-run -a -s "-screen 0 1920x1080x24" godot --path .
## --resolution 1920x1080 -s tools/scheme_shot.gd -- pack=0 map=moor of=hunger out=<folder> [near=6: also each from near] [dist=34] [old=1: without the scheme]
## [only=wolf,rhino] [at=58,66] [hand=<folder>: bodies from elsewhere]. Writes <map>.png as the game sees it, <map>_<art>.png from near.

const Hd := preload("res://view/hd.gd")
const Defs := preload("res://sim/defs.gd")
const TRY := {"id": "try", "first": Color("17131A"), "second": Color("E01B24"), "light": Color("FF8A5C")} # while nobody has one
const ARMY := ["wolf", "wolf", "wolf", "wolf", "wolf", "snapper", "snapper", "quillback", "quillback", "quillback", "croc", "croc", "rhino", "pack_alpha"]
const HOUSES := ["great_den", "kennel", "bone_altar", "bile_pump", "gnawer"]


func _init() -> void:
	var said := {"out": "/tmp", "at": "", "near": "", "map": "moor", "dist": "", "of": "", "old": "0", "only": "", "hand": ""}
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
	var ground: RefCounted = board.units.ground
	var mid: Vector2 = Vector2(float(said.at.get_slice(",", 0)), float(said.at.get_slice(",", 1))) if said.at != "" else Vector2(w.size) * 0.5
	for u: RefCounted in w.units.duplicate():
		if u.pos.distance_to(mid) < 40.0 and not u.d.has("resource"):
			w.gone(u)
	if said.at == "":
		mid = _clear(w, ground, mid)
		print("at ", mid)
	w.step()
	if said.hand != "":
		Hd.drafts = said.hand.trim_suffix("/") + "/"
	var scheme: Dictionary = {} if said.old == "1" else Hd.Schemes.of({"scheme": said.of}) if said.of != "" else TRY
	var stands := {}
	var put := func(art: String, at: Vector2, turn: float) -> void:
		if said.hand != "" and Hd.has("hunger_alpha") and art == "pack_alpha":
			art = "hunger_alpha"
		var n := Hd.make(art, board.units.Dyes.owner(0), 1.0, scheme)
		board.add_child(n)
		n.position = Vector3(at.x, ground.height_at(at), at.y)
		n.rotation.y = deg_to_rad(turn)
		var p: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
		p.play("idle")
		p.seek(0.3 * (stands.size() % 5), true)
		p.pause()
		stands[art] = at
	var spots: Array[Vector2] = [Vector2(4.6, 1.2), Vector2(4.0, 2.9), Vector2(2.6, 4.1), Vector2(0.9, 4.6), Vector2(-0.9, 4.5), Vector2(3.0, 2.2), Vector2(1.4, 2.9), Vector2(-3.2, 2.0), Vector2(-2.6, 3.5), Vector2(-4.4, 0.9), Vector2(5.0, -0.8), Vector2(-4.8, -0.9), Vector2(-1.0, 1.9), Vector2(1.9, 0.5)]
	for i in ARMY.size():
		if said.only == "" or ARMY[i] in said.only.split(","):
			put.call(ARMY[i], mid + spots[i] * 1.15, -48.0 - 9.0 * sin(i * 2.3))
	var homes: Array[Vector2] = [Vector2(0, -4.6), Vector2(-6.2, -4.2), Vector2(6.0, -4.4), Vector2(-9.6, -2.4), Vector2(9.2, -2.6)]
	for i in HOUSES.size():
		if said.only == "" or HOUSES[i] in said.only.split(","):
			put.call(HOUSES[i], mid + homes[i], 0.0)
	board.cam.loose = true
	RenderingServer.render_loop_enabled = true # the land comes out of the dark
	for i in 50:
		board.units.show_all(w, 1.0, true, 0.05)
		board._process(0.05)
		await process_frame
	RenderingServer.render_loop_enabled = false
	var shots := [["", mid + Vector2(0, -0.4), board.cam.dist if said.dist == "" else float(said.dist)]]
	if said.near != "":
		for art: String in stands:
			var house: bool = art in HOUSES
			shots.append(["_" + art, stands[art] + Vector2(0, -0.3), float(said.near) * (2.2 if art == "great_den" else 1.5 if house else 1.3 if art in ["rhino", "croc", "pack_alpha", "hunger_alpha"] else 1.0)])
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
func _clear(w: RefCounted, ground: RefCounted, from: Vector2) -> Vector2:
	for r in 40:
		for a in 24:
			var at := from + Vector2.from_angle(TAU * a / 24.0) * r * 1.5
			var h: float = ground.height_at(at)
			var ok := h > -0.2
			for x in range(-11, 12):
				for y in range(-7, 7):
					var c := at + Vector2(x, y)
					ok = ok and w.free_at(c) and absf(ground.height_at(c) - h) < 0.12
			if ok:
				return at
	return from
