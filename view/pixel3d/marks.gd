extends "res://view/marks3d.gd"
## The marks of marks3d.gd in the texels of the ground: each shape is worked out in the shader, texel by texel.

const Atlas := preload("res://view/pixel3d/atlas.gd")
const Ground := preload("res://view/ground.gd")
const RING := 0
const DISC := 1
const LINE := 2
const BOX := 3
const DART := 4
const MANY := 1500

var paper := ShaderMaterial.new()
var _shapes := MultiMeshInstance3D.new()
var _n := 0
var _flags: Array[Vector2] = []


func _init(p: Node) -> void:
	super(p)
	rings.visible = false
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	var q := PlaneMesh.new()
	q.size = Vector2.ONE
	q.subdivide_width = 7
	q.subdivide_depth = 7
	mm.mesh = q
	mm.instance_count = MANY
	mm.visible_instance_count = 0
	_shapes.multimesh = mm
	paper.shader = load("res://view/pixel3d/paper.gdshader")
	paper.render_priority = 3
	_shapes.material_override = paper
	_shapes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shapes.custom_aabb = AABB(Vector3(-50, -5, -50), Vector3(400, 30, 400))
	add_child(_shapes)


## On a land just built.
func lay(board: Object) -> void:
	paper.set_shader_parameter("heights", board.units.marks.get_shader_parameter("heights"))
	paper.set_shader_parameter("splat_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	paper.set_shader_parameter("splat_size", Vector2(board.ground.w, board.ground.h) * Ground.STEP)
	board.units.extra.append(_draw_flags)


func draw(delta: float) -> void:
	_n = 0
	_flags.clear()
	super(delta)
	_shapes.multimesh.visible_instance_count = _n


func _put(kind: int, mid: Vector2, half: Vector2, a: Vector3, b: Vector3, wide: float, col: Color) -> void:
	if _n >= MANY:
		return
	var mm := _shapes.multimesh
	mm.set_instance_transform(_n, Transform3D(a, b, Vector3(half.x, half.y, 0), Vector3(mid.x, 0, mid.y)))
	mm.set_instance_color(_n, col)
	mm.set_instance_custom_data(_n, Color(kind, wide, 0, 0))
	_n += 1


func _ring(_mm: MultiMesh, n: int, u: RefCounted, col: Color, more: float) -> int:
	var known: Dictionary = play.board.units.by_id.get(u.id, {})
	var f: Vector3 = known.n.position if not known.is_empty() else play.select.foot(u)
	var r: float = reach(u) + more
	if u.structure or u.d.has("resource"):
		var h := Vector2(r, r if not u.d.has("bh") else r * 0.6)
		_put(BOX, Vector2(f.x, f.z), h + Vector2.ONE * 0.2, Vector3(h.x, h.y, 1), Vector3.ZERO, 0.085, col)
	else:
		_put(RING, Vector2(f.x, f.z), Vector2.ONE * (r + 0.2), Vector3(r, 0, 0), Vector3.ZERO, 0.085 if col.a > 0.95 else 0.05, col)
	return n


func _circle(p: Vector2, r: float, wide: float, col: Color) -> void:
	_put(RING, p, Vector2.ONE * (r + 0.1), Vector3(r, 0, 0), Vector3.ZERO, maxf(wide, 0.05), col)


func _disc(p: Vector2, r: float, col: Color) -> void:
	_put(DISC, p, Vector2.ONE * (r + 0.1), Vector3(r, 0, 0), Vector3.ZERO, 0.0, col)


func _line(a: Vector2, b: Vector2, wide: float, col: Color) -> void:
	var many := clampi(ceili(a.distance_to(b) / 4.0), 1, 40)
	for i in many:
		var p := a.lerp(b, float(i) / many)
		var q := a.lerp(b, float(i + 1) / many)
		_put(LINE, (p + q) / 2.0, (p - q).abs() / 2.0 + Vector2.ONE * 0.2, Vector3(p.x, p.y, q.x), Vector3(q.y, 0, 0), maxf(wide, 0.06), col)


func _cell(x: int, y: int, col: Color) -> void:
	_put(DISC, Vector2(x + 0.5, y + 0.5), Vector2.ONE * 0.5, Vector3(-1, 0, 0), Vector3.ZERO, 0.0, col)


func _arrows(p: Vector2, t: float, col: Color) -> void:
	var c := Color(col, 1.0 - t * t)
	var off := lerpf(1.0, 0.18, 1.0 - pow(1.0 - t, 2.0))
	for i in 4:
		var d := Vector2.from_angle(TAU * i / 4.0 + PI / 4.0)
		var s := d.orthogonal() * 0.24
		var q := [p + d * off, p + d * (off + 0.55) + s, p + d * (off + 0.55) - s]
		_put(DART, p + d * (off + 0.3), Vector2.ONE * 0.6, Vector3(q[0].x, q[0].y, q[1].x), Vector3(q[1].y, q[2].x, q[2].y), 0.0, c)
	_circle(p, lerpf(0.75, 0.22, t), 0.05, c)


func _flag(p: Vector2) -> void:
	_circle(p, 0.42, 0.08, Color(GO, 0.9))
	_flags.append(p)


func _draw_flags(b: RefCounted) -> void:
	for p in _flags:
		var fs: Array = Atlas.sheets["prop/flag"]
		b.add(fs[Time.get_ticks_msec() / 130 % fs.size()], _at(p) + Vector3(0, 0, 0.05), false, Color("50ff70"), 0.0, 0.0, 0.0, 0.2, 0.0, 0.0)


func _shine(u: RefCounted) -> void:
	if "hover" in play.board.units: # the demo switches styles under us
		play.board.units.hover = u.id if u != null else 0


func _ghost(kind: String, mid: Vector2, ok: bool) -> void:
	play.board.units.ghost = {"d": play.world.Defs.UNITS[kind], "at": _at(mid), "ok": ok}


func _no_ghost() -> void:
	if is_instance_valid(play.board.units):
		play.board.units.set("ghost", {})
