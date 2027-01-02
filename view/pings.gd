extends CanvasLayer
## Pings, the words the two players have without typing. Alt and a click: look here. Held, a small wheel opens: pull left for danger,
## right for on my way. They go through World.command, so that the other machine hears them too; here they are drawn on the land.

const Brush := preload("res://view/hud/brush.gd")
const BY: Array[Color] = [Brush.GOOD, Color("ffc83d")] # who says it: green for oneself, since crimson would read as danger
const SAYS := {"look": "Look here", "danger": "Danger", "coming": "On my way"}
const OPENS := 160 # ms after which a held button shows the wheel

var play: Node
var spot := Vector2.INF # the place on the land while the button is held
var from := Vector2.ZERO

var _since := 0
var _boxes: Array = []
var _marks := CanvasLayer.new()
var _land := Control.new()
var _wheel := Control.new()


func _init(p: Node) -> void:
	play = p
	layer = 6 # over the HUD, since it opens over the minimap too
	for q: Array in [[_marks, _land, _draw_land], [self, _wheel, _draw_wheel]]:
		q[1].mouse_filter = Control.MOUSE_FILTER_IGNORE
		q[1].texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		q[1].draw.connect(q[2])
		q[0].add_child(q[1])
	add_child(_marks)


func press(at: Vector2, where: Vector2) -> void:
	spot = where
	from = at
	_since = Time.get_ticks_msec()


func away() -> void:
	spot = Vector2.INF


func held() -> bool:
	return spot != Vector2.INF


## What letting go here would say.
func word(at: Vector2) -> String:
	var d: float = at.x - from.x
	return "look" if absf(d) < play.hud.px(20) else ("danger" if d < 0.0 else "coming")


func let_go(at: Vector2) -> void:
	var p := spot
	away()
	say(p, word(at))


func say(p: Vector2, k := "look") -> void:
	play.tell({"c": "ping", "p": p.clamp(Vector2.ZERO, Vector2(play.world.size) - Vector2.ONE * 0.01), "k": k})


## Only those of one's own team are heard.
func heard(e: Dictionary) -> void:
	if play.world.players[e.owner].team != 0:
		return
	play.ping(e.pos, Brush.BAD if e.k == "danger" else BY[e.owner], e.k)
	if e.owner != 0:
		play.hud.tell("Your ally: " + SAYS[e.k], Brush.icon("ping_" + e.k), Brush.BAD if e.k == "danger" else BY[e.owner], e.pos)
		play.note(e.pos)


func update() -> void:
	visible = play.hud.visible
	_marks.visible = visible
	_land.size = play.hud.view
	_wheel.size = play.hud.view
	_land.queue_redraw()
	_wheel.queue_redraw()


func _draw_land() -> void:
	if play.menu_open():
		return
	var now := Time.get_ticks_msec()
	_boxes = _taken()
	var b: float = play.hud.px(30)
	for q: Dictionary in play.pings:
		if q.k == "":
			continue
		var t: float = (now - q.t) / 1000.0
		var a := clampf(minf(t * 6.0, (q.lasts - t) * 2.0), 0.0, 1.0)
		var at := on_screen(q.p)
		if at != Vector2.INF:
			for i in 2: # rings that run out from the place, flat as the land lies
				var w := fposmod(t * 0.9 + i * 0.5, 1.0)
				_land.draw_set_transform(at, 0.0, Vector2(1.0, 0.66))
				Brush.frame(_land, "a_ring", Rect2(-Vector2.ONE * b * (0.4 + w * 1.3), Vector2.ONE * b * (0.8 + w * 2.6)), Color(q.col, a * (1.0 - w)))
				_land.draw_set_transform(Vector2.ZERO)
			_dab(at - Vector2(0, b * (1.25 + 0.12 * absf(sin(t * 5.0)))), b, "ping_" + q.k, q.col, a)
		else:
			_at_edge(q.p, b, "ping_" + q.k, q.col, a)
	for m: Dictionary in play.mission.places():
		if m.state == "on":
			_goal(m, now)
	if play.world.mission != null: # trains, and where the next comes in: only while one does not see them anyway
		for m: Dictionary in play.world.mission.marks(play.world):
			if not m.what in ["train", "mail", "gate"]:
				continue
			var gate: bool = m.what == "gate"
			var at := on_screen(m.p)
			if at != Vector2.INF:
				if not gate and not play.board.reveal and not play.world.seen_at(m.p): # in the fog: there it is heard
					_dab(at, play.hud.px(26), "copper" if m.what == "mail" else "train", Brush.life(m.life), 0.9, m.life)
			else:
				_at_edge(m.p, play.hud.px(26), "copper" if m.what == "mail" else "train", Brush.WARN if gate else Brush.life(m.life), 0.5 + 0.5 * absf(sin(now * 0.003)) if gate else 1.0, 1.0 if gate else m.life)


## A boss or a place that counts now: over it, or at the edge with a tip toward it.
func _goal(m: Dictionary, now: int) -> void:
	var b: float = play.hud.px(32 if m.k == "boss" else 26)
	var col: Color = play.hud.minimap.MARK[m.k]
	var life: float = m.life
	var at := on_screen(m.p)
	if at == Vector2.INF:
		if not m.edge:
			return
		_at_edge(m.p, b, "mark_" + m.k, Brush.life(life) if life >= 0.0 else col, 1.0, life if life >= 0.0 else 1.0)
		return
	var land := Vector3(m.p.x, play.board.ground.face_at(m.p) + 4.0, m.p.y)
	at = play.board.cam.unproject_position(land) - Vector2(0, b * (0.5 + 0.08 * sin(now * 0.004)))
	_land.draw_colored_polygon(PackedVector2Array([at + Vector2(0, b * 0.95), at + Vector2(-b * 0.2, b * 0.62), at + Vector2(b * 0.2, b * 0.62)]), col)
	_dab(at, b, "mark_" + m.k, Brush.life(life) if life >= 0.0 else col, 1.0, life if life >= 0.0 else 1.0)


## Where a place of the land is on the screen, INF if it is beyond its edge.
func on_screen(p: Vector2) -> Vector2:
	var land := Vector3(p.x, play.board.ground.face_at(p), p.y)
	var cam: Camera3D = play.board.cam
	if cam.is_position_behind(land):
		return Vector2.INF
	var at := cam.unproject_position(land)
	return at if Rect2(Vector2.ZERO, play.hud.view).grow(-play.hud.px(12)).has_point(at) else Vector2.INF


## At the edge of the screen, with a tip toward the place. Where the HUD has something it slides along the edge until it is clear of it.
func _at_edge(p: Vector2, b: float, pic: String, col: Color, a: float, life := 1.0) -> void:
	var to := toward(p)
	if to == Vector2.ZERO:
		return
	var e := edge(to, b)
	var s: float = play.hud.px(8)
	_land.draw_colored_polygon(PackedVector2Array([e + to * (b * 0.72 + s * 1.4), e + to * b * 0.66 + to.orthogonal() * s, e + to * b * 0.66 - to.orthogonal() * s]), Color(col, a))
	_dab(e, b, pic, col, a, life)
	_boxes.append(Rect2(e - Vector2(b, b) * 0.6, Vector2(b, b) * 1.2)) # the next one beside it


## The way from the middle of the screen to a place beyond it, by the land itself: what lies behind the camera has no place on the screen.
func toward(p: Vector2) -> Vector2:
	var d: Vector2 = p - play.board.cam.target
	return Vector2(d.x, d.y * 0.83).normalized()


func edge(to: Vector2, b: float) -> Vector2:
	var r := Rect2(Vector2.ZERO, play.hud.view).grow(-b * 0.5 - play.hud.px(16))
	var mid := r.get_center()
	var hit := mid + to * minf(r.size.x / 2.0 / maxf(absf(to.x), 0.001), r.size.y / 2.0 / maxf(absf(to.y), 0.001))
	var from := _along(r, hit)
	var round_ := (r.size.x + r.size.y) * 2.0
	var step: float = play.hud.px(6)
	for i in int(round_ / step / 2.0):
		for way: float in [1.0, -1.0]:
			var q := _place(r, fposmod(from + way * i * step, round_))
			var mine := Rect2(q - Vector2(b, b) * 0.75, Vector2(b, b) * 1.5)
			if not _boxes.any(func(o: Rect2) -> bool: return o.intersects(mine)):
				return q
	return hit


## How far along the edge of r, from its upper left corner clockwise, a point of it is; and back.
static func _along(r: Rect2, p: Vector2) -> float:
	var d := p - r.position
	if d.y <= 0.5:
		return d.x
	if d.x >= r.size.x - 0.5:
		return r.size.x + d.y
	if d.y >= r.size.y - 0.5:
		return r.size.x + r.size.y + r.size.x - d.x
	return r.size.x * 2.0 + r.size.y + r.size.y - d.y


static func _place(r: Rect2, s: float) -> Vector2:
	if s < r.size.x:
		return r.position + Vector2(s, 0)
	s -= r.size.x
	if s < r.size.y:
		return r.position + Vector2(r.size.x, s)
	s -= r.size.y
	if s < r.size.x:
		return r.end - Vector2(s, 0)
	return r.position + Vector2(0, r.size.y - (s - r.size.x))


## Everything of the HUD that is there now.
func _taken() -> Array:
	var hud: CanvasLayer = play.hud
	var out: Array = [hud.map_box.grow(hud.px(4)), hud.goals.box]
	for list: Array in hud.walls.values():
		out.append_array(list)
	for part: Control in [hud.top, hud.minimap, hud.build, hud.card, hud.over] + (play.hunt.parts if play.hunt != null else []):
		for s: Dictionary in part.spots:
			out.append(s.r if s.id != "stock_ore" else s.r.grow_side(SIDE_LEFT, hud.px(60))) # the clock stands left of the ore
	return out.filter(func(r: Rect2) -> bool: return r.has_area())


func _dab(mid: Vector2, b: float, pic: String, col: Color, a: float, life := 1.0) -> void:
	var r := Rect2(mid - Vector2(b, b) / 2.0, Vector2(b, b))
	Brush.frame(_land, "a_dab", r.grow(play.hud.px(3)), Color(1, 1, 1, a))
	Brush.picture(_land, Brush.icon(pic), r.grow(-play.hud.px(3)), Color(1, 1, 1, a))
	Brush.part_ring(_land, "a_ring", r.grow(play.hud.px(4)), life, Color(col, a))


func _draw_wheel() -> void:
	if not held():
		return
	var at: Vector2 = play.orders.mouse
	if Time.get_ticks_msec() - _since < OPENS and from.distance_to(at) < play.hud.px(8):
		return
	var b: float = play.hud.px(34)
	var on := word(at)
	# moved in from the edge of the screen, where the minimap is
	var gap: float = play.hud.px(48)
	var mid := from.clamp(Vector2.ONE * (gap + b), play.hud.view - Vector2.ONE * (gap + b))
	for q: Array in [["danger", -gap], ["look", 0.0], ["coming", gap]]:
		var r := Rect2(mid + Vector2(q[1], 0) - Vector2(b, b) / 2.0, Vector2(b, b))
		Brush.frame(_wheel, "a_dab", r.grow(play.hud.px(4)), Color(1.9, 1.5, 0.9) if q[0] == on else Color.WHITE)
		Brush.picture(_wheel, Brush.icon("ping_" + q[0]), r.grow(-play.hud.px(3) if q[0] == on else -play.hud.px(6)))
		if q[0] == on:
			Brush.frame(_wheel, "a_ring", r.grow(play.hud.px(5)), Brush.GOLD)
	Brush.text(_wheel, mid - Vector2(0, b * 0.5 + play.hud.px(18)), SAYS[on], play.hud.font_px(16), Brush.CREAM, 0, true, true)
