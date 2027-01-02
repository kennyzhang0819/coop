extends Control
## The pause menu with its pages Settings and Keys, and the page at the end of a game.

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const Keys := preload("res://view/keys.gd")
const Quality := preload("res://view/quality3d.gd")
const Start := preload("res://view/hud/prepare.gd")
const Stand := preload("res://view/stand/page.gd")
const TABS := [["display", "Display"], ["sound", "Sound"], ["controls", "Controls"], ["keys", "Keys"], ["mouse", "Mouse"]]
const ROWS := {
	"display": [["full", "Full screen"], ["quality", "Quality"], ["scale", "Render scale"], ["hud", "HUD size"], ["colour", "Unit colour"], ["ground", "HUD ground"], ["motion", "Motion of the HUD"], ["letters", "Key letters under commands"]],
	"sound": [["master", "Everything"], ["effects", "Effects"], ["music", "Music"]],
	"controls": [["wasd", "Move the view with"], ["camera", "Speed of the view"], ["edges", "Screen edge moves the view"], ["follow", "View follows the hero"], ["by_place", "Keys of units and abilities"], ["quick", "Quick cast: on letting go of the key"], ["all_nodes", "Commanders have all their nodes"]],
}
const Sound := preload("res://view/sound/sound.gd")
const WORDS := {"wasd": ["Arrow keys", "WASD and arrows"], "by_place": ["By letter", "Grid"]}
const MOUSE := [["Click, box", "select; Shift adds"], ["Double click", "all of a kind on the screen"], ["Right click", "move, attack, rally"], ["Shift", "one order after another; five units at once"],
	["Ctrl + digit", "make a group; Shift adds to it, Alt takes them from others"], ["Digit", "select it; twice: go there"], ["Alt + click", "ping; hold for more words"], ["Wheel, two fingers, pinch", "zoom; the middle button drags the view"],
	["Escape", "cancel, back; else this menu"]]

var hud: CanvasLayer
var spots: Array = []
var over := "" # won or lost
var page := "" # one of TABS, or the first page
var waits := "" # the action that is to get the next key pressed
var said := "" # what came of the last one
var start := Start.new(self)
var stand := Stand.new(self) # the heroes of Last Stand, and how it went
var greeting := false # the title, before the first game


func _init(h: CanvasLayer) -> void:
	hud = h
	visible = false


func lay_out() -> void:
	pass


func open(on: bool) -> void:
	visible = on
	start.gone()
	stand.gone()
	_forget()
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
		turn("stand" if page == "start" else "")
	elif not greeting:
		open(false)


func turn(to: String) -> void:
	start.gone()
	stand.gone()
	page = "display" if to == "settings" else to
	_forget()
	spots.clear()
	queue_redraw()


## The title, over the land one is about to play on.
func greet() -> void:
	greeting = true
	open(true)
	hud.bare(true)


func _forget() -> void:
	waits = ""
	said = ""
	Keys.catching = false


## A key was pressed while an action waits for one.
func caught(e: InputEventKey) -> void:
	if e.keycode in [KEY_SHIFT, KEY_CTRL, KEY_ALT, KEY_META]: # the other half is still to come
		return
	if e.keycode == KEY_ESCAPE:
		_forget()
		return
	var id := waits
	var why := Keys.why_not(Keys.combo(e))
	var told := Keys.bind(id, Keys.combo(e))
	_forget()
	said = told
	if why != "": # it goes on waiting
		_wait(id)
		said = why
	Settings.keep_keys()
	hud.stale()


func _wait(id: String) -> void:
	waits = id
	said = ""
	Keys.catching = true


## The game is over. Who closes the page looks on; it does not come back.
func end(how: String) -> void:
	over = how
	var w: RefCounted = hud.play.world
	if how == "won" and w.mission != null:
		Settings.win(w.mission.id, w.difficulty)
	open(true)


func _draw() -> void:
	spots.clear()
	if not page in ["start", "stand"]:
		if not greeting or not start.backdrop(Color(0.78, 0.75, 0.74) if page == "" else Color(0.5, 0.48, 0.48)):
			draw_rect(Rect2(Vector2.ZERO, hud.view), Color(0.05, 0.045, 0.04, 0.55))
	match page:
		"display", "sound", "controls": _settings()
		"keys": _keys()
		"mouse": _mouse()
		"start": start.draw()
		"stand": stand.draw()
		_: _title() if greeting else (_main() if over == "" else (stand.draw_end() if hud.stands() else _end()))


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
	var rows := [["resume", "Resume", open.bind(false)], ["settings", "Settings", turn.bind("settings")],
		["restart", "Restart", again], ["leave", "Leave", leave], ["quit", "Quit", func() -> void: get_tree().quit()]]
	var s := _sheet("Paused", 290, rows.size() * 40 + 100)
	var y: float = s[0].position.y + hud.px(68)
	for q: Array in rows:
		_button(Rect2(Vector2(s[0].get_center().x - hud.px(95), y), Vector2(hud.px(190), hud.px(40))), q[0], q[1], q[2], s[1][0])
		y += hud.px(40)


func _title() -> void:
	var mid := Vector2(hud.view.x * 0.5, hud.view.y * 0.24)
	mid.x = maxf(hud.px(250), hud.view.x * 0.21) # in the sky of the picture, which has its heroes in the middle
	var big: int = hud.font_px(92)
	var name_: String = ProjectSettings.get_setting("application/config/name")
	var wide: float = maxf(Brush.wide(name_, big, true), hud.px(200))
	Brush.long(self, "a_stroke", Rect2(mid - Vector2(wide / 2.0 + hud.px(150), hud.px(72)), Vector2(wide + hud.px(300), hud.px(144))), 150, 330)
	Brush.text(self, mid, name_, big, Brush.GOLD, 0, true)
	var y: float = mid.y + hud.px(104)
	for q: Array in [["play", "Play", turn.bind("stand")], ["settings", "Settings", turn.bind("settings")], ["quit", "Quit", func() -> void: get_tree().quit()]]:
		var r := Rect2(mid.x - hud.px(105), y, hud.px(210), hud.px(44))
		Brush.long(self, "a_slip", r, 60, 60)
		_button(r, q[0], q[1], q[2], Brush.CREAM, 24 if q[0] == "play" else 20)
		y += hud.px(50)


func again() -> void:
	if hud.stands() and over != "" and Settings.start.hero == "random": # another one
		stand.go()
		return
	hud.play.board.open(hud.play.board.name_of)


## Out of the game, to the page where one chooses the next.
func leave() -> void:
	over = ""
	var heroes: bool = hud.stands()
	greet()
	turn("stand" if heroes else "start")


## To the page before a game, where the new point can be laid.
func learn() -> void:
	leave()


## How it went: the numbers of the mission if it has any, else what the sandbox can tell.
func _end() -> void:
	var w: RefCounted = hud.play.world
	var facts: Array = [["Time", Brush.clock(w.tick * w.DT)]]
	var score: Array = hud.play.mission.score()
	if score.is_empty():
		var camps := 0
		for c: Dictionary in w.camps:
			camps += c.times
		score = [["Enemies killed", str(hud.play.slain)], ["Camps cleared", str(camps)], ["Ore and oil won", str(int(hud.play.me().mined))]]
	facts.append_array(score)
	var rows := [["restart", "Again", again], ["leave", "Back", leave], ["resume", "Look Around", open.bind(false)]]
	var more: Dictionary = hud.play.mission.gained
	if not more.is_empty() and more.level_after > more.level_before and not hud.play.mission.score().is_empty():
		rows.push_front(["learn", "Learn Something New", learn]) # a level, and with it a point
	var s := _sheet("Victory" if over == "won" else "Defeat", 370, facts.size() * 27 + rows.size() * 40 + 140)
	Brush.text(self, Vector2(s[0].get_center().x, s[0].position.y + hud.px(66)), hud.play.mission.named(), hud.font_px(16), s[1][1], 0)
	var y: float = s[0].position.y + hud.px(100)
	for q: Array in facts:
		Brush.text(self, Vector2(s[0].position.x + hud.px(50), y), q[0], hud.font_px(18), s[1][0])
		Brush.text(self, Vector2(s[0].end.x - hud.px(50), y), q[1], hud.font_px(18), s[1][2], 1, true)
		y += hud.px(27)
	for q: Array in rows:
		_button(Rect2(Vector2(s[0].get_center().x - hud.px(95), y), Vector2(hud.px(190), hud.px(40))), q[0], q[1], q[2], s[1][0] if q[0] != "learn" else s[1][2])
		y += hud.px(40)


## The sheet of a page of the settings with its tabs; gives back [sheet, colours, where the rows begin].
func _tabbed(wide: float, tall: float) -> Array:
	var s := _sheet("Settings", wide, tall + 166)
	var each: float = hud.px(100)
	var x: float = s[0].get_center().x - each * TABS.size() / 2.0
	var y: float = s[0].position.y + hud.px(62)
	for t: Array in TABS:
		var r := Rect2(x, y, each, hud.px(32))
		if page == t[0]:
			Brush.bar(self, r.grow_individual(-hud.px(6), -hud.px(3), -hud.px(6), -hud.px(3)), 1.0, Color(Brush.GOLD, 0.3), Color.TRANSPARENT)
		_button(r, "tab_" + t[0], t[1], turn.bind(t[0]), Brush.GOLD if page == t[0] else s[1][0], 18)
		x += each
	_button(Rect2(s[0].get_center().x - hud.px(60), s[0].end.y - hud.px(50), hud.px(120), hud.px(38)), "back", "Back", turn.bind(""), s[1][0])
	return [s[0], s[1], y + hud.px(56)]


func _settings() -> void:
	var rows: Array = ROWS[page]
	var s := _tabbed(560, ROWS.display.size() * 38)
	var x: float = s[0].position.x + hud.px(36)
	var right: float = s[0].end.x - hud.px(36)
	var y: float = s[2]
	for q: Array in rows:
		var k: String = q[0]
		var v: Variant = hud.play.is_full() if k == "full" else Settings.value(k)
		Brush.text(self, Vector2(x, y), q[1], hud.font_px(18), s[1][0])
		var a := Vector2(hud.px(34), hud.px(34))
		var wide: float = hud.px(164)
		if k == "colour":
			_swatches(Vector2(right, y), v)
		elif page == "sound":
			_slider(Vector2(right, y), k, v)
		elif v is bool:
			var words: Array = WORDS.get(k, ["Off", "On"])
			var act: Callable = hud.play.fullscreen if k == "full" else _change.bind(k, not v)
			_button(Rect2(right - wide, y - a.y / 2, wide, a.y), k, words[int(v)], act, Brush.GOLD if v or WORDS.has(k) else s[1][1], 18)
		else:
			var all: Array = Settings.CHOICES[k]
			for by: int in [-1, 1]:
				if all.find(v) + by >= 0 and all.find(v) + by < all.size():
					_button(Rect2(Vector2(right - wide if by < 0 else right - a.x, y - a.y / 2), a), k + ("-" if by < 0 else "+"), "<" if by < 0 else ">", _step.bind(k, by), s[1][2])
			var word: String = "%d%%" % roundi(float(v) * 100) if v is float or v.is_valid_float() else {"auto": "Automatic", "dynamic": "Adapts"}.get(v, v.capitalize())
			Brush.text(self, Vector2(right - wide / 2.0, y), word, hud.font_px(18 if word.length() < 14 else 14), Brush.GOLD, 0, true)
		y += hud.px(38)
	if page == "controls":
		var foot: float = s[0].end.y - hud.px(72)
		if Settings.wasd:
			Brush.text(self, Vector2(x, foot), "W A S D only move the view. Attack is %s" % Keys.says(Keys.of_command("amove")), hud.font_px(16), s[1][1])
		_button(Rect2(s[0].end.x - hud.px(164), foot - hud.px(17), hud.px(130), hud.px(34)), "usual_controls", "All defaults", _usual_controls, s[1][2], 17)


## Ten steps to press; the last before the first is silence.
func _slider(at: Vector2, k: String, now: float) -> void:
	var all: Array = Settings.CHOICES[k]
	var each: float = hud.px(20)
	for i in all.size():
		var r := Rect2(at.x - hud.px(48) - (all.size() - i) * each, at.y - hud.px(17), each, hud.px(34))
		var high: float = hud.px(5) + hud.px(1.7) * i
		var on: bool = now > 0.0 and i > 0 and all[i] <= now + 0.01
		var lit: int = hud.state(k + str(i), r)
		draw_rect(Rect2(r.position.x + hud.px(3), at.y + hud.px(10) - high, each - hud.px(6), high), Brush.GOLD if on else Color(Brush.CREAM, 0.6 if lit > 0 else 0.25))
		spots.append({"r": r, "id": k + str(i), "act": _set_loud.bind(k, all[i])})
	Brush.text(self, Vector2(at.x, at.y), "Off" if now <= 0.0 else "%d%%" % roundi(now * 100), hud.font_px(18), Brush.GOLD, 1, true)


func _set_loud(k: String, v: float) -> void:
	Settings.set_to(k, v)
	Sound.loud()
	queue_redraw()
	if k != "music":
		Sound.page("gun") # to hear how loud that is


## The colours one's units can have, the chosen one in a ring.
func _swatches(at: Vector2, now: String) -> void:
	var all: Array = Settings.CHOICES.colour
	var each: float = hud.px(34)
	for i in all.size():
		var mid := at - Vector2((all.size() - i - 0.5) * each, 0)
		var r := Rect2(mid - Vector2.ONE * each / 2.0, Vector2.ONE * each)
		var c: Color = Settings.Dyes.CHOICE[all[i]]
		var st: int = hud.state("colour_" + all[i], r)
		draw_circle(mid, hud.px(12 if st > 0 or all[i] == now else 10), Brush.INK, true, -1.0, true)
		draw_circle(mid, hud.px(10.5 if st > 0 or all[i] == now else 8.5), c, true, -1.0, true)
		if all[i] == now:
			draw_arc(mid, hud.px(14), 0.0, TAU, 40, Brush.CREAM, hud.px(2), true)
		spots.append({"r": r, "id": "colour_" + all[i], "act": _change.bind("colour", all[i])})


## Every key, in columns by what it is for. A press on one, then the new key.
func _keys() -> void:
	var groups := {}
	for id: String in Keys.ACTIONS:
		groups.get_or_add(Keys.ACTIONS[id][1], []).append(id)
	var columns := [["Units", "Base"], ["Army", "Powers"], ["View", "Game"]]
	if Keys.by_place:
		groups["Units"] = ["move", "patrol"]
	var row: float = hud.px(25)
	var each: float = hud.px(246)
	var s := _tabbed(246 * columns.size() + 40, 15 * 25 + 50)
	for c in columns.size():
		var x: float = s[0].position.x + hud.px(24) + c * each
		var y: float = s[2] - hud.px(8)
		for g: String in columns[c]:
			Brush.text(self, Vector2(x, y), g, hud.font_px(16), s[1][2], -1, true)
			y += row
			if g == "Units" and Keys.by_place:
				_grid(Vector2(x, y - row / 2))
				y += row * 5.2
			for id: String in groups[g]:
				var r := Rect2(x - hud.px(4), y - row / 2, each - hud.px(8), row)
				var on := waits == id
				var st: int = hud.state("key_" + id, r)
				if on or st > 0:
					Brush.bar(self, r.grow_individual(0, -hud.px(1), 0, -hud.px(1)), 1.0, Color(Brush.GOLD, 0.45 if on else 0.22), Color.TRANSPARENT)
				var key := "?" if on else Keys.says(Keys.of(id))
				Brush.fitted(self, Vector2(x + hud.px(2), y), Keys.name_of(id), hud.font_px(16), each - hud.px(26) - Brush.wide(key, hud.font_px(16), true), s[1][0])
				Brush.text(self, Vector2(r.end.x - hud.px(6), y), key, hud.font_px(16), Brush.GOLD if Keys.of(id) == Keys.usual()[id] else Brush.GOOD, 1, true)
				spots.append({"r": r, "id": "key_" + id, "act": _wait.bind(id)})
				y += row
			y += hud.px(8)
	var foot: float = s[0].end.y - hud.px(72)
	var word := said
	if waits != "" and said == "":
		word = "Press the new key for %s. Escape leaves it" % Keys.name_of(waits)
	elif waits == "" and said == "":
		word = "Press a line, then the new key"
	Brush.text(self, Vector2(s[0].position.x + hud.px(24), foot), word, hud.font_px(16), Brush.WARN if said != "" else s[1][1])
	_button(Rect2(s[0].end.x - hud.px(150), foot - hud.px(17), hud.px(130), hud.px(34)), "usual", "All defaults", _usual, s[1][2], 17)


## The grid of commands as it lies in the corner, each cell with its key.
func _grid(at: Vector2) -> void:
	var c: float = hud.px(40)
	for i in Keys.PLACES:
		var id := "place%d" % (i + 1)
		var r := Rect2(at + Vector2(i % 4, i / 4) * c, Vector2(c, c)).grow(-hud.px(2))
		var on := waits == id
		Brush.frame(self, "a_dab", r, Color(1.5, 1.4, 1.6) if hud.state("key_" + id, r) > 0 else Color.WHITE)
		if on:
			Brush.frame(self, "a_dab_white", r, Color(Brush.GOLD, 0.45))
		var key := "?" if on else Keys.says(Keys.of(id))
		Brush.text(self, r.get_center(), key, hud.font_px(17 if key.length() == 1 else 13), Brush.GOLD if Keys.of(id) == Keys.usual()[id] else Brush.GOOD, 0, true)
		spots.append({"r": r, "id": "key_" + id, "act": _wait.bind(id)})


func _usual_controls() -> void:
	Settings.usual_controls()
	hud.settle()


func _usual() -> void:
	_forget()
	Keys.reset()
	Settings.keep_keys()
	hud.stale()


func _mouse() -> void:
	var s := _tabbed(620, MOUSE.size() * 30)
	for i in MOUSE.size():
		var at := Vector2(s[0].position.x + hud.px(34), s[2] + hud.px(30) * i)
		Brush.text(self, at, MOUSE[i][0], hud.font_px(17), s[1][2], -1, true)
		Brush.text(self, at + Vector2(hud.px(165), 0), MOUSE[i][1], hud.font_px(17), s[1][0])


func _change(k: String, v: Variant) -> void:
	Settings.set_to(k, v)
	_take_up(k)


func _step(k: String, by: int) -> void:
	Settings.step(k, by)
	_take_up(k)


func _take_up(k: String) -> void:
	if k in ["quality", "scale"]:
		Quality.level = Settings.quality
		Quality.scale = Settings.scale
		get_tree().call_group("light", "again")
	if k == "colour":
		hud.play.board.units.dye_anew()
	hud.settle()
