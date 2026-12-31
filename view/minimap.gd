extends Control
## The whole land in the corner: terrain and moss under the fog, everybody as a dot, what the camera sees, pings.
## Above it the clock and the buttons for idle workers, the army and the like.

const Kit := preload("res://view/hud_kit.gd")
const PAD := 10.0
const DOTS: Array[Color] = [Color("5fb4ff"), Color("5fe08a"), Color("ff5240"), Color("cfc6b8")]

var hud: CanvasLayer
var spots: Array = []
var land := Rect2() # where the map itself is drawn

var _ground := TextureRect.new()
var _dots := Control.new()
var _paint := ShaderMaterial.new()
var _moss_at := -1
var _moss: ImageTexture


func _init(h: CanvasLayer) -> void:
	hud = h
	_paint.shader = load("res://view/shaders3d/minimap.gdshader")
	_ground.material = _paint
	_ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ground.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_ground.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_dots.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dots.draw.connect(_draw_dots)
	add_child(_ground)
	add_child(_dots)


func begin() -> void:
	var w: RefCounted = hud.play.world
	var img := Image.create_empty(w.size.x, w.size.y, false, Image.FORMAT_RGB8)
	for y in w.size.y:
		for x in w.size.x:
			var c: int = w.land[x + y * w.size.x]
			var col: Color = [Color("17110f"), Color("5f4c3e"), Color("8b7159"), Color("76604c"), Color("4b423e")][c]
			if c == w.HIGH and y + 1 < w.size.y and w.land[x + (y + 1) * w.size.x] != w.HIGH:
				col = col.lightened(0.18)
			elif c == w.VOID and y > 0 and w.land[x + (y - 1) * w.size.x] != w.VOID:
				col = Color("2b201b")
			elif (x + y) % 2 == 0:
				col = col.darkened(0.035)
			img.set_pixel(x, y, col)
	_ground.texture = ImageTexture.create_from_image(img)
	_moss_at = -1
	_moss = ImageTexture.create_from_image(Image.create_from_data(w.size.x, w.size.y, false, Image.FORMAT_L8, w.moss_map))
	_paint.set_shader_parameter("moss", _moss)


func lay_out() -> void:
	var box: Rect2 = hud.map_box.grow(-hud.px(PAD))
	var n := Vector2(100, 100)
	if hud.play.world != null:
		n = Vector2(hud.play.world.size)
	var k := minf(box.size.x / n.x, box.size.y / n.y)
	land = Rect2((box.position + (box.size - n * k) / 2.0).round(), (n * k).round())
	_ground.position = land.position
	_ground.size = land.size
	_dots.size = size


## The place on the land under a point of the screen, INF outside the minimap; `near` takes the nearest instead.
func place(p: Vector2, near := false) -> Vector2:
	if hud.play.world == null or not near and not land.has_point(p):
		return Vector2.INF
	return ((p - land.position) / land.size).clamp(Vector2.ZERO, Vector2(0.9999, 0.9999)) * Vector2(hud.play.world.size)


func at(p: Vector2) -> Vector2:
	return land.position + p / Vector2(hud.play.world.size) * land.size


func _draw() -> void:
	var u: float = hud.u
	var w: RefCounted = hud.play.world
	Kit.block(self, hud.map_box, u)
	Kit.well(self, hud.map_box.grow(-hud.px(PAD) + u * 2), u)
	var board: Node = hud.play.board
	if board._fog.size() == 2:
		_paint.set_shader_parameter("fog", board._fog[1])
	if _moss_at != w.moss_changed or w.tick % 40 == 0:
		_moss_at = w.moss_changed
		_moss.update(Image.create_from_data(w.size.x, w.size.y, false, Image.FORMAT_L8, w.moss_map))
	_dots.queue_redraw()
	_row(u)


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
			if mine != turn or o.hp <= 0.0 or not sel.shown(o):
				continue
			var s := maxf(hud.px(2.6), k * (o.r * 2.0 if o.structure or res else 1.4))
			var col: Color = Color("6fd3ea") if o.d.get("resource", "") == "ore" else (Kit.OIL.darkened(0.2) if res else DOTS[mini(o.owner, 3)])
			if turn == 2:
				col = Color.WHITE
			var r := Rect2((at(o.pos) - Vector2(s, s) / 2.0).round(), Vector2(s, s).round())
			if not res:
				_dots.draw_rect(r.grow(1.0), Color(Kit.INK, 0.8))
			_dots.draw_rect(r, col)
	var a: Dictionary = hud.play.orders.aim
	if not a.is_empty() and land.has_point(hud.play.orders.mouse):
		_dots.draw_arc(hud.play.orders.mouse, hud.px(6), 0, TAU, 20, Kit.GOOD, hud.u)
	_camera()
	var now := Time.get_ticks_msec()
	for p: Dictionary in hud.play.pings:
		var t: float = (now - p.t) / 1000.0
		for i in 2:
			var q := fposmod(t * 1.2 + i * 0.5, 1.0)
			_dots.draw_arc(at(p.p), lerpf(hud.px(16), hud.px(3), q), 0, TAU, 24, Color(p.col, q * minf(1.0, 4.0 - t)), maxf(1.0, hud.u * 1.5))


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
		_dots.draw_polyline(poly, Color(Kit.INK, 0.7), hud.u * 3.0)
		_dots.draw_polyline(poly, Color("fff3d6"), hud.u * 1.5)


## Idle workers, the army, the hero, bowers that are ready; and the clock.
func _row(u: float) -> void:
	spots.clear()
	var play: Node = hud.play
	var w: RefCounted = play.world
	var b: float = hud.px(38)
	var at_ := Vector2(hud.px(4), hud.map_box.position.y - b - hud.px(5))
	var many: int = play.select.idle().size()
	var who: Dictionary = w.Defs.UNITS[play.me().c.worker]
	var list: Array = []
	if many > 0:
		list.append(["idle", Kit.kind(who.art), str(many), play.orders.idle_worker, "Idle " + who.name + "s" if many > 1 else "Idle " + who.name, "F1", Kit.WARN])
	var army: int = play.select.army().size()
	if army > 0:
		list.append(["army", Kit.icon("army"), str(army), play.orders.army, "Select Army", "F2", Kit.TEXT])
	if not play.select.warpers().is_empty():
		var n: int = w.warps_ready(0)
		list.append(["bowers", Kit.kind("bower"), str(n), func() -> void: play.select.put(play.select.warpers()), "Bowers ready to grow a unit", "W", Kit.GOOD if n > 0 else Kit.DIM])
	var x := at_.x
	for q: Array in list:
		x += _knob(Rect2(x, at_.y, b, b), q, u)
	if play.me().commander == "shepherd":
		var h: RefCounted = w.unit(play.me().hero)
		var left: float = (play.me().hero_back - w.tick) * w.DT
		var r := Rect2(x, at_.y, b, b)
		_knob(r, ["hero", Kit.kind("pack_alpha"), "", func() -> void: _hero(h), "Pack Alpha, level %d" % play.me().hero_level, "", Kit.TEXT], u)
		if h == null:
			draw_rect(r.grow(-u), Color(Kit.INK, 0.55))
			Kit.loud(self, r.get_center(), str(ceili(maxf(0.0, left))), hud.font_px(16), Kit.TEXT)
		else:
			Kit.bar(self, Rect2(r.position.x, r.end.y - hud.px(5), r.size.x, hud.px(5)), h.hp / h.hp_max, Kit.life(h.hp / h.hp_max), u)
	var tag := Rect2(hud.map_box.end.x - hud.px(54), hud.map_box.position.y - hud.px(21), hud.px(50), hud.px(19))
	Kit.button(self, tag, u)
	Kit.text(self, tag.get_center(), Kit.clock(w.tick * w.DT), hud.font_px(15), Kit.TEXT, 0, true)


func _hero(h: RefCounted) -> void:
	if h == null:
		return
	if hud.play.select.ids == [h.id]:
		hud.play.look(h.pos)
	hud.play.select.put([h.id])


func _knob(r: Rect2, q: Array, u: float) -> float:
	Kit.button(self, r, u, hud.state(q[0], r))
	Kit.picture(self, q[1], r.grow(-u * 2))
	Kit.loud(self, r.end - Vector2(hud.px(4), hud.px(8)), q[2], hud.font_px(15), q[6], 1)
	spots.append({"r": r, "id": q[0], "act": q[3], "tip": func() -> Dictionary: return {"name": q[4], "key": q[5]}})
	return r.size.x + hud.px(4)
