extends "res://view/hunt/bar.gd"
## The hero of Last Stand in the middle below, with his health as a thick ring, and his four skills at his sides; when he is low the edge of the
## screen says so too.

const LOW := 0.35


func _draw() -> void:
	spots.clear()
	hud.walls[self] = []
	var w: RefCounted = hunt.w
	if hud.menu.visible or w != hunt.play.world:
		return
	var m: RefCounted = hunt.m
	var now := Time.get_ticks_msec()
	var h: Dictionary = m.hero_told(w)
	_danger(h, now)
	_hero(h, clampf((now - _old) / 1000.0, 0.0, 0.1))
	_old = now
	var mid := face_mid()
	var y: float = hud.view.y - px(14.0 + SKILL / 2.0)
	var step := px(SKILL + 10.0)
	var near := px(FACE / 2.0 + 20.0 + SKILL / 2.0)
	var x := [mid.x - near - step, mid.x - near, mid.x + near, mid.x + near + step]
	var all: Array = m.skills(w)
	for i in mini(4, all.size()):
		var s: Dictionary = all[i]
		var id: String = s.k
		_round(Vector2(x[i], y), px(SKILL / 2.0), Brush.icon(s.icon), LETTERS[id], id, s.err == "", s.left, s.cd)
		_better(Vector2(x[i], y), px(SKILL / 2.0), id, now)
		if s.get("n", -1) >= 0:
			_dots(Vector2(x[i], y + px(SKILL / 2.0 - 3.0)), s.n, maxi(2, s.n))
		_spot(Vector2(x[i], y), px(SKILL / 2.0), id, func() -> void: hunt.take(id), func() -> Dictionary: return {"name": s.name, "key": LETTERS[id], "text": s.text, "lines": [["Cooldown", "%d s" % int(s.cd)]]})


## The edge of the screen, red while he is low: it beats faster the lower he is.
func _danger(h: Dictionary, now: int) -> void:
	var part: float = h.hp / maxf(1.0, h.hp_max)
	if h.id == 0 or part >= LOW:
		return
	var much := 1.0 - part / LOW
	var beat := 0.6 + 0.4 * sin(now * lerpf(0.005, 0.011, much)) if Settings.motion else 0.8
	var col := Color(0.85, 0.06, 0.05, (0.20 + 0.30 * much) * beat)
	var none := Color(col, 0.0)
	var v: Vector2 = hud.view
	var d := px(90)
	for q: Array in [[Vector2.ZERO, Vector2(v.x, 0), Vector2(v.x - d, d), Vector2(d, d)], [Vector2(v.x, 0), v, v - Vector2(d, d), Vector2(v.x - d, d)],
			[v, Vector2(0, v.y), Vector2(d, v.y - d), v - Vector2(d, d)], [Vector2(0, v.y), Vector2.ZERO, Vector2(d, d), Vector2(d, v.y - d)]]:
		draw_polygon(PackedVector2Array(q), PackedColorArray([col, col, none, none]))


func _hero(h: Dictionary, delta: float) -> void:
	var mid := face_mid()
	var r := px(FACE / 2.0)
	var box := Rect2(mid - Vector2(r, r), Vector2(r, r) * 2.0)
	var there: bool = h.id != 0
	Brush.frame(self, "a_dab", box.grow(px(7)))
	Brush.picture(self, Brush.kind(h.art), box.grow(-px(13)), Color.WHITE if there else Color(0.3, 0.3, 0.34))
	var part: float = h.hp / maxf(1.0, h.hp_max) if there else 0.0
	_life = maxf(part, _life - delta * 0.5) if Settings.motion and there else part
	var ring := r - px(3)
	draw_circle(mid, ring, Color(0.05, 0.04, 0.05, 0.9), false, px(10), true)
	_arc(mid, ring, _life, Color(Brush.CREAM, 0.85), px(7))
	_arc(mid, ring, part, Brush.life(part), px(7))
	if h.level > 0:
		_arc(mid, r + px(6), h.part, EMBER, px(2.5))
	_better(mid, r, "hero", Time.get_ticks_msec())
	_nature(Vector2(mid.x, mid.y + r - px(4)))
	if not there:
		Brush.text(self, mid, str(ceili(h.back)), hud.font_px(38), Brush.CREAM, 0, true, true)
	_spot(mid, r, "hero", hunt.hero, func() -> Dictionary: return {"name": h.name, "key": "F", "text": "The camera follows your hero. Press again to let go.",
		"lines": [["Health", "%d / %d" % [ceili(h.hp), roundi(h.hp_max)]] if there else ["Returns after", "%d s" % ceili(h.back)]]})


## What he does by himself, with how much of it there is: his size, his eyes, his Puffs.
func _nature(at: Vector2) -> void:
	var n: Dictionary = hunt.m.nature(hunt.w)
	var r := Rect2(at - Vector2(px(25), px(13)), Vector2(px(50), px(26)))
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.07, 0.05, 0.06, 0.95)
	box.border_color = hunt.light
	box.set_border_width_all(maxi(1, int(px(1.5))))
	box.set_corner_radius_all(int(px(13)))
	box.draw(get_canvas_item(), r)
	Brush.picture(self, Brush.icon(n.icon), Rect2(r.position + Vector2(px(4), px(3)), Vector2(px(20), px(20))))
	Brush.text(self, Vector2(r.end.x - px(14), at.y), str(int(n.n)), hud.font_px(17), hunt.light, 0, true)
	spots.push_front({"r": r, "id": "nature", "act": func() -> void: pass, "tip": func() -> Dictionary: return {"name": n.name, "text": n.text}})


## A step was bought: gold goes out from what has become better.
func _better(mid: Vector2, r: float, col: String, now: int) -> void:
	var t: float = (now - hunt.tree.bought.get(col, -9999)) / 700.0
	if t >= 1.0:
		return
	var far := 1.0 - pow(1.0 - t, 3.0) if Settings.motion else 0.3
	draw_circle(mid, r, Color(Brush.GOLD, 0.55 * (1.0 - t)), true, -1.0, true)
	draw_circle(mid, r * (1.0 + 0.6 * far), Color(Brush.GOLD, 1.0 - t), false, px(4.0 * (1.0 - t) + 1.0), true)
