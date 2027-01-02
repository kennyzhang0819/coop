extends Control
## The round button over the grid, always at the same place whoever is selected: it puts the houses into the grid and takes them away again
## (view/card3d.gd, page "build"). docs/hud.md

const Brush := preload("res://view/hud/brush.gd")
const Keys := preload("res://view/keys.gd")
const Settings := preload("res://view/settings.gd")
const BUTTON := 44.0

var hud: CanvasLayer
var spots: Array = []


func _init(h: CanvasLayer) -> void:
	hud = h


func lay_out() -> void:
	pass


func is_open() -> bool:
	return hud.play.card.page == "build"


## At the right end, above the highest row the grid can have.
func button() -> Rect2:
	var b: float = hud.px(BUTTON)
	return Rect2(hud.card_box.end.x - b - hud.px(4), hud.card_box.position.y - b - hud.px(10), b, b)


## Whether a press there has to do with building, so that the houses stay.
func holds(p: Vector2) -> bool:
	return button().has_point(p) or hud.card_box.has_point(p) and hud.solid(p)


func _draw() -> void:
	spots.clear()
	var r := button()
	var st: int = hud.state("build", r)
	Brush.frame(self, "a_dab", r.grow(hud.px(2)), Color(1.5, 1.4, 1.6) if st > 0 else Color.WHITE)
	Brush.picture(self, Brush.icon("building"), r.grow(-hud.px(6 if st < 2 else 8)))
	Brush.frame(self, "a_ring", r.grow(hud.px(2)), Brush.GOLD if is_open() else Color(Brush.CREAM, 0.85 if st > 0 else 0.55))
	if Settings.letters:
		Brush.text(self, r.position + Vector2(hud.px(3), hud.px(8)), Keys.says(Keys.of("build")), hud.font_px(15), Brush.GOLD, -1, true, true)
	hud.spot(self, r, {"id": "build", "act": hud.play.orders.build_page, "tip": func() -> Dictionary: return {"name": "Build", "key": Keys.says(Keys.of("build"))}})
