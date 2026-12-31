extends SceneTree
## godot --headless --path . -s tests/pixel3d_check.gd
## The pixel looks: every kind has its picture and all of its clips, the blocks are where the sim walks, and a battle
## runs in all three looks with no error.

const Defs := preload("res://sim/defs.gd")
const Atlas := preload("res://view/pixel3d/atlas.gd")
const Board := preload("res://view/pixel3d/board.gd")
const Sprites := preload("res://view/pixel3d/sprites.gd")


class Ears extends Logger:
	var heard: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _notify: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type != Logger.ERROR_TYPE_WARNING:
			heard.append("%s:%d %s %s" % [file, line, code, rationale])


var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var ears := Ears.new()
	OS.add_logger(ears)
	Defs.load_all()
	Atlas.open()
	pictures()
	var board: Board = load("res://scenes/pixel3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.clock.take(null) # ticks are ours
	for name: String in ["trains", "nights", "bell"]:
		if board.name_of != name:
			board.open(name)
		land(board)
	frames(board)
	battle(board)
	ok(ears.heard.is_empty(), "no errors %s" % [ears.heard.slice(0, 5)])
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func pictures() -> void:
	var color := Atlas.color.get_image()
	var size := color.get_size()
	var missing := []
	var clips := 0
	var empty := []
	for k: String in Atlas.info:
		var named := Atlas.sheets.keys().filter(func(s: String) -> bool: return s.get_slice("*", 0) == k)
		if named.is_empty():
			missing.append(k)
		for s: String in named:
			for c: String in Atlas.info[k].anims:
				clips += 1
				var a: Array = Atlas.info[k].anims[c]
				for i in range(int(a[0]), int(a[0]) + int(a[1])):
					var f: Array = Atlas.sheets[s][i] if i < Atlas.sheets[s].size() else [0, 0, 0, 0, 0, 0]
					if f[2] <= 0.0 or f[0] + f[2] > size.x or f[1] + f[3] > size.y or color.get_region(Rect2i(f[0], f[1], f[2], f[3])).get_used_rect().size == Vector2i.ZERO:
						empty.append("%s %s %d" % [s, c, i])
	ok(missing.is_empty(), "%d kinds have pictures %s" % [Atlas.info.size(), missing])
	ok(empty.is_empty(), "%d clips, no frame of them empty %s" % [clips, empty.slice(0, 5)])
	var bare := []
	var mute := []
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		if not d.has("resource") and not Atlas.sheets.has(Atlas.sheet(d)):
			bare.append(k)
		for w: Dictionary in d.w:
			var q: PackedStringArray = w.fx.split("/")
			if q[0] in ["p", "s", "m"] and not Atlas.sheets.has("fx/" + q[1]):
				mute.append(w.fx)
	ok(bare.is_empty(), "%d units and buildings at their size %s" % [Defs.UNITS.size(), bare])
	ok(mute.is_empty(), "every shot and blow has a picture %s" % [mute])


func land(board: Board) -> void:
	var g := board.ground
	var off := 0
	for y in g.size.y:
		for x in g.size.x:
			if g.cell(x, y) != 0:
				for q: Vector2 in [Vector2(0.25, 0.25), Vector2(0.75, 0.75)]:
					var p := Vector2(x, y) + q
					off += 1 if absf(board.pixel_land.height(p) - g.height_at(p)) > 0.01 else 0
	ok(off == 0 and board.pixel_land.tris > 20000 and board.pixel_land.props > 300, "%s: blocks lie where one walks (%d off), %d triangles, %d props" % [board.name_of, off, board.pixel_land.tris, board.pixel_land.props])


func frames(board: Board) -> void:
	var w := board.world
	var bad_ones := []
	var u: RefCounted = w.spawn("archer", 0, w.near_free(Vector2(w.map.starts[0][0], w.map.starts[0][1]) + Vector2(4, 4)))
	for k: String in Defs.UNITS:
		if Defs.UNITS[k].has("resource"):
			continue
		w._wear(u, k)
		var o := {"left": false, "gone": 0.0, "set": -99.0, "pack": false, "cd": INF, "ready": 0.0}
		board.sprites._wear(o, u)
		for way in 8:
			u.face = way * TAU / 8.0
			for t in 40:
				u.moving = t % 2 == 0
				u.tgt = 1 if t % 3 == 0 else 0
				u.fire_tick = 100
				o.gone = t * 0.3
				if u.cds.size() > 0:
					u.cds[0] = (40 - t) / 20.0
				o.set = 100.0 if way == 3 else -99.0
				if board.sprites._frame(u, o, 100.0 + t)[2] <= 0.0:
					bad_ones.append(k)
	w._wear(u, "archer")
	u.fire_tick = -999
	u.tgt = 0
	ok(bad_ones.is_empty(), "everybody stands, walks, strikes and folds %s" % [bad_ones.slice(0, 5)])


func battle(board: Board) -> void:
	var clips := {}
	var stress := Board.Stress.new(board, 200)
	board.add_child(stress)
	var took := 0
	var most := 0
	var fx := 0
	for i in 160:
		board.world.step()
		board.sprites.hear(board.world)
		var t := Time.get_ticks_usec()
		board.draw(0.5, 0.05)
		took += Time.get_ticks_usec() - t
		most = maxi(most, board.sprites.count)
		for u: RefCounted in board.world.units:
			if u.kind in ["archer", "thornblade", "wolf"] and board.sprites.by_id.has(u.id):
				var o: Dictionary = board.sprites.by_id[u.id]
				var at: int = o.frames.find(board.sprites._frame(u, o, board.world.tick + 0.5))
				for c: String in ["idle", "walk", "wind", "hit"]:
					for q: Array in o.clips[c]:
						if not q.is_empty() and at >= q[0] and at < q[0] + q[1]:
							clips[c] = true
		fx = maxi(fx, board.sprites._fx.size())
		if i % 20 == 0:
			stress.fill()
	ok(most > 250 and fx > 5, "200 fight in sprites: %d drawn, %d effects at once, %.1f ms a frame to place them" % [most, fx, took / 160000.0])
	ok(clips.size() == 4, "their clips follow the fight %s" % [clips.keys()])
	for l: String in ["b", "c", "a", "b", "a"]:
		board.show_look(l)
		for i in 6:
			board.world.step()
			board.sprites.hear(board.world)
			board.draw(0.5, 0.05)
	ok(board.look == "a" and board.sprites.count > 200, "looks change while they fight")
	ok(root.msaa_3d == Viewport.MSAA_4X and root.scaling_3d_scale == 1.0, "sprites are drawn at the full size of the screen")
	var p := board.cam_a.target
	ok(board.cam_a.pick(board.cam_a.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))).distance_to(p) < 0.1, "what is clicked is what is meant")
	stress.free()
