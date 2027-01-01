extends Control
## The whole land in the corner: terrain and moss under the fog, everybody as a dot, what the camera sees, pings. Always a square with straight edges;
## the land keeps its shape in the middle of it, and where there is none it is black.
## The land is painted from its shape (view/ground.gd).

const Brush := preload("res://view/hud/brush.gd")
const Ground := preload("res://view/ground.gd")
const Looks := preload("res://view/looks3d.gd")
const Cache := preload("res://view/cache3d.gd")
## Floor, upper ground, rock, what is below (and right at its edge): a row for each map, else for the textures it wears.
const LANDS := {
	"trains": [Color("6e4c37"), Color("8d828a"), Color("4b4454"), Color("37405f"), Color("56617f")],
	"nights": [Color("4b5c33"), Color("668a45"), Color("2d4845"), Color("17405a"), Color("2f6f86")],
	"bell": [Color("9c6c49"), Color("bd946c"), Color("714632"), Color("56445a"), Color("7a5a5c")],
	"moor": [Color("6d8747"), Color("92a354"), Color("8a8272"), Color("2d5d72"), Color("6a9f98")],
	"mesa": [Color("bb9c6c"), Color("d9bd8a"), Color("99553a"), Color("3f7f86"), Color("7fb0a0")],
	"foundry": [Color("6f6070"), Color("92808c"), Color("3b3240"), Color("c2481c"), Color("f0923c")],
}
const Camps := preload("res://sim/camps.gd")
const Dyes := preload("res://view/dyes.gd")
const WAVE := [5.5, 7.5, 10.0] # how large the arrow of a small, a middling and a large attack is
const PULSE := 6.0 # seconds a new wave or an opened place draws rings
const MARK := {"boss": Color("ff5a48"), "goal": Color("ffe08a"), "bonus": Color("86dc5c")}
const TRACK := Color("3d3836")

var hud: CanvasLayer
var spots: Array = []
var land := Rect2() # where the map itself is drawn
var shown := Rect2() # the whole square

var _ground := TextureRect.new()
var _dots := Control.new() # in the same places as everything else, but cut at the edge of the map
var _window := Control.new()
var _paint := ShaderMaterial.new()
var _moss_at := -1
var _moss: ImageTexture


func _init(h: CanvasLayer) -> void:
	hud = h
	_paint.shader = load("res://view/hud/map.gdshader")
	_ground.material = _paint
	_ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ground.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_ground.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_dots.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dots.draw.connect(_draw_dots)
	add_child(_ground)
	_window.clip_contents = true
	_window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_window)
	_window.add_child(_dots)


func begin() -> void:
	var w: RefCounted = hud.play.world
	var g: Ground = hud.play.board.ground
	var name_: String = hud.play.board.name_of
	var tones: Array = LANDS.get(name_, LANDS.get(name_.trim_suffix("_wide"), LANDS.trains))
	var img: Image = Cache.keep("minimap", [g.key, tones, TRACK, "res://view/hud/map.gd"], func() -> Dictionary: return {"img": picture(g, tones)}).img
	_ground.texture = ImageTexture.create_from_image(img)
	_moss_at = -1
	_moss = ImageTexture.create_from_image(Image.create_from_data(w.size.x, w.size.y, false, Image.FORMAT_L8, w.moss_map))
	_paint.set_shader_parameter("moss", _moss)


## The land from above, a texel a node of the ground, lit from the upper left.
static func picture(g: Ground, tones: Array) -> Image:
	var high := PackedFloat32Array()
	high.resize(g.w * g.h)
	var out := PackedByteArray()
	out.resize(g.w * g.h * 3)
	for y in g.h:
		for x in g.w:
			var i := x + y * g.w
			var c := g.cell(floori(x * Ground.STEP) - Ground.PAD, floori(y * Ground.STEP) - Ground.PAD)
			var t := 0.0
			var col: Color = tones[0]
			if c != 0:
				t = g.walk[i]
				col = TRACK if c == 4 else col.lerp(tones[1], clampf(t / Ground.HIGH, 0.0, 1.0))
			elif g.rim[i] <= 0.0:
				t = -1.5
				col = tones[4].lerp(tones[3], clampf(-g.rim[i] / 3.0, 0.0, 1.0))
			else:
				col = tones[2]
				for l in range(Ground.LAYERS - 1, 0, -1):
					if g.field[l][i] > 0.0:
						t = g.top[l][i]
						break
			high[i] = t
			var before := high[i - g.w - 1] if x > 0 and y > 0 else t
			var lit := 1.0 + clampf((t - before) * 0.22, -0.4, 0.3)
			out[i * 3] = int(clampf(col.r * lit, 0.0, 1.0) * 255.0)
			out[i * 3 + 1] = int(clampf(col.g * lit, 0.0, 1.0) * 255.0)
			out[i * 3 + 2] = int(clampf(col.b * lit, 0.0, 1.0) * 255.0)
	var img := Image.create_from_data(g.w, g.h, false, Image.FORMAT_RGB8, out)
	img.generate_mipmaps()
	return img


func lay_out() -> void:
	var box: Rect2 = hud.map_box
	var n := Vector2(100, 100)
	if hud.play.world != null:
		n = Vector2(hud.play.world.size)
	var k := minf(box.size.x / n.x, box.size.y / n.y)
	land = Rect2((box.position + (box.size - n * k) / 2.0).round(), (n * k).round())
	shown = box
	_ground.position = shown.position
	_ground.size = shown.size
	_paint.set_shader_parameter("shown", Vector4((shown.position.x - land.position.x) / land.size.x, (shown.position.y - land.position.y) / land.size.y, shown.size.x / land.size.x, shown.size.y / land.size.y))
	_paint.set_shader_parameter("beyond", Vector2.ONE * Ground.PAD / n)
	_window.position = shown.position
	_window.size = shown.size
	_dots.position = -shown.position
	_dots.size = size


## The place on the land under a point of the screen, INF outside the minimap; `near` takes the nearest instead.
func place(p: Vector2, near := false) -> Vector2:
	if hud.play.world == null or not near and not shown.has_point(p):
		return Vector2.INF
	return ((p - land.position) / land.size).clamp(Vector2.ZERO, Vector2(0.9999, 0.9999)) * Vector2(hud.play.world.size)


func at(p: Vector2) -> Vector2:
	return land.position + p / Vector2(hud.play.world.size) * land.size


func _draw() -> void:
	spots.clear()
	hud.walls[self] = []
	hud.draw_under_map(self)
	var w: RefCounted = hud.play.world
	if w == null:
		return
	var board: Node = hud.play.board
	if board._fog.size() == 2:
		_paint.set_shader_parameter("fog", board._fog[1])
	if _moss_at != w.moss_changed or w.tick % 40 == 0:
		_moss_at = w.moss_changed
		_moss.update(Image.create_from_data(w.size.x, w.size.y, false, Image.FORMAT_L8, w.moss_map))
	_dots.queue_redraw()
	hud.draw_row(self)
	for c: Dictionary in w.camps:
		spots.append({"r": _camp(c), "id": "camp", "tip": _camp_tip.bind(c)})


func _draw_dots() -> void:
	var w: RefCounted = hud.play.world
	var sel: RefCounted = hud.play.select
	if w == null:
		return
	var k: float = land.size.x / w.size.x
	sel.them() # brings sel.has up to date
	for turn in 3: # what matters most is drawn last
		for o: RefCounted in w.units:
			var res: bool = o.d.has("resource")
			var mine: int = 0 if res else (2 if sel.has.has(o.id) else 1)
			if mine != turn or o.hp <= 0.0 or o.ghost or not sel.shown(o):
				continue
			var s := maxf(hud.px(2.6), k * (o.r * 2.0 if o.structure or res else 1.4))
			var col: Color = Color("6fd3ea") if o.d.get("resource", "") == "ore" else (Brush.OIL.darkened(0.2) if res else Dyes.dot(o.owner))
			if turn == 2:
				col = Color.WHITE
			var r := Rect2((at(o.pos) - Vector2(s, s) / 2.0).round(), Vector2(s, s).round())
			if not res:
				_dots.draw_rect(r.grow(1.0), Color(Brush.INK, 0.8))
			_dots.draw_rect(r, col)
	for c: Dictionary in w.camps: # where there is something to farm, full while the guards are in
		var r := _camp(c)
		if c.state != Camps.CLEARED:
			Brush.picture(_dots, Brush.icon("camp_" + c.k), r)
		else: # away: a dark spot that fills as its time runs
			_dots.draw_circle(r.get_center(), r.size.x * 0.4, Color(Brush.INK, 0.75), true, -1.0, true)
			var part: float = clampf(1.0 - (c.back - w.tick) / maxf(1.0, w.Defs.ticks(c.d.back)), 0.0, 1.0)
			_dots.draw_arc(r.get_center(), r.size.x * 0.4, -PI / 2.0, -PI / 2.0 + TAU * part, 20, Color("ffcf5a"), maxf(1.0, hud.px(1.5)), true)
	_marks(w)
	var a: Dictionary = hud.play.orders.aim
	if not a.is_empty() and shown.has_point(hud.play.orders.mouse):
		_dots.draw_arc(hud.play.orders.mouse, hud.px(6), 0, TAU, 20, Brush.GOOD, hud.u)
	_camera()
	var now := Time.get_ticks_msec()
	for p: Dictionary in hud.play.pings:
		var t: float = (now - p.t) / 1000.0
		for i in 2:
			var q := fposmod(t * 1.2 + i * 0.5, 1.0)
			_dots.draw_arc(at(p.p), lerpf(hud.px(16), hud.px(3), q), 0, TAU, 24, Color(p.col, q * minf(1.0, p.lasts - t)), maxf(1.0, hud.u * 1.5))
		if p.k != "":
			var b: float = hud.px(16)
			Brush.picture(_dots, Brush.icon("ping_" + p.k), Rect2(at(p.p) - Vector2(b, b) / 2.0, Vector2(b, b)), Color(1, 1, 1, clampf(p.lasts - t, 0.0, 1.0)))


## What a mission shows wherever it is: trains, which everybody hears, in a ring of their life, and where the next comes in; waves from their
## announcement on, also in the fog; and its places and bosses.
func _marks(w: RefCounted) -> void:
	if w.mission == null:
		return
	var beat: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.006)
	var all: Array = w.mission.marks(w)
	for m: Dictionary in hud.play.mission.places():
		_place_mark(w, m)
	for m: Dictionary in hud.play.mission.waves():
		_wave(w, m)
	for m: Dictionary in all:
		if not m.what in ["train", "mail", "gate"]:
			continue
		var gate: bool = m.what == "gate"
		var b: float = hud.px(17)
		var r := Rect2(at(m.p).clamp(land.position, land.end) - Vector2(b, b) / 2.0, Vector2(b, b))
		if gate:
			_dots.draw_arc(r.get_center(), b * (0.55 + 0.35 * beat), 0, TAU, 24, Color(Brush.WARN, 1.0 - 0.6 * beat), maxf(1.0, hud.px(1.5)), true)
			r = r.grow(-hud.px(2))
		Brush.picture(_dots, Brush.icon("copper" if m.what == "mail" else "train"), r, Color(1, 1, 1, 0.75) if gate else Color.WHITE)
		if not gate:
			_ring(r.get_center(), b * 0.62, m.life)


func _ring(mid: Vector2, r: float, life: float) -> void:
	_dots.draw_arc(mid, r, -PI / 2.0, -PI / 2.0 + TAU, 24, Color(Brush.INK, 0.8), maxf(1.0, hud.px(2.5)), true)
	_dots.draw_arc(mid, r, -PI / 2.0, -PI / 2.0 + TAU * clampf(life, 0.0, 1.0), 24, Brush.life(life), maxf(1.0, hud.px(1.6)), true)


## Rings that run out from a place for the first seconds, so that one looks there.
func _pulse(w: RefCounted, mid: Vector2, since: int, r: float, col: Color) -> void:
	var t: float = (w.tick - since) * w.DT
	if t < 0.0 or t > PULSE:
		return
	for i in 2:
		var q := fposmod(t * 0.9 + i * 0.5, 1.0)
		_dots.draw_arc(mid, r * (0.6 + 1.9 * q), 0, TAU, 28, Color(col, (1.0 - q) * minf(1.0, PULSE - t)), maxf(1.0, hud.px(2)), true)


## Foes on their way: an arrowhead that goes with them and points where they go, larger the more they are.
func _wave(w: RefCounted, m: Dictionary) -> void:
	var mid := at(m.p).clamp(land.position + Vector2.ONE * hud.px(5), land.end - Vector2.ONE * hud.px(5))
	var to: Vector2 = (m.to - m.p).normalized()
	if to == Vector2.ZERO:
		to = Vector2.DOWN
	var s: float = hud.px(WAVE[m.size - 1])
	_pulse(w, mid, m.since, s * 1.3, Brush.BAD)
	var side := to.orthogonal()
	for q: Array in [[1.3, Color(Brush.INK, 0.95)], [1.0, Color("ff4a3c")]]:
		var k: float = s * q[0]
		_dots.draw_colored_polygon(PackedVector2Array([mid + to * k * 1.35, mid - to * k * 0.85 + side * k * 0.72, mid - to * k * 0.4, mid - to * k * 0.85 - side * k * 0.72]), q[1])
	_dots.draw_colored_polygon(PackedVector2Array([mid + to * s * 1.1, mid - to * s * 0.62 + side * s * 0.52, mid - to * s * 0.28]), Color("ff9a78")) # lit on one side


## A boss or a place of the mission: quiet before its time, strong while it counts, grey when it is done.
func _place_mark(w: RefCounted, m: Dictionary) -> void:
	var b: float = hud.px({"boss": 24.0, "goal": 19.0, "bonus": 14.0}[m.k])
	var on: bool = m.state == "on"
	if not on:
		b *= 0.72
	var mid := at(m.p).clamp(land.position + Vector2.ONE * b * 0.5, land.end - Vector2.ONE * b * 0.5)
	if on:
		_pulse(w, mid, m.since, b * 0.7, MARK[m.k])
	Brush.picture(_dots, Brush.icon("mark_" + m.k), Rect2(mid - Vector2(b, b) / 2.0, Vector2(b, b)), tint_of(m.state))
	if on and m.get("life", -1.0) >= 0.0:
		_ring(mid, b * 0.6, m.life)


static func tint_of(state: String) -> Color:
	return Color.WHITE if state == "on" else (Color(0.62, 0.6, 0.66, 0.85) if state == "waits" else Color(0.34, 0.34, 0.36, 0.7))


func _camp(c: Dictionary) -> Rect2:
	var b: float = hud.px(14)
	return Rect2((at(c.at) - Vector2(b, b) / 2.0).round(), Vector2(b, b))


func _camp_tip(c: Dictionary) -> Dictionary:
	var w: RefCounted = hud.play.world
	var left: float = (c.back - w.tick) * w.DT
	var away: bool = c.state == Camps.CLEARED
	return {"name": c.d.name, "costs": [["ore", str(int(c.d.pays[0]))], ["oil", str(int(c.d.pays[1]))]], "text": "" if away else c.d.text,
		"more": "" if not away else ("Back in " + Brush.clock(ceilf(left)) if left > 0.0 else "Returns when you leave")}


## The part of the land the camera sees, cut at the map's edge.
func _camera() -> void:
	var cam: Camera3D = hud.play.board.cam
	var pts := PackedVector2Array()
	for c: Vector2 in [Vector2.ZERO, Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
		var s: Vector2 = c * hud.view
		var o := cam.project_ray_origin(s)
		var d := cam.project_ray_normal(s)
		var hit: Vector3 = o + d * ((o.y - cam.height) / maxf(0.01, -d.y))
		pts.append(at(Vector2(hit.x, hit.z)))
	var frame := PackedVector2Array([land.position, Vector2(land.end.x, land.position.y), land.end, Vector2(land.position.x, land.end.y)])
	for poly: PackedVector2Array in Geometry2D.intersect_polygons(pts, frame):
		poly.append(poly[0])
		_dots.draw_polyline(poly, Color(Brush.INK, 0.7), hud.u * 3.0)
		_dots.draw_polyline(poly, Color("fff3d6"), hud.u * 1.5)


func _hero(h: RefCounted) -> void:
	if h == null:
		return
	if hud.play.select.ids == [h.id]:
		hud.play.look(h.pos)
	hud.play.select.put([h.id])
