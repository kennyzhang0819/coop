extends "res://view/hud/base.gd"
## One Stroke: in the corners a square map and a grid of commands, and between them a stroke of ink as long as what there is to say of who is
## selected. Pressed are the grid, and in the stroke the pictures of several and the tabs of their pages. docs/hud.md

const MAP := 150.0 # the sides of the minimap
const LINE := 74.0 # how high the stroke is
const CELL := 51.0 # of the grid, four by three
const FACE := 92.0
const ONE := Vector2(32, 33) # several selected: the picture of each, two rows a page
const TAB := Vector2(30, 33) # of a page
const WET := 0.20 # seconds it takes to be painted
const DRY := 0.28

var film := -1 # milliseconds, set by tools/hud_clip.gd, which draws slower than it plays

var _ink := Control.new() # the stroke itself, so that it can be painted and dry apart from what lies on it
var _wet := ShaderMaterial.new()
var _alone := true # one is selected, and has his portrait
var page := 0 # of the list of those selected
var _paged := Vector2i(-1, -1) # for which selection and kind it was turned
var _said := Rect2() # where the stroke lies, or lay
var _born := -9999 # when it began to be painted
var _gone := -9999 # when it began to dry
var _who := Color.WHITE
var _lead := "" # whose splash it is
var _splash := -9999
var _ready_at := {} # power -> when it became ready
var _was_ready := {}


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
	_ink.visible = dry < 1.0 and _said.has_area() and panel.visible
	# words come when the ink is under them
	var shown := clampf(to * 2.2 - 0.9, 0.0, 1.0) if Settings.motion else 1.0
	panel.modulate.a = shown
	card.modulate.a = shown
	if now - _splash < 200:
		_ink.queue_redraw()
	if now - _born < 400:
		panel.queue_redraw()
	for k: String in _ready_at:
		if now - _ready_at[k] < 700:
			top.queue_redraw()


func place_all() -> void:
	var s := px(MAP)
	map_box = Rect2(px(10), view.y - s - px(10), s, s)
	var c := px(CELL)
	card_box = Rect2(view.x - c * 4 - px(8), view.y - c * 3 - px(8), c * 4, c * 3)
	mid_box = Rect2(map_box.end.x + px(10), view.y - px(LINE) - px(3), maxf(0.0, card_box.position.x - map_box.end.x - px(18)), px(LINE))
	_ink.size = view
	_ink.queue_redraw()


## What is said of a command stands over the grid, of anything in the stroke over the stroke.
func tip_above(near: Rect2) -> float:
	return super(near) if stands() else (card_box.position.y if card_box.has_point(near.get_center()) else 0.0)


func draw_box(ci: Control, r: Rect2) -> Array:
	Brush.page(ci, "a_page", r.grow_individual(px(8), px(5), px(8), px(5)), px(22))
	return [Brush.CREAM, Brush.DIM, Brush.GOLD, Brush.BAD]


func news_from() -> Array:
	return [Vector2(px(10), map_box.position.y - px(4)), true]


func error_at() -> Vector2:
	return Vector2(view.x / 2, groups_top() - px(18))


func draw_under_map(ci: Control) -> void:
	Brush.edge(ci, map_box.grow(maxf(1.0, px(1))), Color(Brush.INK, 0.9), maxf(1.0, px(1))) # a hair line


## Helpers beside the button for building and the groups over the stroke: small dabs, each there only while there is something in it.
func draw_row(ci: Control) -> void:
	var b := px(34)
	var at := Vector2(build.button().position.x - px(8) - b, build.button().get_center().y - b / 2.0)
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
		at.x -= b + px(3)
	# the groups, in the middle over the stroke, where they stay whoever is selected
	var groups := group_list()
	var w := px(44)
	at = Vector2(roundf((view.x - w * groups.size()) / 2.0), groups_top())
	for g: Dictionary in groups:
		var r := Rect2(at, Vector2(px(40), b))
		var st := state(g.id, r)
		Brush.frame(ci, "a_dab", r.grow(px(2)), Color(1.9, 1.5, 0.9) if g.on else (Color.WHITE if st == 0 else Color(1.5, 1.4, 1.6)))
		Brush.picture(ci, g.pic, Rect2(r.position + Vector2(px(7), px(1)), Vector2(b, b) - Vector2.ONE * px(4)))
		Brush.text(ci, r.position + Vector2(px(5), px(9)), str(g.n), font_px(16), Brush.GOLD, 0, true, true)
		Brush.text(ci, r.end - Vector2(px(2), px(7)), str(g.count), font_px(14), Brush.CREAM, 1, true, true)
		spot(ci, r, g)
		at.x += w


## Clear of the portrait, which looks out over the stroke.
func groups_top() -> float:
	return view.y - px(FACE) - px(48 if play.hunt == null else 104)


func draw_top(ci: Control) -> void:
	# the menu
	var m := Rect2(view.x - px(36), px(6), px(28), px(28))
	Brush.picture(ci, Brush.icon("menu"), m, Color.WHITE if state("menu", m) > 0 else Color(1, 1, 1, 0.88))
	spot(ci, m, {"id": "menu", "act": func() -> void: menu.open(true), "tip": func() -> Dictionary: return {"name": "Menu", "key": Keys.says(Keys.of("menu"))}})
	# what there is, from the right edge inward: floating letters with a dark rim, nothing behind them (the owner's wish)
	var f := font_px(18)
	var all := stock()
	var wide_ := px(44)
	var ws: Array = []
	for q: Array in all:
		ws.append(px(27) + maxf(Brush.wide(q[1], f, true), px(30)) + px(10))
		wide_ += ws[-1]
	var t := clock_text()
	var tw := Brush.wide(t, font_px(15), true) + px(16)
	var box := Rect2(view.x - wide_ - tw - px(54), px(3), wide_ + tw + px(60), px(34))
	walls[ci] = [Rect2(view.x - wide_, 0, wide_, px(36))]
	var x := view.x - wide_
	var y := box.get_center().y
	Brush.text(ci, Vector2(x - px(10), y + px(1)), t, font_px(15), Brush.CREAM, 1, true, true)
	for i in all.size():
		var q: Array = all[i]
		var r := Rect2(x, box.position.y, ws[i], box.size.y)
		var miss: int = short.get(q[0], -1) if over._said_t > 0.0 else -1
		var bad: bool = q[2] or miss > 0 or miss == 0 and q[0] == "army"
		Brush.picture(ci, Brush.icon(q[0]), Rect2(x, y - px(11), px(22), px(22)))
		Brush.text(ci, Vector2(x + px(26), y), q[1], f, Brush.BAD if bad else Brush.CREAM, -1, true, true)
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
				Brush.frame(ci, "a_dab_white" if Brush.skin == "" else "a_splash", r.grow(px(4) + px(16) * (1.0 - new)), Color(Brush.GOLD, new * 0.8))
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
	for d: Array in [] if Brush.skin != "" else [[-26.0, -62.0, 2.6], [-12.0, -47.0, 3.6], [-3.0, -56.0, 1.8], [-16.0, -14.0, 2.2]]:
		var g := px(d[2])
		Brush.frame(_ink, "a_dab_white", Rect2(box.end + Vector2(px(d[0]), px(d[1])) - Vector2(g, g), Vector2(g, g) * 2.0), Brush.GOLD)
	if not _alone:
		return
	var f := _face_box()
	# the splash lands a little larger than it stays
	var t := clampf((_ms() - _splash) / 180.0, 0.0, 1.0) if Settings.motion else 1.0
	if Brush.skin != "":
		Brush.frame(_ink, "a_face", f.grow(px(3)), _who)
		Brush.frame(_ink, "a_face_rim", f.grow(px(3)))
		return
	Brush.frame(_ink, "a_dab_white", f.grow(px(3) + px(7) * (1.0 - t) * (1.0 - t)), _who)
	for d: Array in [[-0.03, 0.30, 7.0], [0.10, 0.06, 5.0], [0.96, 0.10, 4.0], [-0.06, 0.52, 3.5]]: # and some drops of it beside
		var s := px(d[2])
		Brush.frame(_ink, "a_dab_white", Rect2(f.position + Vector2(d[0], d[1]) * f.size - Vector2(s, s), Vector2(s, s) * 2.0), _who)


func _face_box() -> Rect2:
	return Rect2(_said.position.x + px(4), _said.end.y - px(FACE) - px(4), px(FACE), px(FACE))


func draw_panel(ci: Control) -> void:
	var sel: RefCounted = play.select
	var all: Array = sel.sorted()
	if all.is_empty():
		if _gone < _born:
			_gone = _ms()
		_lead = ""
		return
	if all.size() > 1:
		_several(ci, all)
	else:
		_single(ci, all[0])


## One alone: portrait, name, life, and what there is to say of him.
func _single(ci: Control, lead: RefCounted) -> void:
	var aside := side_of(lead)
	var rows := rows_of(lead)
	var facts := marks_of(lead)
	var told := facts_of(lead)
	var words := maxf(px(132), Brush.wide(lead.d.name, font_px(20), true) + Brush.wide(aside, font_px(14)) + px(20))
	# the cells behind the words, in two lines if need be
	var each := px(38)
	var fixed := px(FACE) + px(28) + words
	var room := mid_box.size.x - fixed
	var lines := 1
	if rows.size() * each > room and not rows.is_empty():
		lines = 2
		each = maxf(px(12), minf(each, floorf(room / ceili(rows.size() / 2.0))))
	var per := maxi(1, ceili(float(rows.size()) / lines))
	var high := px(48) if lines == 1 else px(33)
	var beside := ceili(facts.size() / 2.0) * px(58)
	for q: Array in told:
		beside = maxf(beside, Brush.wide(q[0] + "  " + q[1], font_px(15)) + px(14))
	beside = minf(beside, maxf(0.0, room - per * each * mini(rows.size(), 1)))
	_paint(_middle(fixed + per * each * mini(rows.size(), 1) + beside, px(LINE)), lead)
	var box := _said
	walls[ci] = [box, _face_box()]
	Brush.picture(ci, face_of(lead), _face_box().grow(-px(5)))
	var x := box.position.x + px(FACE) + px(8)
	var y := box.position.y
	Brush.text(ci, Vector2(x, y + px(17)), lead.d.name, font_px(20), Brush.GOLD, -1, true)
	Brush.text(ci, Vector2(x + Brush.wide(lead.d.name, font_px(20), true) + px(7), y + px(18)), aside, font_px(14), Brush.DIM)
	_numbers(ci, lead, Rect2(x, y + px(28), px(122), px(38)))
	x += words
	if beside > 0.0:
		_facts(ci, Vector2(x, y + px(10)), facts, told)
		x += beside
	var from := Vector2(x, y + (px(12) if lines == 1 else px(2)))
	for i in rows.size():
		_made(ci, Rect2(from + Vector2(i % per * each, i / per * px(34)), Vector2(minf(px(37), each - px(1)), high)), rows[i])


func _middle(wide: float, high: float) -> Rect2:
	return Rect2(clampf(roundf((view.x - wide) / 2.0), mid_box.position.x, maxf(mid_box.position.x, mid_box.end.x - wide)), mid_box.end.y - high, wide, high)


## Several: everybody, each his picture and his life, by kinds, two rows to a page. A press on one selects it alone, tabs at the side turn the page.
func _several(ci: Control, all: Array) -> void:
	var sel: RefCounted = play.select
	var one := Vector2(px(ONE.x), px(ONE.y))
	var tab := Vector2(px(TAB.x), px(TAB.y))
	var room := maxf(px(80), mid_box.size.x - px(44))
	var pages := 1
	var beside := 0.0
	var per := maxi(1, int(room / one.x)) # in a row
	while pages < ceili(all.size() / 2.0 / per):
		pages = ceili(all.size() / 2.0 / per)
		beside = ceili(pages / 2.0) * tab.x + px(8)
		per = maxi(1, int((room - beside) / one.x))
	var lead: String = sel.kind()
	var as_of := Vector2i(sel.turned, per)
	if as_of != _paged: # somebody else selected, or Tab: to the page of the kind the grid speaks for
		_paged = as_of
		page = all.find_custom(func(u: RefCounted) -> bool: return u.kind == lead) / (per * 2)
	page = clampi(page, 0, pages - 1)
	var here := all.slice(page * per * 2, (page + 1) * per * 2)
	var wide := per if pages > 1 else (here.size() if here.size() <= 12 else maxi(12, ceili(here.size() / 2.0)))
	_paint(_middle(beside + wide * one.x + px(44), px(LINE)), all[0], false)
	walls[ci] = [_said]
	var from := _said.position + Vector2(px(18), (_said.size.y - 2 * one.y) / 2.0)
	var across := ceili(pages / 2.0)
	for i in pages if pages > 1 else 0:
		_page_tab(ci, Rect2(from + Vector2(i % across * tab.x, i / across * tab.y), tab), i, all.slice(i * per * 2, (i + 1) * per * 2))
	from.x += beside
	if pages == 1 and here.size() <= wide:
		from.y += one.y / 2.0
	var mixed: bool = sel.kinds().size() > 1
	for i in here.size():
		_one(ci, Rect2(from + Vector2(i % wide, i / wide) * one, one), here[i], mixed and here[i].kind == lead, mixed)


func _page_tab(ci: Control, r: Rect2, i: int, who: Array) -> void:
	var q := {"id": "page%d" % (i + 1), "act": func() -> void:
		page = i
		stale()}
	var st := state(q.id, r)
	var on := i == page
	if on or st > 0:
		Brush.frame(ci, "a_dab_white", r.grow(-px(2)), Color(Brush.GOLD, 0.5 if on else 0.22))
	Brush.text(ci, r.get_center() - Vector2(0, px(1)), str(i + 1), font_px(18), Brush.CREAM if on else Brush.DIM, 0, true, true)
	if not on and who.any(func(u: RefCounted) -> bool: return u.hp < u.hp_max * 0.5):
		Brush.bar(ci, Rect2(r.position.x + px(7), r.end.y - px(7), r.size.x - px(14), px(4)), 1.0, Brush.BAD)
	spot(ci, r, q)


## Weapon, armour and speed of one alone, two lines of them, or what a house has to say.
func _facts(ci: Control, at: Vector2, marks: Array, told: Array) -> void:
	for i in told.size():
		var n := Brush.text(ci, at + Vector2(0, px(12 + 20 * i)), told[i][0], font_px(15), Brush.DIM)
		Brush.text(ci, at + Vector2(Brush.wide(told[i][0] + "  ", font_px(15)), px(12 + 20 * i)), told[i][1], font_px(15), Brush.CREAM, -1, true)
	if not told.is_empty():
		return
	for i in marks.size():
		var s := px(24)
		var r := Rect2(at + Vector2(i / 2 * px(58), i % 2 * px(28)), Vector2(px(56), s))
		Brush.picture(ci, marks[i][0], Rect2(r.position, Vector2(s, s)))
		Brush.text(ci, Vector2(r.position.x + s + px(3), r.get_center().y), marks[i][1], font_px(16), Brush.CREAM, -1, true)
		spot(ci, r, {"id": marks[i][3], "tip": func() -> Dictionary: return marks[i][2]})


## The ink goes where it is needed: painted anew when there was none, only longer or shorter when there was.
func _paint(box: Rect2, lead: RefCounted, alone := true) -> void:
	var now := _ms()
	if not (_gone < _born and _said.has_area()):
		_born = now
	var key := "%s%d" % [lead.kind, lead.owner]
	if key != _lead:
		_lead = key
		_splash = now
	var who := colour_of(lead).lerp(Color("2c2038"), 0.5) if not lead.d.has("resource") else Color("6c6a88")
	if box != _said or who != _who or alone != _alone or now - _splash < 200:
		_alone = alone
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
		Brush.fitted(ci, Vector2(r.position.x, maxf(r.end.y - px(8), y + px(9))), busy[0], font_px(14), r.size.x + px(4), Brush.CREAM)


## The room for a picture in a cell, over its bar.
func _in(r: Rect2) -> Vector2:
	return Vector2(r.size.x, minf(r.size.x, r.size.y - px(6)))


## One of several. Lit: the grid speaks for his kind; Tab goes on to the next. Over the life of a house its five places; who has nothing to do is lit in amber.
func _one(ci: Control, r: Rect2, o: RefCounted, lit: bool, dull: bool) -> void:
	var work := work_of(o)
	var thick := px(4)
	var pic := Rect2(r.position, Vector2(r.size.x, r.size.y - thick * (2.0 if not work.is_empty() else 1.0))).grow(-px(0.5))
	if work.get("idle", false):
		Brush.frame(ci, "a_dab_white", pic.grow(px(1)), Color(Brush.WARN, 0.8))
	elif lit:
		Brush.frame(ci, "a_dab_white", pic.grow(px(1)), Color(Brush.GOLD, 0.34))
	Brush.picture(ci, Brush.kind(o.d.face), pic, Color.WHITE if lit or not dull else Color(0.84, 0.82, 0.9))
	if lit: # one line over all of them, since they stand side by side
		ci.draw_rect(Rect2(r.position, Vector2(r.size.x, maxf(1.0, px(1.6)))), Brush.GOLD)
	var line := Rect2(r.position.x + px(1), r.end.y - px(1) - thick, r.size.x - px(2), thick)
	Brush.bar(ci, line, o.hp / o.hp_max, Brush.life(o.hp / o.hp_max))
	if o.shield_max > 0.0:
		line.position.y -= thick - px(1)
		Brush.bar(ci, Rect2(line.position, Vector2(line.size.x, thick - px(1))), o.shield / o.shield_max, Brush.SHIELD)
	if not work.is_empty():
		_places(ci, Rect2(line.position - Vector2(0, thick), Vector2(line.size.x, thick - px(1))), work)
	if state("u%d" % o.id, r) > 0:
		Brush.frame(ci, "a_dab_white", pic.grow(px(1)), Color(Brush.GOLD, 0.22))
	spot(ci, r, {"id": "u%d" % o.id, "wants": true, "act": func(e: InputEventMouseButton) -> void: play.select.choose(o, e.shift_pressed, e.is_command_or_control_pressed()), "tip": func() -> Dictionary:
		return {"name": o.d.name, "text": "" if work.is_empty() else ("Idle" if work.idle else ("" if work.pics.is_empty() else "%d at work, %d waiting" % [work.parts.size(), work.waits]))}})


## The places of a house's queue as one bar: gold at work, pale waiting.
func _places(ci: Control, r: Rect2, work: Dictionary) -> void:
	var n: int = maxi(work.places, work.parts.size() + work.waits)
	var w := r.size.x / n
	for i in n:
		var q := Rect2(r.position.x + i * w, r.position.y, maxf(1.0, w - px(1)), r.size.y)
		ci.draw_rect(q, Color(0.02, 0.01, 0.06, 0.75))
		if i < work.parts.size():
			ci.draw_rect(Rect2(q.position, Vector2(q.size.x * maxf(0.12, work.parts[i]), q.size.y)), Brush.GOLD)
		elif i < work.parts.size() + work.waits:
			ci.draw_rect(q, Color(Brush.CREAM, 0.8))


func _made(ci: Control, r: Rect2, q: Dictionary) -> void:
	if q.has("empty"):
		var s := _in(r)
		Brush.frame(ci, "a_dab_white", Rect2(r.position + s * 0.16, s * 0.68), Color(Brush.DIM, 0.5 if q.live else 0.3))
		return
	Brush.picture(ci, q.pic, Rect2(r.position, _in(r)), Color.WHITE if q.live else Color(0.66, 0.64, 0.78))
	if q.part >= 0.0:
		Brush.bar(ci, Rect2(r.position.x + px(1), r.end.y - px(8), r.size.x - px(2), px(6)), q.part, q.col)
	spot(ci, r, q)


# --- the grid ---

## Four by three. Everything has its cell, whoever is selected; an empty one is not there at all, and the land behind it is the land's.
func draw_card(ci: Control) -> void:
	if play.select.ids.is_empty() and not build.is_open():
		return
	var all: Array = play.card.squares()
	var step := px(CELL)
	var solid_: Array = []
	for i in all.size():
		if not all[i].is_empty():
			var r := Rect2(card_box.position + Vector2(i % 4, i / 4) * step, Vector2(step, step))
			solid_.append(r)
			_cell(ci, r.grow(-px(2)), i, all[i])
	walls[ci] = solid_


func _cell(ci: Control, r: Rect2, i: int, s: Dictionary) -> void:
	var st := state(s.id, r)
	Brush.frame(ci, "a_plate" if s.has("learn") and Brush.skin != "" else "a_dab", r.grow(px(2)), Color(1.5, 1.4, 1.6) if st > 0 else Color.WHITE)
	if s.get("on", false):
		Brush.frame(ci, "a_dab_white", r, Color(Brush.GOLD, 0.55))
	Brush.picture(ci, s.pic, r.grow(-px(3) if st != 2 else -px(5)), tint_of(s))
	if s.has("cd"):
		Brush.pie(ci, r.get_center(), r.size.x * 0.46, s.cd)
		Brush.text(ci, r.get_center(), str(ceili(s.secs)), font_px(18), Brush.CREAM, 0, true, true)
	if s.get("auto", false):
		Brush.frame(ci, "a_ring", r.grow(px(1)), Brush.GOLD)
	if s.get("badge", "") != "":
		Brush.text(ci, Vector2(r.end.x - px(1), r.position.y + px(8)), s.badge, font_px(14), Brush.CREAM, 1, true, true)
	if s.k != "" and Settings.letters:
		Brush.text(ci, r.position + Vector2(px(2), px(8)), Keys.says(s.k), font_px(15) if s.k.length() == 1 else font_px(12), Color(Brush.DIM, 0.75) if s.err != "" else (Brush.BAD if s.get("poor", false) else Brush.GOLD), -1, true, true)
	if s.has("cost") and s.err == "" and not s.has("cd"):
		var x := r.get_center().x
		var ore := str(int(s.cost[0])) if s.cost[0] > 0 else ""
		var oil := str(int(s.cost[1])) if s.cost[1] > 0 else ""
		var f := font_px(12)
		var w := Brush.wide(ore, f, true) + Brush.wide(oil, f, true) + (px(3) if ore != "" and oil != "" else 0.0)
		x -= w / 2.0
		for q: Array in [[ore, Color("a8ecff")], [oil, Brush.OIL]]:
			if q[0] != "":
				Brush.text(ci, Vector2(x, r.end.y - px(5)), q[0], f, q[1], -1, true, true)
				x += Brush.wide(q[0], f, true) + px(3)
	if s.has("life") and s.err == "" and not s.has("cd"): # paid with the life of who does it
		Brush.text(ci, Vector2(r.get_center().x, r.end.y - px(5)), "-%d" % s.life, font_px(12), Color("ff9c86"), 0, true, true)
	command_spot(ci, r, i, s)
