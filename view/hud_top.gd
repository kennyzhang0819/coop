extends Control
## Ore, oil and supply at the top right, the commander's powers in the middle, the menu button at the left.

const Kit := preload("res://view/hud_kit.gd")

var hud: CanvasLayer
var spots: Array = []


func _init(h: CanvasLayer) -> void:
	hud = h


func lay_out() -> void:
	pass


func _draw() -> void:
	spots.clear()
	var u: float = hud.u
	var r := Rect2(hud.px(6), hud.px(6), hud.px(62), hud.px(24))
	Kit.button(self, r, u, hud.state("menu", r))
	Kit.text(self, r.get_center(), "Menu", hud.font_px(15), Kit.TEXT, 0, true)
	spots.append({"r": r, "id": "menu", "act": func() -> void: hud.menu.open(true), "tip": func() -> Dictionary: return {"name": "Menu", "key": "F10"}})
	_stock(u)
	_powers(u)


func _stock(u: float) -> void:
	var p: RefCounted = hud.play.me()
	var f: int = hud.font_px(19)
	var tight: bool = p.supply + 0.01 >= p.supply_max and p.supply_max < 200
	var all := [["ore", str(int(p.ore)), Kit.TEXT, "Ore", 78], ["oil", str(int(p.gas)), Kit.TEXT, "Oil", 72],
		["supply", "%s/%d" % [str(ceili(p.supply)), p.supply_max], Kit.BAD if tight else Kit.TEXT, "Supply", 88]]
	var wide := 0.0
	for q: Array in all:
		wide += hud.px(q[4])
	var h: float = hud.px(30)
	var box := Rect2(hud.view.x - wide - hud.px(18), 0, wide + hud.px(18), h + hud.px(4))
	draw_texture_rect(Kit.stone(Kit.grain(u)), box, true)
	draw_rect(Rect2(box.position, Vector2(u, box.size.y)), Kit.INK)
	draw_rect(Rect2(box.position.x + u, 0, u * 2, box.size.y), Kit.BRASS)
	draw_rect(Rect2(box.position.x, box.end.y - u, box.size.x, u), Kit.INK)
	draw_rect(Rect2(box.position.x + u, box.end.y - u * 3, box.size.x, u * 2), Kit.BRASS)
	draw_rect(Rect2(box.position.x + u, box.end.y - u * 4, box.size.x, u), Kit.BRASS_LIT)
	var x: float = box.position.x + hud.px(10)
	for q: Array in all:
		var r := Rect2(x, hud.px(3), hud.px(q[4]) - hud.px(4), hud.px(24))
		Kit.well(self, r, u)
		glyph(self, q[0], Rect2(r.position, Vector2(hud.px(24), hud.px(24))))
		Kit.text(self, Vector2(r.end.x - hud.px(6), r.get_center().y), q[1], f, q[2], 1, true)
		spots.append({"r": r, "id": "stock_" + q[0], "tip": func() -> Dictionary: return {"name": q[3]}})
		x += hud.px(q[4])


## The sign of what a thing costs.
static func glyph(ci: CanvasItem, what: String, r: Rect2) -> void:
	match what:
		"ore", "oil":
			Kit.picture(ci, what, r, Color.WHITE, true)
		"supply":
			Kit.picture(ci, Kit.icon("building"), r, Color.WHITE, true)
		"energy":
			Kit.picture(ci, Kit.icon("nova"), r, Color.WHITE, true)
		"time":
			Kit.picture(ci, Kit.icon("timewarp"), r, Color.WHITE, true)


func _powers(u: float) -> void:
	var play: Node = hud.play
	var w: RefCounted = play.world
	var p: RefCounted = play.me()
	var n: int = p.c.powers.size()
	if n == 0:
		return
	var b: float = hud.px(46)
	var gap: float = hud.px(3)
	var pad: float = hud.px(7)
	var face: float = hud.px(46)
	var wide := face + gap * 2 + n * (b + gap) - gap + pad * 2
	var box := Rect2(roundf((hud.view.x - wide) / 2.0), -u * 6, wide, b + pad * 2 + u * 4)
	Kit.block(self, box, u)
	var y := box.position.y + pad + u * 3
	var r := Rect2(box.position.x + pad, y, face, b)
	Kit.well(self, r, u)
	Kit.picture(self, Kit.kind(p.c.face), r.grow(-u * 2))
	spots.append({"r": r, "id": "face", "tip": func() -> Dictionary: return {"name": p.name, "text": ". ".join(p.c.rules) + "."}})
	var x: float = r.end.x + gap * 2
	for i in n:
		var k: String = p.c.powers[i]
		var d: Dictionary = w.Defs.POWERS[k]
		var left: float = maxf(0.0, (p.power_at.get(k, 0) - w.tick) * w.DT)
		var q := Rect2(x, y, b, b)
		var st: int = 3 if play.orders.aim.get("k", "") == k else (4 if left > 0.0 else hud.state(k, q))
		Kit.button(self, q, u, st)
		Kit.picture(self, Kit.icon(d.icon), q.grow(-u * 2), Color.WHITE if left <= 0.0 else Color(0.75, 0.7, 0.66))
		if left > 0.0:
			Kit.sweep(self, q.grow(-u), left / float(d.cd if left <= d.cd and w.tick * w.DT > d.first else maxf(d.first, left)))
			Kit.loud(self, q.get_center(), Kit.clock(ceilf(left)) if left >= 60.0 else str(ceili(left)), hud.font_px(17), Kit.TEXT)
		elif st == 0:
			Kit.frame(self, q, Color(Kit.BRASS_LIT, 0.55 + 0.45 * sin(Time.get_ticks_msec() / 260.0)), u)
		spots.append({"r": q, "id": k, "act": func() -> void: play.orders.call_power(k), "tip": func() -> Dictionary:
			return {"name": d.name, "key": "Alt+" + "QWER"[i], "costs": [["time", str(int(d.cd))]], "text": d.text, "bad": "Ready in " + Kit.clock(ceilf(left)) if left > 0.0 else ""}})
		x += b + gap
