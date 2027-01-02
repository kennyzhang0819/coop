extends Control
## The round button over the minimap and what comes out of it: all houses of the faction in one row, whoever is selected. It stays open while
## a house is in hand and after it is placed; B, Escape or a press elsewhere closes it (view/orders3d.gd). docs/hud.md

const Brush := preload("res://view/hud/brush.gd")
const Keys := preload("res://view/keys.gd")
const Settings := preload("res://view/settings.gd")
const BUTTON := 44.0
const STEP := 51.0
const GROWS := 0.16 # seconds

var hud: CanvasLayer
var spots: Array = []
var part := 0.0 # how far it has come out


func _init(h: CanvasLayer) -> void:
	hud = h


func lay_out() -> void:
	pass


func is_open() -> bool:
	return hud.play.card.page == "build"


func clear() -> void:
	part = 0.0


func age(delta: float) -> void:
	var to := 1.0 if is_open() else 0.0
	if part != to:
		part = move_toward(part, to, delta / GROWS) if Settings.motion else to
		queue_redraw()
		hud.minimap.queue_redraw()


## The round button itself.
func button() -> Rect2:
	var b: float = hud.px(BUTTON)
	return Rect2(hud.map_box.position.x, hud.map_box.position.y - b - hud.px(12), b, b)


## All of it: the button, and the row, which counts as open at once, however far it is out.
func box() -> Rect2:
	return wide(1.0 if is_open() else 0.0)


func wide(how: float) -> Rect2:
	var r := button()
	if how > 0.0:
		r.size.x += hud.px(10) + hud.px(STEP) * hud.play.card.houses().size() * how
	return r


func _draw() -> void:
	spots.clear()
	hud.walls[self] = []
	var r := button()
	var st: int = hud.state("build", r)
	var all: Array = hud.play.card.houses() if part > 0.0 or is_open() else []
	var step: float = hud.px(STEP)
	if part > 0.0:
		hud.draw_box(self, wide(part).grow(hud.px(3)))
		for i in all.size():
			if i == 0 or part > 0.5: # the later ones are still under the first
				hud.cell(self, Rect2(r.end.x + hud.px(8) + i * step * part, r.position.y - hud.px(1), step, step).grow(-hud.px(3)), 100 + i, all[i])
	spots.clear()
	if is_open(): # pressed where they will be: nothing waits for the motion
		hud.walls[self] = [box()]
		for i in all.size():
			hud.command_spot(self, Rect2(r.end.x + hud.px(8) + i * step, r.position.y - hud.px(1), step, step), 100 + i, all[i])
	Brush.frame(self, "a_dab", r.grow(hud.px(2)), Color(1.5, 1.4, 1.6) if st > 0 else Color.WHITE)
	Brush.picture(self, Brush.icon("building"), r.grow(-hud.px(6 if st < 2 else 8)))
	Brush.frame(self, "a_ring", r.grow(hud.px(2)), Brush.GOLD if is_open() else Color(Brush.CREAM, 0.85 if st > 0 else 0.55))
	if Settings.letters:
		Brush.text(self, r.position + Vector2(hud.px(3), hud.px(8)), Keys.says(Keys.of("build")), hud.font_px(15), Brush.GOLD, -1, true, true)
	hud.spot(self, r, {"id": "build", "act": hud.play.orders.build_page, "tip": (func() -> Dictionary: return {"name": "Build", "key": Keys.says(Keys.of("build"))}) if not is_open() else null})
