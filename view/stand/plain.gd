extends Control
## A stand-in for bar.gd until that is there: the hero's life, four skills, and the tree as buttons at the lower right.

const Brush := preload("res://view/hud/brush.gd")
var hero: Control
var spots: Array = []


func _init(h: Control) -> void:
	hero = h
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _draw() -> void:
	spots.clear()
	var hud: CanvasLayer = hero.hud
	size = hud.view
	hud.walls[self] = []
	if hud.menu.visible or hero.m.h.is_empty():
		return
	var b: float = hud.px(58)
	var t: Dictionary = hero.m.hero_told(hero.w)
	var x: float = size.x / 2.0 - b * 2.4
	var y: float = size.y - b - hud.px(26)
	Brush.bar(self, Rect2(x, y + b + hud.px(8), b * 4.8, hud.px(10)), t.hp / t.hp_max, Brush.life(t.hp / t.hp_max))
	if t.back > 0.0:
		Brush.text(self, Vector2(size.x / 2.0, y - hud.px(24)), "%d" % ceili(t.back), hud.font_px(40), Brush.CREAM, 0, true, true)
	for s: Dictionary in hero.m.skills(hero.w):
		var r := Rect2(x, y, b, b)
		_square(r, s.icon, hero.arm.get("skill", "") == s.k, s.err == "", s.left)
		Brush.text(self, r.position + Vector2(hud.px(5), b - hud.px(9)), s.k.to_upper(), hud.font_px(16), Brush.CREAM, -1, true, true)
		spots.append({"r": r, "act": hero._arm.bind({"skill": s.k}), "name": s.name, "text": s.text})
		x += b * 1.2
	var c: float = hud.px(38)
	var n := 0
	for col: String in ["q", "w", "e", "r", "hero"]:
		for q: Dictionary in hero.m.tree(hero.w).filter(func(o: Dictionary) -> bool: return o.col == col):
			var r := Rect2(size.x - c * 1.15 * (10 - n * 2 - (1 if q.side == 2 else 0)) - hud.px(10), size.y - c * 1.15 * q.step - hud.px(10), c, c)
			_square(r, q.icon, q.state == "taken", q.state in ["can", "taken"], 0.0)
			if q.state in ["can", "poor"]:
				Brush.text(self, r.end - Vector2(hud.px(2), hud.px(7)), str(q.cost), hud.font_px(13), Brush.GOLD if q.state == "can" else Brush.BAD, 1, true, true)
			spots.append({"r": r, "act": hero.buy.bind(q.id), "name": q.name, "text": q.text})
		n += 1
	for q: Dictionary in spots:
		if q.r.has_point(hero.play.orders.mouse):
			Brush.text(self, Vector2(size.x / 2.0, y - hud.px(20)), "%s: %s" % [q.name, q.text], hud.font_px(18), Brush.CREAM, 0, true, true)


func _square(r: Rect2, icon: String, on: bool, can: bool, left: float) -> void:
	draw_rect(r, Color("2a1c20"))
	Brush.picture(self, Brush.icon(icon), r.grow(-3), Color.WHITE if can else Color(0.4, 0.4, 0.46))
	Brush.edge(self, r, hero.light if on else Color(hero.light, 0.4), 3.0 if on else 1.5)
	if left > 0.0:
		Brush.text(self, r.get_center(), str(ceili(left)), hero.hud.font_px(22), Brush.CREAM, 0, true, true)
