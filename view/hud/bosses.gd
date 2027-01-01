extends Control
## At the top in the middle, under the powers: the name of each boss that fights and a wide bar of his health. Only to be read: a click goes
## through to the land.

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const MOST := 3
const COMES := 0.25 # seconds
const GOES := 0.7
const WAITS := 0.35 # so long what was just struck off stays to be seen

var hud: CanvasLayer
var spots: Array = []
var shown: Array = [] # {id, name, life, hp, hp_max, was: the pale end, still: how long it stays, a: 0 to 1, on}


func _init(h: CanvasLayer) -> void:
	hud = h


func lay_out() -> void:
	pass


func clear() -> void:
	shown.clear()
	queue_redraw()


func age(delta: float) -> void:
	var told: Array = hud.play.mission.bosses()
	if shown.is_empty() and told.is_empty():
		return
	for b: Dictionary in shown:
		b.on = false
		var m: Array = told.filter(func(t: Dictionary) -> bool: return t.id == b.id)
		if not m.is_empty():
			b.on = m[0].fights
			if m[0].life < b.life:
				b.still = WAITS
			b.merge({"life": m[0].life, "hp": m[0].hp, "hp_max": m[0].hp_max}, true)
		elif b.life > 0.0: # told of no more: he fell
			b.merge({"life": 0.0, "hp": 0.0, "still": WAITS}, true)
		b.still -= delta
		if b.still <= 0.0 or not Settings.motion:
			b.was = maxf(b.life, b.was - delta * 0.6) if Settings.motion else b.life
		b.was = maxf(b.was, b.life)
		b.a = move_toward(b.a, 1.0 if b.on or b.was > b.life else 0.0, delta / (COMES if b.on else GOES))
	shown = shown.filter(func(b: Dictionary) -> bool: return b.on or b.a > 0.0)
	for t: Dictionary in told:
		if t.fights and shown.size() < MOST and not shown.any(func(b: Dictionary) -> bool: return b.id == t.id):
			shown.append({"id": t.id, "name": t.name, "life": t.life, "hp": t.hp, "hp_max": t.hp_max, "was": t.life, "still": 0.0, "a": 0.0, "on": true})
	queue_redraw()


## Where its lowest line ends, 0 with nobody there.
func below() -> float:
	return 0.0 if shown.is_empty() else hud.px(98)


## The bar of the i-th of those shown.
func place(i: int) -> Rect2:
	var n := shown.size()
	var wide: float = hud.px([440.0, 250.0, 180.0][n - 1])
	var gap: float = hud.px(22)
	return Rect2(roundf((hud.view.x - wide * n - gap * (n - 1)) / 2.0 + i * (wide + gap)), hud.px(81), wide, hud.px(13 if n == 1 else 10))


func _draw() -> void:
	if hud.menu.visible:
		return
	for i in shown.size():
		var b: Dictionary = shown[i]
		var r := place(i)
		var a: float = b.a
		var large := shown.size() == 1
		var y: float = r.position.y - hud.px(13)
		var pic: float = hud.px(24 if large else 20)
		var number := "%d / %d" % [ceili(b.hp), roundi(b.hp_max)] if large else "%d%%" % ceili(b.life * 100.0)
		Brush.picture(self, Brush.icon("mark_boss"), Rect2(r.position.x - hud.px(2), y - pic / 2.0, pic, pic), Color(1, 1, 1, a))
		var n := Brush.wide(number, hud.font_px(14), true)
		Brush.fitted(self, Vector2(r.position.x + pic + hud.px(4), y), b.name, hud.font_px(18 if large else 15), r.size.x - pic - n - hud.px(12), Color(Brush.CREAM, a), -1, true, true)
		Brush.text(self, Vector2(r.end.x, y), number, hud.font_px(14), Color(Brush.CREAM, a), 1, true, true)
		Brush.bar(self, r, b.was, Color(Brush.CREAM, a * 0.85), Color(0.07, 0.05, 0.06, 0.9 * a))
		Brush.bar(self, r, b.life, Color(Color("e5462f"), a), Color.TRANSPARENT)
