extends Node3D
## All that lies on the ground for the player alone: rings, orders, waypoints, rally lines, what is aimed and where a building fits.

const Kit := preload("res://view/hud_kit.gd")
const Units := preload("res://view/units3d.gd")
const OWN := Color("78f06a")
const ALLY := Color("ffd75e")
const FOE := Color("ff5a3c")
const GO := Color("7dfc6e")
const HIT := Color("ff5238")
const CELL_OK := Color(0.35, 1.0, 0.4, 0.34)
const CELL_BAD := Color(1.0, 0.22, 0.15, 0.42)
const LIFT := 0.07
const MOSS := 0.2 # how thick it lies, or it would hide the ring

var play: Node
var rings := MultiMeshInstance3D.new()
var paint := ImmediateMesh.new()
var ghost: Node3D
var spots: Array = [] # orders just given: {p, t, col}
var struck: Array = [] # units just pointed at: {u, t, col}

var _ghost_of := ""
var _ghost_ok := 2
var _verts := PackedVector3Array()
var _cols := PackedColorArray()
var _lit: Array = [] # meshes that glow because the pointer is on them
var _lit_id := 0
var _glow := StandardMaterial3D.new()


func _init(p: Node) -> void:
	play = p
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var q := PlaneMesh.new()
	q.size = Vector2(2, 2)
	mm.mesh = q
	mm.instance_count = 600
	mm.visible_instance_count = 0
	rings.multimesh = mm
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/select.gdshader")
	m.render_priority = 1
	rings.material_override = m
	var i := MeshInstance3D.new()
	i.mesh = paint
	var g := ShaderMaterial.new()
	g.shader = load("res://view/shaders3d/mark.gdshader")
	i.material_override = g
	for n: GeometryInstance3D in [rings, i]:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.custom_aabb = AABB(Vector3(-50, -5, -50), Vector3(400, 30, 400))
		add_child(n)
	_glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD


func begin() -> void:
	spots.clear()
	struck.clear()
	_no_ghost()
	_lit.clear()
	_lit_id = 0


## A marker where an order goes.
func order(p: Vector2, go: bool) -> void:
	spots.append({"p": p, "t": Time.get_ticks_msec(), "col": GO if go else HIT})
	if spots.size() > 24:
		spots.pop_front()


func flash(u: RefCounted, kind: bool) -> void:
	struck = [{"u": u.id, "t": Time.get_ticks_msec(), "col": GO if kind else HIT}]


func draw(_delta: float) -> void:
	_verts.clear()
	_cols.clear()
	var now := Time.get_ticks_msec()
	_rings(now)
	spots = spots.filter(func(s: Dictionary) -> bool: return now - s.t < 650)
	for s: Dictionary in spots:
		_arrows(s.p, (now - s.t) / 650.0, s.col)
	_paths()
	_aim()
	paint.clear_surfaces()
	if not _verts.is_empty():
		paint.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in _verts.size():
			paint.surface_set_color(_cols[i])
			paint.surface_add_vertex(_verts[i])
		paint.surface_end()


# --- rings ---

static func colour(u: RefCounted) -> Color:
	return OWN if u.owner == 0 else (FOE if u.owner == 2 else ALLY)


static func reach(u: RefCounted) -> float:
	return u.r * 1.22 + 0.3 if u.structure else (1.35 if u.d.has("resource") else u.r + 0.3)


func _rings(now: int) -> void:
	var w: RefCounted = play.world
	var sel: RefCounted = play.select
	var mm := rings.multimesh
	var n := 0
	var kind: String = sel.kind()
	for u: RefCounted in sel.them():
		if n < 590 and sel.shown(u):
			n = _ring(mm, n, u, Color(colour(u), 1.0 if u.kind == kind else 0.8), 0.0)
	struck = struck.filter(func(s: Dictionary) -> bool: return now - s.t < 900)
	for s: Dictionary in struck:
		var u: RefCounted = w.unit(s.u)
		if u != null and (now - s.t) / 150 % 2 == 0 and sel.shown(u):
			n = _ring(mm, n, u, s.col, 0.12)
	var h: RefCounted = w.unit(sel.hover)
	var aimed: bool = h != null and play.orders.aim.get("t", "") == "amove"
	if h != null and (aimed or not sel.has.has(h.id)):
		n = _ring(mm, n, h, Color(HIT if aimed else colour(h), 0.75), 0.0)
	mm.visible_instance_count = n
	_shine(h)
	var hushed: Dictionary = play.board.units.hushed
	hushed.clear()
	for id: int in sel.ids:
		hushed[id] = true


func _ring(mm: MultiMesh, n: int, u: RefCounted, col: Color, more: float) -> int:
	var known: Dictionary = play.board.units.by_id.get(u.id, {})
	var f: Vector3 = known.n.position if not known.is_empty() and not u.d.has("resource") else play.select.foot(u)
	if u.air:
		f.y -= u.r * 0.5
	mm.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * (reach(u) + more)), f + Vector3(0, LIFT + (MOSS if not u.air and play.world.on_moss(u.pos) else 0.0), 0)))
	mm.set_instance_color(n, col)
	return n + 1


## Who is under the pointer glows a little.
func _shine(u: RefCounted) -> void:
	var id: int = u.id if u != null else 0
	if id == _lit_id and _lit.all(func(m: Variant) -> bool: return is_instance_valid(m)):
		return
	for m: Variant in _lit:
		if is_instance_valid(m):
			if m is Sprite3D:
				m.modulate = Color.WHITE
			else:
				m.material_overlay = null
	_lit.clear()
	_lit_id = id
	if u == null or not play.board.units.by_id.has(id):
		return
	var node: Node3D = play.board.units.by_id[id].n
	_glow.albedo_color = Color(colour(u).lerp(Color.WHITE, 0.6), 0.055) # more, and light walls bloom
	if node is Sprite3D:
		node.modulate = Color(1.35, 1.35, 1.35)
		_lit.append(node)
		return
	var all: Array = node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		all.append(node)
	for m: MeshInstance3D in all:
		m.material_overlay = _glow
		_lit.append(m)


# --- shapes on the ground ---

func _at(p: Vector2) -> Vector3:
	var g: RefCounted = play.board.ground
	return Vector3(p.x, g.height_at(p.clamp(Vector2.ZERO, Vector2(g.size) - Vector2(0.01, 0.01))) + LIFT, p.y)


func _tri(a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	_verts.append_array([a, b, c])
	_cols.append_array([col, col, col])


func _quad(a: Vector2, b: Vector2, c: Vector2, d: Vector2, col: Color) -> void:
	var q := [_at(a), _at(b), _at(c), _at(d)]
	_tri(q[0], q[1], q[2], col)
	_tri(q[0], q[2], q[3], col)


func _line(a: Vector2, b: Vector2, wide: float, col: Color) -> void:
	var n := clampi(ceili(a.distance_to(b) / 1.5), 1, 60)
	var side := (b - a).normalized().orthogonal() * wide / 2.0
	for i in n:
		var p := a.lerp(b, float(i) / n)
		var q := a.lerp(b, float(i + 1) / n)
		_quad(p + side, q + side, q - side, p - side, col)


func _circle(p: Vector2, r: float, wide: float, col: Color) -> void:
	var n := clampi(int(r * 10.0), 24, 96)
	for i in n:
		var a := Vector2.from_angle(TAU * i / n)
		var b := Vector2.from_angle(TAU * (i + 1) / n)
		_quad(p + a * r, p + b * r, p + b * (r - wide), p + a * (r - wide), col)


func _disc(p: Vector2, r: float, col: Color) -> void:
	var rows := clampi(int(r / 1.2), 1, 6)
	var n := clampi(int(r * 8.0), 20, 40)
	for k in rows:
		var r0 := r * k / rows
		var r1 := r * (k + 1) / rows
		for i in n:
			var a := Vector2.from_angle(TAU * i / n)
			var b := Vector2.from_angle(TAU * (i + 1) / n)
			_quad(p + a * r0, p + a * r1, p + b * r1, p + b * r0, col)


## Four darts that close in on the place.
func _arrows(p: Vector2, t: float, col: Color) -> void:
	var c := Color(col, 1.0 - t * t)
	var off := lerpf(1.0, 0.18, 1.0 - pow(1.0 - t, 2.0))
	for i in 4:
		var d := Vector2.from_angle(TAU * i / 4.0 + PI / 4.0)
		var s := d.orthogonal() * 0.2
		_tri(_at(p + d * off), _at(p + d * (off + 0.5) + s), _at(p + d * (off + 0.5) - s), c)
	_circle(p, lerpf(0.75, 0.22, t), 0.07, c)


# --- where they are going ---

func _paths() -> void:
	var sel: RefCounted = play.select
	var n := 0
	var ends := {}
	for u: RefCounted in sel.mine():
		if u.structure:
			if u.rally != Vector2.INF:
				_line(u.pos, u.rally, 0.09, Color(GO, 0.6))
				_flag(u.rally)
			continue
		var many: bool = u.orders.size() > 1 and not (u.orders.size() == 2 and u.orders[1].t in ["gather", "amove"] and u.orders[0].t == "cast")
		if n >= 30 or not (many or play.orders.shift) or u.orders.is_empty():
			continue
		n += 1
		var from: Vector2 = u.pos
		for o: Dictionary in u.orders:
			var to := _goal(o)
			if to == Vector2.INF:
				continue
			var col := Color(HIT if o.t in ["amove", "attack"] else GO, 0.5)
			_line(from, to, 0.07, col)
			var key := Vector2i((to * 2.0).round())
			if not ends.has(key):
				ends[key] = true
				_circle(to, 0.3, 0.1, Color(col, 0.9))
			from = to
	for u: RefCounted in play.world.units: # what is ordered to be built and does not stand yet
		if u.owner == 0 and u.d.has("worker"):
			for o: Dictionary in u.orders:
				if o.t == "build" and play.world.unit(o.get("u", 0)) == null:
					var r: Rect2i = play.world.plot(o.k, o.p)
					_edge(Rect2(r), Color(GO, 0.7))


func _goal(o: Dictionary) -> Vector2:
	if o.has("u") and o.t != "build":
		var t: RefCounted = play.world.unit(o.u)
		if t != null and play.select.shown(t):
			return t.pos
	return o.get("p", Vector2.INF)


func _flag(p: Vector2) -> void:
	_circle(p, 0.42, 0.1, Color(GO, 0.9))
	var f := _at(p)
	var side := Vector3(0.05, 0, 0)
	_tri(f - side, f + side, f + Vector3(0, 1.5, 0), Color("e8ddc8"))
	_tri(f + Vector3(0, 1.5, 0), f + Vector3(0.75, 1.22, 0), f + Vector3(0, 0.95, 0), GO)


func _edge(r: Rect2, col: Color) -> void:
	var c := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		_line(c[i], c[(i + 1) % 4], 0.08, col)


# --- what is aimed ---

func _aim() -> void:
	play.board.fx.zones.fields_shown = false
	var a: Dictionary = play.orders.aim
	var w: RefCounted = play.world
	var over: bool = play.hud.solid(play.orders.mouse)
	if a.is_empty() or a.t != "build" or over:
		_no_ghost()
	if a.is_empty() or over and a.t != "cast":
		return
	var p: Vector2 = play.board.cam.pick(play.orders.mouse)
	match a.t:
		"build":
			_place(a.k, play.orders.snap(a.k, p))
		"warp":
			_fields()
			var d: Dictionary = w.Defs.UNITS[a.k]
			var ok: bool = w.grow_error(0, a.k, p) == "" and w.warps_ready(0) > 0
			_disc(p, d.r + 0.1, CELL_OK if ok else CELL_BAD)
			_circle(p, d.r + 0.25, 0.08, GO if ok else HIT)
		"power":
			var d: Dictionary = w.Defs.POWERS[a.k]
			if a.k == "p_field":
				_place("glass_bud", p.floor())
				return
			var ok: bool = w.power_error(0, a.k, p) == ""
			var r: float = d.get("r", 6.0 if a.k == "p_moss" else 2.5)
			_disc(p, r, Color(Kit.BRASS_LIT if ok else HIT, 0.16))
			_circle(p, r, 0.12, Color(Kit.BRASS_LIT if ok else HIT, 0.9))
		"cast":
			var ab: Dictionary = w.Defs.ABILITIES[a.a]
			var us: Array = play.orders.casters()
			if us.is_empty():
				return
			if ab.get("range", 999) < 100:
				us.sort_custom(func(x: RefCounted, y: RefCounted) -> bool: return x.pos.distance_squared_to(p) < y.pos.distance_squared_to(p))
				for u: RefCounted in us.slice(0, 1):
					_circle(u.pos, w.range_of(u, a.a) + u.r, 0.07, Color(Kit.BRASS_LIT, 0.65))
			if not over and ab.aim == "point":
				var r: float = ab.get("r", 5.0 if a.a == "defend" else 0.45)
				var col := GO if us.any(func(u: RefCounted) -> bool: return w.point_error(u, a.a, p) == "") else HIT
				_disc(p, r, Color(col, 0.14))
				_circle(p, r, 0.09, Color(col, 0.9))


## The land round plants on which they grow.
func _fields() -> void:
	play.board.fx.zones.fields_shown = true


func _place(kind: String, mid: Vector2) -> void:
	var w: RefCounted = play.world
	var d: Dictionary = w.Defs.UNITS[kind]
	var err: String = w.place_error(0, kind, mid)
	if d.has("needs_power") or d.has("power"):
		_fields()
	if d.has("power"):
		_circle(mid, d.power, 0.12, Color(Kit.SHIELD, 0.9))
	var plot: Rect2i = w.plot(kind, mid)
	if d.race == "beasts" and not d.get("hall", false):
		for y in range(plot.position.y - 9, plot.end.y + 9):
			for x in range(plot.position.x - 9, plot.end.x + 9):
				if not plot.has_point(Vector2i(x, y)) and w.on_moss(Vector2(x + 0.5, y + 0.5)):
					_cell(x, y, Color(0.75, 0.4, 0.95, 0.16))
	var any := false
	for y in range(plot.position.y, plot.end.y):
		for x in range(plot.position.x, plot.end.x):
			any = any or not _fits(d, x, y)
	for y in range(plot.position.y, plot.end.y):
		for x in range(plot.position.x, plot.end.x):
			_cell(x, y, CELL_BAD if err != "" and (not any or not _fits(d, x, y)) else CELL_OK)
	_edge(Rect2(plot), Color(GO if err == "" else HIT, 0.9))
	_ghost(kind, mid, err == "")


## Whether one cell alone is good ground for it.
func _fits(d: Dictionary, x: int, y: int) -> bool:
	var w: RefCounted = play.world
	if d.has("gas"):
		return true
	if not w.inside_map(Vector2i(x, y)):
		return false
	var i: int = x + y * w.size.x
	return w.blocked[i] == 0 and w.land[i] in [w.LOW, w.HIGH] and w.knows[i] != 0 and (d.race != "beasts" or d.get("hall", false) or w.moss_map[i] > 0)


func _cell(x: int, y: int, col: Color) -> void:
	var o := 0.04
	_quad(Vector2(x + o, y + o), Vector2(x + 1 - o, y + o), Vector2(x + 1 - o, y + 1 - o), Vector2(x + o, y + 1 - o), col)


func _no_ghost() -> void:
	if ghost != null:
		ghost.queue_free()
		ghost = null
		_ghost_of = ""


## The building itself, see-through.
func _ghost(kind: String, mid: Vector2, ok: bool) -> void:
	if _ghost_of != kind:
		_no_ghost()
		_ghost_of = kind
		_ghost_ok = 2
		var d: Dictionary = play.world.Defs.UNITS[kind]
		var model: Node3D = Units._model(d.art)
		if model != null:
			ghost = model.duplicate()
		else:
			var s := Sprite3D.new()
			s.texture = Kit.Art.tex(Kit.kind(d.art))
			s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
			s.pixel_size = float(d.scale) / 24.0
			s.offset = Vector2(0, d.r * 0.75 / s.pixel_size)
			ghost = s
		add_child(ghost)
	ghost.position = _at(mid)
	if _ghost_ok != int(ok):
		_ghost_ok = int(ok)
		var tint := Color(0.7, 1.0, 0.7, 0.5) if ok else Color(1.0, 0.45, 0.4, 0.5)
		if ghost is Sprite3D:
			ghost.modulate = tint
		else:
			var m := StandardMaterial3D.new()
			m.albedo_color = tint
			m.vertex_color_use_as_albedo = true
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
			for i: MeshInstance3D in ghost.find_children("*", "MeshInstance3D", true, false):
				i.material_override = m
				i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
