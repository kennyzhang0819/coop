extends RefCounted
## The screen before a game: the mission at the left, in the middle who leads, at the right his powers, his army and what he has learned,
## below how hard. menu.gd shows it; nothing starts before Start is pressed. It fills the window and has a measure of its own, `k`,
## whatever size the HUD is set to. docs/hud.md

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const Defs := preload("res://sim/defs.gd")
const Parade := preload("res://view/hud/parade.gd")
const People := preload("res://view/people3d.gd")
const Dyes := preload("res://view/dyes.gd")
const ROOM := 1.3
const LOOKS := 11.0 # seconds from one look about to the next
const SANDBOX := {"id": "", "name": "Sandbox", "text": "No goals, no clock: a land, its camps, and all there is to build."}
const LANDS := [["moor", "Moor"], ["foundry", "Foundry"], ["mesa", "Mesa"], ["moor_wide", "Large moor"]]
const TABS := [["powers", "Powers"], ["army", "Army"], ["ups", "Upgrades"]]
const PROFILE := "res://view/profile.gd" # levels and nodes; without it there is no third tab
const CLIP := Vector2i(7, 6) # frames in a picture of art/hud/clips/, made by tools/hud/clips.py
const PACE := 12.0 # of them a second
const M := 24.0 # from the edge of the window, and from one thing to the next

static var tab := "powers"

var menu: Control
var k := 1.0
var size := Vector2(1280, 720) # of the window, in this page's measure
var pinned := "" # the power whose clip goes on when nothing is pointed at
var focus := "" # what the keys have gone to, while the mouse rests
var _mouse := Vector2.ZERO
var _missions: Array = []
var _nodes := {}
var _levels := {}
var _profile: GDScript
var _parade: Parade
var _person: People
var _who := "" # whose figure stands there, and in which colour
var _dye := Color.BLACK
var _rest := 0.0
var _came := 0 # when the one in the middle was picked
var _open := false
var _at := 0
var _since := 0 # when the clip that is shown began
var _shown := ""
var _clip := ""
var _last := 0


func _init(m: Control) -> void:
	menu = m
	_missions = missions()
	if FileAccess.file_exists("res://data/nodes.json") and ResourceLoader.exists(PROFILE):
		_nodes = Defs.read("res://data/nodes.json")
		_profile = load(PROFILE)
	if FileAccess.file_exists("res://data/levels.json"):
		_levels = Defs.read("res://data/levels.json")


## Every mission there is, in order: [{id, name, text, goals_text, minutes, open}].
static func missions() -> Array:
	var out: Array = []
	for f in DirAccess.get_files_at("res://data/missions"):
		if not f.ends_with(".json"):
			continue
		var d: Dictionary = Defs.read("res://data/missions/" + f)
		if d.has("name") and d.has("map"):
			out.append({"id": f.get_basename(), "name": d.name, "text": d.get("text", ""), "goals": d.get("goals_text", d.get("aims", [])), "minutes": _about_time(d.get("minutes", "")), "open": d.get("open", true), "order": d.get("order", 1)})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.order < b.order)
	return out


## "15 to 20" as it is; 19 is about 20.
static func _about_time(m: Variant) -> String:
	return m if m is String else "about %d" % (roundi(float(m) / 5.0) * 5)


# --- how things are drawn ---

func R(x: float, y: float, w: float, h: float) -> Rect2:
	return Rect2(Vector2(x, y) * k, Vector2(w, h) * k)


func font(n: float) -> int:
	return maxi(9, roundi(n * k))


func text(x: float, y: float, s: String, size_: float, col := Brush.CREAM, way := -1, heavy := false, edge := false) -> float:
	return Brush.text(menu, Vector2(x, y) * k, s, font(size_), col, way, heavy, edge) / k


## Lines of text from y on; gives back where the next thing can begin.
func words(x: float, y: float, s: String, size_: float, wide: float, col := Brush.DIM, most := 9) -> float:
	for l in Brush.lines(s, font(size_), wide * k).slice(0, most):
		text(x, y + size_ * 0.6, l, size_, col)
		y += size_ * 1.22
	return y


func glass(x: float, y: float, w: float, h: float) -> void:
	Brush.page(menu, "a_page", R(x, y, w, h).grow_individual(8 * k, 5 * k, 8 * k, 5 * k), 22 * k)


func lit(r: Rect2, col := Brush.GOLD, a := 0.26) -> void:
	Brush.bar(menu, r, 1.0, Color(col, a), Color.TRANSPARENT)


func spot(r: Rect2, id: String, act: Callable, alt := Callable()) -> int:
	var s := {"r": r, "id": id, "act": act}
	if alt.is_valid():
		s.alt = alt
	menu.spots.append(s)
	return 1 if focus == id else menu.hud.state(id, r)


## A picture that fills a box, cut where it is too large. `high`: which part of its height stays, 0 the top.
func fill(path: String, r: Rect2, tint := Color.WHITE, high := 0.5) -> bool:
	var t := Brush.tex(path)
	if t == null:
		return false
	var s := t.get_size()
	var q := minf(s.x / r.size.x, s.y / r.size.y)
	var part := r.size * q
	menu.draw_texture_rect_region(t, r, Rect2(Vector2((s.x - part.x) * 0.5, (s.y - part.y) * high), part), tint)
	return true


func fade(r: Rect2, from: Color, to: Color) -> void:
	menu.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([from, from, to, to]))


## A picture cut to a disc, with its cloth.
func disc(path: String, mid: Vector2, r: float, tint := Color.WHITE) -> void:
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for i in 40:
		var d := Vector2.from_angle(TAU * i / 40.0)
		pts.append(mid + d * r)
		uvs.append(Vector2(0.5, 0.5) + d * 0.5)
	for q: Array in [[path, tint], [path.get_base_dir() + "/dye/" + path.get_file(), tint * Brush.own]]:
		var t := Brush.tex(q[0])
		if t != null:
			menu.draw_polygon(pts, PackedColorArray([q[1]]), uvs, t)


# --- the page ---

func draw() -> void:
	var hud: CanvasLayer = menu.hud
	k = minf(hud.view.x / 1280.0, hud.view.y / 720.0)
	size = hud.view / k
	if hud.play.orders.mouse != _mouse:
		_mouse = hud.play.orders.mouse
		focus = ""
	var pick: Dictionary = Settings.start
	if not _open: # the land behind is covered: nothing of it is drawn
		_open = true
		menu.get_viewport().disable_3d = true
		Parade.lights()
	if not fill(_picture(pick.game), Rect2(Vector2.ZERO, hud.view), Color(0.42, 0.40, 0.40), 0.4):
		menu.draw_rect(Rect2(Vector2.ZERO, hud.view), Color(0.07, 0.062, 0.055))
	menu.draw_rect(Rect2(Vector2.ZERO, hud.view), Color(0.03, 0.027, 0.024, 0.30))
	var foot := size.y - 72.0
	_left(M, M, 300.0, foot - M)
	var right := 420.0
	_leader(M * 2 + 300.0, size.x - right - M * 5 - 300.0 + M, foot - M)
	_about(size.x - right - M, M, right, foot - M * 2)
	_foot(foot)


## The picture of the mission chosen last over the whole window, for the title too; false if there is none.
func backdrop(tint: Color) -> bool:
	return fill(_picture(Settings.start.game), Rect2(Vector2.ZERO, menu.hud.view), tint) or fill("missions/freight", Rect2(Vector2.ZERO, menu.hud.view), tint)


## The page is closed, or another is turned to.
func gone() -> void:
	if _open:
		_open = false
		menu.get_viewport().disable_3d = false
		for l: Node in menu.get_tree().get_nodes_in_group("light"):
			if l.has_method("repaint"):
				l.repaint()
	_away()
	if _parade != null:
		_parade.stop()
	Brush.forget("clips/" + _clip)
	_clip = ""


# --- the missions ---

func _left(x: float, y: float, w: float, bottom: float) -> void:
	var pick: Dictionary = Settings.start
	for m: Dictionary in _missions + [SANDBOX]:
		if pick.game == m.id:
			y = _chosen(m, x, y, w) + 10.0
		else:
			y = _card(m, x, y, w) + 10.0


static func _picture(id: String) -> String:
	return "missions/" + (id if id != "" else "sandbox")


func _card(m: Dictionary, x: float, y: float, w: float) -> float:
	var h := 64.0 if m.id != "" else 42.0
	var r := R(x, y, w, h)
	var locked: bool = not m.get("open", true)
	var st := spot(r, "game_" + m.id, _choose.bind("game", m.id) if not locked else func() -> void: pass)
	glass(x, y, w, h)
	var inner := r.grow(-2.0 * k)
	var col := Color(0.62, 0.6, 0.6) if st == 0 else Color(0.9, 0.88, 0.86)
	if fill(_picture(m.id), inner, Color(0.3, 0.3, 0.32) if locked else col):
		menu.draw_rect(inner, Color(0.03, 0.027, 0.024, 0.30))
	elif st > 0:
		lit(inner)
	text(x + 16, y + h / 2.0 - (8.0 if locked else 0.0), m.name, 20, Brush.DIM if locked else Brush.CREAM, -1, true, true)
	if locked:
		text(x + 16, y + h / 2.0 + 13, "Not yet", 14, Brush.DIM)
	_won(m.id, x + w - 14, y + h / 2.0)
	return y + h


## Won, and how hard at the most.
func _won(id: String, x: float, y: float) -> void:
	var best: String = Settings.won.get(id, "")
	if best == "" or not Defs.DIFF.has(best):
		return
	var w := Brush.wide(Defs.DIFF[best].name, font(14), true) / k
	text(x, y, Defs.DIFF[best].name, 14, Brush.GOLD, 1, true, true)
	menu.draw_polyline(PackedVector2Array([Vector2(x - w - 18, y) * k, Vector2(x - w - 13.5, y + 4.5) * k, Vector2(x - w - 6, y - 5) * k]), Brush.GOOD, 2.4 * k, true)


func _chosen(m: Dictionary, x: float, y: float, w: float) -> float:
	var high := 150.0 if m.id != "" else 0.0
	var lines: Array = m.get("goals", [])
	var tall := high + (14.0 if high > 0.0 else 44.0)
	tall += Brush.lines(m.text, font(15), (w - 32) * k).size() * 18.3 + 8.0
	for g: String in lines:
		tall += Brush.lines(g, font(15), (w - 50) * k).size() * 18.3 + 2.0
	tall += 30.0 if m.id != "" and m.minutes != "" else 8.0
	if m.id == "":
		tall += 72.0
	glass(x, y, w, tall)
	spot(R(x, y, w, tall if m.id != "" else 40.0), "game_" + m.id, func() -> void: pass)
	var at := y
	if high > 0.0:
		var r := R(x + 2, y + 2, w - 4, high)
		if not fill("missions/" + m.id, r):
			fade(r, Color("3a3430"), Color("1c1816"))
		fade(Rect2(r.position + Vector2(0, r.size.y * 0.55), Vector2(r.size.x, r.size.y * 0.45)), Color(0.05, 0.045, 0.04, 0.0), Color(0.05, 0.045, 0.04, 0.92))
		text(x + 16, y + high - 16, m.name, 24, Brush.GOLD, -1, true, true)
		_won(m.id, x + w - 14, y + high - 16)
		at += high + 12
	else:
		text(x + 16, y + 21, m.name, 20, Brush.GOLD, -1, true)
		at += 40
	at = words(x + 16, at, m.text, 15, w - 32, Brush.CREAM) + 6
	for g: String in lines:
		var more := g.begins_with("Bonus")
		menu.draw_circle(Vector2(x + 21, at + 9) * k, 2.8 * k, Brush.GOLD if not more else Brush.GOOD, true, -1.0, true)
		at = words(x + 32, at, g, 15, w - 50, Brush.DIM) + 2
	if m.id == "":
		for i in LANDS.size():
			var r := R(x + 10 + i % 2 * (w - 20) / 2, at + i / 2 * 32, (w - 20) / 2, 30)
			var on: bool = Settings.start.land == LANDS[i][0]
			var st := spot(r, "land_" + LANDS[i][0], _choose.bind("land", LANDS[i][0]))
			if on or st > 0:
				lit(r.grow(-2 * k), Brush.GOLD, 0.3 if on else 0.16)
			Brush.text(menu, r.get_center(), LANDS[i][1], font(16), Brush.GOLD if on else Brush.CREAM, 0, true)
	elif m.minutes != "":
		Brush.picture(menu, Brush.icon("time"), R(x + 14, at + 5, 15, 15))
		text(x + 34, at + 13, m.minutes + " min", 14, Brush.DIM)
	return y + tall


# --- who leads ---

func _leader(x: float, w: float, bottom: float) -> void:
	var me: String = Settings.start.me
	var c: Dictionary = Defs.COMMANDERS[me]
	var mid := x + w / 2.0
	var faces := 74.0
	# what is said of him, from below up
	var said := PackedStringArray(c.get("who", [c.blurb])).slice(0, 1) # one sentence: the figure tells the rest
	x += 12
	w -= 24
	var tall := 20.0
	for s in said:
		tall += Brush.lines(s, font(15), (w - 40) * k).size() * 18.3 + 3
	for s: String in c.rules:
		tall += Brush.lines(s, font(15), (w - 58) * k).size() * 18.3 + 3
	tall += 92.0 if _profile != null else 64.0
	var top := bottom - faces - 12 - tall
	# the portrait, its lower edge behind the glass
	var path := "people/" + me
	var t := Brush.tex(path)
	var box := R(x, 4, w, top + 34)
	if t != null:
		var s := t.get_size()
		var q := minf((top - 18.0) * k / (s.y * 0.80), box.size.x * 1.4 / s.x) # the lowest fifth is hidden by the glass
		var show := Rect2(Vector2(box.get_center().x - s.x * q / 2.0, top * k - s.y * q * 0.80), s * q)
		var alive := _alive(me, show)
		if alive:
			menu.draw_texture_rect(_person.get_texture(), _room(show), false)
		else:
			menu.draw_texture_rect(t, show, false)
		var cloth := Brush.tex("people/dye/" + me) if not alive else null
		if cloth != null:
			menu.draw_texture_rect(cloth, show, false, Brush.own)
	else:
		Brush.picture(menu, Brush.kind(Defs.UNITS[c.hall].art), box.grow(-30 * k))
	glass(x, top, w, tall)
	var y := top + 26
	text(mid, y, c.name, 30, Brush.GOLD, 0, true, true)
	if c.has("title"):
		text(mid, y + 25, c.title, 16, Brush.DIM, 0)
		y += 25
	if _profile != null:
		_level(me, mid, y + 23)
		y += 26
	y += 18
	for s in said:
		y = words(x + 20, y, s, 15, w - 40, Brush.CREAM) + 3
	y += 6
	for s: String in c.rules:
		menu.draw_circle(Vector2(x + 26, y + 9) * k, 2.8 * k, Brush.GOLD, true, -1.0, true)
		y = words(x + 38, y, s, 15, w - 58, Brush.DIM) + 3
	# all three, beneath
	var all: Array = Defs.COMMANDERS.keys()
	for i in all.size():
		var at := Vector2(mid + (i - (all.size() - 1) / 2.0) * 104.0, bottom - faces / 2.0) * k
		var on: bool = all[i] == me
		var r := Rect2(at - Vector2.ONE * 36 * k, Vector2.ONE * 72 * k)
		var st := spot(r, "me_" + all[i], _choose.bind("me", all[i]))
		var b := (36.0 if on else (33.0 if st > 0 else 30.0)) * k
		Brush.frame(menu, "a_dab", Rect2(at - Vector2.ONE * b * 1.1, Vector2.ONE * b * 2.2))
		var tint := Color.WHITE if on or st > 0 else Color(0.62, 0.6, 0.62)
		if Brush.tex("people/%s_round" % all[i]) != null:
			disc("people/%s_round" % all[i], at, b * 0.94, tint)
		else:
			Brush.picture(menu, Brush.kind(Defs.UNITS[Defs.COMMANDERS[all[i]].hall].art), Rect2(at - Vector2.ONE * b * 0.8, Vector2.ONE * b * 1.6), tint)
		Brush.frame(menu, "a_ring", Rect2(at - Vector2.ONE * b * 1.1, Vector2.ONE * b * 2.2), Brush.GOLD if on else Color(Brush.CREAM, 0.35 + 0.3 * st))


## Whether his figure can stand there instead of his picture. Without motion in the settings the picture stays.
func _alive(me: String, show: Rect2) -> bool:
	if not Settings.motion or not FileAccess.file_exists("res://art3d/people/%s.glb" % me):
		_away()
		return false
	var now := Time.get_ticks_msec()
	if _who != me or _dye != Dyes.owner(0):
		if now - _came < 250: # the page answers at once, his figure is read a moment later
			return false
		_away()
		_person = People.new()
		menu.add_child(_person)
		if not _person.show_one(me, Dyes.owner(0)):
			_away()
			return false
		_person.look([People.WHOLE[0], People.WHOLE[1] * ROOM])
		_who = me
		_dye = Dyes.owner(0)
		_rest = 0.0
		_came = now
		return false # he is drawn by the next time
	var wide := Vector2i(_room(show).size.ceil())
	if _person.size != wide:
		_person.size = wide
	_rest += clampf((now - _at) / 1000.0, 0.0, 0.1)
	_at = now
	if _rest > LOOKS and _person.play.current_animation == "idle":
		_rest = 0.0
		if _person.play.has_animation("look"):
			_person.play.play("look", 0.3)
			_person.play.queue("idle")
	return now - _came > 60


## His picture with room round it, as large as before: who moves, or wears a wide hat, would be cut off at its edge.
func _room(show: Rect2) -> Rect2:
	return Rect2(show.get_center() - show.size * ROOM / 2.0, show.size * ROOM)


func _away() -> void:
	if _person != null:
		_person.queue_free()
	_person = null
	_who = ""


func _level(me: String, mid: float, y: float) -> void:
	var n: int = _profile.level(me)
	var span: Array = _profile.xp_span(me)
	var xp: int = _profile.xp(me)
	var full: bool = span[1] <= span[0]
	text(mid - 92, y, "Level %d" % n, 17, Brush.CREAM, 1, true)
	Brush.bar(menu, R(mid - 82, y - 5, 164, 10), 1.0 if full else float(xp - span[0]) / (span[1] - span[0]), Brush.GOLD)
	text(mid + 92, y, "Highest" if full else "%d / %d" % [xp - span[0], span[1] - span[0]], 14, Brush.DIM)


# --- what he has ---

func _about(x: float, y: float, w: float, h: float) -> void:
	glass(x, y, w, h)
	var me: String = Settings.start.me
	var tabs := TABS.filter(func(t: Array) -> bool: return t[0] != "ups" or _profile != null)
	if tab == "ups" and _profile == null:
		tab = "powers"
	var each := (w - 24) / tabs.size()
	for i in tabs.size():
		var r := R(x + 12 + i * each, y + 8, each, 36)
		var on: bool = tab == tabs[i][0]
		var st := spot(r, "tab_" + tabs[i][0], turn.bind(tabs[i][0]))
		if st > 0 and not on:
			lit(r.grow(-3 * k), Brush.GOLD, 0.14)
		var s: String = tabs[i][1]
		Brush.text(menu, r.get_center(), s, font(19), Brush.GOLD if on else Brush.CREAM, 0, true)
		if on:
			menu.draw_rect(Rect2(r.position.x + 14 * k, r.end.y - 3 * k, r.size.x - 28 * k, 2.4 * k), Brush.GOLD)
		if tabs[i][0] == "ups" and _profile.points_left(me) > 0: # there is something to lay
			var at := r.get_center() + Vector2(Brush.wide(s, font(19), true) / 2.0 + 15 * k, -1 * k)
			menu.draw_circle(at, 9.5 * k, Brush.GOLD, true, -1.0, true)
			Brush.text(menu, at, str(_profile.points_left(me)), font(14), Brush.INK, 0, true)
	if tab != "army" and _parade != null:
		_parade.stop()
	match tab:
		"powers": _powers(me, x + 14, y + 52, w - 28, h - 62)
		"army": _army(me, x + 14, y + 52, w - 28, h - 62)
		"ups": _upgrades(me, x + 14, y + 52, w - 28, h - 62)


func turn(to: String) -> void:
	tab = to
	focus = ""


func _powers(me: String, x: float, y: float, w: float, h: float) -> void:
	var c: Dictionary = Defs.COMMANDERS[me]
	var rows: Array = []
	if c.has("signature") and not c.powers.any(func(p: String) -> bool: return Defs.POWERS[p].name == c.signature.name):
		rows.append({"id": "sign", "clip": me + "_own", "name": c.signature.name, "icon": c.signature.icon, "text": c.signature.text})
	for p: String in c.powers:
		var d: Dictionary = Defs.POWERS[p]
		rows.append({"id": p, "clip": p, "name": d.name, "icon": d.icon, "text": d.text, "cd": d.cd, "first": d.get("first", 0), "big": d.name == c.get("signature", {}).get("name", "")})
	var now: Dictionary = {} # whose clip is shown: who is pointed at, or was clicked, or the first
	var held := false
	var at := y
	var film := minf((w + 24.0) * 9.0 / 16.0, h - 292.0)
	at += film + 12
	var need := 0.0
	for q: Dictionary in rows:
		need += maxf(44.0, 24.0 + Brush.lines(q.text, font(14), (w - 62) * k).size() * 16.0) + 5.0
	var gap := clampf((y + h - at - need) / rows.size(), 3.0, 18.0)
	for q: Dictionary in rows:
		var big: bool = q.get("big", true)
		var lines := Brush.lines(q.text, font(14), (w - 62) * k)
		var tall := maxf(44.0, 24.0 + lines.size() * 16.0) + (6.0 if big else 2.0)
		var r := R(x - 4, at, w + 8, tall)
		var st := spot(r, "power_" + q.id, func() -> void: pinned = q.id)
		if now.is_empty() or q.id == pinned and not held:
			now = q
		if st > 0:
			now = q
			held = true
			lit(r, Brush.GOLD, 0.15)
		elif _shown == q.id:
			lit(r, Brush.GOLD, 0.09)
		var b := 40.0 if big else 34.0
		var pic := R(x + (40.0 - b) / 2.0, at + tall / 2.0 - b / 2.0, b, b)
		Brush.frame(menu, "a_dab", pic.grow(2 * k))
		Brush.picture(menu, Brush.icon(q.icon), pic.grow(-3 * k))
		if big:
			Brush.frame(menu, "a_ring", pic.grow(3 * k), Brush.GOLD)
		text(x + 52, at + 13, q.name, 17, Brush.GOLD if big else Brush.CREAM, -1, true)
		if q.has("cd"): # how long it takes to come back, and when it is there for the first time
			var right := x + w - 6 - text(x + w - 2, at + 13, Brush.clock(q.cd), 14, Brush.CREAM, 1)
			Brush.picture(menu, Brush.icon("time"), R(right - 11, at + 6.5, 12, 12), Color(1, 1, 1, 0.8))
			if q.first > 0:
				text(right - 18, at + 13, "first after " + Brush.clock(q.first), 13, Color(Brush.DIM, 0.8), 1)
		words(x + 52, at + 23, q.text, 14, w - 62, Brush.DIM, 3)
		at += tall + gap
	if now.id != _shown:
		_shown = now.id
		_since = Time.get_ticks_msec()
	_film(now, R(x - 12, y, w + 24, film))


## A clip out of the game itself, going round and round; the icon where there is none.
func _film(q: Dictionary, r: Rect2) -> void:
	menu.draw_rect(r, Color(0.02, 0.018, 0.016, 0.8))
	if _clip != q.clip: # only one at a time: each takes some 23 MB of the graphics card
		Brush.forget("clips/" + _clip)
		_clip = q.clip
	var t := Brush.tex("clips/" + q.clip)
	if t == null:
		Brush.picture(menu, Brush.icon(q.icon), r.grow(-r.size.y * 0.28), Color(1, 1, 1, 0.5))
	else:
		var n := CLIP.x * CLIP.y
		var i := int((Time.get_ticks_msec() - _since) / 1000.0 * PACE) % (n + 4) # it rests on the last one a moment
		i = mini(i, n - 1)
		var s := t.get_size() / Vector2(CLIP)
		var part := Rect2(Vector2(i % CLIP.x, i / CLIP.x) * s, s).grow(-0.5)
		var high := part.size.x * r.size.y / r.size.x
		part = Rect2(part.position + Vector2(0, (part.size.y - high) / 2.0), Vector2(part.size.x, high))
		menu.draw_texture_rect_region(t, r, part)
	fade(Rect2(r.position + Vector2(0, r.size.y * 0.78), Vector2(r.size.x, r.size.y * 0.22)), Color(0, 0, 0, 0), Color(0, 0, 0, 0.6))
	Brush.text(menu, Vector2(r.position.x + 12 * k, r.end.y - 15 * k), q.name, font(17), Brush.GOLD, -1, true, true)
	Brush.edge(menu, r.grow(k), Color(Brush.CREAM, 0.18), maxf(1.0, k))


func _army(me: String, x: float, y: float, w: float, h: float) -> void:
	var c: Dictionary = Defs.COMMANDERS[me]
	var shine: Array = c.get("shine", c.comp.map(func(q: Array) -> String: return q[0]).slice(-4))
	if _parade == null:
		_parade = Parade.new()
		menu.add_child(_parade)
	_parade.put(shine, Defs.UNITS)
	var film := minf(w * 1.05, h - 186.0)
	var r := R(x, y, w, film)
	var looked := -1
	for i in 4:
		var cell := Rect2(r.position + Vector2(i % 2, i / 2) * r.size / 2.0, r.size / 2.0)
		var st := spot(cell, "unit_" + shine[i], func() -> void: focus = "unit_" + shine[i])
		if st > 0:
			looked = i
		menu.draw_rect(cell.grow(-2 * k), Color(0.02, 0.018, 0.016, 0.5))
		if st > 0:
			lit(cell.grow(-2 * k), Brush.GOLD, 0.10)
		# a little light where he stands, and his shadow
		var foot := Vector2(cell.get_center().x, cell.position.y + cell.size.y * 0.80)
		_pool(foot, Vector2(cell.size.x * 0.44, cell.size.y * 0.20), Color(0.86, 0.74, 0.55, 0.55 if st == 0 else 0.75))
		_pool(foot, Vector2(cell.size.x * 0.25, cell.size.y * 0.09), Color(0.0, 0.0, 0.0, 0.6))
	var now := Time.get_ticks_msec()
	_parade.step(clampf((now - _last) / 1000.0, 0.0, 0.1), looked, Vector2i(r.size))
	_last = now
	menu.draw_texture_rect(_parade.get_texture(), r, false)
	for i in 4:
		var cell := Rect2(r.position + Vector2(i % 2, i / 2) * r.size / 2.0, r.size / 2.0)
		Brush.text(menu, Vector2(cell.get_center().x, cell.end.y - 14 * k), Defs.UNITS[shine[i]].name, font(16), Brush.GOLD if i == looked else Brush.CREAM, 0, true, true)
	y += film + 12
	# all the others, small
	var rest := others(c, shine)
	var per := maxi(1, ceili(rest.size() / 2.0))
	var b := minf(44.0, w / per)
	var at := Vector2(x + (w - per * b) / 2.0, size.y - 72.0 - M - 12 - b * 2)
	var told: String = shine[looked] if looked >= 0 else ""
	for i in rest.size():
		var q := R(at.x + i % per * b, at.y + i / per * b, b, b)
		var st := spot(q, "small_" + rest[i], func() -> void: focus = "small_" + rest[i])
		if st > 0:
			told = rest[i]
			lit(q, Brush.GOLD, 0.2)
		Brush.picture(menu, Brush.kind(Defs.UNITS[rest[i]].art), q.grow((-1.0 if st == 0 else 1.5) * k), Color(0.86, 0.84, 0.86) if st == 0 else Color.WHITE)
	if told != "":
		var d: Dictionary = Defs.UNITS[told]
		text(x + 2, y + 9, d.name, 17, Brush.GOLD, -1, true)
		_price(d, x + w - 2, y + 9)
		words(x + 2, y + 20, d.text, 15, w - 4, Brush.CREAM, 3)
		return
	for q: Array in [["Strong", c.get("strong", ""), Brush.GOOD], ["Weak", c.get("weak", ""), Brush.WARN]]:
		if q[1] != "":
			text(x + 2, y + 9, q[0], 15, q[2], -1, true)
			y = words(x + 62, y, q[1], 15, w - 64, Brush.CREAM, 2) + 5


## What a unit costs, ending at x.
func _price(d: Dictionary, x: float, y: float) -> void:
	for q: Array in [["army", d.supply], ["oil", d.cost[1]], ["ore", d.cost[0]]]:
		if q[1] > 0:
			x -= text(x, y, str(q[1]).trim_suffix(".0"), 15, Brush.CREAM, 1) + 18
			Brush.picture(menu, Brush.icon(q[0]), R(x, y - 8, 16, 16))
			x -= 8


## A soft round of light or shade on the floor.
func _pool(mid: Vector2, r: Vector2, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 33:
		pts.append(mid + Vector2.from_angle(TAU * i / 32.0) * r)
	var none := Color(col, 0.0)
	for i in 32:
		for q: Array in [[1.0, none, 0.55, Color(col, col.a * 0.55)], [0.55, Color(col, col.a * 0.55), 0.0, col]]:
			var a: Vector2 = mid + (pts[i] - mid) * q[0]
			var b: Vector2 = mid + (pts[i + 1] - mid) * q[0]
			if q[2] > 0.0:
				menu.draw_polygon(PackedVector2Array([a, b, mid + (pts[i + 1] - mid) * q[2], mid + (pts[i] - mid) * q[2]]), PackedColorArray([q[1], q[1], q[3], q[3]]))
			else:
				menu.draw_polygon(PackedVector2Array([a, b, mid]), PackedColorArray([q[1], q[1], q[3]]))


## All he can make besides, in the order of units.json.
static func others(c: Dictionary, shine: Array) -> Array:
	var made := {}
	for d: Dictionary in Defs.UNITS.values():
		if d.race == c.race and not d.has("shelf"):
			for u: String in d.makes:
				made[u] = true
	return Defs.UNITS.keys().filter(func(u: String) -> bool: return made.has(u) and not u in shine and not Defs.UNITS[u].has("worker") and not Defs.UNITS[u].has("shelf"))


# --- the nodes ---

## Three branches side by side, each from its first node down to its large one.
func _upgrades(me: String, x: float, y: float, w: float, h: float) -> void:
	var c: Dictionary = Defs.COMMANDERS[me]
	var left: int = _profile.points_left(me)
	text(x + 2, y + 10, "%d point%s left" % [left, "" if left == 1 else "s"], 16, Brush.GOLD if left > 0 else Brush.DIM, -1, true)
	if _profile.nodes(me).size() > _nodes.keys().filter(func(n: String) -> bool: return _nodes[n].of == me and _profile.has(me, n)).size():
		text(x + w / 2, y + 10, "All are on, by the settings", 14, Brush.WARN, 0)
	var r := R(x + w - 66, y - 4, 66, 28)
	var any: bool = _nodes.keys().any(func(n: String) -> bool: return _nodes[n].of == me and _profile.has(me, n))
	var st := spot(r, "reset", func() -> void: _profile.clear(me))
	if st > 0 and any:
		lit(r.grow(-2 * k))
	Brush.text(menu, r.get_center(), "Reset", font(16), Brush.CREAM if any else Color(Brush.DIM, 0.5), 0, true)
	y += 30
	var each := w / 3.0
	var tall := h - 30 - 62 - 20
	var step := tall / 4.0
	var big := clampf((step - 24.0) / 2.0, 24.0, 40.0) # of the large one; the others are three quarters of it
	var about := ""
	var beside := 0.0
	for i in 3:
		var b: Array = c.branches[i]
		var mid := x + (i + 0.5) * each
		text(mid, y + 10, b[1], 18, Brush.GOLD, 0, true)
		var ly := y + 21
		for l in Brush.lines(b[2], font(12.5), (each - 6) * k).slice(0, 3):
			text(mid, ly + 6, l, 12.5, Brush.DIM, 0)
			ly += 13
		var mine: Array = _nodes.keys().filter(func(n: String) -> bool: return _nodes[n].of == me and _nodes[n].branch == b[0])
		mine.sort_custom(func(p: String, q: String) -> bool: return _nodes[p].place < _nodes[q].place)
		for j in range(1, mine.size()): # lines first, they lie beneath; they begin under the name of the one before
			var from := Vector2(mid, y + 58 + (j - 0.5) * step - 8 + _round(mine[j - 1], big) + 18) * k
			var to := Vector2(mid, y + 58 + (j + 0.5) * step - 8 - _round(mine[j], big) - 3) * k
			var on: bool = _profile.has(me, mine[j])
			if to.y > from.y:
				if on:
					menu.draw_line(from, to, Color(Brush.GOLD, 0.25), 9.0 * k, true)
				menu.draw_line(from, to, Brush.GOLD if on else Color(Brush.DIM, 0.4), (3.6 if on else 1.8) * k, true)
		for j in mine.size():
			var at := Vector2(mid, y + 58 + (j + 0.5) * step - 8)
			if _node(me, mine[j], at, _round(mine[j], big), each):
				about = mine[j]
				beside = at.y
	text(x + w / 2.0, y + 58 + tall + 8, "A click takes one, another gives it back. The last of a branch costs two points.", 13, Color(Brush.DIM, 0.8), 0)
	if about != "":
		_told(me, about, x - 14, beside)


func _round(id: String, big: float) -> float:
	return big if _nodes[id].cost > 1 else big * 0.76


## What a node does, in a box that opens at the left of the tree, as high as the node.
func _told(me: String, id: String, right: float, mid: float) -> void:
	var n: Dictionary = _nodes[id]
	var w := 290.0
	var lines := Brush.lines(n.text, font(16), (w - 32) * k)
	var h := 66.0 + lines.size() * 19.5
	var x := right - w - 10
	var y := clampf(mid - h / 2.0, M, size.y - 72.0 - M - h)
	glass(x, y, w, h)
	glass(x, y, w, h) # twice: it lies over the portrait
	text(x + 16, y + 21, n.name, 19, Brush.GOLD, -1, true)
	var has: bool = _profile.has(me, id)
	var why: String = "" if has else _profile.why_not(me, id)
	text(x + 16, y + 41, "Taken" if has else (why if why != "" else "%d point%s" % [n.cost, "" if n.cost == 1 else "s"]), 15, Brush.GOOD if has else (Brush.BAD if why != "" else Brush.DIM))
	words(x + 16, y + 52, n.text, 16, w - 32, Brush.CREAM)


func _node(me: String, id: String, at: Vector2, b: float, wide: float) -> bool:
	var n: Dictionary = _nodes[id]
	var r := R(at.x - wide / 2.0 + 6, at.y - b - 4, wide - 12, b * 2 + 22)
	var st := spot(r, "node_" + id, _toggle.bind(me, id), func() -> void: _profile.give_back(me, id))
	var on: bool = _profile.has(me, id)
	var can: bool = on or _profile.why_not(me, id) == ""
	if st > 0:
		b += 1.5
	var box := R(at.x - b, at.y - b, b * 2, b * 2)
	if on: # light round it
		for q: Array in [[9.0, 0.16], [5.0, 0.30]]:
			menu.draw_circle(box.get_center(), (b + q[0]) * k, Color(Brush.GOLD, q[1]), true, -1.0, true)
	Brush.frame(menu, "a_dab", box.grow(3 * k))
	if on:
		menu.draw_circle(box.get_center(), b * k, Color(Brush.GOLD.darkened(0.35), 0.55), true, -1.0, true)
	Brush.picture(menu, Brush.icon(n.icon), box.grow(-b * 0.2 * k), Color.WHITE if on else (Color(0.86, 0.84, 0.86) if can else Color(0.45, 0.44, 0.48, 0.85)))
	Brush.frame(menu, "a_ring", box.grow(3 * k), Brush.GOLD if on else (Color(Brush.CREAM, 0.95 if st > 0 else 0.65) if can else Color(Brush.DIM, 0.3)))
	Brush.fitted(menu, Vector2(at.x, at.y + b + 11) * k, n.name, font(14.5), (wide - 6) * k, Brush.GOLD if on else (Brush.CREAM if can or st > 0 else Color(Brush.DIM, 0.75)), 0, true, true)
	return st > 0


func _toggle(me: String, id: String) -> void:
	if _profile.has(me, id):
		_profile.give_back(me, id)
	else:
		_profile.take(me, id)


# --- below ---

func _foot(y: float) -> void:
	var back := R(M, y + 8, 120, 46)
	if spot(back, "back", menu.turn.bind("")) > 0:
		lit(back.grow(-4 * k))
	Brush.text(menu, back.get_center(), "Back", font(20), Brush.CREAM, 0, true, true)
	var start := R(size.x - M - 420, y + 4, 420, 54)
	var st := spot(start, "start", go)
	Brush.bar(menu, start, 1.0, Brush.GOLD.lightened(0.25) if st == 1 else (Brush.GOLD.darkened(0.12) if st == 2 else Brush.GOLD), Color(0, 0, 0, 0.5))
	Brush.text(menu, start.get_center(), "Start", font(28), Brush.INK, 0, true)
	if Settings.start.game == "":
		return
	var all: Array = Defs.DIFF.keys()
	var mid := M * 2 + 300.0 + (size.x - 420.0 - M * 4 - 300.0) / 2.0
	var each := 112.0
	glass(mid - each * 2, y + 6, each * 4, 50)
	for i in all.size():
		var r := R(mid + (i - all.size() / 2.0) * each, y + 8, each, 46)
		var on: bool = Settings.start.level == all[i]
		var hot := spot(r, "level_" + all[i], _choose.bind("level", all[i]))
		if on or hot > 0:
			lit(r.grow(-1 * k), Brush.GOLD, 0.34 if on else 0.16)
		var pay: int = int(_levels.get("win", {}).get(all[i], 0))
		Brush.text(menu, r.get_center() - Vector2(0, 8 * k if pay > 0 else 0.0), Defs.DIFF[all[i]].name, font(19), Brush.GOLD if on else Brush.CREAM, 0, true)
		if pay > 0:
			Brush.text(menu, r.get_center() + Vector2(0, 11 * k), "+%d experience" % pay, font(12.5), Brush.DIM, 0)


func _choose(what: String, v: String) -> void:
	var d: Dictionary = Settings.start.duplicate()
	d[what] = v
	Settings.set_to("start", d)
	if what == "me":
		pinned = ""
		if _person != null and _who == v:
			_person.chosen()
		else:
			_came = Time.get_ticks_msec()


## Begins what is chosen.
func go() -> void:
	gone()
	menu.hud.play.board.start(Settings.start)


# --- keys: up and down the missions, left and right who leads, Tab the tabs, 1 to 4 how hard, W A S D among nodes and powers, Space, Enter ---

func key(e: InputEventKey) -> bool:
	match e.keycode:
		KEY_UP, KEY_DOWN:
			var ids: Array = _missions.filter(func(m: Dictionary) -> bool: return m.open).map(func(m: Dictionary) -> String: return m.id) + [""]
			_choose("game", _next(ids, Settings.start.game, 1 if e.keycode == KEY_DOWN else -1))
		KEY_LEFT, KEY_RIGHT:
			_choose("me", _next(Defs.COMMANDERS.keys(), Settings.start.me, 1 if e.keycode == KEY_RIGHT else -1))
		KEY_TAB:
			var ids: Array = TABS.map(func(t: Array) -> String: return t[0])
			if _profile == null:
				ids.erase("ups")
			turn(_next(ids, tab, -1 if e.shift_pressed else 1))
		KEY_1, KEY_2, KEY_3, KEY_4:
			_choose("level", Defs.DIFF.keys()[e.keycode - KEY_1])
		KEY_W, KEY_A, KEY_S, KEY_D:
			_move({KEY_W: Vector2.UP, KEY_A: Vector2.LEFT, KEY_S: Vector2.DOWN, KEY_D: Vector2.RIGHT}[e.keycode])
		KEY_SPACE:
			for s: Dictionary in menu.spots:
				if s.id == focus:
					s.act.call()
		KEY_ENTER, KEY_KP_ENTER:
			go()
		_:
			return false
	return true


static func _next(all: Array, now: String, by: int) -> String:
	return all[posmod(all.find(now) + by, all.size())]


## To the nearest thing at the right that lies that way.
func _move(way: Vector2) -> void:
	var all: Array = menu.spots.filter(func(s: Dictionary) -> bool: return s.id.get_slice("_", 0) in ["node", "power", "unit", "small"])
	if all.is_empty():
		return
	var from: Array = all.filter(func(s: Dictionary) -> bool: return s.id == focus)
	if from.is_empty():
		focus = all[0].id
		return
	var at: Vector2 = from[0].r.get_center()
	var best := INF
	for s: Dictionary in all:
		var d: Vector2 = s.r.get_center() - at
		var far := d.dot(way)
		if far > 2.0 and far + absf(d.dot(way.orthogonal())) * 2.5 < best:
			best = far + absf(d.dot(way.orthogonal())) * 2.5
			focus = s.id
