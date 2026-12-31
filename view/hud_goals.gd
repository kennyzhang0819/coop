extends Control
## The mission's objectives and clocks at the top left. A mission fills them:
## board.play.hud.goals.put([{text, state: "open" | "done" | "failed", progress: "2/5" or 0..1, bonus: true}], [{text, seconds, bad: true}])
## Call it again whenever something changes; the seconds of a clock are as of that call and run down with the sim.

const Kit := preload("res://view/hud_kit.gd")

var hud: CanvasLayer
var spots: Array = []
var goals: Array = []
var timers: Array = []

var _since := 0


func _init(h: CanvasLayer) -> void:
	hud = h


func lay_out() -> void:
	pass


func clear() -> void:
	put([], [])


func put(list: Array, clocks: Array = []) -> void:
	goals = list
	timers = clocks
	_since = hud.play.world.tick if hud.play.world != null else 0
	queue_redraw()


func _draw() -> void:
	if goals.is_empty() and timers.is_empty():
		return
	var u: float = hud.u
	var f: int = hud.font_px(16)
	var row: float = hud.px(22)
	var x: float = hud.px(10)
	var y: float = hud.px(38)
	var tall := 0.0
	for g: Dictionary in goals:
		tall += row + (hud.px(8) if g.get("progress") is float else 0.0)
	tall += timers.size() * row
	var box := Rect2(hud.px(6), y, hud.px(276), tall + hud.px(10))
	draw_rect(box, Color(Kit.INK, 0.62))
	draw_rect(Rect2(box.position, Vector2(u * 2, box.size.y)), Kit.BRASS)
	y += hud.px(5)
	for t: Dictionary in timers:
		var left: float = maxf(0.0, t.seconds - (hud.play.world.tick - _since) * hud.play.world.DT)
		var col: Color = Kit.BAD if t.get("bad", false) and left < 30.0 else Kit.WARN
		Kit.text(self, Vector2(x + hud.px(6), y + row / 2), t.text, f, Kit.TEXT)
		Kit.text(self, Vector2(box.end.x - hud.px(8), y + row / 2), Kit.clock(ceilf(left)), hud.font_px(18), col, 1, true)
		y += row
	for g: Dictionary in goals:
		var st: String = g.get("state", "open")
		var col: Color = {"open": Kit.TEXT, "done": Kit.GOOD, "failed": Kit.DIM}[st]
		var q := Rect2(x + hud.px(6), y + (row - hud.px(12)) / 2, hud.px(12), hud.px(12)).abs()
		draw_rect(q, Kit.INK)
		Kit.frame(self, q, Kit.BRASS if st == "open" else Kit.EDGE, u)
		if st == "done":
			draw_rect(q.grow(-u * 2), Kit.GOOD)
		elif st == "failed":
			draw_line(q.position + Vector2.ONE * u * 2, q.end - Vector2.ONE * u * 2, Kit.BAD, u * 2)
			draw_line(Vector2(q.end.x - u * 2, q.position.y + u * 2), Vector2(q.position.x + u * 2, q.end.y - u * 2), Kit.BAD, u * 2)
		elif g.get("bonus", false):
			draw_rect(q.grow(-hud.px(4)), Kit.BRASS)
		var w := Kit.text(self, Vector2(q.end.x + hud.px(7), y + row / 2), g.text, f, col)
		if st == "failed":
			draw_line(Vector2(q.end.x + hud.px(7), y + row / 2), Vector2(q.end.x + hud.px(7) + w, y + row / 2), Kit.DIM, u)
		if g.get("progress") is String:
			Kit.text(self, Vector2(box.end.x - hud.px(8), y + row / 2), g.progress, f, col, 1, true)
		y += row
		if g.get("progress") is float:
			Kit.bar(self, Rect2(q.position.x, y - hud.px(1), box.end.x - hud.px(8) - q.position.x, hud.px(7)), g.progress, Kit.BRASS_LIT, u)
			y += hud.px(8)
