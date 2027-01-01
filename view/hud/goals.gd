extends Control
## The mission's objectives and clocks at the top left. A mission fills them:
## board.play.hud.goals.put([{text, state: "open" | "done" | "failed", progress: "2/5" or 0..1, seconds, bonus: true}], [{text, seconds, bad: true}])
## Call it again whenever something changes; the seconds of a clock are as of that call and run down with the sim.

const Brush := preload("res://view/hud/brush.gd")

var hud: CanvasLayer
var spots: Array = []
var goals: Array = []
var timers: Array = []
var box := Rect2() # what it takes of the screen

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


## Floating letters with a dark rim, nothing behind them (the owner's wish): clocks, the main goals, the bonus smaller below. Done ones are
## ticked and step back.
func _draw() -> void:
	var x: float = hud.px(14)
	var y: float = hud.px(20)
	var wide := 0.0
	for t: Dictionary in timers:
		var w := _mark(Vector2(x, y), "time", 1.0)
		w += Brush.text(self, Vector2(x + w, y), t.text, hud.font_px(18), Brush.CREAM, -1, true, true)
		_clock(Vector2(x + w + hud.px(9), y), t.seconds, t.get("bad", false), hud.font_px(18))
		wide = maxf(wide, w + hud.px(60))
		y += hud.px(25)
	for bonus: bool in [false, true]:
		for g: Dictionary in goals:
			if g.get("bonus", false) != bonus:
				continue
			var st: String = g.get("state", "open")
			var f: int = hud.font_px(15 if bonus else 18)
			var a := 1.0 if st == "open" else 0.62
			var w := _mark(Vector2(x, y), st, 0.8 if bonus else 1.0)
			w += Brush.text(self, Vector2(x + w, y), g.text, f, Color(Brush.DIM if bonus or st != "open" else Brush.CREAM, a), -1, true, true) + hud.px(9)
			var at := Vector2(x + w, y)
			if st == "open" and g.has("seconds"):
				_clock(at, g.seconds, g.get("bad", false), f)
			elif g.get("progress") is String:
				Brush.text(self, at, g.progress, f, Color(Brush.GOLD, a), -1, true, true)
			elif g.get("progress") is float and st == "open":
				Brush.bar(self, Rect2(at.x, y - hud.px(4), hud.px(70), hud.px(8)), g.progress, Brush.GOLD)
			wide = maxf(wide, w + hud.px(74 if g.get("progress") is float else 48))
			y += hud.px(21 if bonus else 25)
		y += hud.px(3)
	box = Rect2(0, 0, x + wide, y - hud.px(8)) if wide > 0.0 else Rect2()


func _clock(at: Vector2, seconds: float, bad: bool, f: int) -> void:
	var left: float = maxf(0.0, seconds - (hud.play.world.tick - _since) * hud.play.world.DT)
	Brush.text(self, at, Brush.clock(ceilf(left)), f, Brush.BAD if bad and left < 30.0 else Brush.WARN, -1, true, true)


## Before the words: an hourglass, a drop of gold, a tick or a cross, each with the same dark rim. Gives back how wide it is.
func _mark(at: Vector2, what: String, k: float) -> float:
	var s: float = hud.px(18) * k
	var mid := at + Vector2(s / 2.0, 0)
	var line := PackedVector2Array()
	match what:
		"time":
			Brush.picture(self, Brush.icon("time"), Rect2(at - Vector2(0, s / 2.0), Vector2(s, s)))
		"open":
			draw_circle(mid, s * 0.30, Brush.INK, true, -1.0, true)
			draw_circle(mid, s * 0.19, Brush.GOLD, true, -1.0, true)
		"done":
			line = [mid + Vector2(-0.38, 0.02) * s, mid + Vector2(-0.10, 0.30) * s, mid + Vector2(0.40, -0.32) * s]
			draw_polyline(line, Brush.INK, s * 0.36, true)
			draw_polyline(line, Brush.GOOD, s * 0.18, true)
		"failed":
			for q: Array in [[Brush.INK, 0.34], [Brush.BAD, 0.16]]:
				draw_line(mid + Vector2(-0.28, -0.28) * s, mid + Vector2(0.28, 0.28) * s, q[0], s * q[1], true)
				draw_line(mid + Vector2(-0.28, 0.28) * s, mid + Vector2(0.28, -0.28) * s, q[0], s * q[1], true)
	return hud.px(18) + hud.px(6)
