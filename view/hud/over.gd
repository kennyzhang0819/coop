extends Control
## What floats over the land: the selection box, what is wrong, alarms and news, and the tooltip of what the pointer is on.

const Brush := preload("res://view/hud/brush.gd")
const LOUD := 5.0
const SAME := 18.0 # cells: what is told from so near while a large word stands is the same thing again

var hud: CanvasLayer
var spots: Array = []
var said := "" # the error showing
var news: Array = [] # {s, pic, col, at, t}
var loud := {} # what is announced: {s, more, pic, col, at, t}

var _said_t := 0.0


func _init(h: CanvasLayer) -> void:
	hud = h


func lay_out() -> void:
	pass


func clear() -> void:
	loud = {}
	news.clear()
	said = ""
	spots.clear()


func error(s: String) -> void:
	said = s
	_said_t = 2.6


func tell(s: String, pic: String, col: Color, at: Vector2) -> void:
	if not loud.is_empty() and _same(at, loud.at):
		return
	news = news.filter(func(n: Dictionary) -> bool: return n.s != s)
	news.append({"s": s, "pic": pic, "col": col, "at": at, "t": 7.0})
	if news.size() > 5:
		news.pop_front()


## Large, in the middle under the powers, for what nobody may miss. One at a time.
func announce(s: String, more: String, pic: String, col := Brush.CREAM, at := Vector2.ZERO) -> void:
	loud = {"s": s, "more": more, "pic": pic, "col": col, "at": at, "t": long()}
	news = news.filter(func(n: Dictionary) -> bool: return not _same(n.at, at))


## Vector2.ZERO is no place.
static func _same(a: Vector2, b: Vector2) -> bool:
	return a != Vector2.ZERO and b != Vector2.ZERO and a.distance_to(b) < SAME


## In Last Stand the middle belongs to the fight: smaller there, close under the gates, and soon gone.
func long() -> float:
	return 2.2 if hud.stands() else LOUD


func _call() -> void:
	if hud.stands():
		_call_small()
		return
	var t: float = LOUD - loud.t
	var a := clampf(minf(t * 5.0, loud.t * 1.6), 0.0, 1.0)
	var f: int = hud.font_px(30)
	var b: float = hud.px(46)
	var wide: float = b + hud.px(10) + Brush.wide(loud.s, f, true)
	var y: float = maxf(hud.view.y * 0.20, hud.bosses.below() + hud.px(28)) - (hud.px(10) * pow(1.0 - clampf(t * 4.0, 0.0, 1.0), 2.0) if hud.Settings.motion else 0.0)
	var x: float = (hud.view.x - wide) / 2.0
	Brush.picture(self, loud.pic, Rect2(x, y - b / 2.0, b, b), Color(1, 1, 1, a))
	Brush.text(self, Vector2(x + b + hud.px(10), y), loud.s, f, Color(loud.col, a), -1, true, true)
	if loud.more != "":
		Brush.text(self, Vector2(hud.view.x / 2.0, y + hud.px(32)), loud.more, hud.font_px(18), Color(Brush.CREAM, a), 0, true, true)


func _call_small() -> void:
	var a := clampf(minf((long() - loud.t) * 6.0, loud.t * 2.5), 0.0, 1.0)
	var f: int = hud.font_px(20)
	var b: float = hud.px(26)
	var y: float = maxf(hud.px(98), hud.bosses.below() + hud.px(16))
	var x: float = (hud.view.x - b - hud.px(6) - Brush.wide(loud.s, f, true)) / 2.0
	Brush.picture(self, loud.pic, Rect2(x, y - b / 2.0, b, b), Color(1, 1, 1, a))
	Brush.text(self, Vector2(x + b + hud.px(6), y), loud.s, f, Color(loud.col, a), -1, true, true)
	if loud.more != "":
		Brush.text(self, Vector2(hud.view.x / 2.0, y + hud.px(20)), loud.more, hud.font_px(15), Color(Brush.CREAM, a), 0, true, true)


func age(delta: float) -> void:
	if not loud.is_empty():
		loud.t -= delta
		if loud.t <= 0.0:
			loud = {}
	_said_t -= delta
	if _said_t <= 0.0:
		said = ""
	for n: Dictionary in news:
		n.t -= delta
	news = news.filter(func(n: Dictionary) -> bool: return n.t > 0.0)


func _draw() -> void:
	spots.clear()
	var play: Node = hud.play
	if play.orders.boxing:
		var r: Rect2 = play.orders.box()
		if r.size.length() > hud.px(7):
			_lasso(r)
	if said != "":
		Brush.text(self, hud.error_at(), said, hud.font_px(20), Color(Brush.BAD.lightened(0.15), clampf(_said_t * 2.0, 0.0, 1.0)), 0, true, true)
	if play.paused and not hud.menu.visible:
		Brush.text(self, Vector2(hud.view.x / 2, hud.view.y * 0.3), "Paused", hud.font_px(30), Brush.GOLD, 0, true, true)
	_papers()
	if not loud.is_empty() and not hud.menu.visible:
		_call()
	if not play.orders.boxing and not hud.menu.visible:
		var s: Dictionary = hud.spot_at(play.orders.mouse)
		if s.get("tip") != null:
			_note(s.tip.call(), s.r)


## The box that selects: four strokes that cross at the corners, as one draws a frame.
func _lasso(r: Rect2) -> void:
	draw_rect(r, Color(Brush.GOOD, 0.10))
	var w: float = hud.px(6)
	var o: float = hud.px(5)
	for q: Array in [[r.position + Vector2(-o, 0), r.size.x + o * 2, 0.0], [Vector2(r.position.x - o, r.end.y), r.size.x + o * 2, 0.0],
			[r.position + Vector2(0, -o), r.size.y + o * 2, PI / 2], [Vector2(r.end.x, r.position.y - o), r.size.y + o * 2, PI / 2]]:
		draw_set_transform(q[0], q[2])
		Brush.long(self, "a_bar", Rect2(-hud.px(1), -w * 0.75, q[1] + hud.px(2), w * 1.5), 60, 90, Color(Brush.INK, 0.75))
		Brush.long(self, "a_bar", Rect2(0, -w / 2, q[1], w), 60, 90, Color("a6ee7c"))
	draw_set_transform(Vector2.ZERO)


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
		var bad: bool = n.col == Brush.BAD or n.col == Brush.WARN
		var pic: String = Brush.icon("bell") if bad else n.pic
		Brush.picture(self, pic, Rect2(r.position + Vector2(hud.px(3), 0), Vector2(h, h)).grow(hud.px(1)), Color(1, 1, 1, a))
		Brush.text(self, Vector2(r.position.x + h + hud.px(8), r.get_center().y), n.s, f, Color(ink, a), -1, true, true)
		spots.append({"r": r, "id": "news" + n.s, "act": func() -> void: hud.play.look(n.at)})
		y += h + gap


## The tooltip: {name, key, costs, text, more, bad, lines}.
func _note(t: Dictionary, near: Rect2) -> void:
	var pad: float = hud.px(13)
	var f: int = hud.font_px(16)
	var big: int = hud.font_px(18)
	var row: float = hud.px(19)
	var body := Brush.lines(t.get("text", ""), f, hud.px(250))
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
			Brush.picture(self, Brush.icon(c[0]), Rect2(cx - hud.px(2), y - hud.px(10), hud.px(20), hud.px(20)))
			var poor: bool = c[0] == "ore" and me.ore < float(c[1]) or c[0] == "oil" and me.gas < float(c[1]) or c[0] == "army" and me.supply + float(c[1]) > me.supply_max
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
