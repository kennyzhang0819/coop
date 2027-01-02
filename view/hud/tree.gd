extends RefCounted
## A commander's tree on the prepare screen, plain: lines, round nodes with their icon, points on those of mastery. A click lays a point, Shift ten;
## the right button takes back. The tree itself: data/nodes.json; what is laid: view/profile.gd. prepare.gd calls draw() and lends its pencil.

const Brush := preload("res://view/hud/brush.gd")
const Defs := preload("res://sim/defs.gd")
const Profile := preload("res://view/profile.gd")
const KINDS := {"centre": 1.25, "power": 1.1, "change": 0.85, "unit": 1.0, "mastery": 0.8} # how large, beside one another


## Gives back the node that is pointed at, or "".
static func draw(page: RefCounted, me: String, x: float, y: float, w: float, h: float) -> String:
	var mine: Array = Defs.NODES.keys().filter(func(id: String) -> bool: return Defs.NODES[id].of == me)
	if mine.is_empty():
		return ""
	var all := Rect2(Defs.NODES[mine[0]].x, Defs.NODES[mine[0]].y, 0, 0)
	for id: String in mine:
		all = all.expand(Vector2(Defs.NODES[id].x, Defs.NODES[id].y))
	all = all.grow(0.9)
	var unit := minf(w / all.size.x, h / all.size.y)
	var from := Vector2(x + w / 2.0, y + h / 2.0) - all.get_center() * unit
	var at := {}
	for id: String in mine:
		at[id] = from + Vector2(Defs.NODES[id].x, Defs.NODES[id].y) * unit
	var k: float = page.k
	for id: String in mine: # lines first, they lie beneath
		for o: String in Defs.NODES[id].near:
			var on: bool = Profile.has(me, id) and Profile.has(me, o)
			page.menu.draw_line(at[id] * k, at[o] * k, Brush.GOLD if on else Color(Brush.DIM, 0.35), (2.4 if on else 1.4) * k, true)
	var about := ""
	for id: String in mine:
		if _node(page, me, id, at[id], unit * 0.72):
			about = id
	return about


static func _node(page: RefCounted, me: String, id: String, at: Vector2, unit: float) -> bool:
	var n: Dictionary = Defs.NODES[id]
	var b: float = unit * KINDS[n.kind] * (1.2 if int(n.cost) > 1 else 1.0)
	var k: float = page.k
	var st: int = page.spot(page.R(at.x - b, at.y - b, b * 2, b * 2), "node_" + id, func() -> void: Profile.take(me, id, 10 if Input.is_key_pressed(KEY_SHIFT) else 1),
		func() -> void: Profile.give_back(me, id, 10 if Input.is_key_pressed(KEY_SHIFT) else 1))
	var on := Profile.has(me, id)
	var can := on or Profile.why_not(me, id) == ""
	if st > 0:
		b *= 1.12
	var mid := at * k
	page.menu.draw_circle(mid, (b + 1.5) * k, Brush.GOLD if on else (Brush.CREAM if can else Color(Brush.DIM, 0.4)), true, -1.0, true)
	page.menu.draw_circle(mid, b * k, Brush.GOLD.darkened(0.65) if on else Color(0.1, 0.09, 0.1), true, -1.0, true)
	Brush.picture(page.menu, Brush.icon(n.icon), page.R(at.x - b * 0.8, at.y - b * 0.8, b * 1.6, b * 1.6), Color.WHITE if on else (Color(0.8, 0.8, 0.82) if can else Color(0.42, 0.41, 0.45)))
	if n.kind == "mastery" and on:
		page.menu.draw_arc(mid, (b + 2.5) * k, -PI / 2.0, -PI / 2.0 + TAU * Profile.count(me, id) / float(n.max), 24, Brush.GOOD, 2.0 * k, true)
	return st > 0
