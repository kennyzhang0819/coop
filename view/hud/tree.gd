extends RefCounted
## What a commander can learn, as a tree that spans out from him: small in the panel of the page before a game, and large over the whole page
## after a press on it. There a click lays one point, Shift ten, the right button takes back; drag moves it, the wheel zooms. docs/hud.md
## Nodes: data/nodes.json {of, name, icon, text, kind: centre power change unit mastery, x, y, near, cost, max, power_id, unit_id}.

const Brush := preload("res://view/hud/brush.gd")
const Defs := preload("res://sim/defs.gd")
const SIZE := {"centre": 1.05, "power": 0.82, "unit": 0.78, "mastery": 0.62, "change": 0.60} # half as wide, in the tree's own measure
const DRAG := 6.0 # pixels until a press is no click any more
const FAR := 3.0 # how near one can zoom

var page: RefCounted # prepare.gd, which has the measure and the glass
var nodes := {}
var profile: Variant # view/profile.gd, or what stands in for it
var whole := false
var zoom := 1.0
var pan := Vector2.ZERO # in pixels
var _from := Vector2.INF # where the button went down
var _moved := false
var _mid := Vector2.ZERO # of the tree on the screen, and how many pixels one of its steps is
var _step := 1.0


func _init(p: RefCounted, all: Dictionary, prof: Variant) -> void:
	page = p
	nodes = all
	profile = prof


func open(on: bool) -> void:
	whole = on
	zoom = 1.0
	pan = Vector2.ZERO
	_from = Vector2.INF


func of(me: String) -> Array:
	return nodes.keys().filter(func(n: String) -> bool: return nodes[n].of == me)


## The tree of one commander, as large as it fits into r.
func _fit(me: String, r: Rect2) -> void:
	var box := Rect2()
	for n: String in of(me):
		var at := Vector2(nodes[n].x, nodes[n].y)
		var q := Rect2(at, Vector2.ZERO).grow(1.1)
		box = q if not box.has_area() else box.merge(q)
	_step = minf(r.size.x / maxf(1.0, box.size.x), r.size.y / maxf(1.0, box.size.y))
	if whole:
		_step *= zoom
	_mid = r.get_center() - box.get_center() * _step + (pan if whole else Vector2.ZERO)


func at(id: String) -> Vector2:
	return _mid + Vector2(nodes[id].x, nodes[id].y) * _step


func half(id: String) -> float:
	var n: Dictionary = nodes[id]
	return (SIZE[n.kind] + (0.16 if n.kind == "change" and n.cost > 1 else 0.0)) * _step


## Small: only to be looked at, and pressed as one.
func small(me: String, r: Rect2) -> void:
	_fit(me, r)
	_lines(me, 0.7)
	for n: String in of(me):
		_node(me, n, 0)


## Over the whole page. Gives back the node that is pointed at, or "".
func large(me: String) -> String:
	var k: float = page.k
	var view: Vector2 = page.menu.hud.view
	page.menu.draw_rect(Rect2(Vector2.ZERO, view), Color(0.03, 0.027, 0.024, 0.86))
	_fit(me, Rect2(Vector2.ZERO, view).grow(-26.0 * k))
	_lines(me, 1.0)
	var about := ""
	var lost: Array = []
	for n: String in of(me):
		var b := half(n)
		var box := Rect2(at(n) - Vector2(b, b), Vector2(b, b) * 2.0)
		if Rect2(Vector2.ZERO, view).intersects(box):
			if page.spot(box, "node_" + n, _take.bind(me, n), _give.bind(me, n)) > 0:
				about = n
				if profile.has(me, n) and profile.count(me, n) <= 1:
					lost = profile.lost_with(me, n)
	for n: String in of(me):
		_node(me, n, 1 if n == about else 0, n in lost)
	_points(me)
	return about


func _take(me: String, id: String) -> void:
	profile.take(me, id, 10 if page.menu.hud.play.orders.shift else 1)


func _give(me: String, id: String) -> void:
	profile.give_back(me, id, 10 if page.menu.hud.play.orders.shift else 1)


func _lines(me: String, k: float) -> void:
	var ci: Control = page.menu
	for n: String in of(me):
		for o: String in nodes[n].near:
			if not nodes.has(o):
				continue
			var a := at(n)
			var b := at(o)
			var way := (b - a).normalized()
			a += way * half(n)
			b -= way * half(o)
			if (b - a).dot(way) <= 0.0:
				continue
			var had := int(profile.has(me, n)) + int(profile.has(me, o))
			var w: float = page.k * k * sqrt(zoom if whole else 1.0)
			if had == 2:
				ci.draw_line(a, b, Color(Brush.GOLD, 0.25), 9.0 * w, true)
			ci.draw_line(a, b, Brush.GOLD if had == 2 else Color(Brush.CREAM, 0.55 if had == 1 else 0.16), (3.6 if had == 2 else 2.0) * w, true)


func _node(me: String, id: String, st: int, lost := false) -> void:
	var ci: Control = page.menu
	var n: Dictionary = nodes[id]
	var b := half(id) * (1.06 if st > 0 else 1.0)
	var mid := at(id)
	var box := Rect2(mid - Vector2(b, b), Vector2(b, b) * 2.0)
	if not Rect2(Vector2.ZERO, page.menu.hud.view).intersects(box.grow(b)):
		return
	var had: int = profile.count(me, id)
	var can_: bool = had > 0 or profile.why_not(me, id) == ""
	var tint := Color.WHITE if had > 0 else (Color(0.86, 0.84, 0.86) if can_ else Color(0.42, 0.41, 0.45, 0.9))
	if had > 0:
		for q: Array in [[1.34, 0.12], [1.18, 0.26]]:
			ci.draw_circle(mid, b * q[0], Color(Brush.GOLD, q[1]), true, -1.0, true)
	Brush.frame(ci, "a_dab", box.grow(b * 0.06))
	if had > 0:
		ci.draw_circle(mid, b * 0.95, Color(Brush.GOLD.darkened(0.35), 0.5), true, -1.0, true)
	if n.kind == "centre" and Brush.tex("people/%s_round" % me) != null:
		_disc("people/%s_round" % me, mid, b * 0.94)
	elif n.has("unit_id"):
		Brush.picture(ci, Brush.kind(Defs.UNITS[n.unit_id].face), box.grow(-b * 0.10), tint)
	else:
		Brush.picture(ci, Brush.icon(n.icon), box.grow(-b * 0.22), tint)
	var col := Brush.BAD if lost else (Brush.GOLD if had > 0 else (Color(Brush.CREAM, 1.0 if st > 0 else 0.75) if can_ else Color(Brush.DIM, 0.30)))
	if n.max > 1: # mastery: a ring that fills
		Brush.frame(ci, "a_ring", box.grow(b * 0.14), Color(Brush.CREAM, 0.45 if can_ else 0.16))
		Brush.part_ring(ci, "a_ring", box.grow(b * 0.14), float(had) / n.max, Brush.BAD if lost else Brush.GOLD)
		if whole:
			page.label(Vector2(mid.x, mid.y + b * 1.34), "%d/%d" % [had, n.max], 13.0 * sqrt(zoom), Brush.GOLD if had > 0 else Color(Brush.DIM, 0.9 if can_ else 0.45))
	else:
		Brush.frame(ci, "a_ring", box.grow(b * 0.10), col)
		if n.kind in ["power", "centre"]: # two rings
			Brush.frame(ci, "a_ring", box.grow(b * 0.26), Color(col, col.a * 0.55))


func _disc(path: String, mid: Vector2, r: float) -> void:
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for i in 40:
		var d := Vector2.from_angle(TAU * i / 40.0)
		pts.append(mid + d * r)
		uvs.append(Vector2(0.5, 0.5) + d * 0.5)
	for q: Array in [[path, Color.WHITE], [path.get_base_dir() + "/dye/" + path.get_file(), Brush.own]]:
		var t := Brush.tex(q[0])
		if t != null:
			page.menu.draw_polygon(pts, PackedColorArray([q[1]]), uvs, t)


## What is left to lay, at the lower left: of the one kind a gold disc, of mastery a ring. And all of it back.
func _points(me: String) -> void:
	var k: float = page.k
	var x := 46.0
	var y: float = page.size.y - 46.0
	badge(me, x, y)
	var told: int = page.spot(page.R(x - 18.0, y - 18.0, 78, 36), "points", func() -> void: pass)
	var any: bool = of(me).any(func(n: String) -> bool: return nodes[n].kind != "centre" and profile.has(me, n))
	var r: Rect2 = page.R(x + 84.0, y - 16.0, 70, 32)
	var st: int = page.spot(r, "reset", func() -> void: profile.clear(me))
	page.label(r.get_center(), "Reset", 16, (Brush.CREAM if st > 0 else Brush.DIM) if any else Color(Brush.DIM, 0.35))
	var shut: Rect2 = page.R(page.size.x - 56.0, 16, 40, 36)
	var on: int = page.spot(shut, "shut_tree", open.bind(false))
	var m := shut.get_center()
	for d: Vector2 in [Vector2(8, 8), Vector2(8, -8)]:
		page.menu.draw_line(m - d * k, m + d * k, Brush.GOLD if on > 0 else Brush.DIM, 3.0 * k, true)
	if told > 0:
		page._tip("Points", "", Brush.DIM, "One with each level, later for mastery, the ring. A click lays one, Shift ten, the right button takes back. Drag moves the tree, the wheel zooms.", x + 70.0, "points")


## The two numbers, in the page's measure.
func badge(me: String, x: float, y: float) -> void:
	var k: float = page.k
	var ci: Control = page.menu
	var left: int = profile.points_left(me)
	ci.draw_circle(Vector2(x, y) * k, 17 * k, Brush.GOLD if left > 0 else Color(0.16, 0.15, 0.14, 0.9), true, -1.0, true)
	page.label(Vector2(x, y) * k, str(left), 20, Brush.INK if left > 0 else Brush.DIM)
	var more: int = profile.mastery_left(me)
	if more > 0 or profile.mastery_level(me) > 0:
		Brush.frame(ci, "a_ring", page.R(x + 24, y - 18, 36, 36), Brush.GOLD if more > 0 else Brush.DIM)
		page.label(Vector2(x + 42, y) * k, str(more), 18, Brush.GOLD if more > 0 else Brush.DIM)


## What a node is: for a power its clip as well. Beside it, on the side with more room.
func tell(me: String, id: String) -> void:
	var n: Dictionary = nodes[id]
	var k: float = page.k
	var c: Dictionary = Defs.COMMANDERS[me]
	var name_: String = n.name
	var body: String = profile.text_of(me, id)
	var clip := ""
	if n.kind == "centre" and c.has("signature"):
		name_ = c.signature.name
		body = c.signature.text
		clip = me + "_own"
	elif n.has("power_id"):
		clip = n.power_id
	var had: int = profile.count(me, id)
	var why: String = profile.why_not(me, id) if had < n.max else ""
	var under := ""
	var col := Brush.DIM
	if n.kind == "centre":
		pass
	elif n.max > 1:
		under = "%d of %d" % [had, n.max] + (". " + why if why != "" else "")
		col = Brush.GOLD if had > 0 else Brush.DIM
	elif had > 0:
		var gone: Array = profile.lost_with(me, id)
		under = "Taken" if gone.is_empty() else "Taken. Holds %d more" % gone.size()
		col = Brush.GOOD
	else:
		under = why if why != "" else "%d point%s" % [n.cost, "" if n.cost == 1 else "s"]
		col = Brush.BAD if why != "" else Brush.DIM
	var w := 320.0
	var film := w * 9.0 / 16.0 if clip != "" else 0.0
	var lines := Brush.lines(body, page.font(16), (w - 32) * k)
	var h := film + 44.0 + (20.0 if under != "" else 0.0) + lines.size() * 19.5
	var mid := at(id) / k
	var b := half(id) / k * 1.4 + 10.0
	var x := mid.x + b if mid.x + b + w < page.size.x - 12.0 else mid.x - b - w
	var y := clampf(mid.y - h / 2.0, 12.0, page.size.y - 12.0 - h)
	for i in 2: # twice: it lies over nodes
		page.glass(x, y, w, h)
	if clip != "":
		page._film({"clip": clip, "icon": n.get("icon", "army")}, page.R(x + 2, y + 2, w - 4, film))
	y += film
	page.text(x + 16, y + 21, name_, 19, Brush.GOLD, -1, true)
	y += 32
	if under != "":
		page.text(x + 16, y + 9, under, 15, col)
		y += 20
	page.words(x + 16, y, body, 16, w - 32, Brush.CREAM)


## Dragging and the wheel, while it is large. True if it was for the tree alone.
func mouse(e: InputEvent) -> bool:
	if not whole:
		return false
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			if e.pressed:
				near(e.position, 1.12 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 1.12)
			return true
		if e.button_index == MOUSE_BUTTON_LEFT:
			var was := _moved
			_from = e.position if e.pressed else Vector2.INF
			_moved = false
			if was and not e.pressed:
				page.menu.hud.held = ""
				return true
	elif e is InputEventMouseMotion and _from != Vector2.INF:
		if not _moved and e.position.distance_to(_from) > DRAG:
			_moved = true
			pan += e.position - _from - e.relative
		if _moved:
			pan += e.relative
			_keep()
			return true
	elif e is InputEventMagnifyGesture:
		near(e.position, e.factor)
		return true
	elif e is InputEventPanGesture:
		near(e.position, 1.0 - e.delta.y * 0.04)
		return true
	return false


## Nearer or farther; what is under the pointer stays there.
func near(p: Vector2, by: float) -> void:
	var was := zoom
	zoom = clampf(zoom * by, 1.0, FAR)
	var mid: Vector2 = page.menu.hud.view / 2.0
	pan = (pan + mid - p) * (zoom / was) + p - mid
	_keep()


## It cannot be lost beyond the edge.
func _keep() -> void:
	var most: Vector2 = page.menu.hud.view * 0.5 * (zoom - 0.6)
	pan = pan.clamp(-most, most)


## The next node that way, for the keys.
func step(me: String, now: String, way: Vector2) -> String:
	var all := of(me)
	if not now in all:
		for n: String in all:
			if nodes[n].kind == "centre":
				return n
	var best := INF
	var to := now
	for n: String in all:
		var d := Vector2(nodes[n].x - nodes[now].x, nodes[n].y - nodes[now].y)
		var far := d.dot(way)
		var cost := far + absf(d.dot(way.orthogonal())) * 1.6
		if far > 0.2 and cost < best:
			best = cost
			to = n
	return to
