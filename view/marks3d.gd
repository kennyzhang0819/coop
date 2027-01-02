extends Node3D
## All that lies on the ground for the player alone: rings, orders, waypoints, rally lines, what is aimed and where a building fits.

const Brush := preload("res://view/hud/brush.gd")
const Units := preload("res://view/units3d.gd")
const Aim := preload("res://view/aim3d.gd")
const Place := preload("res://view/place3d.gd")
const OWN := Color("aeea80") # of the land's greens, so that it is calm on them
const ALLY := Color("f0d690")
const FOE := Color("ea7a62")
const TAME := Color("f2e3b0") # guards who mind nobody yet
const GO := Color("b4ec88")
const HIT := Color("f0654c")
const CLEAR := 0.78 # a ring of the kind that is commanded
const CAST := Color("ffdf9a") # a spell in hand
const QUIET := 0.58 # and of the others
const ANSWER := 400 # milliseconds a click is answered
const CELL_OK := Color(0.35, 1.0, 0.4, 0.34)
const CELL_BAD := Color(1.0, 0.22, 0.15, 0.42)
const LIFT := 0.07

var play: Node
var aim: Aim
var place: Place
var planned := {} # what aim3d.gd says of the spell in hand, {} without one
var rings := MultiMeshInstance3D.new() # of who is selected, one outline where they meet
var insides := MultiMeshInstance3D.new() # what lies in those, drawn before them
var over := MultiMeshInstance3D.new() # single ones on top
var paint := ImmediateMesh.new()
var ghost: Node3D
var spots: Array = [] # orders just given: {p, t, col}
var struck: Array = [] # units just pointed at: {u, t, col}

var _ghost_of := ""
var _ghost_ok := -1
var _verts := PackedVector3Array()
var _cols := PackedColorArray()
var _lit: Array = [] # meshes that glow because the pointer is on them
var _lit_id := 0
var _glow := StandardMaterial3D.new()


func _init(p: Node) -> void:
	play = p
	aim = Aim.new(p)
	place = Place.new(self, p)
	rings.multimesh = _many(600)
	insides.multimesh = rings.multimesh
	over.multimesh = _many(96)
	for q: Array in [[insides, "select_in", 0], [rings, "select", 1], [over, "select_over", 2]]:
		var m := ShaderMaterial.new()
		m.shader = load("res://view/shaders3d/%s.gdshader" % q[1])
		m.render_priority = q[2]
		q[0].material_override = m
	var i := MeshInstance3D.new()
	i.mesh = paint
	var g := ShaderMaterial.new()
	g.shader = load("res://view/shaders3d/mark.gdshader")
	i.material_override = g
	for n: GeometryInstance3D in [insides, rings, over, i]:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.custom_aabb = AABB(Vector3(-50, -5, -50), Vector3(400, 30, 400))
		add_child(n)
	_glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD


static func _many(n: int) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var q := PlaneMesh.new()
	q.size = Vector2(2, 2)
	mm.mesh = q
	mm.instance_count = n
	mm.visible_instance_count = 0
	return mm


func begin() -> void:
	spots.clear()
	struck.clear()
	_no_ghost()
	_lit.clear()
	_lit_id = 0


## A marker where an order goes. With somebody in the air under that order also one up there, and a beam between them.
func order(p: Vector2, go: bool) -> void:
	var air: bool = play.select.mine().any(func(u: RefCounted) -> bool: return u.air and not u.structure)
	spots.append({"p": p, "t": Time.get_ticks_msec(), "col": GO if go else HIT, "air": air})
	if spots.size() > 24:
		spots.pop_front()


func flash(u: RefCounted, kind: bool) -> void:
	struck = [{"u": u.id, "t": Time.get_ticks_msec(), "col": GO if kind else HIT}]


func draw(_delta: float) -> void:
	_verts.clear()
	_cols.clear()
	var now := Time.get_ticks_msec()
	_plan()
	_rings(now)
	spots = spots.filter(func(s: Dictionary) -> bool: return now - s.t < ANSWER)
	for s: Dictionary in spots:
		_arrows(s.p, (now - s.t) / float(ANSWER), s.col)
		if s.air:
			_arrows(s.p, (now - s.t) / float(ANSWER), s.col, Units.FLY)
			_beam(s.p, (now - s.t) / float(ANSWER), s.col)
	_paths()
	if play.hunt != null:
		play.hunt.mark(self)
	else:
		_pack()
	_aim()
	paint.clear_surfaces()
	if not _verts.is_empty():
		paint.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in _verts.size():
			paint.surface_set_color(_cols[i])
			paint.surface_add_vertex(_verts[i])
		paint.surface_end()


## How far Pack Alpha leads: who stands in it is faster.
func _pack() -> void:
	var w: RefCounted = play.world
	for id: int in [w.players[0].hero, w.players[0].mate]:
		var h: RefCounted = w.unit(id)
		if h != null and h.hp > 0.0:
			_circle(h.pos, float(w.Defs.RULES.pack.r), 0.12, Color(CAST, 0.6 if play.select.has.has(id) else 0.22))


# --- rings ---

static func colour(u: RefCounted) -> Color:
	return OWN if u.owner == 0 else TAME if u.tame else (FOE if u.owner == 2 else ALLY)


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
			n = _ring(mm, n, u, Color(colour(u), CLEAR if u.kind == kind else QUIET), 0.0)
	mm.visible_instance_count = n
	mm = over.multimesh
	n = 0
	struck = struck.filter(func(s: Dictionary) -> bool: return now - s.t < ANSWER)
	for s: Dictionary in struck:
		var u: RefCounted = w.unit(s.u)
		if u != null and sel.shown(u):
			var t := float(now - s.t) / ANSWER
			n = _ring(mm, n, u, Color(s.col, 1.0 - t * t), 0.25 * (1.0 - t))
	var h: RefCounted = w.unit(sel.hover)
	var aimed: bool = h != null and play.orders.aim.get("t", "") == "amove"
	if h != null and (aimed or not sel.has.has(h.id)):
		n = _ring(mm, n, h, Color(HIT if aimed and play.orders.can_attack(h) else colour(h), 0.75 if aimed else 0.36), 0.0)
	for u: RefCounted in planned.get("hits", []).slice(0, 80): # whom the spell in hand would touch
		n = _ring(mm, n, u, Color(OWN if u.team == 0 else FOE, 0.8), -0.1)
	if planned.get("t") != null:
		n = _ring(mm, n, planned.t, Color(HIT if planned.state == "no" else CAST, 0.9), 0.12)
	mm.visible_instance_count = n
	_shine(h)


## Where somebody's ring lies. A body may hang in the air or still rise out of the land, as a house being built does.
func ringed_at(u: RefCounted) -> Vector3:
	var known: Dictionary = play.board.units.by_id.get(u.id, {})
	var f: Vector3 = known.n.position if not known.is_empty() and not u.structure and not u.d.has("resource") else play.select.foot(u)
	if u.air:
		f.y -= u.r * 0.5
	return f + Vector3(0, LIFT, 0)


func _ring(mm: MultiMesh, n: int, u: RefCounted, col: Color, more: float) -> int:
	mm.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * (reach(u) + more)), ringed_at(u)))
	mm.set_instance_color(n, col)
	return n + 1


## Who is under the pointer glows a little.
func _shine(u: RefCounted) -> void:
	var id: int = u.id if u != null else 0
	if id == _lit_id and _lit.all(func(m: Variant) -> bool: return is_instance_valid(m)):
		return
	for m: Variant in _lit:
		if is_instance_valid(m):
			m.material_overlay = null
	_lit.clear()
	_lit_id = id
	if u == null or not play.board.units.by_id.has(id):
		return
	var node: Node3D = play.board.units.by_id[id].n
	_glow.albedo_color = Color(colour(u).lerp(Color.WHITE, 0.6), 0.055) # more, and light walls bloom
	var all: Array = node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		all.append(node)
	for m: MeshInstance3D in all:
		m.material_overlay = _glow
		_lit.append(m)


# --- shapes on the ground ---

func _at(p: Vector2) -> Vector3:
	var g: RefCounted = play.board.ground
	return Vector3(p.x, g.face_at(p.clamp(Vector2.ZERO, Vector2(g.size) - Vector2(0.01, 0.01))) + LIFT, p.y)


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


## One that fades toward its middle, for what is only to be known, not looked at.
func _thread(a: Vector2, b: Vector2, wide: float, col: Color) -> void:
	var n := clampi(ceili(a.distance_to(b) / 1.2), 6, 60)
	for i in n:
		var t := (i + 0.5) / n
		_line(a.lerp(b, float(i) / n), a.lerp(b, float(i + 1) / n), wide, Color(col, col.a * lerpf(0.25, 1.0, pow(absf(t * 2.0 - 1.0), 1.6))))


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
func _arrows(p: Vector2, t: float, col: Color, up := 0.0) -> void:
	var c := Color(col, 0.9 * (1.0 - t * t))
	var off := lerpf(0.8, 0.15, 1.0 - pow(1.0 - t, 2.0))
	for i in 4:
		var d := Vector2.from_angle(TAU * i / 4.0 + PI / 4.0)
		var s := d.orthogonal() * 0.15
		if up > 0.0:
			var m := _at(p) + Vector3(0, up, 0)
			var tip := func(q: Vector2) -> Vector3: return m + Vector3(q.x, 0, q.y)
			_tri(tip.call(d * off), tip.call(d * (off + 0.42) + s), tip.call(d * (off + 0.42) - s), c)
		else:
			_tri(_at(p + d * off), _at(p + d * (off + 0.42) + s), _at(p + d * (off + 0.42) - s), c)


## From the land, or the water, up to where they fly. The camera never turns, so it is flat toward it.
func _beam(p: Vector2, t: float, col: Color) -> void:
	var a := _at(p)
	var b := a + Vector3(0, Units.FLY, 0)
	for q: Array in [[0.11, 0.22], [0.035, 0.8]]:
		var side := Vector3(q[0], 0, 0)
		var c := Color(col, q[1] * (1.0 - t * t))
		var low := Color(c, c.a * 0.35)
		_verts.append_array([a - side, a + side, b + side, a - side, b + side, b - side])
		_cols.append_array([low, low, c, low, c, c])


# --- where they are going ---

## Where a house is to stand.
func _plot(kind: String, p: Vector2) -> void:
	var r := Rect2(play.world.plot(kind, p))
	_quad(r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y), Color(GO, 0.2))
	_edge(r, Color(GO, 0.75))


func _paths() -> void:
	var sel: RefCounted = play.select
	for q: Dictionary in play.world.players[0].plans: # drills that wait for ore
		_plot(q.k, q.p)
	var n := 0
	var ends := {}
	for u: RefCounted in sel.mine():
		if u.structure:
			if u.rally != Vector2.INF:
				var mate: RefCounted = play.world.unit(u.rally_u)
				var to: Vector2 = u.rally
				if mate != null:
					var f: Vector3 = sel.foot(mate)
					to = Vector2(f.x, f.z)
				var fixed: bool = mate != null and (mate.structure or mate.d.has("resource"))
				var end: Vector2 = to - (to - u.pos).limit_length(reach(mate)) if fixed else to
				_thread(u.pos + (to - u.pos).limit_length(u.r), end, 0.06, Color(GO, 0.42))
				if fixed: # ore, a pump, a house: a thin ring round it, since its middle lies under it
					_circle(to, reach(mate), 0.07, Color(GO, 0.55))
				elif mate != null:
					_disc(to, 0.13, Color(GO, 0.7))
				else:
					_flag(to)
			continue
		var many: bool = u.orders.size() > 1 and not (u.orders.size() == 2 and u.orders[1].t in ["amove"] and u.orders[0].t == "cast")
		if n >= 30 or not (many or play.orders.shift) or u.orders.is_empty():
			continue
		n += 1
		var from: Vector2 = u.pos
		for o: Dictionary in u.orders:
			var to := _goal(o)
			if to == Vector2.INF:
				continue
			var col := Color(HIT if o.t in ["amove", "attack"] and (u.d.armed or u.structure) else GO, 0.4)
			_thread(from, to, 0.055, col)
			var key := Vector2i((to * 2.0).round())
			if not ends.has(key):
				ends[key] = true
				_disc(to, 0.13, Color(col, 0.7))
			from = to


func _goal(o: Dictionary) -> Vector2:
	if o.has("u"):
		var t: RefCounted = play.world.unit(o.u)
		if t != null and play.select.shown(t):
			return t.pos
	return o.get("p", Vector2.INF)


func _flag(p: Vector2) -> void:
	_disc(p, 0.11, Color(GO, 0.6))
	var f := _at(p)
	var side := Vector3(0.03, 0, 0)
	_tri(f - side, f + side, f + Vector3(0, 1.0, 0), Color("e8ddc8", 0.85))
	_tri(f + Vector3(0, 1.0, 0), f + Vector3(0.5, 0.81, 0), f + Vector3(0, 0.62, 0), Color(GO, 0.85))


func _edge(r: Rect2, col: Color) -> void:
	var c := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		_line(c[i], c[(i + 1) % 4], 0.08, col)


# --- what is aimed ---

func _aim() -> void:
	play.board.fx.zones.fields_shown = false
	place.clear()
	var a: Dictionary = play.orders.aim
	var w: RefCounted = play.world
	var over: bool = play.hud.solid(play.orders.mouse)
	if a.is_empty() or not (a.t == "build" or a.get("k", "") == "p_field") or over:
		_no_ghost()
	if a.is_empty() or over and a.t != "cast":
		return
	var p: Vector2 = play.board.cam.pick(play.orders.mouse)
	match a.t:
		"build":
			for q: Vector2 in play.orders.lane:
				_plot(a.k, q)
			place.draw(a.k, play.orders.snap(a.k, p))
		"warp":
			_fields()
			var d: Dictionary = w.Defs.UNITS[a.k]
			var ok: bool = w.grow_error(0, a.k, p) == "" and w.warps_ready(0) > 0
			_disc(p, d.r + 0.1, CELL_OK if ok else CELL_BAD)
			_circle(p, d.r + 0.25, 0.08, GO if ok else HIT)
		"power":
			if a.k == "p_field":
				place.draw("glass_bud", p.floor())
			else:
				_spell(planned)
		"cast":
			_spell(planned)


func _plan() -> void:
	planned = {}
	var a: Dictionary = play.orders.aim
	if a.get("t", "") == "cast" or a.get("t", "") == "power" and a.k != "p_field" and not play.hud.solid(play.orders.mouse):
		planned = aim.plan(a, play.board.cam.pick(play.orders.mouse), play.orders.target(play.orders.mouse))
		if play.hud.solid(play.orders.mouse): # only how far he reaches
			planned.merge({"shape": "", "hits": [], "t": null}, true)


## The reach of who casts, and at the pointer what will be, as large as it will be.
func _spell(q: Dictionary) -> void:
	if q.is_empty():
		return
	if q.reach < 100.0:
		_reach(q.from, q.reach)
	var col := HIT if q.state == "no" else CAST
	var k := 0.5 if q.state == "far" else 1.0
	if q.state == "far" and q.shape != "": # he will walk until he reaches it
		var way: Vector2 = (q.at - q.from).normalized()
		_thread(q.from + way * q.reach, q.at - way * minf(q.r, q.from.distance_to(q.at) - q.reach), 0.08, Color(CAST, 0.85))
	match q.shape:
		"circle":
			_area(q.at, q.r, col, k)
		"path":
			var way: Vector2 = q.at - q.from
			_lane(q.from + way.limit_length(q.who.r + 0.1), q.at - way.limit_length(q.r), 0.34, col, k)
			if q.r > 0.0:
				_area(q.at, q.r, col, k)
			else:
				_area(q.at, 0.45, col, k)
		"spot":
			_area(q.at, 0.45, col, k)


## How far he reaches: a breath of light at the edge, nothing in the middle where the fight is.
func _reach(p: Vector2, r: float) -> void:
	_band(p, maxf(0.0, r - 1.6), r, Color(CAST, 0.0), Color(CAST, 0.13))
	_brushed(p, r, 0.05, Color(CAST, 0.5))


func _area(p: Vector2, r: float, col: Color, k: float) -> void:
	_band(p, 0.0, r * 0.55, Color(col, 0.10 * k), Color(col, 0.15 * k))
	_band(p, r * 0.55, r, Color(col, 0.15 * k), Color(col, 0.42 * k))
	_brushed(p, r, clampf(r * 0.06, 0.07, 0.16), Color(col, 0.95 * k))


## The way of something that flies or walks there, stronger toward its end.
func _lane(a: Vector2, b: Vector2, wide: float, col: Color, k: float) -> void:
	if a.distance_to(b) < 0.3:
		return
	var n := clampi(ceili(a.distance_to(b) / 0.8), 2, 50)
	var side := (b - a).normalized().orthogonal() * wide
	for i in n:
		var p := a.lerp(b, float(i) / n)
		var q := a.lerp(b, float(i + 1) / n)
		var c := Color(col, k * lerpf(0.14, 0.5, float(i + 1) / n))
		_quad(p + side, q + side, q - side, p - side, c)
		for s: float in [-1.0, 1.0]:
			_line(p + side * s, q + side * s, 0.05, Color(col, minf(1.0, c.a * 2.2)))


## A ring between two circles whose colour goes over from the inner to the outer.
func _band(p: Vector2, r0: float, r1: float, c0: Color, c1: Color) -> void:
	var n := clampi(int(r1 * 9.0), 24, 96)
	for i in n:
		var a := Vector2.from_angle(TAU * i / n)
		var b := Vector2.from_angle(TAU * (i + 1) / n)
		var q := [_at(p + a * r0), _at(p + a * r1), _at(p + b * r1), _at(p + b * r0)]
		_verts.append_array([q[0], q[1], q[2], q[0], q[2], q[3]])
		_cols.append_array([c0, c1, c1, c0, c1, c0])


## A circle as of one turn of the brush: here broader, there thinner, its outer edge true.
func _brushed(p: Vector2, r: float, wide: float, col: Color) -> void:
	var n := clampi(int(r * 12.0), 32, 128)
	for i in n:
		var t0 := TAU * i / n
		var t1 := TAU * (i + 1) / n
		var w0 := wide * (0.8 + 0.35 * sin(t0 * 2.0 + 0.7) + 0.2 * sin(t0 * 5.0 + 2.0))
		var w1 := wide * (0.8 + 0.35 * sin(t1 * 2.0 + 0.7) + 0.2 * sin(t1 * 5.0 + 2.0))
		var a := Vector2.from_angle(t0)
		var b := Vector2.from_angle(t1)
		_quad(p + a * r, p + b * r, p + b * (r - w1), p + a * (r - w0), col)


## The land round plants on which they grow.
func _fields() -> void:
	play.board.fx.zones.fields_shown = true


func _cell(x: int, y: int, col: Color) -> void:
	var o := 0.04
	_quad(Vector2(x + o, y + o), Vector2(x + 1 - o, y + o), Vector2(x + 1 - o, y + 1 - o), Vector2(x + o, y + 1 - o), col)


func _no_ghost() -> void:
	if ghost != null:
		ghost.queue_free()
		ghost = null
		_ghost_of = ""


## The building itself, see-through: 0 it cannot stand here, 1 it can, 2 it could if it were paid, 3 the ground under it tells.
func _ghost(kind: String, mid: Vector2, ok: int) -> void:
	if _ghost_of != kind:
		_no_ghost()
		_ghost_of = kind
		_ghost_ok = -1
		ghost = Units.body(play.world.Defs.UNITS[kind].art, Units.Hd.Schemes.of(play.world.Defs.UNITS[kind]))
		add_child(ghost)
	ghost.position = _at(mid)
	if _ghost_ok != ok:
		_ghost_ok = ok
		var tint: Color = [Color(1.0, 0.45, 0.4, 0.5), Color(0.7, 1.0, 0.7, 0.5), Color(1.0, 0.82, 0.45, 0.5), Color(0.95, 0.9, 0.85, 0.22)][ok]
		var m := StandardMaterial3D.new()
		m.albedo_color = tint
		m.vertex_color_use_as_albedo = true
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
		for i: MeshInstance3D in ghost.find_children("*", "MeshInstance3D", true, false):
			i.material_override = m
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
