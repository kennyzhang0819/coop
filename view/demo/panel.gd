extends CanvasLayer
## The demo's own small menu at the left, its messages, and the names on parade.

const Lines := preload("res://view/pixel3d/batch.gd")
const Kit := preload("res://view/hud_kit.gd")
const Stage := preload("res://view/demo/stage.gd")
const Roster := preload("res://view/demo/roster.gd")
const WIDE := 250.0
const LINE := 21.0

var board: Node3D
var spots: Array = [] # {r, id, act}
var box := Rect2()
var mouse := Vector2.ZERO
var held := ""
var open := true
var units_open := false
var side := 0 # for whom units are placed
var said := ""
var fps := 0.0
var frame := 0.0 # ms
var gpu := 0.0

var _face := Control.new()
var _said_t := 0.0
var _all := true
var _sum := [0.0, 0, 0.0]
var _s := 1.0
var _u := 1.0


func _init(b: Node3D) -> void:
	board = b
	layer = 6
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	_face.draw.connect(_draw_all)
	add_child(_face)


func say(s: String) -> void:
	said = s
	_said_t = 4.0


func shown(on: bool) -> void:
	_all = on
	if not on:
		say("F9 brings it back")


func visible_now() -> bool:
	return _all


func px(v: float) -> float:
	return roundf(v * _s)


func f(v: float) -> int:
	return maxi(10, roundi(v * _s))


## Called each frame with its length.
func note(real: float) -> void:
	_said_t -= real
	_sum[0] += real
	_sum[1] += 1
	_sum[2] += RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
	if _sum[0] >= 0.5:
		frame = _sum[0] * 1000.0 / _sum[1]
		fps = _sum[1] / _sum[0]
		gpu = _sum[2] / _sum[1]
		_sum = [0.0, 0, 0.0]
	_face.queue_redraw()


func press(p: Vector2, down: bool) -> void:
	var s := _spot(p)
	if down:
		held = s.get("id", "-")
		return
	var was := held
	held = ""
	if s.get("id", "") == was:
		s.act.call()


func _spot(p: Vector2) -> Dictionary:
	for s: Dictionary in spots:
		if s.r.has_point(p):
			return s
	return {}


# --- what is on it ---

func _step(list: Array, now: Variant, by: int) -> Variant:
	return list[posmod(list.find(now) + by, list.size())]


## A name between two arrows.
func _turner(id: String, text: String, list: Array, now: Variant, set_: Callable) -> Array:
	return [[id + "<", "<", func() -> void: set_.call(_step(list, now, -1)), false], [id, text, func() -> void: set_.call(_step(list, now, 1)), false], [id + ">", ">", func() -> void: set_.call(_step(list, now, 1)), false]]


func _rows() -> Array:
	var b := board
	var st: RefCounted = b.stage
	var out: Array = []
	var row := func(title: String, all: Array) -> void: out.append([title, all])
	var lacks: Array = [] if "smooth" in b.styles() else [["no_smooth", b.STYLE_NAMES.smooth, func() -> void: say("%s has no Smooth: its land is only made in HD and Pixel" % b.name_of.capitalize()), false]]
	row.call("Style", b.styles().map(func(s: String) -> Array: return ["style_" + s, b.STYLE_NAMES[s], func() -> void: b.show_style(s), b.style == s]) + lacks)
	if b.style == "pixel":
		row.call("", [["lines", "Coloured lines", _turn_lines, Lines.lines]])
	row.call("Map", b.maps().map(func(m: String) -> Array: return ["map_" + m, m.capitalize(), func() -> void: b.open(m), b.name_of == m]))
	row.call("Scene", Stage.SCENES.slice(0, 3).map(func(s: String) -> Array: return ["scene_" + s, Stage.TITLES[s], func() -> void: b.set_scene(s), st.scene == s]))
	row.call("", Stage.SCENES.slice(3).map(func(s: String) -> Array: return ["scene_" + s, Stage.TITLES[s], func() -> void: b.set_scene(s), st.scene == s]) + [["again", "Again  F4", b.restart, false]])
	var name := func(k: String) -> String: return Roster.name_of(k, st.Defs)
	match st.scene:
		"battle":
			row.call("Ours", _turner("one", Roster.NAMES[st.one], Roster.FACTIONS, st.one, _set_one))
			row.call("Theirs", _turner("two", Roster.NAMES[st.two], Roster.FACTIONS, st.two, _set_two))
			if st.places().size() > 1:
				row.call("Where", _turner("place", st.place, st.places(), st.place, func(k: String) -> void: st.place = k; b.restart(); b.show_scene()))
			row.call("Units", Stage.SIZES.map(func(n: int) -> Array: return ["many%d" % n, str(n), func() -> void: _set_many(n), st.many == n]))
			row.call("", [["endless", "Endless", func() -> void: st.endless = true, st.endless], ["once", "Once", func() -> void: st.endless = false, not st.endless]])
		"base", "march", "parade":
			var list: Array = Roster.FACTIONS if st.scene != "base" else Roster.BASE.keys()
			row.call("Who", _turner("one", Roster.NAMES[st.one], list, st.one, _set_one_look))
			if st.scene == "march":
				row.call("", [["follow", "Follow", func() -> void: b.follow = not b.follow; b._followed = Vector2.INF, b.follow]])
			elif st.scene == "parade":
				row.call("", [["near", "Near", func() -> void: b.view_at(st.mid, 9.0), false], ["game", "Game", func() -> void: b.view_at(st.mid, 17.0), false], ["whole", "All", b.show_scene, false], ["turning", "Turn", func() -> void: st.turning = not st.turning, st.turning]])
		"range":
			row.call("Shoots", _turner("shooter", name.call(st.shooter), Roster.all(), st.shooter, func(k: String) -> void: st.shooter = k; b.restart()))
			row.call("At", _turner("target", name.call(st.target), Roster.all(), st.target, func(k: String) -> void: st.target = k; b.restart()))
			row.call("", [1, 3, 5].map(func(n: int) -> Array: return ["shooters%d" % n, "%d" % n, func() -> void: st.shooters = n; b.restart(), st.shooters == n]) + [["lasting", "Lasts", func() -> void: st.lasting = not st.lasting; b.restart(), st.lasting]])
	row.call("Place", [["units", "Units", func() -> void: units_open = not units_open; b.placing = {}, units_open], ["clear", "Clear all", b.clear, false]])
	if units_open:
		row.call("For", [["side0", "Us", func() -> void: _set_side(0), side == 0], ["side2", "Them", func() -> void: _set_side(2), side == 2]])
		for k: String in Roster.FACTIONS:
			out.append(["#", Roster.KINDS[k]])
	row.call("Time", [["freeze", "Stop", func() -> void: b.frozen = not b.frozen, b.frozen], ["s25", "1/4", func() -> void: b.set_speed(0.25), b.speed == 0.25 and not b.frozen], ["s50", "1/2", func() -> void: b.set_speed(0.5), b.speed == 0.5 and not b.frozen], ["s100", "1", func() -> void: b.set_speed(1.0), b.speed == 1.0 and not b.frozen]])
	row.call("Camera", [["eye", "Free  F8", func() -> void: b.free_eye(not b.eye.on), b.eye.on and b.eye.tour.is_empty()], ["tour", "Tour  F3", b.tour, not b.eye.tour.is_empty()]])
	row.call("", [["bare", "Hide  F9", func() -> void: b.set_bare(true), false], ["picture", "Picture  F12", b.picture, false]])
	return out


func _turn_lines() -> void:
	Lines.lines = not Lines.lines
	board.show_style(board.style)


func _set_one(k: String) -> void:
	board.stage.one = k
	board.restart()


func _set_one_look(k: String) -> void:
	_set_one(k)
	board.show_scene()


func _set_two(k: String) -> void:
	board.stage.two = k
	board.restart()


func _set_many(n: int) -> void:
	board.stage.many = n
	board.restart()


func _set_side(o: int) -> void:
	side = o
	if not board.placing.is_empty():
		board.placing.owner = o


# --- drawing ---

func _draw_all() -> void:
	spots.clear()
	var view := _face.get_viewport_rect().size
	_s = board.play.hud.scale_of
	_u = board.play.hud.u
	_labels()
	if _said_t > 0.0:
		Kit.loud(_face, Vector2(view.x / 2.0, view.y * (0.16 if board.play.hud.visible else 0.95)), said, f(17), Color(Kit.BRASS_LIT, clampf(_said_t, 0.0, 1.0)))
	if board.eye.name_now != "":
		Kit.loud(_face, Vector2(view.x / 2.0, view.y * 0.86), board.eye.name_now, f(30), Kit.TEXT)
	if not _all or board.meter != null:
		return
	if not board.placing.is_empty():
		Kit.picture(_face, Kit.kind(board.stage.Defs.UNITS[board.placing.kind].art), Rect2(mouse + Vector2(px(12), px(8)), Vector2(px(30), px(30))), Color(1, 1, 1, 0.85))
	var rows := _rows() if open else []
	var wrong: Array = board.fault()
	var said_wrong := Kit.lines(wrong[1], f(14), px(WIDE - 18.0)) if not wrong.is_empty() else PackedStringArray()
	var h := px(28) + said_wrong.size() * px(17)
	for r: Array in rows:
		h += px(30.0 if r[0] == "#" else LINE + 2.0)
	box = Rect2(px(6), px(34), px(WIDE), h + px(4))
	_face.draw_rect(box, Color(Kit.DEEP, 0.86))
	Kit.frame(_face, box, Kit.INK, _u)
	Kit.frame(_face, box.grow(-_u), Kit.BRASS_DARK, _u)
	var head := Rect2(box.end.x - px(24), box.position.y + px(4), px(20), px(20))
	_button(head, "open", "-" if open else "+", func() -> void: open = not open, false)
	Kit.text(_face, box.position + Vector2(px(9), px(14)), "%d fps   %.1f ms   GPU %.1f ms" % [roundi(fps), frame, gpu], f(14), Kit.WARN, -1, true)
	var y := box.position.y + px(28)
	for l in said_wrong:
		Kit.text(_face, Vector2(box.position.x + px(9), y + px(7)), l, f(14), Kit.BAD if wrong[0] == "bad" else Kit.DIM, -1, wrong[0] == "bad")
		y += px(17)
	if not wrong.is_empty() and wrong[0] == "bad":
		Kit.loud(_face, Vector2(view.x / 2.0, view.y * 0.22), wrong[1], f(20), Kit.BAD)
	for r: Array in rows:
		if r[0] == "#":
			_kinds(r[1], y)
			y += px(30)
			continue
		Kit.text(_face, Vector2(box.position.x + px(9), y + px(LINE / 2.0)), r[0], f(14), Kit.DIM)
		_line(r[1], Rect2(box.position.x + px(58), y, box.size.x - px(64), px(LINE)))
		y += px(LINE + 2.0)


## Buttons side by side over the whole width; arrows are narrow.
func _line(all: Array, r: Rect2) -> void:
	var arrows := all.filter(func(b: Array) -> bool: return b[1] in ["<", ">"]).size()
	var gap := px(2)
	var wide := (r.size.x - arrows * px(20) - gap * (all.size() - 1)) / maxi(1, all.size() - arrows)
	var x := r.position.x
	for b: Array in all:
		var w := px(20) if b[1] in ["<", ">"] else floorf(wide)
		_button(Rect2(x, r.position.y, w, r.size.y), b[0], b[1], b[2], b[3])
		x += w + gap


func _button(r: Rect2, id: String, text: String, act: Callable, on: bool) -> void:
	Kit.button(_face, r, _u, 3 if on else _state(id, r))
	Kit.text(_face, r.get_center(), text, f(14), Kit.BRASS_LIT if on else Kit.DIM if id == "no_smooth" else Kit.TEXT, 0, on)
	spots.append({"r": r, "id": id, "act": act})


func _state(id: String, r: Rect2) -> int:
	if not r.has_point(mouse):
		return 0
	return 2 if held == id else (1 if held == "" else 0)


func _kinds(kinds: Array, y: float) -> void:
	var x := box.position.x + px(58)
	for k: String in kinds:
		var r := Rect2(x, y, px(29), px(28))
		var on: bool = board.placing.get("kind", "") == k
		Kit.button(_face, r, _u, 3 if on else _state("put_" + k, r))
		Kit.picture(_face, Kit.kind(board.stage.Defs.UNITS[k].art), r.grow(-_u * 2))
		if k.ends_with("_set"): # the same picture, another form
			_face.draw_rect(Rect2(r.end - Vector2(px(8), px(8)), Vector2(px(5), px(5))), Kit.WARN)
		if r.has_point(mouse):
			Kit.text(_face, Vector2(box.position.x + px(9), box.end.y + px(12)), Roster.name_of(k, board.stage.Defs), f(16), Kit.BRASS_LIT, -1, true)
		spots.append({"r": r, "id": "put_" + k, "act": func() -> void: board.placing = {} if on else {"kind": k, "owner": side}})
		x += px(31)


## The names of who is on parade, where they stand.
func _labels() -> void:
	var cam: Camera3D = board.cam
	for l: Dictionary in board.stage.labels:
		var at := Vector3(l.p.x, board.ground.height_at(board.stage.mid if l.head else l.p) + 0.3, l.p.y)
		if not cam.is_position_behind(at):
			Kit.loud(_face, cam.unproject_position(at), l.text, f(19 if l.head else 17), Kit.BRASS_LIT if l.head else Kit.TEXT, l.way)
