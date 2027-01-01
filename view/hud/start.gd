extends RefCounted
## The page before a game: what one plays, as whom, how hard. menu.gd shows it; nothing starts before Start is pressed.

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const Defs := preload("res://sim/defs.gd")
const SANDBOX := "No goals, no clock: a land, its camps, and all there is to build."
const LANDS := [["moor", "Moor"], ["foundry", "Foundry"], ["mesa", "Mesa"], ["moor_wide", "Large moor"]]

var menu: Control
var _told := {} # the mission, as its file tells it


func _init(m: Control) -> void:
	menu = m


func draw() -> void:
	var hud: CanvasLayer = menu.hud
	var pick: Dictionary = Settings.start
	var s: Array = menu._sheet("Play", 660, 490)
	var box: Rect2 = s[0]
	var ink: Array = s[1]
	var mid: float = box.get_center().x
	var y: float = box.position.y + hud.px(80)
	var freight: Dictionary = Defs.read("res://data/missions/freight.json") if _told.is_empty() else _told
	_told = freight
	_row([["freight", freight.name], ["", "Sandbox"]], "game", mid, y, 180, 22)
	Brush.text(menu, Vector2(mid, y + hud.px(34)), freight.text if pick.game != "" else SANDBOX, hud.font_px(16), ink[1], 0)
	y += hud.px(76)
	var all: Dictionary = Defs.COMMANDERS
	var wide: float = hud.px(196)
	for i in all.size():
		var k: String = all.keys()[i]
		var c: Dictionary = all[k]
		var r := Rect2(mid + (i - 1.5) * wide + hud.px(6), y, wide - hud.px(12), hud.px(142))
		var on: bool = pick.me == k
		var st: int = hud.state("me_" + k, r)
		var face := Rect2(r.get_center().x - hud.px(48), r.position.y, hud.px(96), hud.px(96))
		if on:
			Brush.frame(menu, "a_dab_white", face.grow(hud.px(6)), hud.colour_of_owner(0).lerp(Color("2c2038"), 0.4))
		elif st > 0:
			Brush.frame(menu, "a_dab_white", face.grow(hud.px(4)), Color(Brush.GOLD, 0.25))
		Brush.picture(menu, Brush.kind(Defs.UNITS[c.hall].art), face.grow(-hud.px(2)), Color.WHITE if on or st > 0 else Color(0.66, 0.63, 0.74))
		Brush.text(menu, Vector2(r.get_center().x, r.position.y + hud.px(116)), c.name, hud.font_px(20), Brush.GOLD if on else ink[0], 0, true)
		menu.spots.append({"r": r, "id": "me_" + k, "act": _choose.bind("me", k)})
	y += hud.px(150)
	var words: PackedStringArray = Brush.lines(all[pick.me].blurb, hud.font_px(16), hud.px(560))
	for l in words.slice(0, 2):
		Brush.text(menu, Vector2(mid, y), l, hud.font_px(16), ink[1], 0)
		y += hud.px(20)
	y = box.position.y + hud.px(366)
	if pick.game == "":
		_row(LANDS, "land", mid, y, 130, 20)
	else:
		_row(Defs.DIFF.keys().map(func(k: String) -> Array: return [k, Defs.DIFF[k].name]), "level", mid, y, 130, 20)
	y = box.end.y - hud.px(64)
	menu._button(Rect2(mid - hud.px(95), y - hud.px(8), hud.px(190), hud.px(46)), "start", "Start", go, Brush.GOLD, 26)
	menu._button(Rect2(box.position.x + hud.px(24), y, hud.px(100), hud.px(34)), "back", "Back", menu.turn.bind(""), ink[0], 18)


func _row(all: Array, what: String, mid: float, y: float, each: float, size_: int) -> void:
	var hud: CanvasLayer = menu.hud
	var w: float = hud.px(each)
	for i in all.size():
		var on: bool = Settings.start[what] == all[i][0]
		var r := Rect2(mid + (i - all.size() / 2.0) * w, y - hud.px(18), w, hud.px(36))
		if on:
			Brush.bar(menu, r.grow_individual(-hud.px(6), -hud.px(3), -hud.px(6), -hud.px(3)), 1.0, Color(Brush.GOLD, 0.3), Color.TRANSPARENT)
		menu._button(r, "%s_%s" % [what, all[i][0]], all[i][1], _choose.bind(what, all[i][0]), Brush.GOLD if on else Brush.CREAM, size_)


func _choose(what: String, v: String) -> void:
	var d: Dictionary = Settings.start.duplicate()
	d[what] = v
	Settings.set_to("start", d)


## Begins what is chosen.
func go() -> void:
	menu.hud.play.board.start(Settings.start)
