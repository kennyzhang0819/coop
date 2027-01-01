extends SceneTree
## What effects cost: a hundred on each side, and four spells or powers a second on top, each of them in turn.
## godot --headless --path . -s tools/fx_bench.gd -- map=moor [spells=0]. CPU only; draws and triangles: run it under xvfb with look=1.

const Defs := preload("res://sim/defs.gd")
const MID := Vector2(68.5, 51.5)
const KINDS: Array[String] = ["archer", "wolf", "thornblade", "quillback", "howitzer", "ironbark", "rhino", "bramble", "bat", "flamer", "slinger", "dew_lens"]


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	RenderingServer.render_loop_enabled = false
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	board.cam.look_at_place(MID)
	var w: RefCounted = board.world
	var casters := {}
	for k: String in Defs.UNITS:
		for a: String in Defs.UNITS[k].abilities:
			if not casters.has(a) and not Defs.ABILITIES[a].has("to") and not Defs.ABILITIES[a].has("grow") and not a in ["load", "unload", "merge", "tumor", "tumor_spread", "jump"]:
				casters[a] = k
	var all: Array = casters.keys() + (Defs.POWERS.keys() if not "powers=0" in args else [])
	if "spells=0" in args:
		all.clear()
	var took := [0.0, 0.0, 0.0]
	var every: Array[float] = []
	var draws := 0
	var tris := 0
	var looks := 0
	var n := 1000
	for i in n:
		if i % 40 == 0:
			_fill(w)
		if i % 5 == 0 and not all.is_empty():
			_spell(w, all[i / 5 % all.size()], casters)
		w.step()
		var t0 := Time.get_ticks_usec()
		board.fx.take(w)
		var t1 := Time.get_ticks_usec()
		board.units.show_all(w, 0.5, true, 0.025)
		var t2 := Time.get_ticks_usec()
		board.fx.show_all(w, 0.5, true, 0.025)
		var t3 := Time.get_ticks_usec()
		board.units.show_all(w, 1.0, true, 0.025)
		var t4 := Time.get_ticks_usec()
		board.fx.show_all(w, 1.0, true, 0.025)
		var t5 := Time.get_ticks_usec()
		took[0] += (t1 - t0) / 1000.0 / n
		took[1] += (t3 - t2) / 1000.0 / n
		took[2] += (t5 - t4) / 1000.0 / n
		every.append((t1 - t0 + t3 - t2) / 1000.0)
		if i % 100 == 0:
			await process_frame
		if "look=1" in args and i % 250 == 249:
			for shown: bool in [true, false]:
				board.fx.visible = shown
				RenderingServer.render_loop_enabled = true
				RenderingServer.force_draw(false)
				RenderingServer.force_draw(false)
				RenderingServer.render_loop_enabled = false
				var sign_ := 1 if shown else -1
				draws += sign_ * board.draws(root.get_viewport_rid())
				tris += sign_ * RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
			board.fx.visible = true
			looks += 1
	every.sort()
	print("a tick's events %.2f ms, its first frame %.2f, the next %.2f; events and frame: 95%% under %.1f, worst %.1f" % [took[0], took[1], took[2], every[int(n * 0.95)], every[-1]])
	if looks > 0:
		print("effects: %d draws, %d triangles" % [draws / looks, tris / looks])
	quit()


func _spell(w: RefCounted, a: String, casters: Dictionary) -> void:
	w.sees.fill(255)
	var at := MID + Vector2.from_angle(w.tick * 1.7) * 4.0
	if not casters.has(a):
		w.players[0].c = w.players[0].c.duplicate(true)
		w.players[0].c.powers = [a]
		w.players[0].power_at[a] = 0
		w.power(0, a, at)
		return
	var ab: Dictionary = Defs.ABILITIES[a]
	var u: RefCounted = w.spawn(casters[a], 0, MID + Vector2(-8, 0).rotated(w.tick * 0.9) * 0.6)
	u.energy = 200.0
	u.dies = w.tick + 200
	w._fill_buckets()
	var t: RefCounted = null
	if ab.get("aim", "point") != "point":
		for o: RefCounted in w.units:
			if o != u and o.hp > 0.0 and w.good_target(u, a, o):
				t = o
				at = o.pos
				break
		if t == null:
			return
	w.begin_cast(u, a, at, t)


func _fill(w: RefCounted) -> void:
	for side in 2:
		var ids: Array = []
		for u: RefCounted in w.units:
			if u.owner == side * 2 and not u.structure and not u.d.has("worker"):
				ids.append(u.id)
		for i in range(ids.size(), 100):
			ids.append(w.spawn(KINDS[i % 12], side * 2, w.near_free(MID + Vector2((side * 2 - 1) * (10.0 + i / 14 % 4 * 1.5), (i % 14 - 6.5) * 1.3))).id)
		w.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": MID}})
