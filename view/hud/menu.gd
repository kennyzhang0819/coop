extends Control
## The pause menu, and the page at the end of a game.

const Brush := preload("res://view/hud/brush.gd")

var hud: CanvasLayer
var spots: Array = []
var over := "" # won or lost


func _init(h: CanvasLayer) -> void:
	hud = h
	visible = false


func lay_out() -> void:
	pass


func open(on: bool) -> void:
	visible = on
	hud.play.paused = on
	hud.held = ""
	spots.clear()
	queue_redraw()


## The game is over. Who closes the page looks on; it does not come back.
func end(how: String) -> void:
	over = how
	open(true)


func _draw() -> void:
	spots.clear()
	draw_rect(Rect2(Vector2.ZERO, hud.view), Color(Brush.INK, 0.5))
	var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
	var rows := [["resume", "Resume", open.bind(false)], ["full", "Window" if full else "Full Screen", hud.play.fullscreen],
		["restart", "Restart", func() -> void: hud.play.board.open(hud.play.board.name_of)], ["quit", "Quit", func() -> void: get_tree().quit()]]
	if over != "":
		rows[0][1] = "Look Around"
	var b := Vector2(hud.px(230), hud.px(40))
	var box := Rect2(Vector2.ZERO, Vector2(b.x + hud.px(60), rows.size() * b.y + hud.px(100)))
	box.position = ((hud.view - box.size) / 2.0).round()
	var ink: Array = hud.draw_box(self, box)
	Brush.text(self, Vector2(box.get_center().x, box.position.y + hud.px(38)), {"won": "Victory", "lost": "Defeat"}.get(over, "Paused"), hud.font_px(28), ink[2], 0, true)
	var y: float = box.position.y + hud.px(68)
	for q: Array in rows:
		var r := Rect2(Vector2(box.position.x + hud.px(30), y), b)
		var st: int = hud.state(q[0], r)
		if st > 0:
			Brush.bar(self, r.grow_individual(-hud.px(20), -hud.px(4), -hud.px(20), -hud.px(4)), 1.0, Color(Brush.GOLD, 0.35), Color.TRANSPARENT)
		Brush.text(self, r.get_center() + Vector2(0, hud.u if st == 2 else 0.0), q[1], hud.font_px(20), ink[0], 0, true)
		spots.append({"r": r, "id": q[0], "act": q[2]})
		y += b.y
