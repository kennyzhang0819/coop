extends Control
## The run at a glance, above in the middle: the clock with a mark for each boss, what comes next, and the three gates and the keep as small bars
## that crack. And an arrow at the edge of the screen to what is being lost where one does not look.

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const WIDE := 440.0
const SHOWS := 6.0 # seconds an arrow stays
const WARNS := 10.0 # seconds before it comes, what comes next is red

var stand: Control
var hud: CanvasLayer
var spots: Array = []
var hurt: Array = [] # {id, p, t, broke}
var _life := {} # id -> [what it had, when it was last struck]


func _init(s: Control) -> void:
	stand = s
	hud = s.hud


func px(v: float) -> float:
	return hud.px(v)


func struck(id: Variant, broke: bool, p: Vector2) -> void:
	hurt = hurt.filter(func(q: Dictionary) -> bool: return q.id != id)
	hurt.append({"id": id, "p": p, "t": Time.get_ticks_msec(), "broke": broke})


func _draw() -> void:
	spots.clear()
	hud.walls[self] = []
	if hud.menu.visible or stand.w != stand.play.world:
		return
	if not stand.m.has_method("clock"): # the yard has no end and nothing to defend
		return
	_clock(stand.m.clock(stand.w))
	var all: Array = stand.m.defences(stand.w)
	var each := px(104)
	var x: float = hud.view.x / 2.0 - each * all.size() / 2.0
	for d: Dictionary in all:
		_defence(d, Rect2(x + px(6), px(58), each - px(12), px(8)))
		x += each
	_arrows()


func _clock(c: Dictionary) -> void:
	var wide := px(WIDE)
	var r := Rect2((hud.view.x - wide) / 2.0, px(24), wide, px(7))
	var part: float = clampf(c.t / c.end, 0.0, 1.0)
	draw_rect(r.grow(px(1.5)), Color(0.05, 0.04, 0.05, 0.75))
	draw_rect(Rect2(r.position, Vector2(wide * part, r.size.y)), Brush.GOLD)
	draw_rect(r.grow(px(1.5)), Color(Brush.CREAM, 0.25), false, maxf(1.0, px(1)))
	Brush.text(self, Vector2(r.position.x - px(10), r.get_center().y), Brush.clock(c.t), hud.font_px(22), Brush.CREAM, 1, true, true)
	Brush.text(self, Vector2(r.end.x + px(10), r.get_center().y), Brush.clock(c.end), hud.font_px(15), Brush.DIM, -1, true, true)
	for m: Dictionary in c.marks:
		if m.kind == "quiet":
			continue
		var b := px(22 if m.kind == "boss" else 11)
		var at := Vector2(r.position.x + wide * m.t / c.end, r.get_center().y)
		if m.kind == "boss":
			Brush.picture(self, Brush.icon("mark_boss"), Rect2(at - Vector2(b, b) / 2.0, Vector2(b, b)), Color(0.42, 0.42, 0.44, 0.9) if m.get("done", false) else Color.WHITE)
			spots.append({"r": Rect2(at - Vector2(b, b) / 2.0, Vector2(b, b)), "id": "boss_%d" % int(m.t), "tip": func() -> Dictionary: return {"name": m.name, "text": "At " + Brush.clock(m.t)}})
		else:
			draw_circle(at, b * 0.3, Color(Brush.INK, 0.9), true, -1.0, true)
			draw_circle(at, b * 0.2, Brush.DIM if m.get("done", false) else Color("ff4a3c"), true, -1.0, true)
	var next: Dictionary = c.get("next", {})
	if not next.is_empty():
		var near: bool = next.seconds < WARNS and next.get("kind", "") != "quiet"
		Brush.text(self, Vector2(hud.view.x / 2.0, px(43)), "%s in %s" % [next.name, Brush.clock(ceilf(next.seconds))], hud.font_px(15), Brush.BAD if near else Brush.CREAM, 0, true, true)


## Its name, what is left of it, and cracks in the bar as in the wall.
func _defence(d: Dictionary, r: Rect2) -> void:
	var now := Time.get_ticks_msec()
	var was: Array = _life.get(d.id, [d.life, -9999])
	if d.life < was[0] - 0.0005:
		was = [d.life, now]
	_life[d.id] = [d.life, was[1]]
	var fresh := 1.0 - clampf((now - was[1]) / 900.0, 0.0, 1.0)
	var broken: bool = d.state == "broken"
	var col: Color = Brush.DIM if broken else Brush.life(d.life)
	Brush.text(self, Vector2(r.get_center().x, r.end.y + px(10)), _short(d.name), hud.font_px(13), Color(Brush.DIM, 0.6) if broken else Brush.CREAM.lerp(Brush.BAD, fresh), 0, true, true)
	draw_rect(r.grow(px(1.5)), Color(0.05, 0.04, 0.05, 0.8))
	draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(d.life, 0.0, 1.0), r.size.y)), col.lerp(Color.WHITE, 0.5 * fresh))
	if d.get("ring", 1) > 1 and not broken: # the second wall of that side: a double edge
		draw_rect(r.grow(px(3.5)), Color(Brush.GOLD, 0.55), false, maxf(1.0, px(1)))
	if d.state != "whole":
		for i in 2 if not broken else 4:
			var x: float = r.position.x + r.size.x * [0.34, 0.68, 0.18, 0.86][i]
			draw_polyline(PackedVector2Array([Vector2(x, r.position.y - px(2)), Vector2(x + px(3), r.position.y + r.size.y * 0.4), Vector2(x - px(2), r.position.y + r.size.y * 0.65), Vector2(x + px(1), r.end.y + px(2))]), Color(0.05, 0.04, 0.05), px(2), true)
	spots.append({"r": r.grow_individual(0, px(4), 0, px(16)), "id": "defence_%s" % d.id, "act": stand.play.look.bind(d.p),
		"tip": func() -> Dictionary: return {"name": d.name, "text": "Broken" if broken else "", "lines": [] if broken else [["Health", "%d%%" % ceili(d.life * 100.0)]]}})


## Under a bar "The inner north gate" is "Inner north".
static func _short(s: String) -> String:
	return s.trim_prefix("The ").trim_suffix(" gate").capitalize()


## To what cracks or falls off the screen.
func _arrows() -> void:
	var now := Time.get_ticks_msec()
	hurt = hurt.filter(func(q: Dictionary) -> bool: return now - q.t < SHOWS * 1000.0)
	for q: Dictionary in hurt:
		if stand.play.words.on_screen(q.p) != Vector2.INF:
			continue
		var s: Vector2 = stand.play.words.toward(q.p)
		var at: Vector2 = stand.play.words.edge(s, px(40))
		var a := clampf((SHOWS * 1000.0 - (now - q.t)) / 800.0, 0.0, 1.0)
		var beat := 0.5 + 0.5 * sin(now * 0.012) if Settings.motion else 1.0
		var b := px(40)
		draw_circle(at, b * (0.62 + 0.10 * beat), Color(Brush.BAD, 0.25 * a), true, -1.0, true)
		Brush.frame(self, "a_dab", Rect2(at - Vector2(b, b) / 2.0, Vector2(b, b)), Color(1, 1, 1, a))
		Brush.picture(self, Brush.icon(("keep" if str(q.id) == "keep" else "gate") + ("_broken" if q.broke else "")), Rect2(at - Vector2(b, b) * 0.34, Vector2(b, b) * 0.68), Color(1, 1, 1, a))
		draw_circle(at, b * 0.52, Color(Brush.BAD, a), false, px(2.5), true)
		var way := (s - Vector2.ZERO).normalized() if s.length() > 0.0 else Vector2.UP
		var tip_ := at + way * b * 0.95
		draw_colored_polygon(PackedVector2Array([tip_, tip_ - way * px(11) + way.orthogonal() * px(8), tip_ - way * px(11) - way.orthogonal() * px(8)]), Color(Brush.BAD, a))
		spots.append({"r": Rect2(at - Vector2(b, b) / 2.0, Vector2(b, b)), "id": "arrow_%s" % q.id, "act": stand.play.look.bind(q.p), "tip": null})
