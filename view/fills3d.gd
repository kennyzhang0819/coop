extends SkeletonModifier3D
## A body shows how much energy it holds. The facts say
## "fills": {"turn": bones that come one after the other, "with": a bone as large as all of it, "any": bones that are there unless it is empty}.
## While it gives, the bone of `with` flares. Other units do without.

const LEAST := 0.001

var turn := PackedInt32Array()
var all := -1
var up := Vector3.UP # which way is up for that bone
var any := PackedInt32Array()
var full := 1.0 # 0 to 1, as it is shown
var flare := 0.0
var _held := -1.0
var _tick := -1
var _gave := -100


static func on(o: Dictionary, facts: Dictionary) -> void:
	if not facts.has("fills") or o.n.find_children("*", "Skeleton3D", true, false).is_empty():
		return
	var s: Skeleton3D = o.n.find_children("*", "Skeleton3D", true, false)[0]
	var me: SkeletonModifier3D = new()
	for b: String in facts.fills.turn:
		me.turn.append(s.find_bone(b))
	me.all = s.find_bone(facts.fills.with)
	if me.all >= 0:
		me.up = (s.get_bone_global_rest(me.all).basis.inverse() * Vector3.UP).abs().normalized().snapped(Vector3.ONE)
	for b: String in facts.fills.any:
		me.any.append(s.find_bone(b))
	s.add_child(me)
	o["fills"] = me


func watch(u: RefCounted, tick: int, delta: float) -> void:
	var want: float = clampf(u.energy / maxf(u.energy_max, 1.0), 0.0, 1.0)
	if _held < 0.0:
		full = want
	if tick != _tick:
		if u.energy < _held - 0.0001:
			_gave = tick
		_held = u.energy
		_tick = tick
	full = lerpf(full, want, 1.0 - exp(-8.0 * delta))
	flare = lerpf(flare, 1.0 if tick - _gave < 6 else 0.0, 1.0 - exp(-12.0 * delta))


## How large the n-th of the bones that come in turn is.
func part(n: int) -> float:
	return clampf(full * turn.size() - n, 0.0, 1.0)


func _process_modification_with_delta(_delta: float) -> void:
	var s := get_skeleton()
	if s == null:
		return
	for i in turn.size():
		_grow(s, turn[i], Vector3.ONE * part(i))
	for b in any:
		_grow(s, b, Vector3.ONE * smoothstep(0.02, 0.10, full))
	var wide := sqrt(full) * (1.0 + 0.24 * flare * (0.8 + 0.2 * sin(_tick * 0.9)))
	var high := smoothstep(0.0, 0.05, full) * (1.0 + 3.6 * flare * (0.8 + 0.2 * sin(_tick * 0.9)))
	_grow(s, all, (Vector3.ONE - up) * wide + up * high)


func _grow(s: Skeleton3D, bone: int, by: Vector3) -> void:
	if bone >= 0:
		s.set_bone_pose_scale(bone, s.get_bone_pose_scale(bone) * by.max(Vector3.ONE * LEAST))
