extends SkeletonModifier3D
## What a body bears ripens while the ability that uses it up is not ready. The facts say
## "ripe": {"bone": "seed", "of": "nova_ball", "from": 2.3, "sinks": 0.34}: gone at the clip's `hit`, a bud after `from` seconds,
## whole when it can be cast again; `sinks` is how much lower a bud lies. Other units do without.

const Defs := preload("res://sim/defs.gd")
const BUD := 0.34

var bone := -1
var size := 1.0
var facts := {}
var hit := 0.0


static func on(o: Dictionary, all: Dictionary) -> void:
	if not all.has("ripe") or o.n.find_children("*", "Skeleton3D", true, false).is_empty():
		return
	var s: Skeleton3D = o.n.find_children("*", "Skeleton3D", true, false)[0]
	var me: SkeletonModifier3D = new()
	me.facts = all.ripe
	me.hit = all.clips.get(all.ripe.of, {}).get("hit", 0.0)
	me.bone = s.find_bone(all.ripe.bone)
	s.add_child(me)
	o["ripe"] = me


## How large it is `since` seconds after the cast, with `whole` seconds between two.
func ripeness(since: float, whole: float) -> float:
	if since < hit:
		return 1.0
	if since < facts.from:
		return 0.0
	if since < whole:
		return BUD * smoothstep(0.0, 1.0, (since - facts.from) / 0.7) + (0.9 - BUD) * clampf((since - facts.from - 0.7) / (whole - facts.from - 0.7), 0.0, 1.0)
	return 1.0 + 0.16 * maxf(0.0, 1.0 - absf(since - whole - 0.2) / 0.2) # it swells up and is ready


func watch(u: RefCounted, tick: int, delta: float) -> void:
	var whole: float = Defs.ABILITIES[facts.of].cd
	var want := 1.0
	if u.ab_cd.has(facts.of):
		want = ripeness(whole - (u.ab_cd[facts.of] - tick) / 20.0, whole)
	size = 0.0 if want == 0.0 else lerpf(size, want, 1.0 - exp(-14.0 * delta))
	active = absf(size - 1.0) > 0.002
	if active and get_index() < get_parent().get_child_count() - 1:
		get_parent().move_child(self, -1) # after a clip that plays over the others


func _process_modification_with_delta(_delta: float) -> void:
	var s := get_skeleton()
	if s == null or bone < 0:
		return
	s.set_bone_pose_scale(bone, s.get_bone_pose_scale(bone) * maxf(size, 0.001))
	s.set_bone_pose_position(bone, s.get_bone_pose_position(bone) - Vector3(0, float(facts.get("sinks", 0.0)) * (1.0 - minf(size, 1.0)), 0))
