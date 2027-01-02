extends Control
## The hero's tree at the lower right, always there: a column for each skill and one for himself, from below up, the last step a choice of two. What
## can be bought is lit, one click buys it, or Ctrl and the letter of its column. `tree(w)` of the mission: [{id, col, step, side, name, icon, text,
## cost, state: taken can poor locked shut}].

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const COLS: Array[String] = ["q", "w", "e", "r", "hero"]
const LETTERS := {"q": "Q", "w": "W", "e": "E", "r": "R", "hero": "F"}
const WIDE := 50.0
const HIGH := 39.0
const LANE := 3 # steps of his own column that stand one over the other; the rest stands beside them
const FRESH := 0.6 # seconds of light when something is bought or becomes affordable

var stand: Control
var hud: CanvasLayer
var spots: Array = []
var _state := {} # node -> [its state, since when]


func _init(s: Control) -> void:
	stand = s
	hud = s.hud


func px(v: float) -> float:
	return hud.px(v)


func nodes() -> Array:
	return stand.m.tree(stand.w)


## Where each stands: {id: [middle, half its width]}, and the box round all of them.
func places(all: Array) -> Dictionary:
	var out := {}
	var lanes := 1
	for n: Dictionary in all:
		if n.col == "hero":
			lanes = maxi(lanes, ceili(n.step / float(LANE)))
	var rows := LANE
	for n: Dictionary in all:
		if n.col != "hero":
			rows = maxi(rows, int(n.step))
	var cols := 4 + lanes
	var box := Rect2(hud.view.x - px(WIDE * cols + 16), hud.view.y - px(HIGH * rows + 62), px(WIDE * cols + 8), px(HIGH * rows + 54))
	for n: Dictionary in all:
		var c: int = COLS.find(n.col)
		var step: int = n.step - 1
		if n.col == "hero":
			c += step / LANE
			step = step % LANE
		var fork: bool = n.side > 0
		var at := Vector2(box.position.x + px(4 + WIDE * (c + 0.5)), box.end.y - px(24 + HIGH * (step + 0.5)))
		if fork:
			at.x += px(12.0 if n.side == 2 else -12.0)
		out[n.id] = [at, px(11.0 if fork else 15.0)]
	out[""] = box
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
	_purse(box)
	var held := Input.is_key_pressed(KEY_CTRL) or Input.is_key_pressed(KEY_META)
	for i in COLS.size():
		var x := box.position.x + px(4 + WIDE * (i + 0.5))
		Brush.text(self, Vector2(x, box.end.y - px(11)), LETTERS[COLS[i]], hud.font_px(15), Brush.GOLD if held else Brush.DIM, 0, true, true)
	# the lines, each to the step below it
	for n: Dictionary in all:
		for o: Dictionary in all:
			if o.col == n.col and o.step == n.step - 1 and (n.col != "hero" or o.step % LANE != 0):
				var had: bool = n.state == "taken"
				var a: Vector2 = at[o.id][0]
				var b: Vector2 = at[n.id][0]
				var way := (b - a).normalized()
				draw_line(a + way * at[o.id][1], b - way * at[n.id][1], Brush.GOLD if had else Color(Brush.CREAM, 0.14 if n.state in ["locked", "shut"] else 0.45), px(2.5 if had else 1.5), true)
	var now := Time.get_ticks_msec()
	for n: Dictionary in all:
		_node(n, at[n.id][0], at[n.id][1], now)


## What one has to spend, over the tree.
func _purse(box: Rect2) -> void:
	var what: Dictionary = stand.m.d.get("resource", {"name": "Essence", "icon": "blood"})
	var n := str(int(stand.w.players[0].ore))
	var f: int = hud.font_px(23)
	var y := box.position.y + px(17)
	var x := box.end.x - px(12)
	x -= Brush.text(self, Vector2(x, y), n, f, Brush.CREAM, 1, true, true) + px(4)
	Brush.picture(self, Brush.icon(what.icon), Rect2(x - px(24), y - px(12), px(24), px(24)))
	spots.append({"r": Rect2(x - px(24), y - px(13), box.end.x - x + px(20), px(26)), "id": "purse", "tip": func() -> Dictionary: return {"name": what.name, "text": what.get("text", "From kills. Buys your hero's upgrades.")}})


func _node(n: Dictionary, mid: Vector2, r: float, now: int) -> void:
	var was: Array = _state.get(n.id, [n.state, -9999])
	if was[0] != n.state:
		was = [n.state, now if n.state in ["taken", "can"] else -9999]
	_state[n.id] = was
	var new := 1.0 - clampf((now - was[1]) / 1000.0 / FRESH, 0.0, 1.0) if Settings.motion else 0.0
	var can: bool = n.state == "can"
	var had: bool = n.state == "taken"
	var over: bool = mid.distance_to(stand.play.orders.mouse) < r + px(2)
	if can:
		var beat := 0.5 + 0.5 * sin(now * 0.004) if Settings.motion else 0.5
		for q: Array in [[1.55, 0.12], [1.28, 0.26]]:
			draw_circle(mid, r * (q[0] + 0.10 * beat), Color(Brush.GOLD, q[1]), true, -1.0, true)
	if new > 0.0:
		draw_circle(mid, r * (1.2 + 1.4 * (1.0 - new)), Color(Brush.GOLD if had else Brush.CREAM, 0.5 * new), false, px(2.5), true)
	draw_circle(mid, r, Brush.GOLD.darkened(0.45) if had else Color(0.09, 0.08, 0.08, 0.95), true, -1.0, true)
	var tint := Color.WHITE if had or can else (Color(0.78, 0.76, 0.78) if n.state == "poor" else Color(0.36, 0.35, 0.39, 0.9 if n.state == "locked" else 0.5))
	Brush.picture(self, Brush.icon(n.icon), Rect2(mid - Vector2(r, r) * 0.84, Vector2(r, r) * 1.68), tint)
	draw_circle(mid, r, Brush.GOLD if had or can else Color(Brush.CREAM, 0.9 if over else (0.5 if n.state == "poor" else 0.14)), false, px(2.2 if had or can else 1.4), true)
	if n.state == "shut":
		draw_line(mid - Vector2(r, -r) * 0.7, mid + Vector2(r, -r) * 0.7, Color(Brush.DIM, 0.45), px(1.6), true)
	if n.state in ["can", "poor"]:
		Brush.text(self, mid + Vector2(0, r + px(3)), str(int(n.cost)), hud.font_px(12), Brush.GOLD if can else Brush.BAD, 0, true, true)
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
			out.costs = [["ore", str(int(n.cost))]] if not stand.m.d.has("resource") else [[stand.m.d.resource.icon, str(int(n.cost))]]
			if n.state == "poor":
				out.bad = "Not enough %s" % stand.m.d.get("resource", {"name": "Essence"}).name
	return out


func buy(n: Dictionary) -> void:
	match n.state:
		"can":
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
