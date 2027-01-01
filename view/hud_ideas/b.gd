extends "res://view/hud_ideas/base.gd"
## Idea B, The Cairn: what the moor is made of, in the two lower corners. The map in a frame of wood and stone with the one selected beside it;
## commands are stones laid on one another from the corner up, one for each there is. The middle is open down to the edge. docs/hud-ideas.md

const MAP_W := 170.0
const STONE_ := 47.0
const PICTURE := Vector2(576, 524) # the frame, and the window in it
const WINDOW := Rect2(24, 22, 528, 480)

var _map_frame := Rect2()


func place_all() -> void:
	var k := px(MAP_W) / WINDOW.size.x
	var s := (PICTURE * k).round()
	_map_frame = Rect2(px(2), view.y - s.y - px(1), s.x, s.y)
	map_box = Rect2((_map_frame.position + WINDOW.position * k).round(), (WINDOW.size * k).round())
	minimap.white()
	minimap.aged(Color.WHITE, 0.0)
	mid_box = Rect2(_map_frame.end.x, view.y - px(88), px(300), px(88))
	card_box = Rect2(view.x - px(280), view.y - px(150), px(280), px(150))


func draw_box(ci: Control, r: Rect2) -> Array:
	Brush.page(ci, "b_page", r.grow(px(5)), px(18))
	return [Brush.CREAM, Brush.DIM, Brush.GOLD, Brush.BAD]


func news_from() -> Array:
	return [Vector2(px(92) if not group_list().is_empty() else px(8), _map_frame.position.y - px(44)), true]


func draw_news(ci: Control, r: Rect2, a: float) -> Color:
	Brush.long(ci, "b_tag", r.grow_individual(px(3), px(2), px(3), px(2)), 24, 24, Color(1, 1, 1, a))
	return Brush.CREAM


func error_at() -> Vector2:
	return Vector2(view.x / 2, view.y - px(120))


func draw_under_map(ci: Control) -> void:
	ci.draw_rect(map_box.grow(px(3)), Color(0.07, 0.06, 0.12))


func draw_over_map(ci: Control) -> void:
	Brush.frame(ci, "b_map", _map_frame)


## Helpers in wells above the map, groups as tags of wood up the left edge.
func draw_row(ci: Control) -> void:
	walls[ci] = [_map_frame]
	var b := px(34)
	var at := Vector2(px(6), _map_frame.position.y - b - px(3))
	for h: Dictionary in helpers():
		var r := Rect2(at, Vector2(b, b))
		var st := state(h.id, r)
		Brush.frame(ci, "b_well", r, Color.WHITE if st == 0 else Color(1.35, 1.3, 1.4))
		Brush.picture(ci, h.pic, r.grow(-px(4)))
		if h.has("life"):
			Brush.bar(ci, Rect2(r.position.x + px(4), r.end.y - px(8), b - px(8), px(5)), h.life, Brush.life(h.life))
		if h.text != "":
			Brush.text(ci, r.end - Vector2(px(3), px(8)), h.text, font_px(15), h.col, 1, true, true)
		spot(ci, r, h)
		at.x += b + px(3)
	Brush.text(ci, Vector2(_map_frame.end.x - px(6), at.y + b - px(9)), clock_text(), font_px(17), Brush.CREAM, 1, true, true)
	var groups := group_list()
	groups.reverse()
	at = Vector2(px(4), at.y - px(33))
	for g: Dictionary in groups:
		var r := Rect2(at, Vector2(px(82), px(30)))
		var st := state(g.id, r)
		Brush.frame(ci, "b_tag", r, Color(1.5, 1.25, 0.85) if g.on else (Color.WHITE if st == 0 else Color(1.2, 1.2, 1.2)))
		Brush.text(ci, r.position + Vector2(px(12), r.size.y / 2), str(g.n), font_px(18), Brush.GOLD, 0, true, true)
		Brush.picture(ci, g.pic, Rect2(r.position + Vector2(px(22), px(1)), Vector2(px(28), px(28))))
		Brush.text(ci, Vector2(r.end.x - px(9), r.get_center().y), str(g.count), font_px(16), Brush.CREAM, 1, true, true)
		spot(ci, r, g)
		at.y -= px(32)


func draw_top(ci: Control) -> void:
	var m := Rect2(px(6), px(6), px(34), px(34))
	Brush.frame(ci, "b_stone1", m.grow(px(2)), Color.WHITE if state("menu", m) == 0 else Color(1.2, 1.2, 1.2))
	Brush.picture(ci, Kit.icon("menu"), m.grow(-px(5)))
	spot(ci, m, {"id": "menu", "act": func() -> void: menu.open(true), "tip": func() -> Dictionary: return {"name": "Menu", "key": "F10"}})
	# a board at the upper right
	var f := font_px(18)
	var ws: Array = []
	var wide_ := px(24)
	var all := stock()
	for q: Array in all:
		ws.append(px(26) + maxf(Brush.wide(q[1], f, true), px(30)) + px(12))
		wide_ += ws[-1]
	var box := Rect2(view.x - wide_ - px(4), px(4), wide_, px(32))
	Brush.long(ci, "b_tag", box, 24, 24)
	walls[ci] = [box]
	var x := box.position.x + px(14)
	for i in all.size():
		var q: Array = all[i]
		Brush.picture(ci, Kit.icon(q[0]), Rect2(x, box.get_center().y - px(12), px(24), px(24)))
		Brush.text(ci, Vector2(x + px(28), box.get_center().y), q[1], f, Brush.BAD if q[2] else Brush.CREAM, -1, true, true)
		spot(ci, Rect2(x, box.position.y, ws[i], box.size.y), {"id": "stock_" + q[0], "tip": func() -> Dictionary: return {"name": q[3]}})
		x += ws[i]
	# the powers stand along the right edge, where nobody fights
	var b := px(STONE_)
	var y := box.end.y + px(8)
	var i := 0
	for p: Dictionary in powers():
		var r := Rect2(view.x - b - px(5), y, b, b)
		_stone(ci, r, i, {"id": p.k, "pic": p.pic, "on": p.aimed, "k": "", "err": ""}, p.left > 0.0)
		if p.left > 0.0:
			Brush.pie(ci, r.get_center() + Vector2(0, -px(0.5)), b * 0.36, p.part, Color(0.10, 0.08, 0.18, 0.62))
			Brush.text(ci, r.get_center(), wait_text(p.left), font_px(17), Brush.CREAM, 0, true, true)
		elif not p.aimed:
			Brush.frame(ci, "b_stone_lit", r, Color(1, 1, 1, breath() - 0.15))
		spot(ci, r, p)
		y += b + px(3)
		i += 1


func _stone(ci: Control, r: Rect2, i: int, s: Dictionary, dull := false) -> void:
	var st := state(s.id, r)
	var tint := Color(0.78, 0.76, 0.84) if dull or s.err != "" else (Color.WHITE if st == 0 else Color(1.16, 1.14, 1.1))
	var q := r
	if st == 2:
		q.position.y += px(1.5)
	Brush.frame(ci, "b_stone%d" % (1 + i * 7 % 3), q, tint)
	if "/kinds/" in s.pic and s.err == "": # a light behind it: most of them are as dark as the stone
		ci.draw_circle(q.get_center(), q.size.x * 0.31, Color(0.66, 0.74, 0.95, 0.42), true, -1.0, true)
	Brush.picture(ci, s.pic, q.grow(-q.size.x * (0.13 if "/kinds/" in s.pic else 0.17)), Color(0.6, 0.6, 0.7) if dull else tint_of(s))
	if s.get("on", false) or st == 1 and s.err == "":
		Brush.frame(ci, "b_stone_lit", q, Color.WHITE if s.get("on", false) else Color(1, 1, 1, 0.55))


# --- beside the map ---

func draw_panel(ci: Control) -> void:
	var sel: RefCounted = play.select
	var all: Array = sel.sorted()
	if all.is_empty():
		mid_box.size.x = 0.0
		return
	var lead: RefCounted = sel.some()[0]
	var ring := px(100)
	var f := Rect2(_map_frame.end.x - px(3), view.y - ring - px(1), ring, ring)
	var h := px(86)
	var kinds := kind_list()
	var many := all.size() > 1
	var by_kind := all.size() > 24 # so many that only the kinds can be told apart
	var cell := px(30)
	var rows: Array = [] if many else rows_of(lead)
	var facts := [] if many else facts_of(lead)
	var inside := px(170)
	if by_kind:
		inside = kinds.size() * px(48)
	elif many:
		inside = ceilf(maxi(all.size(), 8) / 2.0) * cell
	elif not rows.is_empty():
		inside = maxf(inside, maxf(mini(rows.size(), 10) * px(36), Brush.wide(lead.d.name, font_px(20), true) + px(84)))
	else:
		inside = maxf(inside, Brush.wide(lead.d.name, font_px(20), true) + Brush.wide(side_of(lead), font_px(14)) + px(16))
	inside = maxf(inside, Brush.wide(lead.d.name, font_px(20), true) + px(70))
	var board := Rect2(f.end.x - px(34), view.y - h - px(3), inside + px(60), h)
	Brush.long(ci, "b_plank", board, 60, 60)
	mid_box = board
	walls[ci] = [board, f]
	# the one in the ring, before his owner's colour
	Brush.frame(ci, "b_ring", f)
	ci.draw_circle(f.get_center(), ring * 0.35, colour_of(lead).lerp(Color("2a2442"), 0.45) if not lead.d.has("resource") else Color("4c4866"), true, -1.0, true)
	Brush.picture(ci, face_of(lead), Rect2(f.get_center() - Vector2.ONE * ring * 0.37, Vector2.ONE * ring * 0.74))
	var bars := bars_of(lead)
	var x := f.end.x + px(6)
	var y := board.position.y
	Brush.text(ci, Vector2(x, y + px(15)), lead.d.name, font_px(20), Brush.GOLD, -1, true, true)
	var nw := Brush.wide(lead.d.name, font_px(20), true) + px(8)
	if many:
		Brush.text(ci, Vector2(x + nw, y + px(16)), "%d of %d" % [sel.some().size(), all.size()], font_px(15), Brush.CREAM, -1, false, true)
		if by_kind:
			for k: Dictionary in kinds:
				_kind(ci, Rect2(x, y + px(27), px(45), px(47)), k)
				x += px(48)
			return
		var per := ceili(maxi(all.size(), 8) / 2.0)
		for i in all.size():
			_soul(ci, Rect2(Vector2(x + i % per * cell, y + px(24) + i / per * (cell - px(1))), Vector2(cell - px(1), cell - px(2))), all[i], sel.kind())
		return
	Brush.text(ci, Vector2(x + nw, y + px(16)), side_of(lead), font_px(14), Brush.DIM, -1, false, true)
	y += px(27)
	if rows.is_empty():
		for b: Array in bars:
			var q := Rect2(x, y, px(140), px(15) if bars.size() < 3 else px(13))
			Brush.bar(ci, q, b[0] / maxf(1.0, b[1]), b[2])
			Brush.text(ci, q.get_center(), "%d / %d" % [ceili(b[0]), roundi(b[1])], font_px(14), Brush.CREAM, 0, true, true)
			y += q.size.y
		var busy := busy_of(lead)
		if not busy.is_empty():
			Brush.text(ci, Vector2(x, y + px(12)), busy[0], font_px(15), Brush.CREAM, -1, false, true)
		elif bars.size() < 3:
			y += px(3)
			for m: Array in marks_of(lead):
				if lead.structure and not lead.d.armed and m[3] == "speed":
					continue
				var q := Rect2(x, y, px(24) + Brush.wide(m[1], font_px(16), true) + px(9), px(24))
				Brush.picture(ci, m[0], Rect2(q.position, Vector2(px(23), px(23))))
				Brush.text(ci, Vector2(x + px(25), q.get_center().y), m[1], font_px(16), Brush.CREAM, -1, true, true)
				spot(ci, q, {"id": m[3], "tip": func() -> Dictionary: return m[2]})
				x += q.size.x
			for m: Array in facts.slice(0, 1):
				Brush.text(ci, Vector2(x + px(3), y + px(12)), m[0], font_px(14), Brush.DIM, -1, false, true)
				x += Brush.wide(m[0], font_px(14)) + px(7)
				x += Brush.text(ci, Vector2(x + px(3), y + px(12)), m[1], font_px(15), Brush.CREAM, -1, true, true) + px(10)
		return
	# a queue or passengers, its life beside the name
	if not bars.is_empty():
		Brush.bar(ci, Rect2(x + nw + Brush.wide(side_of(lead), font_px(14)), y - px(17), px(62), px(11)), bars[0][0] / bars[0][1], bars[0][2])
	for i in mini(rows.size(), 10):
		_made(ci, Rect2(x + i * px(36), y - px(1), px(34), px(34)), rows[i])
	var busy := busy_of(lead)
	if not busy.is_empty():
		Brush.text(ci, Vector2(x, y + px(42)), busy[0], font_px(15), Brush.CREAM, -1, false, true)


func _soul(ci: Control, r: Rect2, o: RefCounted, kind: String) -> void:
	var id := "u%d" % o.id
	var st := state(id, r)
	var on: bool = o.kind == kind
	Brush.frame(ci, "b_well", r, Color(2.3, 1.75, 1.0) if on else (Color(1.25, 1.25, 1.35, 1.0) if st == 0 else Color(1.3, 1.3, 1.4)))
	Brush.picture(ci, Kit.kind(o.d.art), r.grow_individual(-px(2), -px(1), -px(2), -px(5)), Color.WHITE if on or st > 0 else Color(0.9, 0.89, 0.95))
	Brush.bar(ci, Rect2(r.position.x + px(3), r.end.y - px(6), r.size.x - px(6), px(4)), o.hp / o.hp_max, Brush.life(o.hp / o.hp_max))
	if o.shield_max > 0.0:
		Brush.bar(ci, Rect2(r.position.x + px(3), r.end.y - px(9), r.size.x - px(6), px(3)), o.shield / o.shield_max, Brush.SHIELD)
	ci.spots.append({"r": r, "id": id, "wants": true, "act": panel.pick.bind(o.id), "tip": func() -> Dictionary: return {"name": o.d.name}})


func _kind(ci: Control, r: Rect2, k: Dictionary) -> void:
	var id: String = "k_" + k.kind
	var st := state(id, r)
	Brush.frame(ci, "b_well", r, Color(2.3, 1.75, 1.0) if k.active else (Color(1.25, 1.25, 1.35, 1.0) if st == 0 else Color(1.3, 1.3, 1.4)))
	Brush.picture(ci, Kit.kind(k.d.art), r.grow_individual(-px(3), -px(2), -px(3), -px(8)))
	Brush.text(ci, Vector2(r.end.x - px(3), r.end.y - px(16)), str(k.us.size()), font_px(16), Brush.CREAM, 1, true, true)
	Brush.bar(ci, Rect2(r.position.x + px(4), r.end.y - px(9), r.size.x - px(8), px(5)), k.life, Brush.life(k.life))
	ci.spots.append({"r": r, "id": id, "wants": true, "act": pick_kind.bind(k.kind), "tip": func() -> Dictionary: return {"name": k.d.name, "key": "Tab"}})


func _made(ci: Control, r: Rect2, q: Dictionary) -> void:
	var st := state(q.id, r)
	Brush.frame(ci, "b_well", r, Color.WHITE if st == 0 else Color(1.3, 1.3, 1.4))
	Brush.picture(ci, q.pic, r.grow_individual(-px(3), -px(2), -px(3), -px(5)), Color.WHITE if q.live else Color(0.62, 0.6, 0.72))
	if q.part >= 0.0:
		Brush.bar(ci, Rect2(r.position.x + px(4), r.end.y - px(8), r.size.x - px(8), px(5)), q.part, q.col)
	if st > 0:
		Brush.picture(ci, Kit.icon("cancel"), Rect2(r.position + Vector2(r.size.x * 0.5, 0), r.size * 0.5))
	spot(ci, r, q)


# --- the cairn ---

func draw_card(ci: Control) -> void:
	var all := commands()
	if all.is_empty():
		card_box = Rect2(view, Vector2.ZERO)
		return
	var b := px(STONE_)
	var g := px(1)
	var i := 0
	var line := 0
	var top_ := view.y
	while i < all.size():
		var n := mini(5, all.size() - i)
		var y := view.y - px(3) - (line + 1) * (b - px(1))
		var wide_ := n * (b + g)
		# every other course lies half a stone to the left, as a mason lays them
		var x := view.x - px(4) - wide_ - (b * 0.5 if line % 2 == 1 and n < 5 else 0.0)
		for j in n:
			var s: Dictionary = all[i + j][1]
			var r := Rect2(x + j * (b + g), y, b, b)
			_stone(ci, r, i + j + line, s)
			if s.has("cd"):
				Brush.pie(ci, r.get_center(), b * 0.36, s.cd)
				Brush.text(ci, r.get_center(), str(ceili(s.secs)), font_px(18), Brush.CREAM, 0, true, true)
			if s.get("auto", false):
				Brush.frame(ci, "b_stone_lit", r, Color(0.8, 1.2, 0.7))
			if s.k != "" and s.k != "Escape":
				Brush.text(ci, r.position + Vector2(px(9), px(10)), s.k, font_px(15), Brush.DIM if s.err != "" else Brush.GOLD, 0, true, true)
			if s.get("badge", "") != "":
				Brush.text(ci, r.end - Vector2(px(5), px(10)), s.badge, font_px(15), Brush.CREAM, 1, true, true)
			command_spot(ci, r, all[i + j][0], s)
		i += n
		line += 1
		top_ = y
	card_box = Rect2(view.x - 5 * (b + g) - px(4), top_, 5 * (b + g) + px(4), view.y - top_)
