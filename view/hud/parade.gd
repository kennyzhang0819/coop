extends SubViewport
## Units alive on a page: four bodies side by side in a small world of their own, two rows of two. The one looked at turns and strikes.

const Units := preload("res://view/units3d.gd")
const Person := preload("res://view/hud/person.gd")
const CELL := 10.0 # metres from one to the next, so that none is in another's picture

const REST := -0.9 # how they stand when nobody looks at them

var _kinds: Array = []
var _stands: Array = [] # {n, play, attack, turn}
var _eye := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _looked := -1


func _init() -> void:
	own_world_3d = true
	transparent_bg = true
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	_eye.projection = Camera3D.PROJECTION_ORTHOGONAL
	_eye.size = CELL * 2.0
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("c9c4d6")
	env.ambient_light_energy = 0.6
	_eye.environment = env
	add_child(_eye)
	add_child(_sun)


## Who stands there, by kinds of units.json, the upper row first.
func put(kinds: Array, defs: Dictionary) -> void:
	if kinds == _kinds:
		return
	_kinds = kinds.duplicate()
	for s: Dictionary in _stands:
		s.n.queue_free()
	_stands.clear()
	_looked = -1
	for i in mini(4, kinds.size()):
		var d: Dictionary = defs[kinds[i]]
		var n := Units.body(d.art)
		var hold := Node3D.new()
		add_child(hold)
		hold.add_child(n)
		var box := _box(n)
		var big := maxf(box.size.y, maxf(box.size.x, box.size.z) * 0.86)
		var k := CELL * 0.72 / maxf(0.1, big)
		n.scale *= k
		n.position = -box.get_center() * k
		var ps := n.find_children("*", "AnimationPlayer", true, false)
		var p: AnimationPlayer = ps[0] if not ps.is_empty() else null
		_stands.append({"n": hold, "play": p, "pre": d.pre, "turn": REST})
		if p != null:
			_play(p, [d.pre + "idle", "idle", "walk"])
			p.advance(i * 0.7)
	render_target_update_mode = SubViewport.UPDATE_ALWAYS


func stop() -> void:
	render_target_update_mode = SubViewport.UPDATE_DISABLED


static func _play(p: AnimationPlayer, names: Array) -> void:
	for c: String in names:
		if p.has_animation(c):
			p.play(c, 0.15)
			return


static func _box(n: Node3D) -> AABB:
	var out := AABB()
	var any := false
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var t := Transform3D.IDENTITY
		var at: Node = m
		while at != n.get_parent() and at is Node3D:
			t = at.transform * t
			at = at.get_parent()
		var b := t * m.get_aabb()
		out = b if not any else out.merge(b)
		any = true
	return out


## `looked`: which of them is looked at, -1 for none.
func step(delta: float, looked: int, wide: Vector2i) -> void:
	if size != wide:
		size = wide
	var pitch := deg_to_rad(24.0)
	var from := Person.side()
	var round_ := atan2(from.x, from.z)
	var away := Vector3(0, sin(pitch), cos(pitch)).rotated(Vector3.UP, round_)
	_eye.look_at_from_position(away * 60.0, Vector3.ZERO)
	_sun.look_at_from_position(Person.sunward(), Vector3.ZERO)
	var half := CELL * size.x / float(maxi(1, size.y)) * 0.5
	for i in _stands.size():
		var s: Dictionary = _stands[i]
		s.n.position = _eye.global_basis * Vector3((i % 2 * 2 - 1) * half, (1 - i / 2 * 2) * CELL * 0.5, 0)
		s.turn = lerp_angle(s.turn, s.turn + 1.4 * delta, 1.0) if i == looked else lerp_angle(s.turn, REST, minf(1.0, delta * 4.0))
		s.n.rotation.y = s.turn + round_
		if s.play != null and i == looked and _looked != i:
			_play(s.play, [s.pre + "attack", "attack", "cast", "walk"])
		elif s.play != null and (i != looked and _looked == i or not s.play.is_playing()):
			_play(s.play, [s.pre + "idle", "idle", "walk"])
	_looked = looked
