extends "res://view/hud/prepare.gd"
## The pages before and after Last Stand. Before: the three heroes side by side, each in his own light, and Random; below how hard, and Start.
## After: how long it held, what still stands, what was killed, and the tree one took. menu.gd shows both. docs/stand.md, docs/hud.md

const HEROES: Array[String] = ["hunger", "regard", "underneath"]
const ALL: Array[String] = ["hunger", "regard", "underneath", "random"]

var _people := {} # hero -> [his figure or null, when it was asked for]


func _hero(id: String) -> Dictionary:
	return Defs.HEROES.heroes[id]


# --- before ---

func draw() -> void:
	_measure()
	_behind()
	_back()
	var on: String = Settings.start.hero
	var foot := 86.0
	var top := 54.0
	var x := 40.0
	var gap := 12.0
	var w := (size.x - 80.0 - gap * 3.0) / 3.56
	var h := size.y - top - foot - 18.0
	var about := [] # [what is pointed at, its spot]
	for id in ALL:
		var wide := w if id != "random" else w * 0.56
		if id == "random":
			_random(x, top, wide, h, on == id)
		else:
			var q := _panel(id, x, top, wide, h, on == id)
			if not q.is_empty():
				about = q
		x += wide + gap
	_foot(size.y - foot, foot - 24.0)
	if not about.is_empty():
		_tell(about)


func _measure() -> void:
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


## One of them, from top to bottom of the page; gives back what of his is pointed at.
func _panel(id: String, x: float, y: float, w: float, h: float, on: bool) -> Array:
	var d := _hero(id)
	var r := R(x, y, w, h)
	var about := []
	var b := 46.0
	for i in 5: # first, so that a press there is not one on the panel: what he does by himself, and his four
		var q: Dictionary = d.nature if i == 0 else d.skills["qwer"[i - 1]]
		var c := R(x + w / 2.0 + (i - 2.5) * (b + 8.0) + 4.0, y + h - b - 18.0, b, b)
		if spot(c, "%s_%d" % [id, i], _pick.bind(id)) > 0:
			about = [q, "" if i == 0 else "QWER"[i - 1], c]
	var st := spot(r, "hero_" + id, _pick.bind(id))
	var bright := 1.0 if on or st > 0 else 0.62
	var own := Color(d.colors[1])
	var dark := own.darkened(0.82).lerp(Color("14110f"), 0.4)
	if on:
		for q: Array in [[8.0, 0.10], [5.5, 0.18], [3.0, 0.34]]:
			Brush.edge(menu, r.grow(q[0] * k), Color(Brush.GOLD, q[1]), 3.0 * k)
	fade(r, dark.lerp(own, 0.20 * bright), dark)
	_figure_in(id, r, own, bright)
	fade(Rect2(r.position + Vector2(0, r.size.y * 0.62), Vector2(r.size.x, r.size.y * 0.38)), Color(0.03, 0.025, 0.022, 0.0), Color(0.03, 0.025, 0.022, 0.94))
	Brush.edge(menu, r, Brush.GOLD if on else Color(Brush.CREAM, 0.5 if st > 0 else 0.2), (3.0 if on else 1.5) * k)
	text(x + w / 2.0, y + h - 126.0, d.name, 32, Brush.CREAM if on or st > 0 else Brush.DIM, 0, true, true)
	text(x + w / 2.0, y + h - 95.0, d.play, 17, Color(d.colors[2]) if on or st > 0 else Brush.DIM, 0, false, true)
	for i in 5:
		var q: Dictionary = d.nature if i == 0 else d.skills["qwer"[i - 1]]
		_icon(q.icon, R(x + w / 2.0 + (i - 2.5) * (b + 8.0) + 4.0, y + h - b - 18.0, b, b), "" if i == 0 else "QWER"[i - 1], bright, not about.is_empty() and about[0] == q)
	return about


func _icon(icon: String, r: Rect2, key_: String, bright: float, over: bool) -> void:
	var tint := Color(bright, bright, bright)
	if key_ == "": # he does it by himself: round, not a key
		menu.draw_circle(r.get_center(), r.size.x * 0.5, Color(0.08, 0.07, 0.07, 0.95), true, -1.0, true)
		Brush.picture(menu, Brush.icon(icon), r.grow(-6 * k), tint)
		menu.draw_circle(r.get_center(), r.size.x * 0.5, Brush.GOLD if over else Color(Brush.CREAM, 0.35), false, 1.6 * k, true)
		return
	menu.draw_rect(r, Color(0.08, 0.07, 0.07, 0.95))
	Brush.picture(menu, Brush.icon(icon), r.grow(-3 * k), tint)
	Brush.edge(menu, r, Brush.GOLD if over else Color(Brush.CREAM, 0.35), 1.6 * k)
	label(r.position + Vector2(9, 10) * k, key_, 14, Brush.CREAM)


## Alive if there is a model of him, else his picture.
func _figure_in(id: String, r: Rect2, own: Color, bright: float) -> void:
	_pool(r.position + r.size * Vector2(0.5, 0.40), r.size * Vector2(0.62, 0.40), Color(own, 0.34 * bright))
	var p := _person_of(id, Vector2i(r.size.ceil()))
	var tint := Color(bright, bright, bright)
	if p != null:
		menu.draw_texture_rect(p.get_texture(), r, false, tint)
		return
	var t := Brush.tex("people/" + id)
	if t != null:
		var s := t.get_size() * (r.size.y * 0.92 / t.get_height())
		menu.draw_texture_rect_region(t, Rect2(r.position.x, r.position.y, r.size.x, s.y), Rect2((t.get_width() - r.size.x * t.get_height() / s.y) / 2.0, 0, r.size.x * t.get_height() / s.y, t.get_height()), tint)
		return
	var b := minf(r.size.x * 0.94, r.size.y * 0.66)
	Brush.picture(menu, Brush.kind(Defs.UNITS[_hero(id).kind].art), Rect2(r.position + Vector2((r.size.x - b) / 2.0, r.size.y * 0.37 - b / 2.0), Vector2(b, b)), tint)


func _person_of(id: String, wide: Vector2i) -> People:
	if not Settings.motion or not FileAccess.file_exists("res://art3d/people/%s.glb" % id):
		return null
	var now := Time.get_ticks_msec()
	if not _people.has(id): # the page first, then one after the other
		if _people.values().any(func(q: Array) -> bool: return now - q[1] < 120):
			return null
		var made := People.new()
		menu.add_child(made)
		if not made.show_one(id, Dyes.owner(0)):
			made.queue_free()
			made = null
		_people[id] = [made, now]
		return null # he is drawn by the next time
	var p: People = _people[id][0]
	if p == null:
		return null
	if p.size != wide:
		p.size = wide
		var cut: Array = _page_of(id).get("panel", _page_of(id).get("whole", People.WHOLE))
		var deep: float = cut[1] * maxf(1.0, 0.62 * wide.y / wide.x) # as wide as the panel lets him
		p.look([cut[0] - deep * 0.11, deep])
	return p if now - _people[id][1] > 60 else null


func _random(x: float, y: float, w: float, h: float, on: bool) -> void:
	var r := R(x, y, w, h)
	var st := spot(r, "hero_random", _pick.bind("random"))
	if on:
		for q: Array in [[8.0, 0.10], [5.5, 0.18], [3.0, 0.34]]:
			Brush.edge(menu, r.grow(q[0] * k), Color(Brush.GOLD, q[1]), 3.0 * k)
	fade(r, Color("3a3128") if on or st > 0 else Color("2a241e"), Color("171310"))
	_pool(r.position + r.size * Vector2(0.5, 0.40), r.size * Vector2(0.7, 0.34), Color(Brush.GOLD, 0.26 if on or st > 0 else 0.12))
	label(r.position + r.size * Vector2(0.5, 0.40), "?", 170, Brush.GOLD if on or st > 0 else Brush.DIM)
	Brush.edge(menu, r, Brush.GOLD if on else Color(Brush.CREAM, 0.5 if st > 0 else 0.2), (3.0 if on else 1.5) * k)
	text(x + w / 2.0, y + h - 126.0, "Random", 32, Brush.CREAM if on or st > 0 else Brush.DIM, 0, true, true)


func _foot(y: float, h: float) -> void:
	var all: Array = Defs.DIFF.keys()
	var each := 112.0
	glass(40, y, each * all.size(), h)
	for i in all.size():
		var on: bool = Settings.start.level == all[i]
		var st := spot(R(40 + each * i, y, each, h), "level_" + all[i], _keep.bind("level", all[i]))
		if on or st > 0:
			lit(R(40 + each * i + 4, y + 4, each - 8, h - 8), Brush.GOLD, 0.36 if on else 0.14)
		text(40 + each * (i + 0.5), y + h / 2.0, Defs.DIFF[all[i]].name, 21, Brush.GOLD if on else Brush.CREAM, 0, true)
	var wide := 260.0
	var r := R(size.x - 40 - wide, y, wide, h)
	var st := spot(r, "start", go)
	Brush.bar(menu, r, 1.0, Brush.GOLD.lightened(0.25) if st == 1 else (Brush.GOLD.darkened(0.12) if st == 2 else Brush.GOLD), Color(0, 0, 0, 0.5))
	text(size.x - 40 - wide / 2.0, y + h / 2.0, "Start", 31, Brush.INK, 0, true)
	st = spot(R(size.x - 140, 14, 104, 34), "missions", menu.turn.bind("start"))
	text(size.x - 40, 31, "Missions", 18, Brush.GOLD if st > 0 else Brush.DIM, 1, true, true)


func _tell(q: Array) -> void:
	var d: Dictionary = q[0]
	var more: String = "By itself" if q[1] == "" else "Cooldown %s s" % str(d.cd).trim_suffix(".0")
	_box(d.name, more, d.text, q[2])


## A few words over something.
func _box(name_: String, more: String, body: String, by: Rect2) -> void:
	var w := 320.0
	var lines := Brush.lines(body, font(17), (w - 32) * k).size()
	var h := lines * 21.0 + (70.0 if more != "" else 50.0)
	var x := clampf(by.get_center().x / k - w / 2.0, M, size.x - M - w)
	var y := by.position.y / k - h - 12.0
	if y < M:
		y = by.end.y / k + 12.0
	for i in 2:
		glass(x, y, w, h)
	text(x + 16, y + 22, name_, 20, Brush.GOLD, -1, true)
	if more != "":
		text(x + 16, y + 44, more, 15, Brush.DIM)
	words(x + 16, y + (58.0 if more != "" else 38.0), body, 17, w - 32, Brush.CREAM)


func _pick(id: String) -> void:
	_keep("hero", id)
	if _people.has(id) and _people[id][0] != null:
		_people[id][0].chosen()


func _keep(what: String, v: String) -> void:
	var d: Dictionary = Settings.start.duplicate()
	d[what] = v
	Settings.set_to("start", d)


func go() -> void:
	gone()
	var who: String = Settings.start.hero
	if who == "random":
		who = HEROES[randi() % HEROES.size()] # before the game begins: nothing of it hangs on this
	menu.hud.play.board.start({"me": who, "level": Settings.start.level, "game": "stand", "land": "stand"})


func gone() -> void:
	super()
	for q: Array in _people.values():
		if q[0] != null:
			q[0].queue_free()
	_people.clear()


func key(e: InputEventKey) -> bool:
	match e.keycode:
		KEY_LEFT, KEY_RIGHT, KEY_A, KEY_D:
			_pick(_next(ALL, Settings.start.hero, 1 if e.keycode in [KEY_RIGHT, KEY_D] else -1))
		KEY_UP, KEY_DOWN:
			var all: Array = Defs.DIFF.keys()
			_keep("level", all[clampi(all.find(Settings.start.level) + (1 if e.keycode == KEY_UP else -1), 0, all.size() - 1)])
		KEY_1, KEY_2, KEY_3, KEY_4:
			_keep("level", Defs.DIFF.keys()[e.keycode - KEY_1])
		KEY_R:
			_pick("random")
		KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
			go()
		_:
			return false
	return true


# --- after ---

func draw_end() -> void:
	var hud: CanvasLayer = menu.hud
	k = minf(hud.view.x / 1280.0, hud.view.y / 720.0)
	size = hud.view / k
	said.clear()
	var w: RefCounted = hud.play.world
	var m: RefCounted = w.mission
	var won: bool = menu.over == "won"
	menu.draw_rect(Rect2(Vector2.ZERO, hud.view), Color(0.04, 0.03, 0.028, 0.45))
	var wide := 860.0
	var tall := 540.0
	var x := (size.x - wide) / 2.0
	var y := (size.y - tall) / 2.0
	glass(x, y, wide, tall)
	glass(x, y, wide, tall)
	var mid := size.x / 2.0
	var h: Dictionary = m.hero_told(w)
	text(mid, y + 40, "The keep stands" if won else "The keep has fallen", 38, Brush.GOLD if won else Brush.BAD, 0, true, true)
	# who, and how long
	var b := 132.0
	menu.draw_circle(Vector2(x + 110, y + 150) * k, b * 0.5 * k, Color(0.07, 0.05, 0.06, 0.95), true, -1.0, true)
	Brush.picture(menu, Brush.kind(h.art), R(x + 110 - b * 0.44, y + 150 - b * 0.44, b * 0.88, b * 0.88))
	menu.draw_circle(Vector2(x + 110, y + 150) * k, b * 0.5 * k, Brush.GOLD if won else Brush.BAD, false, 3.0 * k, true)
	text(x + 200, y + 126, Brush.clock(w.tick * w.DT), 62, Brush.CREAM, -1, true, true)
	text(x + 202, y + 174, "%s, %s" % [h.name, Defs.DIFF[w.difficulty].name], 18, Brush.DIM)
	# what stood
	var all: Array = m.defences(w)
	for i in all.size():
		var at := x + wide - 372.0 + i * 88.0
		var stood: bool = all[i].life > 0.0 and all[i].get("ring", 3) != 2
		var half: bool = all[i].life > 0.0 and not stood
		Brush.picture(menu, Brush.icon("building"), R(at + 18, y + 106, 48, 48), Color.WHITE if stood else (Color(0.75, 0.62, 0.5) if half else Color(0.3, 0.28, 0.28)))
		if not stood and not half:
			menu.draw_line(Vector2(at + 20, y + 150) * k, Vector2(at + 64, y + 110) * k, Brush.BAD, 3.0 * k, true)
		text(at + 42, y + 172, all[i].name.trim_prefix("The ").trim_prefix("inner ").trim_suffix(" gate").capitalize(), 15, Brush.CREAM if stood else Brush.DIM, 0)
	# what was killed
	var s: Dictionary = m.score
	var facts := [["Enemies killed", s.get("killed", menu.hud.play.slain)], ["Elites", s.get("elites", 0)], ["Bosses", "%d/%d" % [s.get("bosses", 0), m.d.get("bosses", []).size()]], ["Allies alive", "%d/%d" % [s.get("allies", 0), s.get("allies_of", 0)]]]
	for i in facts.size():
		var at := x + wide * (i + 0.5) / facts.size()
		text(at, y + 246, str(facts[i][1]), 36, Brush.CREAM, 0, true, true)
		text(at, y + 276, facts[i][0], 16, Brush.DIM, 0)
	_taken_tree(m.tree(w), x, y + 306, wide)
	var each := 200.0
	var row := [["restart", "Again", menu.again], ["leave", "Heroes", menu.leave], ["resume", "Look Around", menu.open.bind(false)]]
	for i in row.size():
		var at := mid + (i - 1.5) * (each + 12.0) + 6.0
		var r := R(at, y + tall - 72, each, 50)
		var st := spot(r, row[i][0], row[i][2])
		if i == 0:
			Brush.bar(menu, r, 1.0, Brush.GOLD.lightened(0.25) if st > 0 else Brush.GOLD, Color(0, 0, 0, 0.5))
		elif st > 0:
			lit(r, Brush.GOLD, 0.2)
		text(at + each / 2.0, y + tall - 47, row[i][1], 23, Brush.INK if i == 0 else Brush.CREAM, 0, true)


## The steps one took, column by column; the others stay dark.
func _taken_tree(all: Array, x: float, y: float, wide: float) -> void:
	var cols: Array[String] = ["q", "w", "e", "r", "hero"]
	var count := {}
	for n: Dictionary in all:
		count[n.col] = count.get(n.col, 0) + 1
	var about := []
	var gap := 14.0
	var b: float = minf(36.0, (wide - 60.0 - gap * 4.0) / maxf(1.0, all.size()) - 3.0)
	var at: float = x + (wide - all.size() * (b + 3.0) - gap * 4.0) / 2.0
	for c in cols:
		text(at + count.get(c, 0) * (b + 3.0) / 2.0, y + 10, c.to_upper() if c != "hero" else "Hero", 15, Brush.DIM, 0, true)
		for n: Dictionary in all.filter(func(q: Dictionary) -> bool: return q.col == c):
			var had: bool = n.state == "taken"
			var r := R(at, y + 24, b, b)
			if spot(r, "node_" + n.id, func() -> void: pass) > 0:
				about = [n, r]
			menu.draw_rect(r, Brush.GOLD.darkened(0.5) if had else Color(0.08, 0.07, 0.07, 0.9))
			Brush.picture(menu, Brush.icon(n.icon), r.grow(-2 * k), Color.WHITE if had else Color(0.3, 0.29, 0.3))
			Brush.edge(menu, r, Brush.GOLD if had else Color(Brush.CREAM, 0.12), 1.5 * k)
			at += b + 3.0
		at += gap
	if not about.is_empty():
		_box(about[0].name, "", about[0].text, about[1])
