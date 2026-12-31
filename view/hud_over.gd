extends Control
## What floats over the land: the selection box, what is wrong, alarms and news, and the tooltip of what the pointer is on.

const Kit := preload("res://view/hud_kit.gd")
const Top := preload("res://view/hud_top.gd")

var hud: CanvasLayer
var spots: Array = []
var said := "" # the error showing
var news: Array = [] # {s, pic, col, at, t}

var _said_t := 0.0


func _init(h: CanvasLayer) -> void:
	hud = h


func lay_out() -> void:
	pass


func clear() -> void:
	news.clear()
	said = ""
	spots.clear()


func error(s: String) -> void:
	said = s
	_said_t = 2.6


func tell(s: String, pic: String, col: Color, at: Vector2) -> void:
	news = news.filter(func(n: Dictionary) -> bool: return n.s != s)
	news.append({"s": s, "pic": pic, "col": col, "at": at, "t": 7.0})
	if news.size() > 5:
		news.pop_front()


func age(delta: float) -> void:
	_said_t -= delta
	if _said_t <= 0.0:
		said = ""
	for n: Dictionary in news:
		n.t -= delta
	news = news.filter(func(n: Dictionary) -> bool: return n.t > 0.0)


func _draw() -> void:
	spots.clear()
	var u: float = hud.u
	var play: Node = hud.play
	if play.orders.boxing:
		var r: Rect2 = play.orders.box()
		if r.size.length() > hud.px(7):
			draw_rect(r, Color(Kit.GOOD, 0.10))
			Kit.frame(self, r.grow(1), Color(Kit.INK, 0.6), u + 2)
			Kit.frame(self, r, Kit.GOOD, u)
	if said != "":
		Kit.loud(self, Vector2(hud.view.x / 2, hud.mid_box.position.y - hud.px(44)), said, hud.font_px(20), Color(Kit.BAD.lightened(0.2), clampf(_said_t * 2.0, 0.0, 1.0)))
	if play.paused and not hud.menu.visible:
		Kit.loud(self, Vector2(hud.view.x / 2, hud.view.y * 0.3), "Paused", hud.font_px(30), Kit.BRASS_LIT)
	_news(u)
	if not play.orders.boxing and not hud.menu.visible:
		var s: Dictionary = hud.spot_at(play.orders.mouse)
		if s.has("tip") and s.tip != null:
			_tip(s.tip.call(), s.r, u)


func _news(u: float) -> void:
	var h: float = hud.px(26)
	var y: float = hud.map_box.position.y - hud.px(50) - news.size() * (h + hud.px(3))
	for n: Dictionary in news:
		var a := clampf(n.t, 0.0, 1.0)
		var f: int = hud.font_px(16)
		var r := Rect2(hud.px(4), y, h + Kit.wide(n.s, f, true) + hud.px(16), h)
		draw_rect(r, Color(Kit.INK, 0.66 * a))
		draw_rect(Rect2(r.position, Vector2(u * 2, h)), Color(n.col, a))
		Kit.picture(self, n.pic, Rect2(r.position + Vector2(u * 2, 0), Vector2(h, h)).grow(-u * 1), Color(1, 1, 1, a))
		Kit.text(self, Vector2(r.position.x + h + hud.px(8), r.get_center().y), n.s, f, Color(n.col, a), -1, true)
		spots.append({"r": r, "id": "news" + n.s, "act": func() -> void: hud.play.look(n.at)})
		y += h + hud.px(3)


## {name, key, costs: [[glyph, number]], text, more, bad, lines: [[left, right]]}
func _tip(t: Dictionary, near: Rect2, u: float) -> void:
	var pad: float = hud.px(9)
	var f: int = hud.font_px(16)
	var row: float = hud.px(19)
	var most: float = hud.px(270)
	var head: String = t.name + (" (%s)" % t.key if t.get("key", "") != "" else "")
	var body := Kit.lines(t.get("text", ""), f, most - pad * 2)
	var costs: Array = t.get("costs", [])
	var wide := Kit.wide(head, hud.font_px(18), true)
	for l in body:
		wide = maxf(wide, Kit.wide(l, f))
	var bad: String = t.get("bad", "")
	var more: String = t.get("more", "")
	wide = maxf(wide, maxf(Kit.wide(bad, f), Kit.wide(more, f)))
	var cw := 0.0
	for c: Array in costs:
		cw += hud.px(24) + Kit.wide(c[1], f, true) + hud.px(10)
	for l: Array in t.get("lines", []):
		cw = maxf(cw, Kit.wide(l[0] + "    " + l[1], f))
	wide = maxf(wide, cw)
	var tall: float = hud.px(22) + (hud.px(22) if not costs.is_empty() else 0.0) + body.size() * row + (row if more != "" else 0.0) + (row if bad != "" else 0.0) + t.get("lines", []).size() * row
	var s := Vector2(wide + pad * 2, tall + pad * 2 - hud.px(3))
	var p := Vector2(near.get_center().x - s.x / 2, near.position.y - s.y - hud.px(6))
	if hud.card_box.encloses(near.grow(-1)):
		p = Vector2(hud.view.x - s.x - hud.px(6), hud.card_box.position.y - s.y - hud.px(6))
	elif near.position.y < hud.view.y / 2:
		p.y = near.end.y + hud.px(12)
	elif hud.mid_box.encloses(near.grow(-1)):
		p.y = minf(p.y, hud.mid_box.position.y - s.y - hud.px(28))
	p = p.clamp(Vector2.ONE * hud.px(4), hud.view - s - Vector2.ONE * hud.px(4)).round()
	var box := Rect2(p, s.round())
	draw_rect(box, Color(Kit.DEEP, 0.96))
	Kit.frame(self, box, Kit.INK, u)
	Kit.frame(self, box.grow(-u), Kit.BRASS, u)
	var x: float = p.x + pad
	var y: float = p.y + pad + hud.px(8)
	Kit.text(self, Vector2(x, y), head, hud.font_px(18), Kit.BRASS_LIT, -1, true)
	y += hud.px(21)
	if not costs.is_empty():
		var cx := x
		var p0: RefCounted = hud.play.me()
		for c: Array in costs:
			Top.glyph(self, c[0], Rect2(cx - hud.px(2), y - hud.px(12), hud.px(24), hud.px(24)))
			var poor: bool = c[0] == "ore" and p0.ore < float(c[1]) or c[0] == "oil" and p0.gas < float(c[1]) or c[0] == "supply" and p0.supply + float(c[1]) > p0.supply_max
			cx += hud.px(24)
			cx += Kit.text(self, Vector2(cx, y), c[1], f, Kit.BAD if poor else Kit.TEXT, -1, true) + hud.px(10)
		y += hud.px(21)
	for l in body:
		Kit.text(self, Vector2(x, y), l, f, Kit.TEXT)
		y += row
	for l: Array in t.get("lines", []):
		Kit.text(self, Vector2(x, y), l[0], f, Kit.DIM)
		Kit.text(self, Vector2(box.end.x - pad, y), l[1], f, Kit.TEXT, 1, true)
		y += row
	if more != "":
		Kit.text(self, Vector2(x, y), more, f, Kit.DIM)
		y += row
	if bad != "":
		Kit.text(self, Vector2(x, y), bad, f, Kit.BAD)
