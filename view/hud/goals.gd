extends Control
## The mission's objectives and clocks at the top left. A mission fills them:
## board.play.hud.goals.put([{text, state: "open" | "done" | "failed", progress: "2/5" or 0..1, bonus: true}], [{text, seconds, bad: true}])
## Call it again whenever something changes; the seconds of a clock are as of that call and run down with the sim.

const Brush := preload("res://view/hud/brush.gd")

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
	var f: int = hud.font_px(16)
	var row: float = hud.px(23)
	var x: float = hud.px(14)
	var y: float = hud.px(52)
	for t: Dictionary in timers:
		var left: float = maxf(0.0, t.seconds - (hud.play.world.tick - _since) * hud.play.world.DT)
		Brush.picture(self, Brush.icon("time"), Rect2(x - hud.px(2), y - hud.px(9), hud.px(18), hud.px(18)))
		var w := Brush.text(self, Vector2(x + hud.px(22), y), t.text, f, Brush.CREAM, -1, true, true)
		Brush.text(self, Vector2(x + hud.px(32) + w, y), Brush.clock(ceilf(left)), hud.font_px(18), Brush.BAD if t.get("bad", false) and left < 30.0 else Brush.WARN, -1, true, true)
		y += row
	for g: Dictionary in goals:
		var st: String = g.get("state", "open")
		var col: Color = {"open": Brush.CREAM, "done": Brush.GOOD, "failed": Brush.DIM}[st]
		var mid := Vector2(x + hud.px(7), y)
		draw_circle(mid, hud.px(6.5), Brush.INK, true, -1.0, true)
		draw_circle(mid, hud.px(4.5), {"open": Brush.DIM if g.get("bonus", false) else Brush.GOLD, "done": Brush.GOOD, "failed": Brush.BAD}[st], true, -1.0, true)
		var w := Brush.text(self, Vector2(x + hud.px(22), y), g.text, f, col, -1, true, true)
		if g.get("progress") is String:
			Brush.text(self, Vector2(x + hud.px(32) + w, y), g.progress, f, Brush.GOLD, -1, true, true)
		elif g.get("progress") is float:
			Brush.bar(self, Rect2(x + hud.px(32) + w, y - hud.px(4), hud.px(70), hud.px(8)), g.progress, Brush.GOLD)
		y += row
