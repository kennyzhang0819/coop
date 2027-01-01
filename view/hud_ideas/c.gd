extends "res://view/hud_ideas/base.gd"
## Idea C, A Hand of Cards: the army is held like cards, a card a kind, the one commanded drawn out of the hand. The map is a sheet of paper
## pinned up at the upper right with the stores written on it; powers are pennants that hang down when they are ready. docs/hud-ideas.md

const MAP_W := 176.0
const PICTURE := Vector2(568, 590)
const WINDOW := Rect2(20, 76, 528, 480)
const TICKET := 46.0
const CARD := Vector2(216, 300)

var _sheet := Rect2()


func place_all() -> void:
	var k := px(MAP_W) / WINDOW.size.x
	var s := (PICTURE * k).round()
	_sheet = Rect2(view.x - s.x - px(2), px(1), s.x, s.y)
	map_box = Rect2(_sheet.position + WINDOW.position * k, WINDOW.size * k)
	minimap.edge(Brush.tex("frames/a_map"))
	minimap.aged(Color("ecd6a6"), 0.5)
	mid_box = Rect2(view.x * 0.3, view.y - px(110), view.x * 0.4, px(110))
	card_box = Rect2(view.x - px(260), view.y - px(150), px(260), px(150))


func draw_box(ci: Control, r: Rect2) -> Array:
	Brush.page(ci, "c_page", r.grow(px(5)), px(16))
	return [Brush.PEN, Brush.PALE, Color("8a2f2a"), Color("b02a22")]


func news_from() -> Array:
	return [Vector2(px(10), view.y - px(60)), true]


func draw_news(ci: Control, r: Rect2, a: float) -> Color:
	Brush.page(ci, "c_page", r.grow(px(3)), px(10), 40.0, Color(1, 1, 1, a))
	return Color("8a2f2a")


func error_at() -> Vector2:
	return Vector2(view.x / 2, view.y - px(165))


func draw_under_map(ci: Control) -> void:
	Brush.frame(ci, "c_map", _sheet)
	# the land is drawn over the sheet, so the rose of the winds is in draw_over_map
	walls[ci] = [_sheet]
	var all := stock()
	var y := _sheet.position.y + (map_box.position.y - _sheet.position.y) * 0.56
	var x := map_box.position.x + px(6)
	var step := (map_box.size.x - px(4)) / 3.0
	for q: Array in all:
		Brush.picture(ci, Kit.icon(q[0]), Rect2(x, y - px(9), px(18), px(18)))
		Brush.fitted(ci, Vector2(x + px(20), y), q[1], font_px(17), step - px(21), Color("b02a22") if q[2] else Brush.PEN, -1, true)
		spot(ci, Rect2(x, y - px(11), step, px(22)), {"id": "stock_" + q[0], "tip": func() -> Dictionary: return {"name": q[3]}})
		x += step


func draw_over_map(ci: Control) -> void:
	var s := Vector2(112, 112) # its corner with the rose
	var k := _sheet.size.x / PICTURE.x
	ci.draw_texture_rect_region(Brush.tex("frames/c_rose"), Rect2(_sheet.end - s * k * 0.94, s * k), Rect2(Vector2.ZERO, s))
	Brush.text(ci, Vector2(_sheet.position.x - px(8), px(16)), clock_text(), font_px(17), Brush.CREAM, 1, true, true)


## Bookmarks that look out at the lower left: idle workers, the army, the groups.
func draw_row(ci: Control) -> void:
	var b := px(44)
	var x := px(8)
	var y := view.y - px(41)
	for h: Dictionary in helpers():
		_mark(ci, Rect2(x, y, b, b), h, h.text, "", Color("d9663c") if h.id == "idle" else Color("b9a06e"))
		x += b + px(3)
	x += px(6)
	for g: Dictionary in group_list():
		_mark(ci, Rect2(x, y, b, b), g, str(g.count), str(g.n), Color("f0c860") if g.on else Color("6f86b8"))
		x += b + px(3)
	set_meta("marks_end", x)


func _mark(ci: Control, r: Rect2, q: Dictionary, count: String, n: String, col: Color) -> void:
	var st := state(q.id, Rect2(r.position, Vector2(r.size.x, view.y - r.position.y)))
	if st > 0 or q.get("on", false):
		r.position.y -= px(5)
	Brush.frame(ci, "c_mark", r.grow_individual(0, 0, 0, px(4)), col)
	Brush.picture(ci, q.pic, Rect2(r.position + Vector2(px(6), px(4)), Vector2(px(33), px(33))))
	if n != "":
		Brush.text(ci, r.position + Vector2(px(8), px(10)), n, font_px(17), Brush.GOLD, 0, true, true)
	Brush.text(ci, Vector2(r.end.x - px(5), view.y - px(9)), count, font_px(15), Brush.CREAM, 1, true, true)
	spot(ci, Rect2(r.position, Vector2(r.size.x, view.y - r.position.y)), q)


func draw_top(ci: Control) -> void:
	var m := Rect2(px(8), px(6), px(30), px(30))
	Brush.picture(ci, Kit.icon("menu"), m.grow(px(2) if state("menu", m) > 0 else 0.0))
	spot(ci, m, {"id": "menu", "act": func() -> void: menu.open(true), "tip": func() -> Dictionary: return {"name": "Menu", "key": "F10"}})
	var all := powers()
	if all.is_empty():
		return
	var w := px(44)
	var step := px(50)
	var x := roundf(view.x / 2.0 - step * all.size() / 2.0 + px(3))
	var dye: Color = Units.OWNERS[0]
	for p: Dictionary in all:
		var ready: bool = p.left <= 0.0
		# rolled up while it waits, and coming down with the last tenth of it
		var full := px(62)
		var down := full if ready else lerpf(px(33), full, clampf(1.0 - p.part * 10.0, 0.0, 1.0) * 0.5)
		var r := Rect2(x, 0, w, down)
		var st := state(p.k, r)
		if st > 0 and ready:
			down += px(3)
		var t := Brush.tex("frames/c_pennant")
		var cut := t.get_width() * down / w # its lower end stays as it is
		var src := Rect2(0, t.get_height() - cut, t.get_width(), cut)
		var at := Rect2(x, px(3), w, down)
		ci.draw_texture_rect_region(t, at, src, dye.lightened(0.12) if ready else Color(0.50, 0.50, 0.62))
		ci.draw_texture_rect_region(Brush.tex("frames/c_pennant_gold"), at, src, Color(1.2, 1.2, 1.2) if p.aimed else (Color.WHITE if ready else Color(0.62, 0.6, 0.66)))
		if ready:
			Brush.picture(ci, p.pic, Rect2(x + px(4), at.end.y - px(55), px(36), px(36)).grow(px(2) if st > 0 or p.aimed else 0.0), Color(1, 1, 1, 1).lerp(Color(1.15, 1.12, 1.0), breath()))
		else:
			Brush.text(ci, Vector2(x + w / 2, at.end.y - px(19)), wait_text(p.left), font_px(15), Brush.CREAM, 0, true, true)
		spot(ci, Rect2(x, 0, w, maxf(down, px(36))), p)
		x += step
	var rod := Rect2(view.x / 2.0 - step * all.size() / 2.0 - px(10), -px(3), step * all.size() + px(20), px(15))
	Brush.long(ci, "c_rod", rod, 36, 36)


# --- the hand ---

func draw_panel(ci: Control) -> void:
	var sel: RefCounted = play.select
	var all: Array = sel.them()
	if all.is_empty():
		mid_box = Rect2(view.x / 2, view.y, 0, 0)
		return
	var kinds := kind_list()
	var from: float = get_meta("marks_end", px(200)) + px(8)
	var to: float = view.x - px(5 * (TICKET + 2)) - px(14)
	var big := CARD * px(96) / CARD.x
	var small := CARD * px(74) / CARD.x
	if kinds.size() == 1:
		_single(ci, kinds[0], from, to, big)
		return
	var lap := minf(small.x - px(5), (to - from - big.x - px(10)) / maxf(1.0, kinds.size() - 1))
	var wide_ := lap * (kinds.size() - 1) + big.x
	var x := clampf(view.x * 0.47 - wide_ / 2.0, from, maxf(from, to - wide_))
	var act := 0
	var places: Array = []
	for i in kinds.size():
		if kinds[i].active:
			act = i
		var s := big if kinds[i].active else small
		places.append(x + s.x / 2.0)
		x += big.x - px(3) if kinds[i].active else lap
	var mid := (places[0] + places[-1]) / 2.0 as float
	mid_box = Rect2(places[0] - small.x / 2, view.y - small.y + px(18), wide_, small.y)
	walls[ci] = []
	var order := range(kinds.size())
	order.erase(act)
	order.append(act) # the one drawn out lies on top
	for i: int in order:
		var k: Dictionary = kinds[i]
		var s := big if k.active else small
		var off: float = (places[i] - mid) / maxf(1.0, wide_)
		var id: String = "k_" + k.kind
		var low := view.y - s.y + (px(8) if k.active else px(5) + absf(off) * px(10))
		var r := Rect2(places[i] - s.x / 2, low, s.x, s.y)
		if state(id, r) > 0 and not k.active:
			r.position.y -= px(7)
		_card(ci, r, k.d, k.us[0], str(k.us.size()), k.life, k.shield, 0.0 if k.active else off * 0.22, k.active)
		ci.spots.push_front({"r": r, "id": id, "wants": true, "act": pick_kind.bind(k.kind), "tip": func() -> Dictionary: return {"name": k.d.name, "key": "Tab"}})
		walls[ci].append(r)


func _card(ci: Control, r: Rect2, d: Dictionary, o: RefCounted, count: String, life_: float, shield: float, turn: float, on: bool) -> void:
	var foot := Vector2(r.get_center().x, r.end.y)
	ci.draw_set_transform(foot, turn)
	var q := Rect2(r.position - foot, r.size)
	Brush.frame(ci, "c_card", q, Color(1.06, 1.05, 1.0) if on else Color(0.90, 0.88, 0.90))
	var w := q.size.x
	if on:
		ci.draw_rect(Rect2(q.position + Vector2(w * 0.10, w * 1.035), Vector2(w * 0.8, w * 0.03)), colour_of(o))
	Brush.picture(ci, face_of(o), Rect2(q.position + Vector2(w * 0.09, w * 0.15), Vector2(w * 0.82, w * 0.82)), Color.WHITE if on else Color(0.93, 0.92, 0.95))
	if life_ >= 0.0:
		Brush.bar(ci, Rect2(q.position + Vector2(w * 0.15, w * 0.955), Vector2(w * 0.70, px(8))), life_, Brush.life(life_))
	if shield >= 0.0:
		Brush.bar(ci, Rect2(q.position + Vector2(w * 0.15, w * 0.89), Vector2(w * 0.70, px(6))), shield, Brush.SHIELD)
	Brush.fitted(ci, q.position + Vector2(w * 0.5, w * 1.14), d.name, font_px(16) if on else font_px(13), w * 0.80, Brush.PEN, 0, true)
	if count != "":
		var b := px(27) if on else px(23)
		var at := q.position + Vector2(w - b * 0.95, -b * 0.18)
		Brush.frame(ci, "c_seal", Rect2(at, Vector2(b, b)))
		Brush.text(ci, at + Vector2(b, b) * 0.49, count, font_px(16) if on else font_px(14), Brush.CREAM, 0, true, true)
	ci.draw_set_transform(Vector2.ZERO)


## One kind alone: its card, and a page beside it with what there is to know.
func _single(ci: Control, k: Dictionary, from: float, to: float, s: Vector2) -> void:
	var o: RefCounted = play.select.some()[0]
	var many: bool = k.us.size() > 1
	var rows: Array = [] if many else rows_of(o)
	var facts := [] if many else facts_of(o)
	var busy := [] if many else busy_of(o)
	var page := Vector2(px(178), px(78))
	if many:
		page.x = px(190)
	elif not rows.is_empty():
		page.x = maxf(page.x, mini(rows.size(), 8) * px(36) + px(36))
	elif facts.size() > 1:
		page.x = px(200)
	var wide_ := s.x + page.x - px(10)
	var x := clampf(view.x * 0.47 - wide_ / 2.0, from, maxf(from, to - wide_))
	var p := Rect2(x + s.x - px(12), view.y - page.y + px(4), page.x, page.y)
	var r := Rect2(x, view.y - s.y + px(8), s.x, s.y)
	mid_box = Rect2(x, r.position.y, wide_, s.y)
	walls[ci] = [r, p]
	Brush.page(ci, "c_page", p, px(16))
	_card(ci, r, k.d, o, str(k.us.size()) if many else "", k.life if not o.d.has("resource") else -1.0, k.shield, 0.0, true)
	x = p.position.x + px(20)
	var y := p.position.y + px(17)
	if many:
		# everybody of them, a stroke of the pen each
		var w := clampf((p.size.x - px(36)) / k.us.size(), px(4), px(11))
		var per := int((p.size.x - px(36)) / w)
		for i: int in mini(k.us.size(), per * 2):
			var part: float = k.us[i].hp / k.us[i].hp_max
			var q := Rect2(x + i % per * w, y - px(6) + i / per * px(28), w - px(2), px(24))
			ci.draw_rect(q, Color(Brush.PEN, 0.45))
			ci.draw_rect(Rect2(q.position.x, q.end.y - q.size.y * part, q.size.x, q.size.y * part), Brush.life(part).darkened(0.12))
		return
	if not rows.is_empty():
		for i in mini(rows.size(), 8):
			var q := Rect2(x + i * px(36) - px(4), y - px(7), px(34), px(34))
			var it: Dictionary = rows[i]
			Brush.picture(ci, it.pic, q.grow(-px(1)), Color.WHITE if it.live else Color(1, 1, 1, 0.55))
			if it.part >= 0.0:
				Brush.bar(ci, Rect2(q.position.x + px(2), q.end.y - px(6), q.size.x - px(4), px(6)), it.part, it.col)
			if state(it.id, q) > 0:
				Brush.picture(ci, Kit.icon("cancel"), Rect2(q.position + Vector2(q.size.x * 0.5, 0), q.size * 0.5))
			spot(ci, q, it)
		Brush.text(ci, Vector2(x, y + px(39)), busy[0], font_px(15), Brush.PEN, -1, true)
		return
	for b: Array in bars_of(o):
		var n := "%d / %d" % [ceili(b[0]), roundi(b[1])]
		ci.draw_circle(Vector2(x + px(4), y), px(5), Brush.PEN, true, -1.0, true)
		ci.draw_circle(Vector2(x + px(4), y), px(3.6), b[2], true, -1.0, true)
		x += px(13) + Brush.text(ci, Vector2(x + px(13), y), n, font_px(16), Brush.PEN, -1, true) + px(10)
	if bars_of(o).size() < 3:
		Brush.text(ci, Vector2(p.end.x - px(18), y), side_of(o), font_px(14), Brush.PALE, 1)
	x = p.position.x + px(18)
	y += px(25)
	if not busy.is_empty():
		Brush.bar(ci, Rect2(x, y - px(8), p.size.x - px(40), px(9)), busy[1], Brush.GOLD)
		Brush.text(ci, Vector2(x, y + px(13)), busy[0], font_px(15), Brush.PEN)
		return
	if not facts.is_empty():
		for m: Array in facts.slice(0, 2):
			Brush.text(ci, Vector2(x, y - px(3)), m[0], font_px(15), Brush.PALE)
			Brush.text(ci, Vector2(p.end.x - px(20), y - px(3)), m[1], font_px(15), Brush.PEN, 1, true)
			y += px(18)
		return
	for m: Array in marks_of(o):
		var q := Rect2(x, y - px(11), px(25) + Brush.wide(m[1], font_px(17), true) + px(10), px(26))
		Brush.picture(ci, m[0], Rect2(q.position, Vector2(px(24), px(24))))
		Brush.text(ci, Vector2(x + px(26), q.get_center().y), m[1], font_px(17), Brush.PEN, -1, true)
		spot(ci, q, {"id": m[3], "tip": func() -> Dictionary: return m[2]})
		x += q.size.x


# --- the tickets ---

## In the card's five columns, so that everything is always found in the same place; lines with nothing in them are left out.
func draw_card(ci: Control) -> void:
	var all := commands()
	if all.is_empty():
		card_box = Rect2(view, Vector2.ZERO)
		return
	# one that would stand in a line by itself goes to the end of the first with room there
	var at_ := {}
	var lines := {}
	for q: Array in all:
		lines[q[0] / 5] = lines.get(q[0] / 5, 0) + 1
	for q: Array in all:
		var to: int = q[0]
		if lines[q[0] / 5] == 1 and q[0] % 5 == 4:
			for l: int in lines:
				if l < q[0] / 5 and lines[l] > 0 and not at_.values().has(l * 5 + 4) and all.all(func(o: Array) -> bool: return o[0] != l * 5 + 4):
					lines[q[0] / 5] = 0
					to = l * 5 + 4
					break
		at_[q[0]] = to
	for l: int in lines.keys():
		if lines[l] == 0:
			lines.erase(l)
	var has: Array = lines.keys()
	has.sort()
	var b := px(TICKET)
	var g := px(2)
	var left := view.x - 5 * (b + g) - px(4)
	var top_ := view.y - has.size() * (b + g) - px(3)
	card_box = Rect2(left, top_, 5 * (b + g), view.y - top_)
	for q: Array in all:
		var i: int = q[0]
		var s: Dictionary = q[1]
		var r := Rect2(left + at_[i] % 5 * (b + g), top_ + has.find(at_[i] / 5) * (b + g), b, b)
		var st := state(s.id, r)
		var off: bool = s.err != "" and not s.has("cd")
		var at := r.grow(px(1.5))
		if st == 1 and s.err == "":
			at.position.y -= px(2)
		Brush.frame(ci, "c_ticket%d" % (1 + i % 2), at, Color(1.0, 0.86, 0.5) if s.get("on", false) else (Color(0.66, 0.64, 0.72, 0.9) if off else (Color.WHITE if st != 2 else Color(0.85, 0.82, 0.8))))
		Brush.picture(ci, s.pic, at.grow(-px(6)), tint_of(s))
		if s.has("cd"):
			Brush.pie(ci, at.get_center(), b * 0.42, s.cd, Color(0.16, 0.10, 0.18, 0.6))
			Brush.text(ci, at.get_center(), str(ceili(s.secs)), font_px(18), Brush.CREAM, 0, true, true)
		if s.get("auto", false):
			Brush.frame(ci, "a_ring", at, Color("d9663c"))
		if s.k != "" and s.k != "Escape":
			Brush.text(ci, at.position + Vector2(px(9), px(10)), s.k, font_px(15), Brush.DIM if off else Brush.GOLD, 0, true, true)
		if s.get("badge", "") != "":
			Brush.text(ci, at.end - Vector2(px(6), px(10)), s.badge, font_px(15), Brush.CREAM, 1, true, true)
		command_spot(ci, r, i, s)
