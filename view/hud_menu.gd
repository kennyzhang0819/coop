extends Control
## The pause menu.

const Kit := preload("res://view/hud_kit.gd")

var hud: CanvasLayer
var spots: Array = []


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


func _draw() -> void:
	spots.clear()
	var u: float = hud.u
	draw_rect(Rect2(Vector2.ZERO, hud.view), Color(Kit.INK, 0.55))
	var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
	var rows := [["resume", "Resume", open.bind(false)], ["full", "Window" if full else "Full Screen", hud.play.fullscreen],
		["restart", "Restart", func() -> void: hud.play.board.open(hud.play.board.name_of)], ["quit", "Quit", func() -> void: get_tree().quit()]]
	var b := Vector2(hud.px(230), hud.px(38))
	var box := Rect2(Vector2.ZERO, Vector2(b.x + hud.px(48), rows.size() * (b.y + hud.px(8)) + hud.px(84)))
	box.position = ((hud.view - box.size) / 2.0).round()
	Kit.block(self, box, u)
	Kit.text(self, Vector2(box.get_center().x, box.position.y + hud.px(34)), "Paused", hud.font_px(26), Kit.BRASS_LIT, 0, true)
	var y: float = box.position.y + hud.px(64)
	for q: Array in rows:
		var r := Rect2(Vector2(box.position.x + hud.px(24), y), b)
		var st: int = hud.state(q[0], r)
		Kit.button(self, r, u, st)
		Kit.text(self, r.get_center() + Vector2(0, u if st == 2 else 0.0), q[1], hud.font_px(19), Kit.TEXT, 0, true)
		spots.append({"r": r, "id": q[0], "act": q[2]})
		y += b.y + hud.px(8)
