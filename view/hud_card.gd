extends Control
## The command card, five by three.

const Kit := preload("res://view/hud_kit.gd")
const BTN := 48.0
const GAP := 3.0
const PAD := 10.0

var hud: CanvasLayer
var spots: Array = []


func _init(h: CanvasLayer) -> void:
	hud = h


func want() -> Vector2:
	return Vector2(5, 3) * hud.px(BTN) + Vector2(4, 2) * hud.px(GAP) + Vector2.ONE * hud.px(PAD) * 2


func lay_out() -> void:
	pass


func square(i: int) -> Rect2:
	var b: float = hud.px(BTN)
	return Rect2(hud.card_box.position + Vector2.ONE * hud.px(PAD) + Vector2(i % 5, i / 5) * (b + hud.px(GAP)), Vector2(b, b))


func _draw() -> void:
	var u: float = hud.u
	Kit.block(self, hud.card_box, u)
	Kit.well(self, hud.card_box.grow(-hud.px(PAD) + u * 2), u, 0.6)
	spots.clear()
	var all: Array = hud.play.card.squares()
	for i in 15:
		var r := square(i)
		var s: Dictionary = all[i]
		if s.is_empty():
			draw_rect(r, Color(Kit.INK, 0.28))
			continue
		_square(r, s, u)
		spots.append({"r": r, "id": s.id, "act": func() -> void: hud.play.orders.do(s), "tip": func() -> Dictionary: return tip(s)})
		if s.has("auto"):
			spots[-1].alt = func() -> void: hud.play.orders.switch_auto(s.id)


func _square(r: Rect2, s: Dictionary, u: float) -> void:
	var off: bool = s.err != ""
	var st: int = 4 if off else (3 if s.get("on", false) else hud.state(s.id, r))
	Kit.button(self, r, u, st)
	var inner := r.grow(-u * 2)
	if st == 2:
		inner.position.y += u
	var waits: bool = s.has("cd")
	var tint := Color.WHITE
	if off and not waits:
		tint = Color(0.42, 0.38, 0.36, 0.75)
	elif s.get("poor", false):
		tint = Color(0.72, 0.62, 0.58)
	Kit.picture(self, s.pic, inner, tint)
	if waits:
		Kit.sweep(self, r.grow(-u), s.cd)
		Kit.loud(self, r.get_center(), str(ceili(s.secs)), hud.font_px(18), Kit.TEXT)
	if s.k != "" and s.k != "Escape":
		var f: int = hud.font_px(13)
		draw_rect(Rect2(r.position + Vector2(u, u), Vector2(Kit.wide(s.k, f, true) + hud.px(5), hud.px(13))), Color(Kit.INK, 0.78))
		Kit.text(self, r.position + Vector2(u + hud.px(2.5), u + hud.px(6.5)), s.k, f, Kit.DIM if off else Kit.BRASS_LIT, -1, true)
	if s.has("auto"): # what it does by itself: corners, lit when on
		var c: Color = Kit.BRASS_LIT if s.auto else Kit.EDGE
		var n: float = hud.px(9)
		for q: Vector2 in [Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN, Vector2.ONE]:
			var at := r.position + u * Vector2.ONE + (r.size - Vector2.ONE * u * 2) * q
			draw_rect(Rect2(at, Vector2(n, u * 2) * (Vector2.ONE - q * 2)).abs(), c)
			draw_rect(Rect2(at, Vector2(u * 2, n) * (Vector2.ONE - q * 2)).abs(), c)
	if s.get("badge", "") != "":
		Kit.loud(self, r.end - Vector2(hud.px(4), hud.px(8)), s.badge, hud.font_px(14), Kit.TEXT, 1)


static func tip(s: Dictionary) -> Dictionary:
	var costs: Array = []
	if s.has("cost"):
		if s.cost[0] > 0:
			costs.append(["ore", str(int(s.cost[0]))])
		if s.cost[1] > 0:
			costs.append(["oil", str(int(s.cost[1]))])
	if s.get("supply", 0) > 0:
		costs.append(["supply", str(s.supply).trim_suffix(".0")])
	if s.get("energy", 0) > 0:
		costs.append(["energy", str(int(s.energy))])
	if s.get("time", 0) > 0:
		costs.append(["time", str(int(s.time))])
	if s.get("wait", 0) > 0:
		costs.append(["time", str(s.wait).trim_suffix(".0")])
	var more := PackedStringArray()
	if s.get("gives", 0) > 0:
		more.append("+%d supply" % s.gives)
	if s.has("range"):
		more.append("Range %s" % str(s.range).trim_suffix(".0"))
	return {"name": s.name, "key": "Esc" if s.k == "Escape" else s.k, "costs": costs, "text": s.text, "more": "   ".join(more) if not s.has("auto") else "By itself: %s (right click)" % ("on" if s.auto else "off"), "bad": s.err}
