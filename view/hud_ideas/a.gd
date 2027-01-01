extends "res://view/hud_ideas/base.gd"
## Idea A, One Stroke: nothing but the map's corner and a few numbers, until something is selected. Then one stroke of ink is pulled
## along the lower edge, as long as what there is to say, with everything on it in a single line. docs/hud-ideas.md

const MAP_H := 138.0
const LINE := 74.0 # how high the stroke is
const CMD := 44.0


func place_all() -> void:
	var n := Vector2(176, 160)
	if play.world != null:
		n = Vector2(play.world.size)
	var h := px(MAP_H)
	map_box = Rect2(px(10), view.y - h - px(10), roundf(h * n.x / n.y), h)
	minimap.edge(Brush.tex("frames/a_map"))
	minimap.aged(Color.WHITE, 0.0)
	mid_box = Rect2(map_box.end.x + px(14), view.y - px(LINE) - px(4), view.x - map_box.end.x - px(22), px(LINE))
	card_box = mid_box


func draw_box(ci: Control, r: Rect2) -> Array:
	Brush.page(ci, "a_page", r.grow_individual(px(8), px(5), px(8), px(5)), px(22))
	return [Brush.CREAM, Brush.DIM, Brush.GOLD, Brush.BAD]


func news_from() -> Array:
	return [Vector2(px(10), map_box.position.y - px(46)), true]


func error_at() -> Vector2:
	return Vector2(view.x / 2, mid_box.position.y - px(50))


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
		Brush.picture(ci, h.pic, r.grow(-px(3)))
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


func draw_top(ci: Control) -> void:
	# the menu
	var m := Rect2(px(8), px(7), px(28), px(28))
	Brush.picture(ci, Kit.icon("menu"), m, Color.WHITE if state("menu", m) > 0 else Color(1, 1, 1, 0.82))
	spot(ci, m, {"id": "menu", "act": func() -> void: menu.open(true), "tip": func() -> Dictionary: return {"name": "Menu", "key": "F10"}})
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
	var x := view.x - wide_
	var y := box.get_center().y
	Brush.text(ci, Vector2(x - px(10), y + px(1)), t, font_px(15), Brush.DIM, 1, true)
	for i in all.size():
		var q: Array = all[i]
		var r := Rect2(x, box.position.y, ws[i], box.size.y)
		Brush.picture(ci, Kit.icon(q[0]), Rect2(x, y - px(11), px(22), px(22)))
		Brush.text(ci, Vector2(x + px(26), y), q[1], f, Brush.BAD if q[2] else Brush.CREAM, -1, true)
		spot(ci, r, {"id": "stock_" + q[0], "tip": func() -> Dictionary: return {"name": q[3]}})
		x += ws[i]
	_powers(ci)


## One that is ready lies there in full colour; one that is not shrinks to a small grey dab with its time.
func _powers(ci: Control) -> void:
	var all := powers()
	var big := px(42)
	var step := px(48)
	var x := roundf(view.x / 2.0 - step * (all.size() - 1) / 2.0)
	for p: Dictionary in all:
		var ready: bool = p.left <= 0.0
		var mid := Vector2(x, px(27))
		var r := Rect2(mid - Vector2.ONE * big / 2.0, Vector2(big, big))
		var st := state(p.k, r)
		if ready:
			Brush.frame(ci, "a_dab", r.grow(px(3)), Color(1.9, 1.5, 0.9) if p.aimed else Color.WHITE)
			Brush.frame(ci, "a_ring", r.grow(px(2)), Color(Brush.GOLD, 1.0 if p.aimed or st > 0 else breath() * 0.85))
			Brush.picture(ci, p.pic, r.grow(-px(6)))
		else:
			var s := Rect2(mid - Vector2.ONE * px(16), Vector2.ONE * px(32))
			Brush.frame(ci, "a_dab", s.grow(px(2)))
			Brush.picture(ci, p.pic, s.grow(-px(4)), Color(0.42, 0.42, 0.55, 0.9))
			Brush.pie(ci, s.get_center(), px(12), p.part, Color(0.10, 0.08, 0.18, 0.5))
			Brush.text(ci, s.get_center(), wait_text(p.left), font_px(14), Brush.CREAM, 0, true, true)
		spot(ci, r, p)
		x += step


# --- the stroke ---

func draw_panel(ci: Control) -> void:
	var sel: RefCounted = play.select
	var all: Array = sel.them()
	if all.is_empty():
		mid_box.size.x = 0.0
		return
	var kinds := kind_list()
	var lead: RefCounted = sel.some()[0]
	var cmds := commands()
	var many := all.size() > 1
	# how long it has to be
	var face := px(92)
	var words := px(132)
	var middle := 0.0
	var rows: Array = [] if many else rows_of(lead)
	var each := px(40)
	if kinds.size() > 1:
		middle = (kinds.size() - 1) * each + px(6)
	elif not many:
		words = maxf(words, Brush.wide(lead.d.name, font_px(20), true) + Brush.wide(side_of(lead), font_px(14)) + px(20))
		middle = mini(rows.size(), 8) * px(38) + (px(6) if not rows.is_empty() else 0.0)
	var c := px(CMD)
	var gap := px(4)
	var tail := cmds.size() * (c + gap)
	var need := face + px(8) + words + middle + tail + px(74)
	var left := map_box.end.x + px(10)
	var room := view.x - left - px(4)
	if need > room: # the squares give way, the words stay
		c = floorf((room - (need - tail)) / maxf(1, cmds.size()) - gap)
		need = room
	var x := clampf((view.x - need) / 2.0, left, view.x - need)
	var box := Rect2(x, view.y - px(LINE) - px(3), need, px(LINE))
	mid_box = box
	Brush.long(ci, "a_stroke", box.grow_individual(px(10), px(4), px(10), px(4)), 150, 330)
	Brush.long(ci, "a_line", Rect2(box.position.x + px(70), box.end.y - px(7), need - px(150), px(5)), 60, 200, Color(1, 1, 1, 0.9))
	walls[ci] = [box]
	# who: a dab of his owner's colour, and he steps out of it
	var f := Rect2(box.position.x + px(4), box.end.y - face - px(4), face, face)
	Brush.frame(ci, "a_dab_white", f.grow(px(1)), colour_of(lead).lerp(Color("2c2850"), 0.28) if not lead.d.has("resource") else Color("6c6a88"))
	Brush.picture(ci, face_of(lead), f.grow(-px(5)))
	walls[ci].append(f)
	x = f.end.x + px(8)
	var y := box.position.y
	Brush.text(ci, Vector2(x, y + px(17)), lead.d.name, font_px(20), Brush.GOLD, -1, true)
	if many:
		Brush.text(ci, Vector2(x + Brush.wide(lead.d.name, font_px(20), true) + px(7), y + px(18)), "%d" % sel.some().size() if kinds.size() == 1 else "%d/%d" % [sel.some().size(), all.size()], font_px(15), Brush.DIM, -1, true)
		_crowd(ci, sel.some(), Rect2(x, y + px(31), words - px(10), px(30)))
	else:
		Brush.text(ci, Vector2(x + Brush.wide(lead.d.name, font_px(20), true) + px(7), y + px(18)), side_of(lead), font_px(14), Brush.DIM)
		_numbers(ci, lead, Rect2(x, y + px(30), px(122), px(38)))
	x += words
	if kinds.size() > 1:
		for k: Dictionary in kinds:
			if not k.active:
				_kind(ci, Rect2(x, y + px(12), px(36), px(48)), k)
				x += each
	for i in mini(rows.size(), 8):
		_made(ci, Rect2(x, y + px(14), px(35), px(44)), rows[i])
		x += px(38)
	# and what he can do
	card_box = Rect2(box.end.x - tail - px(44), y, tail, box.size.y)
	card.queue_redraw()
	card.set_meta("c", c)


## Everybody of the active kind as a small bar, as full as he has life: who is hurt is seen at once.
func _crowd(ci: Control, us: Array, r: Rect2) -> void:
	var n := us.size()
	var lines := 3 if n > 8 else (2 if n > 4 else 1)
	var per := maxi(4, ceili(float(n) / lines))
	var w := r.size.x / per
	var h := minf(r.size.y / lines, px(11))
	for i in n:
		var o: RefCounted = us[i]
		var q := Rect2(r.position + Vector2(i % per * w, i / per * h), Vector2(maxf(2.0, w - px(2.5)), h - px(3)))
		_life(ci, q, o.hp / o.hp_max, o.shield / o.shield_max if o.shield_max > 0.0 else 0.0)


func _life(ci: Control, q: Rect2, part: float, shield: float) -> void:
	ci.draw_rect(q.grow(px(1)), Color(Brush.INK, 0.9))
	ci.draw_rect(Rect2(q.position, Vector2(q.size.x * part, q.size.y)), Brush.life(part))
	if shield > 0.0:
		ci.draw_rect(Rect2(q.position, Vector2(q.size.x * shield, q.size.y * 0.4)), Brush.SHIELD)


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
		Brush.fitted(ci, Vector2(r.position.x, r.end.y - px(8)), busy[0], font_px(14), r.size.x, Brush.CREAM)
	elif bars.size() == 1:
		var x := r.position.x - px(2)
		for m: Array in marks_of(o):
			var q := Rect2(x, r.end.y - px(18), px(18) + Brush.wide(m[1], font_px(14), true) + px(6), px(18))
			Brush.picture(ci, m[0], Rect2(q.position, Vector2(px(17), px(17))))
			Brush.text(ci, Vector2(x + px(18), q.get_center().y), m[1], font_px(14), Brush.CREAM, -1, true)
			spot(ci, q, {"id": m[3], "tip": func() -> Dictionary: return m[2]})
			x += q.size.x
		if o.structure:
			for m: Array in facts_of(o).slice(0, 1):
				Brush.text(ci, Vector2(x + px(4), r.end.y - px(9)), m[0] + "  " + m[1], font_px(14), Brush.DIM)


func _kind(ci: Control, r: Rect2, k: Dictionary) -> void:
	var id: String = "k_" + k.kind
	var st := state(id, r)
	Brush.picture(ci, Kit.kind(k.d.art), Rect2(r.position, Vector2(r.size.x, r.size.x)).grow(px(1) if st > 0 else 0.0), Color.WHITE if st > 0 else Color(0.86, 0.84, 0.92))
	Brush.text(ci, Vector2(r.end.x, r.position.y + px(29)), str(k.us.size()), font_px(15), Brush.CREAM, 1, true, true)
	Brush.bar(ci, Rect2(r.position.x + px(1), r.end.y - px(8), r.size.x - px(2), px(6)), k.life, Brush.life(k.life))
	ci.spots.append({"r": r, "id": id, "wants": true, "act": pick_kind.bind(k.kind), "tip": func() -> Dictionary: return {"name": k.d.name, "key": "Tab"}})


func _made(ci: Control, r: Rect2, q: Dictionary) -> void:
	var st := state(q.id, r)
	Brush.picture(ci, q.pic, Rect2(r.position, Vector2(r.size.x, r.size.x)), Color.WHITE if q.live else Color(0.62, 0.6, 0.72))
	if q.part >= 0.0:
		Brush.bar(ci, Rect2(r.position.x + px(1), r.end.y - px(8), r.size.x - px(2), px(6)), q.part, q.col)
	if st > 0:
		Brush.picture(ci, Kit.icon("cancel"), Rect2(r.position + Vector2(r.size.x * 0.5, 0), Vector2(r.size.x, r.size.x) * 0.5))
	spot(ci, r, q)


func draw_card(ci: Control) -> void:
	if play.select.ids.is_empty():
		return
	var c: float = ci.get_meta("c", px(CMD))
	var x := card_box.position.x
	var y := card_box.position.y + px(7)
	for q: Array in commands():
		var s: Dictionary = q[1]
		var r := Rect2(x, y, c, c)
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
		if s.k != "" and s.k != "Escape":
			Brush.text(ci, Vector2(r.get_center().x, r.end.y + px(8)), s.k, font_px(14), Color(Brush.DIM, 0.55) if s.err != "" else Brush.GOLD, 0, true)
		command_spot(ci, Rect2(r.position - Vector2(px(2), px(4)), Vector2(c + px(4), px(LINE) - px(6))), q[0], s)
		x += c + px(4)
