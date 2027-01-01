extends "res://view/hud_over.gd"
## What floats over the land, for the HUD ideas: the same as today's, on what the idea is made of.

const Brush := preload("res://view/hud_ideas/brush.gd")


func _init(h: CanvasLayer) -> void:
	super(h)


func _draw() -> void:
	spots.clear()
	var play: Node = hud.play
	if play.orders.boxing:
		var r: Rect2 = play.orders.box()
		if r.size.length() > hud.px(7):
			draw_rect(r, Color(Brush.GOOD, 0.10))
			Kit.frame(self, r.grow(1), Color(Brush.INK, 0.5), hud.u + 2)
			Kit.frame(self, r, Brush.GOOD, hud.u)
	if said != "":
		Brush.text(self, hud.error_at(), said, hud.font_px(20), Color(Brush.BAD.lightened(0.15), clampf(_said_t * 2.0, 0.0, 1.0)), 0, true, true)
	if play.paused and not hud.menu.visible:
		Brush.text(self, Vector2(hud.view.x / 2, hud.view.y * 0.3), "Paused", hud.font_px(30), Brush.GOLD, 0, true, true)
	_papers()
	if not play.orders.boxing and not hud.menu.visible:
		var s: Dictionary = hud.spot_at(play.orders.mouse)
		if s.get("tip") != null:
			_note(s.tip.call(), s.r)


func _papers() -> void:
	var h: float = hud.px(26)
	var gap: float = hud.px(5)
	var from: Array = hud.news_from()
	var y: float = from[0].y - (news.size() * (h + gap) if from[1] else 0.0)
	for n: Dictionary in news:
		var a := clampf(n.t, 0.0, 1.0)
		var f: int = hud.font_px(16)
		var r := Rect2(from[0].x, y, h + Brush.wide(n.s, f, true) + hud.px(18), h)
		var ink: Color = hud.draw_news(self, r, a)
		var bad: bool = n.col == Kit.BAD or n.col == Kit.WARN
		var pic: String = Kit.icon("bell") if bad else n.pic
		Brush.picture(self, pic, Rect2(r.position + Vector2(hud.px(3), 0), Vector2(h, h)).grow(hud.px(1)), Color(1, 1, 1, a))
		Brush.text(self, Vector2(r.position.x + h + hud.px(8), r.get_center().y), n.s, f, Color(ink, a), -1, true)
		spots.append({"r": r, "id": "news" + n.s, "act": func() -> void: hud.play.look(n.at)})
		y += h + gap


## The tooltip: {name, key, costs, text, more, bad, lines} as in hud_over.gd.
func _note(t: Dictionary, near: Rect2) -> void:
	var pad: float = hud.px(13)
	var f: int = hud.font_px(16)
	var big: int = hud.font_px(18)
	var row: float = hud.px(19)
	var body := Kit.lines(t.get("text", ""), f, hud.px(250))
	var costs: Array = t.get("costs", [])
	var lines: Array = t.get("lines", [])
	var key: String = t.get("key", "")
	var bad: String = t.get("bad", "")
	var more: String = t.get("more", "")
	var wide: float = Brush.wide(t.name, big, true) + (Brush.wide(key, f, true) + hud.px(22) if key != "" else 0.0)
	for l: String in Array(body) + [bad, more]:
		wide = maxf(wide, Brush.wide(l, f))
	for l: Array in lines:
		wide = maxf(wide, Brush.wide(l[0] + "     " + l[1], f))
	var cw := 0.0
	for c: Array in costs:
		cw += hud.px(33) + Brush.wide(c[1], f, true)
	wide = maxf(wide, cw)
	var tall: float = hud.px(20) + (hud.px(23) if not costs.is_empty() else 0.0) + (body.size() + lines.size() + int(more != "") + int(bad != "")) * row
	var s := Vector2(wide + pad * 2, tall + pad * 2 - hud.px(3)).round()
	var p := Vector2(near.get_center().x - s.x / 2, near.position.y - s.y - hud.px(8))
	if near.position.y < hud.view.y / 2:
		p.y = near.end.y + hud.px(10)
	elif hud.tip_above(near) > 0.0:
		p.y = minf(p.y, hud.tip_above(near) - s.y - hud.px(6))
	p = p.clamp(Vector2.ONE * hud.px(4), hud.view - s - Vector2.ONE * hud.px(4)).round()
	var box := Rect2(p, s)
	var ink: Array = hud.draw_box(self, box)
	var x: float = p.x + pad
	var y: float = p.y + pad + hud.px(8)
	Brush.text(self, Vector2(x, y), t.name, big, ink[2], -1, true)
	if key != "":
		Brush.text(self, Vector2(box.end.x - pad, y), key, f, ink[1], 1, true)
	y += hud.px(21)
	if not costs.is_empty():
		var cx := x
		var me: RefCounted = hud.play.me()
		for c: Array in costs:
			Brush.picture(self, Kit.icon(c[0]), Rect2(cx - hud.px(2), y - hud.px(10), hud.px(20), hud.px(20)))
			var poor: bool = c[0] == "ore" and me.ore < float(c[1]) or c[0] == "oil" and me.gas < float(c[1]) or c[0] == "supply" and me.supply + float(c[1]) > me.supply_max
			cx += hud.px(21)
			cx += Brush.text(self, Vector2(cx, y), c[1], f, ink[3] if poor else ink[0], -1, true) + hud.px(12)
		y += hud.px(22)
	for l in body:
		Brush.text(self, Vector2(x, y), l, f, ink[0])
		y += row
	for l: Array in lines:
		Brush.text(self, Vector2(x, y), l[0], f, ink[1])
		Brush.text(self, Vector2(box.end.x - pad, y), l[1], f, ink[0], 1, true)
		y += row
	if more != "":
		Brush.text(self, Vector2(x, y), more, f, ink[1])
		y += row
	if bad != "":
		Brush.text(self, Vector2(x, y), bad, f, ink[3], -1, true)
