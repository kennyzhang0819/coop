extends CanvasLayer
## What floats over the land for the player: over a house what it makes and what it waits for, over a camp its name, what it pays and
## when it is back, over a guard who calls for help how much is left to break it off.

const Brush := preload("res://view/hud/brush.gd")
const Camps := preload("res://sim/camps.gd")
const Economy := preload("res://sim/economy.gd")

var play: Node
var paid: Array = [] # {p, t, ore, oil}
var _face := Control.new()


func _init(p: Node) -> void:
	play = p
	layer = 0
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_face.draw.connect(_draw)
	add_child(_face)


func begin() -> void:
	paid.clear()


func update() -> void:
	_face.size = play.hud.view
	_face.queue_redraw()


func pay(p: Vector2, ore: float, oil: float) -> void:
	paid.append({"p": p, "t": Time.get_ticks_msec(), "ore": ore, "oil": oil})


func _draw() -> void:
	var w: RefCounted = play.world
	if w == null or play.menu_open():
		return
	for u: RefCounted in w.units:
		if u.hp <= 0.0:
			continue
		if u.owner == 0 and u.structure and u.built >= 1.0 and (not u.queue.is_empty() or not u.repeat.is_empty()):
			_house(u)
		elif u.camp and not u.channel.is_empty() and w.spot(u.channel.a).has("breaks") and play.select.shown(u):
			_calling(u)
	for c: Dictionary in w.camps:
		_camp(c)
	_in_hand()
	var now := Time.get_ticks_msec()
	paid = paid.filter(func(q: Dictionary) -> bool: return now - q.t < 2600)
	for q: Dictionary in paid:
		var t: float = (now - q.t) / 2600.0
		var at := _on(q.p, 1.5 + t * 2.0)
		if at != Vector2.INF:
			_prices(at, [["ore", q.ore], ["oil", q.oil]], play.hud.font_px(22), "+", 1.0 - t * t)


## Why the building in hand cannot stand where it is held, or what is missing for it.
func _in_hand() -> void:
	var q: Dictionary = play.marks.place.now
	if q.is_empty() or q.err == "":
		return
	var at := _on(Vector2(q.mid.x, q.plot.end.y), 0.0)
	if at == Vector2.INF:
		return
	at.y += play.hud.px(16)
	_loud(at, q.err, play.hud.font_px(18), Brush.WARN if q.state == "poor" else Brush.BAD)
	if q.state == "poor":
		var list: Array = [["ore", q.ore], ["oil", q.oil]].filter(func(c: Array) -> bool: return c[1] > 0)
		_prices(at + Vector2(0, play.hud.px(21)), list, play.hud.font_px(16), "-", 1.0, Brush.WARN)


## A place on the screen over the land, INF if it is not on it.
func _on(p: Vector2, high: float) -> Vector2:
	var at := Vector3(p.x, play.board.ground.height_at(p) + high, p.y)
	if play.board.cam.is_position_behind(at):
		return Vector2.INF
	var s: Vector2 = play.board.cam.unproject_position(at)
	return s if _face.get_rect().grow(60).has_point(s) else Vector2.INF


func _house(u: RefCounted) -> void:
	var at := _on(u.pos - Vector2(0, u.r * 0.5), u.r * 1.7)
	if at == Vector2.INF:
		return
	var w: RefCounted = play.world
	var b: float = play.hud.px(24)
	var list: Array = [] # [picture, part or -1, whether it goes on]
	var at_once := 8 if u.d.has("larva") else int(u.d.get("slots", 1))
	var made := {}
	for i in mini(u.queue.size(), at_once):
		var q: Dictionary = u.queue[i]
		made[q.k] = true
		list.append([Brush.icon(w.Defs.UPGRADES[q.k].icon) if q.has("up") else Brush.kind(w.Defs.UNITS[q.k].art), q.t / q.total, q.k in u.repeat])
	for k: String in u.repeat:
		if not made.has(k):
			list.append([Brush.kind(w.Defs.UNITS[k].art), -1.0, true])
	var step: float = b + play.hud.px(9)
	at += Vector2(step * (1 - list.size()) / 2.0, -b * 0.6)
	for q: Array in list: # as on the card: a golden ring goes on until it is stopped; the bright part of it is how far he is
		var r := Rect2(at - Vector2(b, b) / 2.0, Vector2(b, b))
		var ring := r.grow(play.hud.px(5))
		Brush.frame(_face, "a_dab", r.grow(play.hud.px(3)))
		Brush.picture(_face, q[0], r, Color.WHITE if q[1] >= 0.0 else Color(0.6, 0.6, 0.66, 0.9))
		if q[2]:
			Brush.frame(_face, "a_ring", ring, Color(Brush.GOLD, 0.38))
		Brush.part_ring(_face, "a_ring", ring, q[1], Brush.GOLD if q[2] else Brush.CREAM)
		at.x += step
	if u.lacks != "":
		_missing(at - Vector2(play.hud.px(3), 0), u.lacks, b)


## What a house waits for: what is missing, ringed in red. What has no picture is said.
func _missing(at: Vector2, why: String, b: float) -> void:
	for q: Array in [["Not enough ore", "ore"], ["Not enough oil", "oil"], [Economy.FULL, "army"]]:
		if why == q[0]:
			var r := Rect2(at - Vector2(b, b) * 0.4, Vector2(b, b) * 0.8)
			Brush.frame(_face, "a_dab", r.grow(play.hud.px(3)))
			Brush.picture(_face, Brush.icon(q[1]), r)
			Brush.frame(_face, "a_ring", r.grow(play.hud.px(4)), Brush.BAD)
			return
	_loud(at - Vector2(b * 0.5, 0), why, play.hud.font_px(14), Brush.WARN, -1)


func _calling(u: RefCounted) -> void:
	var at := _on(u.pos, 4.2)
	if at == Vector2.INF:
		return
	var w: RefCounted = play.world
	var wide: float = play.hud.px(90)
	var left: float = 1.0 - clampf((w.tick - u.channel.from) / float(u.channel.end - u.channel.from), 0.0, 1.0)
	var need: float = w.spot(u.channel.a).breaks
	var done: float = clampf((u.channel.get("hp", u.hp) - u.hp) / need, 0.0, 1.0)
	var r := Rect2(at - Vector2(wide / 2.0, 0), Vector2(wide, play.hud.px(10)))
	Brush.bar(_face, r, left, Color("a45cff"))
	Brush.bar(_face, Rect2(r.position + Vector2(0, play.hud.px(9)), r.size), done, Brush.GOLD)
	_loud(at - Vector2(0, play.hud.px(10)), "He calls! Hit him", play.hud.font_px(16), Brush.WARN, 0)


func _camp(c: Dictionary) -> void:
	var w: RefCounted = play.world
	if not w.known_at(c.at) or c.state in [Camps.ANGRY, Camps.GOING_HOME]:
		return
	var at := _on(c.at + Vector2(0, 4.2), 0.0)
	if at == Vector2.INF:
		return
	if c.state == Camps.CLEARED:
		var left: float = (c.back - w.tick) * w.DT
		if left > 0.0:
			_loud(at, "Back in " + Brush.clock(ceilf(left)), play.hud.font_px(14), Brush.DIM, 0)
		elif w.tick > c.back + w.TICK and not w.near(c.at, 9.0, 0).is_empty(): # they wait for that, _keep_camp in sim/camps.gd
			_loud(at, "Back when you have left", play.hud.font_px(14), Brush.DIM, 0)
		return
	_loud(at, c.d.name, play.hud.font_px(16), Brush.GOLD, 0)
	for i in int(c.d.level):
		_face.draw_circle(at + Vector2((i - (c.d.level - 1) / 2.0) * play.hud.px(9), -play.hud.px(13)), play.hud.px(3), Brush.GOLD, true, -1.0, true)
	_prices(at + Vector2(0, play.hud.px(17)), [["ore", c.d.pays[0]], ["oil", c.d.pays[1]]], play.hud.font_px(15), "", 1.0)


func _prices(at: Vector2, list: Array, f: int, sign_: String, a: float, col := Brush.CREAM) -> void:
	var b := f * 1.15
	var wide := 0.0
	for q: Array in list:
		wide += b + Brush.wide(sign_ + str(int(q[1])), f, true) + f * 0.7
	var x := at.x - wide / 2.0
	for q: Array in list:
		Brush.picture(_face, Brush.icon(q[0]), Rect2(x, at.y - b / 2.0, b, b), Color(1, 1, 1, a))
		x += b
		_loud(Vector2(x, at.y), sign_ + str(int(q[1])), f, Color(col, a), -1)
		x += Brush.wide(sign_ + str(int(q[1])), f, true) + f * 0.7


func _loud(at: Vector2, s: String, size: int, col: Color, way := 0) -> void:
	Brush.text(_face, at, s, size, col, way, true, true)
