extends SceneTree
## Two armies of thirty and six spells among them, as frames for ffmpeg: xvfb-run -a -s "-screen 0 960x540x24" godot --resolution 960x540 --path .
## -s tools/spell_fight.gd -- pack=0 map=moor out=<folder> [from=0 to=180] [every=1]. A tick a frame; those before `from` are played, not drawn,
## so that several can share the work.

const AT := Vector2(68.5, 51.5)
const OURS: Array[String] = ["archer", "archer", "thornblade", "sapper", "dew_lens", "rhino", "archer", "sun_reed", "thornblade", "howitzer"]
const THEIRS: Array[String] = ["shambler", "shambler", "runner", "brute", "slinger", "shambler", "ghoul", "shambler", "runner", "hulk"]
# second, who, what, where he stands and where it goes, from the middle
const SPELLS := [[1.2, "sporecaller", "storm", [-6, -1], [3.0, -1.5]], [2.4, "pack_alpha", "leap", [-6.5, 2.5], [2.0, 2.0]], [3.6, "canopy_ark", "timewarp", [-7, -3], [3.5, 0.5]], [4.6, "snapvine", "stasis", [-6, 3], [1.5, 1.5]],
	[5.2, "cruiser", "yamato", [-7.5, -4], []], [6.4, "sporecaller", "storm", [-5, 1], [4.5, 1.5]], [7.2, "", "p_sunstrike", [], [4.0, 0.0]]]


func _init() -> void:
	var said := {"out": "/tmp/fight", "from": "0", "to": "180", "every": "1"}
	for a in OS.get_cmdline_user_args():
		if said.has(a.get_slice("=", 0)):
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	var w: RefCounted = board.world
	for u: RefCounted in w.units:
		if not u.structure and u.owner != 3:
			u.hp = 0.0
			u.tag = "dead"
	w.knows.fill(255)
	w.step()
	board.look_now()
	board.look_now()
	for side in 2:
		var ids: Array = []
		for i in 30:
			var u: RefCounted = w.spawn((OURS if side == 0 else THEIRS)[i % 10], side * 2, w.near_free(AT + Vector2((side * 2 - 1) * (4.0 + i / 7 * 1.7), (i % 7 - 3.0) * 1.5)))
			u.born = -100
			u.hp_max *= 2.5
			u.hp = u.hp_max
			ids.append(u.id)
		w.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": AT}})
	board.cam.dist = 30.0
	board.cam.look_at_place(AT + Vector2(0.5, 0))
	DirAccess.make_dir_recursive_absolute(said.out)
	for i in int(said.to):
		w.sees.fill(255)
		for q: Array in SPELLS:
			if int(q[0] * 20.0) == i:
				_cast(w, q)
		w.step()
		board.fx.take(w)
		for part: float in [0.5, 1.0]:
			board.units.show_all(w, part, true, 0.025)
			board.fx.show_all(w, part, true, 0.025)
		await process_frame
		if i >= int(said.from) and i % int(said.every) == 0:
			RenderingServer.render_loop_enabled = true
			RenderingServer.force_draw(false)
			RenderingServer.render_loop_enabled = false
			root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [said.out, i], 0.94)
	quit()


func _cast(w: RefCounted, q: Array) -> void:
	if q[1] == "":
		w.players[0].c = w.players[0].c.duplicate(true)
		w.players[0].c.powers.append(q[2])
		w.players[0].power_at[q[2]] = 0
		w.power(0, q[2], AT + Vector2(q[4][0], q[4][1]))
		return
	var u: RefCounted = w.spawn(q[1], 0, AT + Vector2(q[3][0], q[3][1]))
	u.energy = 200.0
	w._fill_buckets()
	w._look()
	w.sees.fill(255)
	var t: RefCounted = null
	if q[4].is_empty():
		for o: RefCounted in w.units:
			if o.owner == 2 and o.kind == "hulk" and o.hp > 0.0:
				t = o
	if t != null or not q[4].is_empty():
		w.begin_cast(u, q[2], t.pos if t != null else AT + Vector2(q[4][0], q[4][1]), t)
