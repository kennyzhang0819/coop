extends Control
## The pause menu with its pages Settings and Keys, and the page at the end of a game.

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const KEYS := [["Click, box", "select; Shift adds"], ["Double click", "all of a kind on the screen"], ["Right click", "move, attack, rally"], ["Shift", "one order after another"],
	["Ctrl + digit", "make a group"], ["Digit", "select it; twice: go there"], ["Tab", "next kind in the selection"], ["Escape", "cancel, back"],
	["F2", "the whole army"], ["Space", "where something happened"], ["Backspace", "next base"], ["Alt + Q W E R", "powers"], ["Alt + click", "ping; hold for more words"],
	["Wheel, arrows", "zoom, move the camera"], ["F5 to F8", "places; Ctrl keeps one"], ["Pause, F11", "stop, full screen"]]

var hud: CanvasLayer
var spots: Array = []
var over := "" # won or lost
var page := "" # settings or keys
var greeting := false # the title, before the first game


func _init(h: CanvasLayer) -> void:
	hud = h
	visible = false


func lay_out() -> void:
	pass


func open(on: bool) -> void:
	visible = on
	if greeting and not on:
		greeting = false
		hud.bare(false)
	page = ""
	hud.play.paused = on
	hud.held = ""
	spots.clear()
	queue_redraw()


## Escape: from a page back to the menu, from there back to the game.
func back() -> void:
	if page != "":
		turn("")
	elif not greeting:
		open(false)


func turn(to: String) -> void:
	page = to
	spots.clear()
	queue_redraw()


## The title, over the land one is about to play on.
func greet() -> void:
	greeting = true
	open(true)
	hud.bare(true)


## The game is over. Who closes the page looks on; it does not come back.
func end(how: String) -> void:
	over = how
	open(true)


func _draw() -> void:
	spots.clear()
	draw_rect(Rect2(Vector2.ZERO, hud.view), Color(Brush.INK, 0.5 if not greeting else 0.25))
	match page:
		"settings": _settings()
		"keys": _keys()
		_: _title() if greeting else (_main() if over == "" else _end())


## The sheet with its title; gives back [where the rows begin, the colours].
func _sheet(title: String, wide: float, tall: float) -> Array:
	var box := Rect2(Vector2.ZERO, Vector2(hud.px(wide), hud.px(tall)))
	box.position = ((hud.view - box.size) / 2.0).round()
	var ink: Array = hud.draw_box(self, box)
	Brush.text(self, Vector2(box.get_center().x, box.position.y + hud.px(38)), title, hud.font_px(28), ink[2], 0, true)
	return [box, ink]


func _button(r: Rect2, id: String, s: String, act: Callable, ink: Color, size_ := 20) -> void:
	var st: int = hud.state(id, r)
	if st > 0:
		Brush.bar(self, r.grow_individual(-hud.px(2), -hud.px(4), -hud.px(2), -hud.px(4)), 1.0, Color(Brush.GOLD, 0.35), Color.TRANSPARENT)
	Brush.text(self, r.get_center() + Vector2(0, hud.u if st == 2 else 0.0), s, hud.font_px(size_), ink, 0, true)
	spots.append({"r": r, "id": id, "act": act})


func _main() -> void:
	var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
	var rows := [["resume", "Resume", open.bind(false)], ["settings", "Settings", turn.bind("settings")], ["keys", "Keys", turn.bind("keys")],
		["full", "Window" if full else "Full Screen", hud.play.fullscreen], ["restart", "Restart", func() -> void: hud.play.board.open(hud.play.board.name_of)], ["quit", "Quit", func() -> void: get_tree().quit()]]
	var s := _sheet("Paused", 290, rows.size() * 40 + 100)
	var y: float = s[0].position.y + hud.px(68)
	for q: Array in rows:
		_button(Rect2(Vector2(s[0].get_center().x - hud.px(95), y), Vector2(hud.px(190), hud.px(40))), q[0], q[1], q[2], s[1][0])
		y += hud.px(40)


func _title() -> void:
	var mid := Vector2(hud.view.x / 2.0, hud.view.y * 0.30)
	var big: int = hud.font_px(92)
	var name_: String = ProjectSettings.get_setting("application/config/name")
	var wide: float = maxf(Brush.wide(name_, big, true), hud.px(200))
	Brush.long(self, "a_stroke", Rect2(mid - Vector2(wide / 2.0 + hud.px(150), hud.px(72)), Vector2(wide + hud.px(300), hud.px(144))), 150, 330)
	Brush.text(self, mid, name_, big, Brush.GOLD, 0, true)
	var y: float = mid.y + hud.px(104)
	for q: Array in [["play", "Play", open.bind(false)], ["settings", "Settings", turn.bind("settings")], ["keys", "Keys", turn.bind("keys")], ["quit", "Quit", func() -> void: get_tree().quit()]]:
		var r := Rect2(mid.x - hud.px(105), y, hud.px(210), hud.px(44))
		Brush.long(self, "a_slip", r, 60, 60)
		_button(r, q[0], q[1], q[2], Brush.CREAM, 24 if q[0] == "play" else 20)
		y += hud.px(50)


func _end() -> void:
	var w: RefCounted = hud.play.world
	var camps := 0
	for c: Dictionary in w.camps:
		camps += c.times
	var facts := [["Time", Brush.clock(w.tick * w.DT)], ["Foes slain", str(hud.play.slain)], ["Camps cleared", str(camps)], ["Ore and oil won", str(int(hud.play.me().mined))]]
	var rows := [["resume", "Look Around", open.bind(false)], ["restart", "Play Again", func() -> void: hud.play.board.open(hud.play.board.name_of)], ["quit", "Quit", func() -> void: get_tree().quit()]]
	var s := _sheet("Victory" if over == "won" else "Defeat", 330, facts.size() * 27 + rows.size() * 40 + 116)
	var y: float = s[0].position.y + hud.px(82)
	for q: Array in facts:
		Brush.text(self, Vector2(s[0].position.x + hud.px(50), y), q[0], hud.font_px(18), s[1][0])
		Brush.text(self, Vector2(s[0].end.x - hud.px(50), y), q[1], hud.font_px(18), s[1][2], 1, true)
		y += hud.px(27)
	for q: Array in rows:
		_button(Rect2(Vector2(s[0].get_center().x - hud.px(95), y), Vector2(hud.px(190), hud.px(40))), q[0], q[1], q[2], s[1][0])
		y += hud.px(40)


func _settings() -> void:
	var rows := [["hud", "HUD size"], ["motion", "Motion of the HUD"], ["letters", "Key letters"], ["quick", "Quick cast: on letting go of the key"], ["camera", "Camera speed"], ["edges", "Screen edge moves the camera"]]
	var s := _sheet("Settings", 460, rows.size() * 38 + 140)
	var x: float = s[0].position.x + hud.px(36)
	var right: float = s[0].end.x - hud.px(36)
	var y: float = s[0].position.y + hud.px(88)
	for q: Array in rows:
		var v: Variant = Settings.value(q[0])
		Brush.text(self, Vector2(x, y), q[1], hud.font_px(18), s[1][0])
		var a := Vector2(hud.px(34), hud.px(34))
		if v is bool:
			_button(Rect2(right - hud.px(124), y - a.y / 2, hud.px(124), a.y), q[0], "On" if v else "Off", _change.bind(q[0], not v), Brush.GOLD if v else s[1][1], 18)
		else:
			var all: Array = Settings.CHOICES[q[0]]
			for by: int in [-1, 1]:
				if all.find(v) + by >= 0 and all.find(v) + by < all.size():
					_button(Rect2(Vector2(right - hud.px(124) if by < 0 else right - a.x, y - a.y / 2), a), q[0] + ("-" if by < 0 else "+"), "<" if by < 0 else ">", _step.bind(q[0], by), s[1][2])
			Brush.text(self, Vector2(right - hud.px(62), y), "%d%%" % roundi(v * 100), hud.font_px(18), Brush.GOLD, 0, true)
		y += hud.px(38)
	_button(Rect2(s[0].get_center().x - hud.px(60), y - hud.px(6), hud.px(120), hud.px(38)), "back", "Back", turn.bind(""), s[1][0])


func _keys() -> void:
	var half := ceili(KEYS.size() / 2.0)
	var s := _sheet("Keys", 690, half * 27 + 130)
	for i in KEYS.size():
		var at := Vector2(s[0].position.x + hud.px(34 + i / half * 318), s[0].position.y + hud.px(80 + i % half * 27))
		Brush.text(self, at, KEYS[i][0], hud.font_px(17), s[1][2], -1, true)
		Brush.text(self, at + Vector2(hud.px(112), 0), KEYS[i][1], hud.font_px(17), s[1][0])
	_button(Rect2(s[0].get_center().x - hud.px(60), s[0].end.y - hud.px(52), hud.px(120), hud.px(38)), "back", "Back", turn.bind(""), s[1][0])


func _change(k: String, v: Variant) -> void:
	Settings.set_to(k, v)
	hud.settle()


func _step(k: String, by: int) -> void:
	Settings.step(k, by)
	hud.settle()
