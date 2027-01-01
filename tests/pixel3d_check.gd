extends SceneTree
## godot --headless --path . -s tests/pixel3d_check.gd
## The pixel style: every kind has its picture and all of its clips, the blocks are where the sim walks, a battle runs with
## no error, everybody dies in some way, and the board changes between the styles while it goes on.
## The controls in this style: tests/controls_check.gd -- style=pixel.

const Defs := preload("res://sim/defs.gd")
const Atlas := preload("res://view/pixel3d/atlas.gd")
const Board := preload("res://view/board3d.gd")
const Views := preload("res://view/pixel3d/views.gd")
const Units := preload("res://view/pixel3d/units.gd")
const Land := preload("res://view/pixel3d/land.gd")
const Batch := preload("res://view/pixel3d/batch.gd")
const Places := preload("res://view/pixel3d/places.gd")
const Brood := preload("res://view/pixel3d/brood.gd")
const FxView := preload("res://view/pixel3d/fx.gd")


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
	Views.open()
	pictures()
	var board: Board = load("res://scenes/main3d.tscn").instantiate()
	board.pixel = true
	root.add_child(board)
	await process_frame
	board.set_process(false)
	for name: String in Land.KINDS:
		if board.name_of != name:
			board.open(name)
		land(board)
	places(board)
	board.open("trains")
	behind(board)
	battle(board)
	board.dress()
	board.pixel = false
	var u: RefCounted = board.world.units[-1]
	board.dress()
	board.units.show_all(board.world, 1.0, true, 0.05)
	ok(not board.units is Units and board.units.by_id.has(u.id), "the other style shows the same game")
	board.pixel = true
	board.dress()
	frame(board)
	ok(board.units is Units and board.units.by_id.has(u.id) and board.cam.get("pitch") != null, "and back")
	var p := board.cam.target
	ok(board.cam.pick(board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))).distance_to(p) < 0.1, "what is clicked is what is meant")
	ok(ears.heard.is_empty(), "no errors %s" % [ears.heard.slice(0, 5)])
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


## Whatever places.gd names is there, finds room, and lies on open land.
func places(board: Board) -> void:
	var marks: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art3d/pixel3d/marks.json"))
	for name: String in Places.STAND:
		board.open(name)
		var g := board.ground
		var look: Dictionary = board.Looks.ALL[name].duplicate()
		look["void"] = Color.BLACK
		var l := Land.new(g, look, name, board.world.map, board.terrain.splat)
		var off := []
		for m: Dictionary in l.marks:
			if g.cell(floori(m.at.x), floori(m.at.y)) == 0 and name + m.k != "moorrunes":
				off.append("%s %s" % [m.k, m.at])
		var unknown: Array = Places.LIE[name].filter(func(q: Array) -> bool: return not marks.has(q[0]) or q[3] >= marks[q[0]].size())
		ok(l.missed.is_empty() and off.is_empty() and unknown.is_empty() and l.marks.size() > 40, "%s: %d things stand and %d marks lie where they should %s %s %s" % [name, Places.STAND[name].size(), l.marks.size(), l.missed, off, unknown])
		ok(not l.covered.is_empty() and l.covered.keys().all(func(c: Vector2i) -> bool: return g.cell(c.x, c.y) != 0), "%s: it knows where one is hidden (%d cells)" % [name, l.covered.size()])
		l.node.free()


## Who stands behind a building shows through it, but nobody shows through another unit; and every pass has its shader.
func behind(board: Board) -> void:
	var w: RefCounted = board.world
	var at := Vector2(w.map.starts[0][0], w.map.starts[0][1]) + Vector2(6, 6)
	var hulk: RefCounted = w.spawn("hulk", 2, at)
	var ours: RefCounted = w.spawn("archer", 0, at + Vector2(0, -1.8))
	frame(board)
	var units: Units = board.units
	var home: RefCounted = w.units.filter(func(u: RefCounted) -> bool: return u.structure and u.owner == 0)[0]
	ok(not units._behind(Vector3(ours.pos.x, 0, ours.pos.y)) and units._behind(Vector3(home.pos.x, 0, home.pos.y - 2.0)) and not units._behind(Vector3(home.pos.x, 0, home.pos.y + 3.0)), "buildings show whom they hide, units do not")
	ok(not Batch.lines and Batch.PLAIN.all(func(q: Array) -> bool: return not q[3].has("PART")) and not units.has_node("crowd"), "no lines in the owner's colour, and nothing is drawn for them")
	board.fx.jolt(board.fx.ground.up(board.cam.target) if board.fx.ground.has_method("up") else Vector3(board.cam.target.x, 0, board.cam.target.y), 1.0)
	frame(board)
	ok(not board.fx.shake and board.cam.h_offset == 0.0 and board.cam.v_offset == 0.0, "the camera does not shake")
	Batch.lines = true
	board.dress()
	frame(board)
	units = board.units
	ok(units.has_node("crowd"), "and with lines there is the picture of all bodies")
	Batch.lines = false
	board.dress()
	var bodies := Batch.LIVE.filter(func(q: Array) -> bool: return q[3].get("PART", 0) == 1)
	var lines := Batch.LIVE.filter(func(q: Array) -> bool: return q[3].get("PART", 0) > 1)
	ok(bodies.size() == 2 and lines.size() == 2 and bodies.all(func(b: Array) -> bool: return lines.all(func(l: Array) -> bool: return l[1] > b[1] and l[2].begins_with("read, compare"))), "lines are drawn after all bodies, and ask what is there")
	for u: RefCounted in [hulk, ours]:
		w.hurt(u, 99999.0)


func pictures() -> void:
	var index: Image = Atlas.image("index", Image.FORMAT_RG8)
	var size := index.get_size()
	var empty := {}
	var clips := 0
	var bare := []
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		if d.has("resource"):
			continue
		if not Atlas.sheets.has(Atlas.sheet(d)):
			bare.append(k)
			continue
		for view: String in ["side"] + Views.index.get(d.art, {}).keys():
			if view != "side" and not Views.ours(d.art, view) or not Atlas.sheets.has(Views.sheet(d.art, d.scale, view)):
				continue
			var s := Views.sheet(d.art, d.scale, view)
			var all := Views.clips(d.art, d.pre, view)
			for c: String in all: # all that can be asked for is there
				for a: Array in ([] if c == "turns" else [all.set] if c == "set" else all[c]):
					clips += 1
					for i in range(a[0], a[0] + a[1]) if not a.is_empty() else []:
						_empty(empty, index, size, "%s %s %d" % [s, c, i], Atlas.sheets[s][i])
		var fall := Views.death(d.art) if d.scale == 1.0 else []
		for i in (fall[2] if not fall.is_empty() else 0):
			_empty(empty, index, size, "%s fall %d" % [k, i], Atlas.sheets[fall[0]][fall[1] + i])
	for k: String in ["hive_egg", "pod", "maggot"]:
		_empty(empty, index, size, k, Brood._pic(k, "walk", 0))
	for tone: String in FxView.DRAWN:
		for s: String in ["boom_s", "boom_m", "boom_l"]:
			var row: int = Atlas.fx[s].names.find(FxView.DRAWN[tone])
			_empty(empty, index, size, "%s %s" % [s, tone], Atlas.sheets["fx/" + s][row * int(Atlas.fx[s].frames) + 1])
	ok(empty.is_empty(), "%d clips, no frame of them empty %s" % [clips, empty.keys().slice(0, 5)])
	ok(bare.is_empty(), "%d units and buildings at their size %s" % [Defs.UNITS.size(), bare])
	ok(size.x * size.y * 3 < 64e6, "the atlas takes %d MB" % (size.x * size.y * 3 / 1000000))


func _empty(out: Dictionary, index: Image, size: Vector2i, name: String, f: Array) -> void:
	if f[2] <= 0.0 or f[0] + f[2] > size.x or f[1] + f[3] > size.y:
		out[name] = true
		return
	var mid := index.get_region(Rect2i(f[0], f[1], f[2], f[3])).get_data()
	if mid.count(0) + mid.count(120) == mid.size(): # no colour, no slope
		out[name] = true


func land(board: Board) -> void:
	var g := board.ground
	var l := Land.new(g, {"seed": 1}, board.name_of, board.world.map, board.terrain.splat, true)
	var off := 0
	for y in g.size.y:
		for x in g.size.x:
			if g.cell(x, y) != 0:
				for q: Vector2 in [Vector2(0.25, 0.25), Vector2(0.75, 0.75)]:
					var p := Vector2(x, y) + q
					off += 1 if absf(l.height(p) - g.height_at(p)) > 0.01 else 0
	ok(off == 0, "%s: blocks lie where one walks (%d off)" % [board.name_of, off])


func frame(board: Board) -> void:
	board.units.show_all(board.world, 0.5, true, 0.05)
	board.fx.show_all(board.world, 0.5, true, 0.05)


func battle(board: Board) -> void:
	var w := board.world
	var kinds := Defs.UNITS.keys().filter(func(k: String) -> bool: return not Defs.UNITS[k].has("resource"))
	var all: Array = []
	for i in kinds.size(): # everybody there is, once, and then their end
		all.append(w.spawn(kinds[i], i % 3, Vector2(20 + i % 14 * 5, 20 + i / 14 * 5)))
	for i in 12:
		w.step()
		board._heard()
		frame(board)
	ok(all.all(func(u: RefCounted) -> bool: return w.unit(u.id) == null or board.units.by_id.has(u.id) and board.units.by_id[u.id].f[2] > 0.0), "%d kinds stand on the board" % all.size())
	for u: RefCounted in all:
		if w.unit(u.id) != null:
			w.hurt(u, 99999.0)
	w.step()
	board._heard()
	frame(board)
	var ways := {}
	for d: Dictionary in board.units._fallen:
		ways[d.how] = true
	ok(ways.size() == 6, "and end in %d ways %s" % [ways.size(), ways.keys()])
	board.open("trains")
	w = board.world
	var stress := Board.Stress.new(board, 200)
	board.add_child(stress)
	var clips := {}
	var took := 0
	var most := 0
	for i in 160:
		w.step()
		board._heard()
		var t := Time.get_ticks_usec()
		board.units.show_all(w, 0.5, true, 0.05)
		var t2 := Time.get_ticks_usec()
		board.fx.show_all(w, 0.5, true, 0.05)
		took += Time.get_ticks_usec() - t
		most = maxi(most, board.units.count)
		for id: int in board.units.by_id:
			var o: Dictionary = board.units.by_id[id]
			if o.get("kind", "") in ["archer", "thornblade", "wolf"]:
				var at: int = o.frames.find(o.f)
				for c: String in ["idle", "walk", "wind", "hit"]:
					for q: Array in o.clips[c]:
						if not q.is_empty() and at >= q[0] and at < q[0] + q[1]:
							clips[c] = true
		if i % 20 == 0:
			stress.fill()
	stress.free()
	ok(most > 220, "200 fight in sprites: %d drawn, %.1f ms a frame for units and effects" % [most, took / 160000.0])
	ok(clips.size() == 4, "their clips follow the fight %s" % [clips.keys()])
	for i in 130:
		w.step()
		board._heard()
		frame(board)
	ok(board.units.batch.n < Units.MANY, "nothing piles up")
