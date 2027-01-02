extends Control
## The hero's tree at the lower right, always there: a column for each skill and one for himself. The next step of each stands large in the same
## place all the time, with its price; what is bought lies small and gold below it, what is to come small above. The last is a choice of two on
## one plate. One click buys, or Ctrl and the letter of its column. `tree(w)` of the mission: [{id, col, step, side, name, icon, text,
## cost, state: taken can poor locked shut}].

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const COLS: Array[String] = ["q", "w", "e", "r", "hero"]
const LETTERS := {"q": "Q", "w": "W", "e": "E", "r": "R", "hero": "F"}
const WIDE := 72.0
const BIG := 23.0 # the next step
const HALF := 16.0 # each of two
const SMALL := 9.0 # what is to come
const PIP := 6.5 # what is bought
const FRESH := 0.9 # seconds of light when something is bought or can be from now on
const AGAIN := 250 # milliseconds in which a second press on a column is the same one

var stand: Control
var hud: CanvasLayer
var spots: Array = []
var _state := {} # node -> [its state, since when]
var _bought := {} # column -> when


func _init(s: Control) -> void:
	stand = s
	hud = s.hud


func px(v: float) -> float:
	return hud.px(v)


func nodes() -> Array:
	return stand.m.tree(stand.w)


## Where each stands: {id: [middle, radius]}, what the choice has shut nowhere; "" is the box round all of them, "next" the plates {column: steps}.
func places(all: Array) -> Dictionary:
	var rows := 1 # most steps above the large one
	for n: Dictionary in all:
		rows = maxi(rows, int(n.step) - 1)
	var out := {"next": {}}
	var box := Rect2(hud.view.x - px(WIDE * 5 + 16), 0, px(WIDE * 5 + 8), px(rows * SMALL * 2.3 + 118))
	box.position.y = hud.view.y - box.size.y - px(8)
	out[""] = box
	var low := box.end.y - px(73) # the middle of the large ones
	for i in COLS.size():
		var x := box.position.x + px(4 + WIDE * (i + 0.5))
		var mine := all.filter(func(n: Dictionary) -> bool: return n.col == COLS[i])
		var had := mine.filter(func(n: Dictionary) -> bool: return n.state == "taken")
		var left := mine.filter(func(n: Dictionary) -> bool: return not n.state in ["taken", "shut"])
		had.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.step < b.step)
		var now: int = left.reduce(func(s: int, n: Dictionary) -> int: return mini(s, int(n.step)), 99)
		var next: Array = left.filter(func(n: Dictionary) -> bool: return n.step == now)
		if next.is_empty() and not had.is_empty(): # all of it: the last one stays large
			next = [had.pop_back()]
		out.next[COLS[i]] = next
		for n: Dictionary in next:
			out[n.id] = [Vector2(x + (0.0 if next.size() == 1 else px(HALF + 1.5) * (1 if n.side == 2 else -1)), low), px(BIG if next.size() == 1 else HALF)]
		for j in had.size():
			out[had[j].id] = [Vector2(x + px(PIP * 2.2) * (j - (had.size() - 1) / 2.0), box.end.y - px(25)), px(PIP)]
		for n: Dictionary in left:
			if n.step > now:
				out[n.id] = [Vector2(x + (px(SMALL + 1) * (1 if n.side == 2 else -1) if n.side > 0 else 0.0), low - px(BIG + 2 + SMALL * 2.3 * (n.step - now - 0.5))), px(SMALL)]
	return out


func _draw() -> void:
	spots.clear()
	hud.walls[self] = []
	if hud.menu.visible or stand.w != stand.play.world:
		return
	var all := nodes()
	var at := places(all)
	var box: Rect2 = at[""]
	hud.walls[self] = [box]
	hud.draw_box(self, box)
	draw_rect(box.grow(-px(2)), Color(0.04, 0.035, 0.035, 0.55)) # it is read while bright things pass below it
	_purse(box)
	var held := Input.is_key_pressed(KEY_CTRL) or Input.is_key_pressed(KEY_META)
	for i in COLS.size():
		var x := box.position.x + px(4 + WIDE * (i + 0.5))
		Brush.text(self, Vector2(x, box.end.y - px(10)), LETTERS[COLS[i]], hud.font_px(15), Brush.GOLD if held else Brush.DIM, 0, true, true)
	for col: String in at.next: # two on one plate: one or the other
		var two: Array = at.next[col]
		if two.size() == 2:
			var a: Vector2 = at[two[0].id][0]
			var b: Vector2 = at[two[1].id][0]
			var plate := Rect2(minf(a.x, b.x), a.y, absf(a.x - b.x), 0).grow(px(HALF + 2))
			var lit: bool = two[0].state == "can"
			_capsule(plate, Color(0.13, 0.11, 0.09, 0.95), Brush.GOLD if lit else Color(Brush.CREAM, 0.35))
	var now := Time.get_ticks_msec()
	for n: Dictionary in all:
		if at.has(n.id):
			_node(n, at[n.id][0], at[n.id][1], now)
	for col: String in at.next:
		var two: Array = at.next[col]
		var mid: Vector2 = at[two[0].id][0]
		if two.size() == 2:
			mid = (mid + at[two[1].id][0]) / 2.0
			draw_circle(mid, px(7.5), Color(0.07, 0.06, 0.05), true, -1.0, true)
			Brush.text(self, mid, "or", hud.font_px(11), Brush.CREAM, 0, true)
		if two[0].state in ["can", "poor"]:
			Brush.text(self, mid + Vector2(0, px(BIG + 9)), str(int(two[0].cost)), hud.font_px(16), Brush.GOLD if two[0].state == "can" else Brush.DIM, 0, true, true)


func _capsule(r: Rect2, col: Color, line: Color) -> void:
	var box := StyleBoxFlat.new()
	box.bg_color = col
	box.border_color = line
	box.set_border_width_all(maxi(1, int(px(1.5))))
	box.set_corner_radius_all(int(r.size.y / 2.0))
	box.draw(get_canvas_item(), r)


## What one has to spend, over the tree.
func _purse(box: Rect2) -> void:
	var what: Dictionary = stand.m.resource(stand.w)
	var at := box.position + Vector2(px(22), px(20))
	Brush.picture(self, Brush.icon(what.icon), Rect2(at - Vector2(px(15), px(15)), Vector2(px(30), px(30))))
	var wide := Brush.text(self, at + Vector2(px(18), 0), str(what.n), hud.font_px(27), Brush.CREAM, -1, true, true)
	spots.append({"r": Rect2(at - Vector2(px(15), px(15)), Vector2(px(36) + wide, px(30))), "id": "purse", "tip": func() -> Dictionary: return {"name": what.name, "text": "From kills. Buys your hero's upgrades."}})


func _node(n: Dictionary, mid: Vector2, r: float, now: int) -> void:
	var was: Array = _state.get(n.id, [n.state, -9999])
	if was[0] != n.state:
		was = [n.state, now if n.state in ["taken", "can"] else -9999]
	_state[n.id] = was
	var new := 1.0 - clampf((now - was[1]) / 1000.0 / FRESH, 0.0, 1.0) if Settings.motion else 0.0
	var can: bool = n.state == "can"
	var had: bool = n.state == "taken"
	var over: bool = mid.distance_to(stand.play.orders.mouse) < r + px(2)
	if can: # a steady light; it swells once when the step comes within reach
		var much := sin(PI * (1.0 - new)) if new > 0.0 else 0.0
		for q: Array in [[1.30, 0.13], [1.15, 0.26]]:
			draw_circle(mid, r * (q[0] + 0.22 * much), Color(Brush.GOLD, q[1] + 0.25 * much), true, -1.0, true)
	if new > 0.0 and had:
		draw_circle(mid, r * (1.2 + 1.4 * (1.0 - new)), Color(Brush.GOLD if had else Brush.CREAM, 0.5 * new), false, px(2.5), true)
	draw_circle(mid, r, Brush.GOLD.darkened(0.45) if had else Color(0.09, 0.08, 0.08, 0.95), true, -1.0, true)
	var tint := Color.WHITE if had or can else (Color(0.78, 0.76, 0.78) if n.state == "poor" else Color(0.36, 0.35, 0.39, 0.9 if n.state == "locked" else 0.5))
	Brush.picture(self, Brush.icon(n.icon), Rect2(mid - Vector2(r, r) * 0.84, Vector2(r, r) * 1.68), tint)
	draw_circle(mid, r, Brush.GOLD if had or can else Color(Brush.CREAM, 0.9 if over else (0.5 if n.state == "poor" else 0.14)), false, px(2.2 if had or can else 1.4), true)
	spots.append({"r": Rect2(mid - Vector2(r, r), Vector2(r, r) * 2.0), "id": "node_" + n.id, "act": buy.bind(n), "tip": tip.bind(n)})


func tip(n: Dictionary) -> Dictionary:
	var out := {"name": n.name, "text": n.text}
	match n.state:
		"taken":
			out.more = "Bought"
		"shut":
			out.bad = "You chose the other one"
		"locked":
			out.bad = "Needs the step before"
		_:
			out.key = "Ctrl%s+%s" % ["+Shift" if n.side == 2 else "", LETTERS[n.col]]
			out.costs = [[stand.m.resource(stand.w).icon, str(int(n.cost))]]
			if n.state == "poor":
				out.bad = "Not enough %s" % stand.m.resource(stand.w).name
	return out


func buy(n: Dictionary) -> void:
	match n.state:
		"can":
			var now := Time.get_ticks_msec()
			if now - _bought.get(n.col, -9999) < AGAIN: # the next step has come to the same place
				return
			_bought[n.col] = now
			stand.play.tell({"c": "node", "k": n.id})
		"taken":
			pass
		_:
			hud.error(tip(n).bad)


## The next one of a column; at a fork the left or the right one.
func buy_next(col: String, side: int) -> void:
	var open := nodes().filter(func(n: Dictionary) -> bool: return n.col == col and n.state in ["can", "poor"])
	open.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.step < b.step)
	var fits := open.filter(func(n: Dictionary) -> bool: return n.step == open[0].step and n.side in [0, side])
	if fits.is_empty():
		hud.error("Nothing left to buy there")
	else:
		buy(fits[0])
