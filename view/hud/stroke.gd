extends "res://view/hud/base.gd"
## One Stroke: nothing but the map's corner and a few numbers until something is selected. Then one stroke of ink is pulled along the lower edge,
## as long as what there is to say. Commands begin in the middle of the screen and stay where they are, whoever is selected; he is shown to the left of them. docs/hud.md

const MAP_H := 138.0
const LINE := 74.0 # how high the stroke is
const CMD := 44.0
const FACE := 92.0
const SINGLY := 12 # up to so many are shown one by one
const WET := 0.20 # seconds it takes to be painted
const DRY := 0.28
const REST := 160 # milliseconds on another kind before that one opens

var film := -1 # milliseconds, set by tools/hud_clip.gd, which draws slower than it plays

var _ink := Control.new() # the stroke itself, so that it can be painted and dry apart from what lies on it
var _wet := ShaderMaterial.new()
var _said := Rect2() # where the stroke lies, or lay
var _born := -9999 # when it began to be painted
var _gone := -9999 # when it began to dry
var _who := Color.WHITE
var _lead := "" # whose splash it is
var _splash := -9999
var _open := "" # the kind whose single units are shown
var _twig := Rect2()
var _row_end := 0.0 # where the groups end
var _wants := "" # the kind the pointer is on
var _want_at: Array = [] # its place and what kind_list says of it
var _since := 0 # when it was last on the one that is open
var _ready_at := {} # power -> when it became ready
var _was_ready := {}
var _last_click := [0, -9999]


func _ms() -> int:
	return Time.get_ticks_msec() if film < 0 else film


func _ready() -> void:
	super()
	_wet.shader = load("res://view/hud/ink.gdshader")
	_ink.material = _wet
	_ink.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ink.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_ink.draw.connect(_draw_ink)
	add_child(_ink)
	move_child(_ink, 0)


func begin() -> void:
	menu.over = ""
	super()
	_said = Rect2()
	_born = -9999
	_gone = -9999
	_open = ""
	_was_ready.clear()
	_ready_at.clear()


func update(delta: float) -> void:
	super(delta)
	if play.world.state != "playing" and not menu.visible and not menu.over:
		menu.end(play.world.state)
	var now := _ms()
	var to := clampf((now - _born) / 1000.0 / WET, 0.0, 1.0)
	var dry := clampf((now - _gone) / 1000.0 / DRY, 0.0, 1.0) if play.select.ids.is_empty() else 0.0
	_wet.set_shader_parameter("to", to if Settings.motion else 1.0)
	_wet.set_shader_parameter("dry", dry if Settings.motion else (1.0 if dry > 0.0 else 0.0))
	_ink.visible = dry < 1.0 and _said.has_area()
	# words come when the ink is under them
	var shown := clampf(to * 2.2 - 0.9, 0.0, 1.0) if Settings.motion else 1.0
	panel.modulate.a = shown
	card.modulate.a = shown
	if now - _splash < 200:
		_ink.queue_redraw()
	if now - _born < 400 or _open != "": # whoever rests on a kind sees it open at once
		panel.queue_redraw()
	for k: String in _ready_at:
		if now - _ready_at[k] < 700:
			top.queue_redraw()


func place_all() -> void:
	var n := Vector2(176, 160)
	if play.world != null:
		n = Vector2(play.world.size)
	var h := px(MAP_H)
	map_box = Rect2(px(10), view.y - h - px(10), roundf(h * n.x / n.y), h)
	mid_box = Rect2(map_box.end.x + px(14), view.y - px(LINE) - px(4), maxf(0.0, view.x - map_box.end.x - px(22)), px(LINE))
	card_box = mid_box
	_ink.size = view


func draw_box(ci: Control, r: Rect2) -> Array:
	Brush.page(ci, "a_page", r.grow_individual(px(8), px(5), px(8), px(5)), px(22))
	return [Brush.CREAM, Brush.DIM, Brush.GOLD, Brush.BAD]


func news_from() -> Array:
	return [Vector2(px(10), map_box.position.y - px(46)), true]


func error_at() -> Vector2:
	return Vector2(view.x / 2, view.y - px(LINE) - px(54))


func draw_under_map(ci: Control) -> void:
	var g := map_box.size * 0.075
	Brush.frame(ci, "a_glow", map_box.grow_individual(g.x, g.y, g.x, g.y))


## Groups and helpers: small dabs over the map, each there only while there is something in it.
func draw_row(ci: Control) -> void:
	var b := px(34)
	var at := Vector2(map_box.position.x - px(2), map_box.position.y - b - px(7))
	for h: Dictionary in helpers():
		var r := Rect2(at, Vector2(b, b))
		var st := state(h.id, r)
		Brush.frame(ci, "a_dab", r.grow(px(2)), Color.WHITE if st == 0 else Color(1.5, 1.4, 1.6))
		Brush.picture(ci, h.pic, r.grow(-px(3)), Color.WHITE if not h.has("life") or h.life > 0.0 else Color(0.5, 0.5, 0.62))
		if h.get("life", 0.0) > 0.0:
			Brush.bar(ci, Rect2(r.position.x + px(3), r.end.y - px(6), b - px(6), px(5)), h.life, Brush.life(h.life))
		if h.text != "":
			Brush.text(ci, r.end - Vector2(px(1), px(7)), h.text, font_px(15), h.col, 1, true, true)
		spot(ci, r, h)
		at.x += b + px(3)
	at.x += px(6)
	for g: Dictionary in group_list():
		var r := Rect2(at, Vector2(px(40), b))
		var st := state(g.id, r)
		Brush.frame(ci, "a_dab", r.grow(px(2)), Color(1.9, 1.5, 0.9) if g.on else (Color.WHITE if st == 0 else Color(1.5, 1.4, 1.6)))
		Brush.picture(ci, g.pic, Rect2(r.position + Vector2(px(7), px(1)), Vector2(b, b) - Vector2.ONE * px(4)))
		Brush.text(ci, r.position + Vector2(px(5), px(9)), str(g.n), font_px(16), Brush.GOLD, 0, true, true)
		Brush.text(ci, r.end - Vector2(px(2), px(7)), str(g.count), font_px(14), Brush.CREAM, 1, true, true)
		spot(ci, r, g)
		at.x += r.size.x + px(4)
	_row_end = at.x


func draw_top(ci: Control) -> void:
	# the menu
	var m := Rect2(px(8), px(7), px(28), px(28))
	Brush.picture(ci, Brush.icon("menu"), m, Color.WHITE if state("menu", m) > 0 else Color(1, 1, 1, 0.88))
	spot(ci, m, {"id": "menu", "act": func() -> void: menu.open(true), "tip": func() -> Dictionary: return {"name": "Menu", "key": Keys.says(Keys.of("menu"))}})
	# what there is, from the right edge inward; the stroke runs dry toward the middle
	var f := font_px(18)
	var all := stock()
	var wide_ := px(14)
	var ws: Array = []
	for q: Array in all:
		ws.append(px(27) + maxf(Brush.wide(q[1], f, true), px(30)) + px(10))
		wide_ += ws[-1]
	var t := clock_text()
	var tw := Brush.wide(t, font_px(15), true) + px(16)
	var box := Rect2(view.x - wide_ - tw - px(54), px(3), wide_ + tw + px(60), px(34))
	Brush.long(ci, "a_slip", box, 60, 190, Color.WHITE, true)
	walls[ci] = [Rect2(view.x - wide_, 0, wide_, px(36))]
	var x := view.x - wide_
	var y := box.get_center().y
	Brush.text(ci, Vector2(x - px(10), y + px(1)), t, font_px(15), Brush.CREAM, 1, true, true)
	for i in all.size():
		var q: Array = all[i]
		var r := Rect2(x, box.position.y, ws[i], box.size.y)
		var miss: int = short.get(q[0], -1) if over._said_t > 0.0 else -1
		var bad: bool = q[2] or miss > 0 or miss == 0 and q[0] == "army"
		if bad and miss >= 0:
			Brush.frame(ci, "a_dab_white", Rect2(x - px(4), y - px(15), ws[i] - px(4), px(30)), Color(Brush.BAD, 0.38))
		Brush.picture(ci, Brush.icon(q[0]), Rect2(x, y - px(11), px(22), px(22)))
		Brush.text(ci, Vector2(x + px(26), y), q[1], f, Brush.BAD if bad else Brush.CREAM, -1, true)
		if miss > 0:
			Brush.text(ci, Vector2(x + px(26), y + px(25)), "-%d" % miss, font_px(18), Brush.BAD, -1, true, true)
		spot(ci, r, {"id": "stock_" + q[0], "tip": func() -> Dictionary: return {"name": q[3]}})
		x += ws[i]
	var a := ally()
	if not a.is_empty(): # the other player in his colour, under one's own stock
		var r := Rect2(view.x - px(40), box.end.y + px(7), px(30), px(30))
		Brush.frame(ci, "a_dab", r.grow(px(3)), Color.WHITE if state("ally", r) == 0 else Color(1.5, 1.4, 1.6))
		Brush.picture(ci, a.pic, r.grow(-px(2)))
		Brush.frame(ci, "a_ring", r.grow(px(3)), a.col.lightened(0.15))
		spot(ci, r, a)
	_powers(ci)


## Round each a ring is painted while it waits; when it closes, the power lies there in full colour.
func _powers(ci: Control) -> void:
	var all := powers()
	var big := px(42)
	var step := px(50)
	var x := roundf(view.x / 2.0 - step * (all.size() - 1) / 2.0)
	var now := _ms()
	for p: Dictionary in all:
		var ready: bool = p.left <= 0.0
		if ready and not _was_ready.get(p.k, true):
			_ready_at[p.k] = now
		_was_ready[p.k] = ready
		var mid := Vector2(x, px(27))
		var r := Rect2(mid - Vector2.ONE * big / 2.0, Vector2(big, big))
		var st := state(p.k, r)
		if ready:
			var new := 1.0 - clampf((now - _ready_at.get(p.k, -9999)) / 600.0, 0.0, 1.0) if Settings.motion else 0.0
			if new > 0.0: # a splash, once, as it becomes ready
				Brush.frame(ci, "a_dab_white", r.grow(px(4) + px(16) * (1.0 - new)), Color(Brush.GOLD, new * 0.8))
			Brush.frame(ci, "a_dab", r.grow(px(3)), Color(1.9, 1.5, 0.9) if p.aimed else (Color(1.5, 1.4, 1.6) if st > 0 else Color.WHITE))
			Brush.frame(ci, "a_ring", r.grow(px(3) if p.aimed or st > 0 else px(2)), Brush.GOLD)
			Brush.picture(ci, p.pic, r.grow(-px(6)))
		else:
			var s := Rect2(mid - Vector2.ONE * px(18), Vector2.ONE * px(36))
			Brush.frame(ci, "a_dab", s.grow(px(2)))
			Brush.picture(ci, p.pic, s.grow(-px(6)), Color(0.45, 0.45, 0.58, 0.9))
			Brush.part_ring(ci, "a_ring", s.grow(px(1)), 1.0 - p.part, Color(Brush.ENERGY, 0.95))
			Brush.text(ci, s.get_center(), wait_text(p.left), font_px(14), Brush.CREAM, 0, true, true)
		spot(ci, r, p)
		x += step


# --- the stroke ---

func _draw_ink() -> void:
	if not _said.has_area():
		return
	var box := _said
	Brush.long(_ink, "a_stroke", box.grow_individual(px(10), px(4), px(10), px(4)), 150, 330)
	# where the brush left the paper: a few drops of gold
	for d: Array in [[-26.0, -62.0, 2.6], [-12.0, -47.0, 3.6], [-3.0, -56.0, 1.8], [-16.0, -14.0, 2.2]]:
		var g := px(d[2])
		Brush.frame(_ink, "a_dab_white", Rect2(box.end + Vector2(px(d[0]), px(d[1])) - Vector2(g, g), Vector2(g, g) * 2.0), Brush.GOLD)
	var f := _face_box()
	# the splash lands a little larger than it stays
	var t := clampf((_ms() - _splash) / 180.0, 0.0, 1.0) if Settings.motion else 1.0
	Brush.frame(_ink, "a_dab_white", f.grow(px(3) + px(7) * (1.0 - t) * (1.0 - t)), _who)
	for d: Array in [[-0.03, 0.30, 7.0], [0.10, 0.06, 5.0], [0.96, 0.10, 4.0], [-0.06, 0.52, 3.5]]: # and some drops of it beside
		var s := px(d[2])
		Brush.frame(_ink, "a_dab_white", Rect2(f.position + Vector2(d[0], d[1]) * f.size - Vector2(s, s), Vector2(s, s) * 2.0), _who)


func _face_box() -> Rect2:
	return Rect2(_said.position.x + px(4), _said.end.y - px(FACE) - px(4), px(FACE), px(FACE))


func draw_panel(ci: Control) -> void:
	var sel: RefCounted = play.select
	var all: Array = sel.sorted()
	_twig = Rect2()
	_wants = ""
	if all.is_empty():
		if mid_box.size.x > 0.0 and _gone < _born:
			_gone = _ms()
		mid_box.size.x = 0.0
		card_box.size.x = 0.0
		_open = ""
		_lead = ""
		return
	var kinds := kind_list()
	var lead: RefCounted = sel.some()[0]
	var cmds := commands()
	var many := all.size() > 1
	var aside := side_of(lead)
	if not many and not facts_of(lead).is_empty():
		aside = " ".join(facts_of(lead)[0])
	elif many:
		aside = str(sel.some().size()) if kinds.size() == 1 else "%d/%d" % [sel.some().size(), all.size()]
	# Commands have their places, whoever is selected; what is to the left of them makes do with the room there is, in two lines if need be.
	var start := roundf(view.x / 2.0)
	var words := maxf(px(132), Brush.wide(lead.d.name, font_px(20), true) + Brush.wide(aside, font_px(14), many) + px(20))
	var rows: Array = [] if many else rows_of(lead)
	var singly := many and all.size() <= SINGLY
	var houses: bool = singly and all.all(func(u: RefCounted) -> bool: return not work_of(u).is_empty())
	var things := 0
	var each := px(40)
	if singly:
		words = maxf(px(84), Brush.wide(lead.d.name, font_px(20), true) + px(12)) # no bars under the name
		things = all.size()
		each = px(58) if houses else px(38)
	elif kinds.size() > 1:
		things = kinds.size()
	elif many:
		words = maxf(words, px(190))
	else:
		things = mini(rows.size(), 10)
		each = px(38)
	var more := px(28) if rows.size() > 10 else 0.0
	var fixed := px(FACE) + px(22) + words + more
	var room := start - map_box.end.x - px(14) - fixed
	var lines := 1
	if things * each > room and things > 0:
		each = room / things
		if each < px(48 if houses else 32):
			lines = 2
			each = minf(px(58) if houses else px(38), room / ceili(things / 2.0))
	var per := maxi(1, ceili(float(things) / lines))
	var cell := func(i: int) -> Vector2: return Vector2(i % per * each, i / per * px(34))
	var high := px(48) if lines == 1 else px(33)
	var need := fixed + per * each * (1 if things > 0 else 0)
	var tail := _step(slots(cmds)) * slots(cmds)
	var end := px(44) if not cmds.is_empty() else px(20)
	var box := Rect2(start - need, view.y - px(LINE) - px(3), minf(need + tail + end, view.x - px(4) - start + need), px(LINE))
	_paint(box, lead)
	mid_box = box
	walls[ci] = [box, _face_box()]
	Brush.picture(ci, face_of(lead), _face_box().grow(-px(5)))
	var x := box.position.x + px(FACE) + px(8)
	var y := box.position.y
	Brush.text(ci, Vector2(x, y + px(17)), lead.d.name, font_px(20), Brush.GOLD, -1, true)
	if not singly or kinds.size() == 1:
		Brush.text(ci, Vector2(x + Brush.wide(lead.d.name, font_px(20), true) + px(7), y + px(18)), aside, font_px(14), Brush.DIM, -1, many)
	if singly:
		aside = "%d of %d" % [sel.some().size(), all.size()] if kinds.size() > 1 else ""
		Brush.text(ci, Vector2(x, y + px(38)), aside, font_px(14), Brush.CREAM)
	if many and not singly:
		crowd(ci, sel.some(), Rect2(x + px(1), y + px(32), (words if kinds.size() == 1 else px(132)) - px(12), px(30)))
		if kinds.size() == 1:
			_opens(ci, Rect2(x, y + px(28), words - px(10), px(38)), kinds[0])
	elif not many:
		_numbers(ci, lead, Rect2(x, y + px(28), px(122), px(38)))
	x += words
	var from := Vector2(x, y + (px(12) if lines == 1 else px(2)))
	for i in things:
		var r := Rect2(from + cell.call(i), Vector2(minf(px(54 if houses else 37), each - px(1)), high))
		if houses:
			_busy(ci, r, all[i], all[i].kind == sel.kind() and kinds.size() > 1)
		elif singly:
			_one(ci, r, all[i], all[i].kind == sel.kind() and kinds.size() > 1)
		elif many:
			_kind(ci, r, kinds[i])
		else:
			_made(ci, r, rows[i])
	if more > 0.0:
		Brush.text(ci, Vector2(x + per * each + px(2), y + px(34)), "+%d" % (rows.size() - 10), font_px(16), Brush.CREAM, -1, true)
	_settle()
	if not singly and not kinds.any(func(k: Dictionary) -> bool: return k.kind == _open):
		_open = ""
	if _open != "" and not singly:
		_unfold(ci, kinds.filter(func(k: Dictionary) -> bool: return k.kind == _open)[0])
	# and what he can do
	card_box = Rect2(start, y, tail, box.size.y)
	card.queue_redraw()


## The ink goes where it is needed: painted anew when there was none, only longer or shorter when there was.
func _paint(box: Rect2, lead: RefCounted) -> void:
	var now := _ms()
	if not (_gone < _born and _said.has_area()):
		_born = now
	var key := "%s%d" % [lead.kind, lead.owner]
	if key != _lead:
		_lead = key
		_splash = now
	var who := colour_of(lead).lerp(Color("2c2850"), 0.25) if not lead.d.has("resource") else Color("6c6a88")
	if box != _said or who != _who or now - _splash < 200:
		_said = box
		_who = who
		_wet.set_shader_parameter("from_x", box.position.x)
		_wet.set_shader_parameter("till_x", box.end.x)
		_ink.queue_redraw()


func _numbers(ci: Control, o: RefCounted, r: Rect2) -> void:
	var bars := bars_of(o)
	if bars.is_empty():
		return
	var busy := busy_of(o)
	var y := r.position.y
	var h := px(15) if bars.size() == 1 else px(13)
	for b: Array in bars.slice(0, 2 if not busy.is_empty() else 3):
		var q := Rect2(r.position.x, y, r.size.x, h)
		Brush.bar(ci, q, b[0] / maxf(1.0, b[1]), b[2])
		Brush.text(ci, q.get_center(), "%d / %d" % [ceili(b[0]), roundi(b[1])], font_px(13), Brush.CREAM, 0, true, true)
		y += h
	if not busy.is_empty():
		Brush.fitted(ci, Vector2(r.position.x, r.end.y - px(8)), busy[0], font_px(14), r.size.x + px(4), Brush.CREAM)
	elif bars.size() < 3:
		var s := px(18) if bars.size() == 1 else px(14)
		var x := r.position.x - px(2)
		for m: Array in marks_of(o):
			var q := Rect2(x, r.end.y - s, s + Brush.wide(m[1], font_px(14), true) + px(6), s)
			Brush.picture(ci, m[0], Rect2(q.position, Vector2(s, s)))
			Brush.text(ci, Vector2(x + s + px(1), q.get_center().y), m[1], font_px(14), Brush.CREAM, -1, true)
			spot(ci, q, {"id": m[3], "tip": func() -> Dictionary: return m[2]})
			x += q.size.x


## A kind: a press makes it the one commanded, and as long as the pointer rests on it its single units are shown above it.
func _kind(ci: Control, r: Rect2, k: Dictionary) -> void:
	var id: String = "k_" + k.kind
	var st := state(id, r)
	if k.active:
		Brush.frame(ci, "a_dab_white", r.grow_individual(px(1), px(2), px(1), -px(8)), Color(Brush.GOLD, 0.38))
	Brush.picture(ci, Brush.kind(k.d.art), Rect2(r.position, _in(r)).grow(px(1) if st > 0 else 0.0), Color.WHITE if st > 0 or k.active else Color(0.86, 0.84, 0.92))
	Brush.text(ci, Vector2(r.end.x, r.end.y - px(17 if r.size.y > px(40) else 12)), str(k.us.size()), font_px(15), Brush.CREAM, 1, true, true)
	Brush.bar(ci, Rect2(r.position.x + px(1), r.end.y - px(8), r.size.x - px(2), px(6)), k.life, Brush.life(k.life))
	var idle: int = k.us.filter(func(u: RefCounted) -> bool: return work_of(u).get("idle", false)).size() if k.d.has("structure") else 0
	if idle > 0:
		Brush.text(ci, r.position + Vector2(px(1), px(7)), str(idle), font_px(15), Brush.WARN, -1, true, true)
	ci.spots.append({"r": r, "id": id, "wants": true, "act": pick_kind.bind(k.kind), "tip": null})
	_opens(ci, r, k)


## Opens a kind while the pointer is on `r` and on what it opened. Another one opens, and it closes, only after REST: on the way to
## a single unit the pointer brushes others.
func _opens(_ci: Control, r: Rect2, k: Dictionary) -> void:
	if r.grow(px(2)).has_point(play.orders.mouse) and not play.orders.boxing:
		_wants = k.kind
		_want_at = [r, k]
	if _open == k.kind:
		_spread(r, k)


func _spread(r: Rect2, k: Dictionary) -> void:
	var per := mini(k.us.size(), 10)
	var lines := mini(4, ceili(k.us.size() / 10.0))
	var s := Vector2(per * px(37) + px(44), lines * px(46) + px(30))
	s.x = maxf(s.x, Brush.wide(k.d.name, font_px(16), true) + px(70))
	var y := mid_box.position.y - s.y + px(3)
	var low := _row_end + px(8) if y < map_box.position.y - px(7) else px(4) # not over the groups
	_twig = Rect2(Vector2(clampf(r.get_center().x - s.x / 2.0, low, maxf(low, view.x - s.x - px(4))), y), s)


func _settle() -> void:
	var now := _ms()
	if _wants == _open or _twig.has_area() and _twig.grow_individual(px(4), px(6), px(4), px(8)).has_point(play.orders.mouse):
		_since = now
	elif _open == "" or now - _since > REST:
		_open = _wants
		_since = now
		_twig = Rect2()
		if _open != "":
			_spread(_want_at[0], _want_at[1])


## The room for a picture in a cell, over its bar.
func _in(r: Rect2) -> Vector2:
	return Vector2(r.size.x, minf(r.size.x, r.size.y - px(6)))


func _unfold(ci: Control, k: Dictionary) -> void:
	if not _twig.has_area():
		return
	draw_box(ci, _twig)
	walls[ci].append(_twig)
	var x := _twig.position.x + px(20)
	var y := _twig.position.y + px(24)
	Brush.text(ci, Vector2(x, y - px(8)), k.d.name, font_px(16), Brush.GOLD, -1, true)
	Brush.text(ci, Vector2(_twig.end.x - px(20), y - px(8)), str(k.us.size()), font_px(15), Brush.DIM, 1, true)
	for i in mini(k.us.size(), 40):
		_one(ci, Rect2(x + i % 10 * px(37), y + px(3) + i / 10 * px(46), px(35), px(43)), k.us[i], false)


## One of them. A press: only he, with Shift: not he, twice or with Ctrl: his kind.
func _one(ci: Control, r: Rect2, o: RefCounted, lit: bool) -> void:
	var id := "u%d" % o.id
	var st := state(id, r)
	if st > 0 or lit:
		Brush.frame(ci, "a_dab_white", r.grow_individual(px(1), px(2), px(1), -px(6)), Color(Brush.ENERGY, 0.5) if st > 0 else Color(Brush.GOLD, 0.32))
	Brush.picture(ci, Brush.kind(o.d.art), Rect2(r.position, _in(r)))
	Brush.bar(ci, Rect2(r.position.x + px(1), r.end.y - px(7), r.size.x - px(2), px(6)), o.hp / o.hp_max, Brush.life(o.hp / o.hp_max))
	if o.shield_max > 0.0:
		Brush.bar(ci, Rect2(r.position.x + px(1), r.end.y - px(11), r.size.x - px(2), px(4)), o.shield / o.shield_max, Brush.SHIELD)
	ci.spots.push_front({"r": r, "id": id, "wants": true, "act": _pick_one.bind(o.id), "tip": null if _open != "" else func() -> Dictionary: return {"name": o.d.name}})


## One of several houses: what it makes, and its five places as a bar of five. Who has nothing to do is lit in amber: that is what one looks for.
func _busy(ci: Control, r: Rect2, o: RefCounted, lit: bool) -> void:
	var id := "u%d" % o.id
	var st := state(id, r)
	var work := work_of(o)
	var b := minf(r.size.y - px(9), px(30))
	var mine := Rect2(r.position + Vector2(0, (r.size.y - px(9) - b) / 2.0), Vector2(b, b))
	var makes := Rect2(Vector2(r.end.x - b, mine.position.y), Vector2(b, b))
	if work.idle:
		Brush.frame(ci, "a_dab_white", r.grow_individual(px(1), px(1), px(1), -px(7)), Color(Brush.WARN, 0.8))
	elif st > 0 or lit:
		Brush.frame(ci, "a_dab_white", r.grow_individual(px(1), px(1), px(1), -px(7)), Color(Brush.ENERGY, 0.5) if st > 0 else Color(Brush.GOLD, 0.26))
	Brush.picture(ci, Brush.kind(o.d.art), mine)
	if work.idle:
		Brush.picture(ci, Brush.icon("time"), makes.grow(-px(4)))
	else:
		for i in range(mini(work.pics.size(), 2) - 1, -1, -1): # the second at work looks out from behind the first
			Brush.picture(ci, work.pics[i], makes if i == 0 else Rect2(makes.position - Vector2(px(8), px(4)), makes.size), Color.WHITE if i == 0 else Color(0.72, 0.7, 0.82))
	if o.hp < o.hp_max * 0.99:
		Brush.bar(ci, Rect2(mine.position.x, r.end.y - px(13), b, px(4)), o.hp / o.hp_max, Brush.life(o.hp / o.hp_max))
	var n: int = work.places if work.parts.size() + work.waits <= work.places else work.parts.size() + work.waits
	var w := (r.size.x - px(1)) / n
	for i in n:
		var q := Rect2(r.position.x + i * w, r.end.y - px(7), maxf(1.0, w - px(1.5)), px(5))
		ci.draw_rect(q, Color(0.02, 0.01, 0.06, 0.75) if not work.idle else Color(Brush.WARN, 0.45))
		if i < work.parts.size():
			ci.draw_rect(Rect2(q.position, Vector2(q.size.x * maxf(0.08, work.parts[i]), q.size.y)), Brush.GOLD)
		elif i < work.parts.size() + work.waits:
			ci.draw_rect(q, Color(Brush.CREAM, 0.8))
	ci.spots.push_front({"r": r, "id": id, "wants": true, "act": _pick_one.bind(o.id), "tip": func() -> Dictionary:
		return {"name": o.d.name, "text": "Idle" if work.idle else ("" if work.pics.is_empty() else "%d at work, %d waiting" % [work.parts.size(), work.waits])}})


func _pick_one(e: InputEventMouseButton, id: int) -> void:
	var o: RefCounted = play.world.unit(id)
	if o == null:
		return
	var now := _ms()
	# the first of two presses has left only him selected, so that his kind is taken from those who were with him
	if not e.shift_pressed and _last_click[0] == id and now - _last_click[1] < 350:
		play.select.put(_last_click[2].filter(func(i: int) -> bool: return play.world.unit(i) != null and play.world.unit(i).kind == o.kind))
		_last_click = [0, -9999]
		return
	_last_click = [id, now, play.select.ids.duplicate()]
	pick(e, id)


## A second press lands where the first was, though what stood there is gone.
func press(p: Vector2, down: bool, e: InputEventMouseButton) -> void:
	if down and _last_click[0] != 0 and _ms() - _last_click[1] < 350 and p.distance_to(_last_click[3] if _last_click.size() > 3 else Vector2.INF) < px(6):
		_pick_one(e, _last_click[0])
		held = ""
		return
	super(p, down, e)
	if not down and _last_click.size() == 3:
		_last_click.append(p)


func solid(p: Vector2) -> bool:
	return super(p) or _last_click.size() > 3 and _ms() - _last_click[1] < 350 and p.distance_to(_last_click[3]) < px(6)


func _made(ci: Control, r: Rect2, q: Dictionary) -> void:
	if q.has("empty"):
		var s := _in(r)
		Brush.frame(ci, "a_dab_white", Rect2(r.position + s * 0.16, s * 0.68), Color(Brush.DIM, 0.5 if q.live else 0.3))
		return
	var st := state(q.id, r)
	Brush.picture(ci, q.pic, Rect2(r.position, _in(r)), Color.WHITE if q.live else Color(0.66, 0.64, 0.78))
	if q.part >= 0.0:
		Brush.bar(ci, Rect2(r.position.x + px(1), r.end.y - px(8), r.size.x - px(2), px(6)), q.part, q.col)
	if st > 0:
		Brush.picture(ci, Brush.icon("cancel"), Rect2(r.position + Vector2(r.size.x * 0.5, 0), Vector2(r.size.x, r.size.x) * 0.5))
	spot(ci, r, q)


## Where each command stands, counted from the middle of the screen: what everybody can do (Move, Stop, Hold, Patrol, Attack) always on its own
## of the first five places, also where one of them is missing; what only some can do beside them, in the order of the card.
func places_of(cmds: Array) -> Array:
	var walks: bool = cmds.any(func(q: Array) -> bool: return q[1].id == "stop") and not cmds.any(func(q: Array) -> bool: return q[1].has("supply"))
	var out: Array = []
	var next := 5 if walks else 0
	for q: Array in cmds:
		var own := ["move", "stop", "hold", "patrol", "amove"].find(q[1].id) if walks else -1
		out.append(own if own >= 0 else next)
		next += 0 if own >= 0 else 1
	return out


## From one command to the next: the same for all up to twelve, on a narrow screen and with a large HUD too.
func _step(n: int) -> float:
	return minf(px(CMD + 4), floorf((view.x / 2.0 - px(30)) / maxi(n, 12)))


func slots(cmds: Array) -> int:
	return 0 if cmds.is_empty() else places_of(cmds).max() + 1


func draw_card(ci: Control) -> void:
	if play.select.ids.is_empty():
		return
	var cmds := commands()
	var where := places_of(cmds)
	# up to twelve keep their places; only who has more moves together
	var step := _step(slots(cmds))
	var c := step - px(4)
	for i in cmds.size():
		var s: Dictionary = cmds[i][1]
		var r := Rect2(card_box.position.x + where[i] * step, card_box.position.y + px(5), c, c)
		var st := state(s.id, r)
		if s.get("on", false):
			Brush.frame(ci, "a_dab_white", r.grow(px(2)), Color(Brush.GOLD, 0.55))
		elif st > 0:
			Brush.frame(ci, "a_dab_white", r.grow(px(2)), Color(Brush.ENERGY, 0.35))
		Brush.picture(ci, s.pic, r.grow(-px(3) if st != 2 else -px(5)), tint_of(s))
		if s.has("cd"):
			Brush.pie(ci, r.get_center(), c * 0.48, s.cd)
			Brush.text(ci, r.get_center(), str(ceili(s.secs)), font_px(18), Brush.CREAM, 0, true, true)
		if s.get("auto", false):
			Brush.frame(ci, "a_ring", r.grow(px(1)), Brush.GOLD)
		if s.get("badge", "") != "":
			Brush.text(ci, r.end - Vector2(px(1), px(7)), s.badge, font_px(15), Brush.CREAM, 1, true, true)
		if s.k != "" and Settings.letters:
			Brush.text(ci, Vector2(r.get_center().x, r.end.y + px(9)), Keys.says(s.k), font_px(17) if s.k.length() == 1 else font_px(13), Color(Brush.DIM, 0.75) if s.err != "" else (Brush.BAD if s.get("poor", false) else Brush.GOLD), 0, true)
		command_spot(ci, Rect2(r.position - Vector2(px(2), px(4)), Vector2(c + px(4), px(LINE) - px(6))), cmds[i][0], s)
