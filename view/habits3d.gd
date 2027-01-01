extends SkeletonModifier3D
## What animals do beside their clips: the head goes ahead of the body into a turn and watches whom they are after. A baked unit says
## in its facts which bones share the turn: "look": {"neck": 0.4, "head": 0.6}. Who has no such line is left alone.

const MOST := 1.05 # radians a neck gives
const SEES := 9.0 # cells

var shares: Array = [] # [bone, how much of the turn]
var angle := 0.0


static func on(o: Dictionary, facts: Dictionary) -> void:
	if not facts.has("look") or o.n.find_children("*", "Skeleton3D", true, false).is_empty():
		return
	var s: Skeleton3D = o.n.find_children("*", "Skeleton3D", true, false)[0]
	var me: SkeletonModifier3D = new()
	for b: String in facts.look:
		me.shares.append([s.find_bone(b), float(facts.look[b])])
	me.active = false
	s.add_child(me)
	o["habit"] = me


func _process_modification_with_delta(_delta: float) -> void:
	var s := get_skeleton()
	for q: Array in shares:
		if q[0] >= 0:
			var g := s.get_bone_global_pose(q[0])
			g.basis = Basis(Vector3.UP, angle * q[1]) * g.basis
			s.set_bone_global_pose(q[0], g)


## Each frame: toward `face` (a turn about y), or toward whom it is told to attack.
static func watch(o: Dictionary, u: RefCounted, foe: Vector2, dt: float) -> void:
	var me: SkeletonModifier3D = o.habit
	var to: float = -u.face
	if foe != Vector2.INF and foe.distance_to(u.pos) < SEES:
		to = -(foe - u.pos).angle()
	var want: float = angle_difference(o.n.rotation.y, to)
	want = clampf(want, -MOST, MOST) if absf(want) < 2.4 else 0.0 # what is behind it, it does not see
	me.angle = lerpf(me.angle, want, 1.0 - exp(-11.0 * dt))
	me.active = absf(me.angle) > 0.02


## Just born or hatched: shakes itself, until it has something to do.
static func newborn(o: Dictionary, u: RefCounted, tick: int) -> bool:
	if not o.play.has_animation("born") or u.moving or tick - u.fire_tick < 12:
		return false
	var k: float = (tick - u.born) / 20.0 / o.play.get_animation("born").length
	if k >= 1.0:
		return false
	if o.play.current_animation != "born":
		if k > 0.15: # seen for the first time later on
			return false
		o.play.speed_scale = 1.0
		o.play.get_animation("born").loop_mode = Animation.LOOP_NONE
		o.play.play("born")
	return true


## Who has more than one blow takes them in turn.
static func blow(o: Dictionary, u: RefCounted, tick: int) -> String:
	if not o.play.has_animation("attack2"):
		return "attack"
	if tick - u.fire_tick < 12 and u.fire_tick != o.get("fired", -1):
		o["second"] = not o.get("second", true)
	return "attack2" if o.get("second", false) else "attack"
