extends RefCounted
## The screen before a game: the commander at the right, as large as the window; at the left all three to choose from, his name, his powers
## and his nodes; below Start, the mission and how hard. At rest no sentence stands on it: what something does is told when one points at it.
## menu.gd shows it; nothing starts before Start is pressed. It fills the window and has a measure of its own, `k`, whatever size the HUD is
## set to. docs/hud.md

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const Defs := preload("res://sim/defs.gd")
const People := preload("res://view/people3d.gd")
const Tree_ := preload("res://view/hud/tree.gd")
const Dyes := preload("res://view/dyes.gd")
const LOOKS := 11.0 # seconds from one look about to the next
const CUT := [1.49, 1.97] # of the figure: the height in the middle of the window, and how much is seen, in cells; the hips are at its foot
const SANDBOX := {"id": "", "name": "Sandbox", "text": "No goals, no clock: a land, its camps, and all there is to build."}
const LANDS := [["moor", "Moor"], ["foundry", "Foundry"], ["mesa", "Mesa"]]
const PROFILE := "res://view/profile.gd" # levels and nodes; without it there are none
const CLIP := Vector2i(7, 6) # frames in a picture of art/hud/clips/, made by tools/hud/clips.py
const PACE := 12.0 # of them a second
const M := 24.0 # from the edge of the window

var menu: Control
var k := 1.0
var size := Vector2(1280, 720) # of the window, in this page's measure
var open := "" # the choice that lies over the page: game or level
var pinned := "" # the power whose clip stays when nothing is pointed at
var focus := "" # what the keys have gone to, while the mouse rests
var said: PackedStringArray = [] # all that is written on the page now
var _mouse := Vector2.ZERO
var _missions: Array = []
var _nodes := {}
var _levels := {}
var tree: Tree_ # null while the nodes are no tree
var _profile: GDScript
var _person: People
var _who := "" # whose figure stands there, and in which colour
var _dye := Color.BLACK
var _rest := 0.0
var _came := 0 # when the one who leads was picked
var _here := false
var _under := false # drawn beneath an open choice: nothing of it can be pressed
var _at := 0
var _since := 0 # when the clip that is shown began
var _clip := ""
var _soft: ImageTexture # the picture of the mission, out of focus
var _soft_of := "-"


func _init(m: Control) -> void:
	menu = m
	_missions = missions()
	if FileAccess.file_exists("res://data/nodes.json") and ResourceLoader.exists(PROFILE):
		_nodes = Defs.read("res://data/nodes.json")
		_profile = load(PROFILE)
		if Tree_.can(_nodes):
			tree = Tree_.new(self, _nodes, _profile)
	if FileAccess.file_exists("res://data/levels.json"):
		_levels = Defs.read("res://data/levels.json")


## Every mission there is, in order: [{id, name, text, goals, open}].
static func missions() -> Array:
	var out: Array = []
	for f in DirAccess.get_files_at("res://data/missions"):
		if not f.ends_with(".json"):
			continue
		var d: Dictionary = Defs.read("res://data/missions/" + f)
		if d.has("name") and d.has("map"):
			out.append({"id": f.get_basename(), "name": d.name, "text": d.get("text", ""), "goals": d.get("goals_text", d.get("aims", [])), "open": d.get("open", true), "order": d.get("order", 1)})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.order < b.order)
	return out


# --- how things are drawn ---

func R(x: float, y: float, w: float, h: float) -> Rect2:
	return Rect2(Vector2(x, y) * k, Vector2(w, h) * k)


func font(n: float) -> int:
	return maxi(9, roundi(n * k))


func text(x: float, y: float, s: String, size_: float, col := Brush.CREAM, way := -1, heavy := false, edge := false) -> float:
	said.append(s)
	return Brush.text(menu, Vector2(x, y) * k, s, font(size_), col, way, heavy, edge) / k


## In the middle of a place on the screen.
func label(at: Vector2, s: String, size_: float, col: Color) -> void:
	said.append(s)
	Brush.text(menu, at, s, font(size_), col, 0, true, col != Brush.INK)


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
	if _under:
		return 0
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


## As `fade`, from left to right.
func fade_wide(r: Rect2, from: Color, to: Color) -> void:
	menu.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([from, to, to, from]))


func _tick(x: float, y: float) -> void:
	menu.draw_polyline(PackedVector2Array([Vector2(x - 6, y) * k, Vector2(x - 1.5, y + 4.5) * k, Vector2(x + 6, y - 5) * k]), Brush.GOOD, 2.6 * k, true)


# --- the page ---

func draw() -> void:
	var hud: CanvasLayer = menu.hud
	k = minf(hud.view.x / 1280.0, hud.view.y / 720.0)
	size = hud.view / k
	said.clear()
	if hud.play.orders.mouse != _mouse:
		_mouse = hud.play.orders.mouse
		focus = ""
	if not _here: # the land behind is covered: nothing of it is drawn
		_here = true
		menu.get_viewport().disable_3d = true
	_under = open != "" or tree != null and tree.whole
	var me: String = Settings.start.me
	_behind()
	_figure(me)
	# what is higher than 720 goes to the air between, and to the panel
	var more := size.y - 720.0
	var x := maxf(64.0, (size.x - 1280.0) * 0.12 + 64.0)
	var w := 474.0
	var y := 72.0 + more * 0.22
	_back()
	_tiles(me, x, y)
	y += 130.0 + 42.0 + more * 0.06
	text(x - 2, y, Defs.COMMANDERS[me].name, 58, Brush.CREAM, -1, true, true)
	y += 40.0
	_level(me, x, y, w)
	var power := {}
	var node := ""
	var piece := ""
	var tall := 226.0 + more * 0.25
	if tree != null:
		piece = _kit(me, x + w, y - 36.0)
		y += 20.0 + more * 0.06
		tall += 68.0 + more * 0.06
		_small_tree(me, x, y, w, tall)
	else:
		y += 20.0 + more * 0.06
		power = _powers(me, x, y)
		piece = _kit(me, x + w, y + 25.0)
		y += 50.0 + 18.0 + more * 0.06
		node = _upgrades(me, x, y, w, tall)
	y += tall + 18.0
	_buttons(x, y, w, 64.0)
	_under = false
	if open == "game":
		_choice()
	elif open == "level":
		_hard(x, y, w)
	elif tree != null and tree.whole:
		var about := tree.large(me)
		if about != "":
			tree.tell(me, about)
	elif not power.is_empty():
		_tip_power(power, x + w + 18.0)
	elif node != "":
		_tip_node(me, node, x + w + 18.0)
	elif piece != "":
		_tip(Defs.KITS[piece].name, "", Brush.DIM, Defs.KITS[piece].text, x + w + 18.0, "kit_" + piece)


## The picture of the mission chosen last over the whole window, for the title too; false if there is none.
func backdrop(tint: Color) -> bool:
	return fill(_picture(Settings.start.game), Rect2(Vector2.ZERO, menu.hud.view), tint) or fill("missions/freight", Rect2(Vector2.ZERO, menu.hud.view), tint)


## The same out of focus and dark, so that nothing behind him asks to be looked at.
func _behind() -> void:
	var all := Rect2(Vector2.ZERO, menu.hud.view)
	menu.draw_rect(all, Color(0.05, 0.044, 0.04))
	var path := "res://art/hud/%s.webp" % _picture(Settings.start.game)
	if _soft_of != path:
		_soft_of = path
		_soft = null
		var i := Image.new()
		if FileAccess.file_exists(path) and i.load_webp_from_buffer(FileAccess.get_file_as_bytes(path)) == OK:
			i.convert(Image.FORMAT_RGB8)
			i.resize(64, 36, Image.INTERPOLATE_LANCZOS)
			i.resize(640, 360, Image.INTERPOLATE_CUBIC)
			_soft = ImageTexture.create_from_image(i)
	if _soft != null:
		var s := _soft.get_size()
		var part := all.size * minf(s.x / all.size.x, s.y / all.size.y)
		menu.draw_texture_rect_region(_soft, all, Rect2((s - part) / 2.0, part), Color(0.42, 0.39, 0.38))
	fade_wide(Rect2(0, 0, all.size.x * 0.55, all.size.y), Color(0.04, 0.035, 0.03, 0.72), Color(0.04, 0.035, 0.03, 0.0))
	fade(Rect2(0, all.size.y * 0.6, all.size.x, all.size.y * 0.4), Color(0.04, 0.035, 0.03, 0.0), Color(0.04, 0.035, 0.03, 0.6))


## The page is closed, or another is turned to.
func gone() -> void:
	if _here:
		_here = false
		menu.get_viewport().disable_3d = false
	_away()
	open = ""
	if tree != null:
		tree.open(false)
	pinned = ""
	focus = ""
	_soft = null
	_soft_of = "-"
	Brush.forget("clips/" + _clip)
	_clip = ""


func _back() -> void:
	var r := R(16, 14, 40, 36)
	var st := spot(r, "back", menu.turn.bind(""))
	var m := r.get_center()
	menu.draw_polyline(PackedVector2Array([m + Vector2(5, -9) * k, m + Vector2(-5, 0) * k, m + Vector2(5, 9) * k]), Brush.GOLD if st > 0 else Brush.DIM, 3.0 * k, true)


# --- who leads ---

## Alone in the right half, from the hips up. The window is the frame: nothing of him is cut at the sides.
func _figure(me: String) -> void:
	var v: Vector2 = menu.hud.view
	var mid := v.x * 0.725
	var wide := v.x * 0.70
	var show := Rect2(mid - wide / 2.0, 0, wide, v.y)
	_pool(Vector2(mid, v.y * 0.46), Vector2(v.x * 0.30, v.y * 0.56), Color(0.62, 0.50, 0.36, 0.26))
	if _alive(me, Vector2i(show.size.ceil())):
		menu.draw_texture_rect(_person.get_texture(), show, false)
		return
	var t := Brush.tex("people/" + me)
	if t == null:
		Brush.picture(menu, Brush.kind(Defs.UNITS[Defs.COMMANDERS[me].hall].art), show.grow(-120 * k))
		return
	# his picture shows People.WHOLE: laid so that it has the figure's place and size
	var cut := _cut()
	var cell: float = v.y / cut[1]
	var high: float = People.WHOLE[1] * cell
	var s := Vector2(high * t.get_width() / t.get_height(), high)
	var r := Rect2(Vector2(mid - s.x / 2.0, v.y / 2.0 + (cut[0] - People.WHOLE[0]) * cell - s.y / 2.0), s)
	r.position.y = minf(r.position.y, 0.0) # a feather ends at its upper edge
	menu.draw_texture_rect(t, r, false)
	var cloth := Brush.tex("people/dye/" + me)
	if cloth != null:
		menu.draw_texture_rect(cloth, r, false, Brush.own)


## Whether his figure can stand there instead of his picture. Without motion in the settings the picture stays.
func _alive(me: String, wide: Vector2i) -> bool:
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
		_who = me
		_dye = Dyes.owner(0)
		_rest = 0.0
		_came = now
		return false # he is drawn by the next time
	if _person.size != wide:
		_person.size = wide
		_person.look(_cut())
	_rest += clampf((now - _at) / 1000.0, 0.0, 0.1)
	_at = now
	if _rest > LOOKS and _person.play.current_animation == "idle":
		_rest = 0.0
		if _person.play.has_animation("look"):
			_person.play.play("look", 0.3)
			_person.play.queue("idle")
	return now - _came > 60


func _away() -> void:
	if _person != null:
		_person.queue_free()
	_person = null
	_who = ""


## In a window higher than 16:9 more of him is seen instead of a larger one, who would stand over the left half.
func _cut() -> Array:
	var v: Vector2 = menu.hud.view
	var high: float = CUT[1] * maxf(1.0, v.y / (v.x * 0.5625))
	return [CUT[0] + (high - CUT[1]) * 0.3, high]


func _tiles(me: String, x: float, y: float) -> void:
	var all: Array = Defs.COMMANDERS.keys()
	for i in all.size():
		var on: bool = all[i] == me
		var r := R(x + i * 112.0, y, 98, 130)
		var st := spot(r, "me_" + all[i], _choose.bind("me", all[i]))
		if on: # light round the one who was picked
			for q: Array in [[7.0, 0.10], [5.0, 0.16], [3.0, 0.30]]:
				Brush.edge(menu, r.grow(q[0] * k), Color(Brush.GOLD, q[1]), 3.0 * k)
		fade(r, Color("4a4036") if on else Color("2c2722"), Color("1d1916"))
		var tint := Color.WHITE if on or st > 0 else Color(0.60, 0.58, 0.58)
		for q: Array in [["people/" + all[i], tint], ["people/dye/" + all[i], tint * Brush.own]]:
			var t := Brush.tex(q[0])
			if t != null:
				var high := t.get_height() * 0.40
				menu.draw_texture_rect_region(t, r, Rect2(t.get_width() * 0.52 - high * 98 / 130 / 2.0, t.get_height() * 0.015, high * 98 / 130, high), q[1])
		fade(Rect2(r.position + Vector2(0, r.size.y * 0.72), Vector2(r.size.x, r.size.y * 0.28)), Color(0, 0, 0, 0), Color(0, 0, 0, 0.7))
		Brush.edge(menu, r, Brush.GOLD if on else Color(Brush.CREAM, 0.5 if st > 0 else 0.22), (3.0 if on else 1.5) * k)
		if _profile != null:
			text(x + i * 112.0 + 90, y + 117, str(_profile.level(all[i])), 17, Brush.GOLD if on else Brush.CREAM, 1, true, true)


## How far it is to the next level, as a thin line.
func _level(me: String, x: float, y: float, w: float) -> void:
	if _profile == null:
		return
	var span: Array = _profile.xp_span(me)
	var part: float = 1.0 if span[1] <= span[0] else float(_profile.xp(me) - span[0]) / (span[1] - span[0])
	menu.draw_rect(R(x, y, w, 3), Color(Brush.CREAM, 0.14))
	menu.draw_rect(R(x, y, w * clampf(part, 0.0, 1.0), 3), Brush.GOLD)


# --- his powers ---

## A row of icons; gives back the one that is to be told of, or {}.
func _powers(me: String, x: float, y: float) -> Dictionary:
	var c: Dictionary = Defs.COMMANDERS[me]
	var rows: Array = []
	if c.has("signature") and not c.powers.any(func(p: String) -> bool: return Defs.POWERS[p].name == c.signature.name):
		rows.append({"id": "sign", "clip": me + "_own", "name": c.signature.name, "icon": c.signature.icon, "text": c.signature.text, "big": true})
	for p: String in c.powers:
		var d: Dictionary = Defs.POWERS[p]
		rows.append({"id": p, "clip": p, "name": d.name, "icon": d.icon, "text": d.text, "big": d.name == c.get("signature", {}).get("name", "")})
	var now := {}
	var stays := {}
	for i in rows.size():
		var q: Dictionary = rows[i]
		var r := R(x + i * 62.0, y, 50, 50)
		var st := spot(r, "power_" + q.id, _pin.bind(q.id))
		q.y = y + 25.0
		if st > 0:
			now = q
		if pinned == q.id:
			stays = q
		Brush.frame(menu, "a_dab", r.grow(2 * k))
		Brush.picture(menu, Brush.icon(q.icon), r.grow((-5 if st == 0 else -3) * k))
		Brush.frame(menu, "a_ring", r.grow(3 * k), Brush.GOLD if q.big or st > 0 or pinned == q.id else Color(Brush.CREAM, 0.45))
	return now if not now.is_empty() else stays


## What his houses do otherwise than those of the base kit (data/kits.json), on plates at the end of the row; gives back the one pointed at.
func _kit(me: String, right: float, mid: float) -> String:
	var all: Array = Defs.COMMANDERS[me].get("kit", {}).keys()
	var about := ""
	for i in all.size():
		var r := R(right - (all.size() - i) * 46.0 + 6.0, mid - 20.0, 40, 40)
		var st := spot(r, "kit_" + all[i], func() -> void: pass)
		if st > 0:
			about = all[i]
		fade(r, Color("2c2722"), Color("1d1916"))
		Brush.picture(menu, Brush.icon(Defs.KITS[all[i]].icon), r.grow((-4 if st == 0 else -2) * k))
		Brush.edge(menu, r, Brush.GOLD if st > 0 else Color(Brush.CREAM, 0.3), 1.5 * k)
	return about


func _pin(id: String) -> void:
	pinned = "" if pinned == id else id


func _tip_power(q: Dictionary, x: float) -> void:
	var w := 340.0
	var film := w * 9.0 / 16.0
	var h := film + 46.0 + Brush.lines(q.text, font(16), (w - 32) * k).size() * 19.5 + 8.0
	var y := clampf(q.y - 25.0, M, size.y - M - h) # from the icons down, so that his face stays free
	glass(x, y, w, h)
	glass(x, y, w, h) # twice: it lies over the figure
	_film(q, R(x + 2, y + 2, w - 4, film))
	text(x + 16, y + film + 21, q.name, 20, Brush.GOLD, -1, true)
	words(x + 16, y + film + 36, q.text, 16, w - 32, Brush.CREAM)


## A clip out of the game itself, going round and round; the icon where there is none.
func _film(q: Dictionary, r: Rect2) -> void:
	menu.draw_rect(r, Color(0.02, 0.018, 0.016, 0.8))
	if _clip != q.clip: # only one at a time: each takes some 23 MB of the graphics card
		Brush.forget("clips/" + _clip)
		_clip = q.clip
		_since = Time.get_ticks_msec()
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


## A soft round of light or shade.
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


# --- the nodes ---

## The tree, small: a press anywhere on it opens it over the page (tree.gd).
func _small_tree(me: String, x: float, y: float, w: float, h: float) -> void:
	glass(x, y, w, h)
	var r := R(x, y, w, h)
	var st := spot(r, "tree", tree.open.bind(true))
	if st > 0:
		lit(r.grow(-4 * k), Brush.GOLD, 0.07)
	if tree.whole:
		return
	tree.small(me, r.grow(-8 * k))
	tree.badge(me, x + 28, y + h - 28)

## Three branches under one another, each from its first node at the left to its large one. Gives back the node that is pointed at.
func _upgrades(me: String, x: float, y: float, w: float, h: float) -> String:
	if _profile == null:
		return ""
	glass(x, y, w, h)
	var c: Dictionary = Defs.COMMANDERS[me]
	var about := ""
	var side := 78.0 # at the right: the points
	var step := (w - side - 12.0) / 4.0
	var row := (h - 16.0) / 3.0
	var big := clampf(row / 2.0 - 5.0, 20.0, 34.0) # of the large one; the others are three quarters of it
	for i in 3:
		var mid := y + 8.0 + (i + 0.5) * row
		var mine: Array = _nodes.keys().filter(func(n: String) -> bool: return _nodes[n].of == me and _nodes[n].branch == c.branches[i][0])
		mine.sort_custom(func(p: String, q: String) -> bool: return _nodes[p].place < _nodes[q].place)
		for j in range(1, mine.size()): # lines first, they lie beneath
			var from := Vector2(x + 8 + (j - 0.5) * step + _round(mine[j - 1], big) + 5, mid) * k
			var to := Vector2(x + 8 + (j + 0.5) * step - _round(mine[j], big) - 5, mid) * k
			var on: bool = _profile.has(me, mine[j])
			if on:
				menu.draw_line(from, to, Color(Brush.GOLD, 0.25), 9.0 * k, true)
			menu.draw_line(from, to, Brush.GOLD if on else Color(Brush.DIM, 0.4), (3.6 if on else 1.8) * k, true)
		for j in mine.size():
			if _node(me, mine[j], Vector2(x + 8 + (j + 0.5) * step, mid), _round(mine[j], big), Vector2(step, row)):
				about = mine[j]
	# how many points are left, and all of them back
	var left: int = _profile.points_left(me)
	var at := Vector2(x + w - side / 2.0 - 4.0, y + h / 2.0 - 16.0)
	var st := spot(R(at.x - 24, at.y - 24, 48, 48), "points", func() -> void: pass)
	menu.draw_circle(at * k, 19 * k, Brush.GOLD if left > 0 else Color(Brush.DIM, 0.16), true, -1.0, true)
	text(at.x, at.y, str(left), 22, Brush.INK if left > 0 else Brush.DIM, 0, true)
	if st > 0:
		about = "points"
	var any: bool = _nodes.keys().any(func(n: String) -> bool: return _nodes[n].of == me and _profile.has(me, n))
	var r := R(at.x - 32, at.y + 30, 64, 26)
	st = spot(r, "reset", func() -> void: _profile.clear(me))
	if st > 0 and any:
		lit(r.grow(-2 * k))
	text(at.x, at.y + 43, "Reset", 14, (Brush.CREAM if st > 0 else Brush.DIM) if any else Color(Brush.DIM, 0.4), 0, true)
	return about


func _round(id: String, big: float) -> float:
	return big if _nodes[id].cost > 1 else big * 0.80


func _node(me: String, id: String, at: Vector2, b: float, room: Vector2) -> bool:
	var n: Dictionary = _nodes[id]
	var st := spot(R(at.x - room.x / 2.0 + 2, at.y - room.y / 2.0 + 2, room.x - 4, room.y - 4), "node_" + id, _toggle.bind(me, id), func() -> void: _profile.give_back(me, id))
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
	return st > 0


## What a node does, or what the number of points means, beside the panel.
func _tip_node(me: String, id: String, x: float) -> void:
	var name_ := "Points"
	var under := ""
	var col := Brush.DIM
	var body := "One with each level. A click takes a node, another gives it back; the last of a row costs two."
	if id != "points":
		var n: Dictionary = _nodes[id]
		var has: bool = _profile.has(me, id)
		var why: String = "" if has else _profile.why_not(me, id)
		name_ = n.name
		body = n.text
		under = "Taken" if has else (why if why != "" else "%d point%s" % [n.cost, "" if n.cost == 1 else "s"])
		col = Brush.GOOD if has else (Brush.BAD if why != "" else Brush.DIM)
	elif _profile.nodes(me).size() > _nodes.keys().filter(func(n: String) -> bool: return _nodes[n].of == me and _profile.has(me, n)).size():
		body = "All are on, by the settings."
	_tip(name_, under, col, body, x, "points" if id == "points" else "node_" + id)


## A few words on what is pointed at, beside the panel and as high as the spot they belong to.
func _tip(name_: String, under: String, col: Color, body: String, x: float, id: String) -> void:
	var s: Array = menu.spots.filter(func(q: Dictionary) -> bool: return q.id == id)
	var w := 300.0
	var h := (66.0 if under != "" else 46.0) + Brush.lines(body, font(16), (w - 32) * k).size() * 19.5
	var y := clampf(s[0].r.get_center().y / k - h / 2.0, M, size.y - M - h)
	glass(x, y, w, h)
	glass(x, y, w, h) # twice: it lies over the figure
	text(x + 16, y + 21, name_, 19, Brush.GOLD, -1, true)
	if under != "":
		text(x + 16, y + 41, under, 15, col)
	words(x + 16, y + h - 14.0 - (h - (66.0 if under != "" else 46.0)), body, 16, w - 32, Brush.CREAM)


func _toggle(me: String, id: String) -> void:
	if _profile.has(me, id):
		_profile.give_back(me, id)
	else:
		_profile.take(me, id)


# --- below: Start, which mission, how hard ---

func _buttons(x: float, y: float, w: float, h: float) -> void:
	var each := (w - 20.0) / 3.0
	var start := R(x, y, each, h)
	var st := spot(start, "start", go)
	Brush.bar(menu, start, 1.0, Brush.GOLD.lightened(0.25) if st == 1 else (Brush.GOLD.darkened(0.12) if st == 2 else Brush.GOLD), Color(0, 0, 0, 0.5))
	text(x + each / 2.0, y + h / 2.0, "Start", 27, Brush.INK, 0, true)
	var m := _mission(Settings.start.game)
	x += each + 10.0
	st = spot(R(x, y, each, h), "game", turn.bind("game"))
	glass(x, y, each, h)
	var inner := R(x + 2, y + 2, each - 4, h - 4)
	if fill(_picture(m.id), inner, Color(0.66, 0.64, 0.64) if st == 0 else Color(0.95, 0.93, 0.9)):
		menu.draw_rect(inner, Color(0.03, 0.027, 0.024, 0.34))
	_name_in(m.name, x, y, each, h, st)
	x += each + 10.0
	st = spot(R(x, y, each, h), "level", turn.bind("level")) if m.id != "" else 0
	glass(x, y, each, h)
	if st > 0:
		lit(R(x + 4, y + 4, each - 8, h - 8), Brush.GOLD, 0.16)
	if m.id != "":
		_name_in(Defs.DIFF[Settings.start.level].name, x, y, each, h, st)
	else: # in the sandbox there is nothing hard: which land instead
		st = spot(R(x, y, each, h), "land", func() -> void: _choose("land", _next(LANDS.map(func(l: Array) -> String: return l[0]), Settings.start.land, 1)))
		_name_in(LANDS.filter(func(l: Array) -> bool: return l[0] == Settings.start.land)[0][1] if LANDS.any(func(l: Array) -> bool: return l[0] == Settings.start.land) else LANDS[0][1], x, y, each, h, st)


func _name_in(s: String, x: float, y: float, w: float, h: float, st: int) -> void:
	said.append(s)
	Brush.fitted(menu, Vector2(x + w / 2.0, y + h / 2.0) * k, s, font(19), (w - 16) * k, Brush.GOLD if st > 0 else Brush.CREAM, 0, true, true)


static func _picture(id: String) -> String:
	return "missions/" + (id if id != "" else "sandbox")


func _mission(id: String) -> Dictionary:
	for m: Dictionary in _missions:
		if m.id == id:
			return m
	return SANDBOX


func turn(to: String) -> void:
	open = "" if open == to else to
	focus = ""
	pinned = ""


## All missions as large pictures; what one is about shows on the one that is pointed at.
func _choice() -> void:
	menu.draw_rect(Rect2(Vector2.ZERO, menu.hud.view), Color(0.03, 0.027, 0.024, 0.84))
	var all: Array = _missions + [SANDBOX]
	var cols := ceili(sqrt(all.size()))
	var rows := ceili(all.size() / float(cols))
	var gap := 18.0
	var w := minf((size.x - 128.0 - gap * (cols - 1)) / cols, ((size.y - 90.0 - gap * (rows - 1)) / rows) * 16.0 / 9.0)
	var h := w * 9.0 / 16.0
	var from := (size - Vector2(w * cols + gap * (cols - 1), h * rows + gap * (rows - 1))) / 2.0
	for i in all.size():
		_one(all[i], from.x + i % cols * (w + gap), from.y + i / cols * (h + gap), w, h)
	spot(Rect2(Vector2.ZERO, menu.hud.view), "shut", turn.bind(""))


func _one(m: Dictionary, x: float, y: float, w: float, h: float) -> void:
	var r := R(x, y, w, h)
	var locked: bool = not m.get("open", true)
	var on: bool = Settings.start.game == m.id
	var st := spot(r, "game_" + m.id, _take.bind(m.id) if not locked else func() -> void: pass)
	var tint := Color(0.3, 0.3, 0.32) if locked else (Color(0.50, 0.48, 0.48) if st > 0 else (Color.WHITE if on else Color(0.80, 0.78, 0.78)))
	if not fill(_picture(m.id), r, tint):
		fade(r, Color("3a3430"), Color("1c1816"))
	fade(Rect2(r.position + Vector2(0, r.size.y * 0.6), Vector2(r.size.x, r.size.y * 0.4)), Color(0, 0, 0, 0), Color(0, 0, 0, 0.75))
	if on:
		for q: Array in [[7.0, 0.10], [5.0, 0.16], [3.0, 0.30]]:
			Brush.edge(menu, r.grow(q[0] * k), Color(Brush.GOLD, q[1]), 3.0 * k)
	Brush.edge(menu, r, Brush.GOLD if on else Color(Brush.CREAM, 0.6 if st > 0 else 0.2), (3.0 if on else 1.5) * k)
	text(x + 20, y + h - 26, m.name, 26, Brush.DIM if locked else (Brush.GOLD if on or st > 0 else Brush.CREAM), -1, true, true)
	var best: String = Settings.won.get(m.id, "")
	if Defs.DIFF.has(best): # won, and how hard at the most
		var wide := text(x + w - 18, y + h - 25, Defs.DIFF[best].name, 15, Brush.GOLD, 1, true, true)
		_tick(x + w - 18 - wide - 14, y + h - 25)
	if st == 0:
		return
	var at := y + 20.0
	if locked:
		text(x + 20, at + 8, "Not yet", 16, Brush.DIM, -1, true, true)
		return
	for g: String in m.get("goals", [m.text]):
		menu.draw_circle(Vector2(x + 25, at + 10) * k, 3.0 * k, Brush.GOLD if not g.begins_with("Bonus") else Brush.GOOD, true, -1.0, true)
		at = words(x + 38, at, g, 17, w - 60, Brush.CREAM) + 5.0


func _take(id: String) -> void:
	_choose("game", id)
	open = ""


## The four levels, upward from their button.
func _hard(x: float, y: float, w: float) -> void:
	var all: Array = Defs.DIFF.keys()
	var each := (w - 20.0) / 3.0
	var row := 46.0
	x += (each + 10.0) * 2.0
	var top := y - row * all.size() - 16.0
	for i in 3: # thrice: it lies over the nodes
		glass(x, top, each, row * all.size() + 8.0)
	for i in all.size():
		var at := top + 4.0 + i * row
		var on: bool = Settings.start.level == all[i]
		var st := spot(R(x + 4, at, each - 8, row), "level_" + all[i], func() -> void:
			_choose("level", all[i])
			open = "")
		if on or st > 0:
			lit(R(x + 6, at + 3, each - 12, row - 6), Brush.GOLD, 0.34 if on else 0.16)
		text(x + each / 2.0, at + row / 2.0, Defs.DIFF[all[i]].name, 20, Brush.GOLD if on else Brush.CREAM, 0, true)
		var pay: int = int(_levels.get("win", {}).get(all[i], 0))
		if st > 0 and pay > 0:
			for j in 2:
				glass(x + each + 12, at + 4, 142, row - 8)
			text(x + each + 83, at + row / 2.0, "+%d experience" % pay, 16, Brush.CREAM, 0)
	spot(Rect2(Vector2.ZERO, menu.hud.view), "shut", turn.bind(""))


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


# --- keys: left and right who leads, up and down the missions, Tab their pictures, 1 to 4 how hard, W A S D among powers and nodes, Space, Enter ---

func key(e: InputEventKey) -> bool:
	if tree != null and tree.whole and open == "":
		return _tree_key(e)
	match e.keycode:
		KEY_UP, KEY_DOWN:
			var ids: Array = _missions.filter(func(m: Dictionary) -> bool: return m.open).map(func(m: Dictionary) -> String: return m.id) + [""]
			_choose("game", _next(ids, Settings.start.game, 1 if e.keycode == KEY_DOWN else -1))
		KEY_LEFT, KEY_RIGHT:
			_choose("me", _next(Defs.COMMANDERS.keys(), Settings.start.me, 1 if e.keycode == KEY_RIGHT else -1))
		KEY_TAB:
			turn("game")
		KEY_1, KEY_2, KEY_3, KEY_4:
			_choose("level", Defs.DIFF.keys()[e.keycode - KEY_1])
		KEY_W, KEY_A, KEY_S, KEY_D:
			_move({KEY_W: Vector2.UP, KEY_A: Vector2.LEFT, KEY_S: Vector2.DOWN, KEY_D: Vector2.RIGHT}[e.keycode])
		KEY_SPACE:
			for s: Dictionary in menu.spots:
				if s.id == focus:
					s.act.call()
		KEY_ENTER, KEY_KP_ENTER:
			if open != "":
				open = ""
			else:
				go()
		KEY_ESCAPE:
			if open == "" and pinned == "":
				return false
			open = ""
			pinned = ""
		_:
			return false
	return true


## In the open tree: arrows or W A S D from node to node, Space takes, Backspace gives back, Shift ten at once, Escape or Enter closes it.
func _tree_key(e: InputEventKey) -> bool:
	var me: String = Settings.start.me
	var id := focus.trim_prefix("node_") if focus.begins_with("node_") else ""
	var ways := {KEY_W: Vector2.UP, KEY_A: Vector2.LEFT, KEY_S: Vector2.DOWN, KEY_D: Vector2.RIGHT, KEY_UP: Vector2.UP, KEY_LEFT: Vector2.LEFT, KEY_DOWN: Vector2.DOWN, KEY_RIGHT: Vector2.RIGHT}
	if ways.has(e.keycode):
		focus = "node_" + tree.step(me, id, ways[e.keycode])
	elif e.keycode == KEY_SPACE and id != "":
		tree.profile.take(me, id, 10 if e.shift_pressed else 1)
	elif e.keycode == KEY_BACKSPACE and id != "":
		tree.profile.give_back(me, id, 10 if e.shift_pressed else 1)
	elif e.keycode in [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER]:
		tree.open(false)
		focus = ""
	else:
		return false
	return true


static func _next(all: Array, now: String, by: int) -> String:
	return all[posmod(all.find(now) + by, all.size())]


## To the nearest thing that lies that way: a power or a node, or what an open choice has.
func _move(way: Vector2) -> void:
	var all: Array = menu.spots.filter(func(s: Dictionary) -> bool: return s.id.get_slice("_", 0) in ["node", "power", "kit", "game", "level", "tree"] and ("_" in s.id or s.id == "tree"))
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
