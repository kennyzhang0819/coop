extends SkeletonModifier3D
## Plays a clip over whatever else a body does, on one bone and all that hangs from it: who walks or shoots casts with his arms
## while his legs go on. The clip says which bone: `upper` in its facts.

const IN := 0.08
const OUT := 0.16

var clip: Animation
var at := 0.0
var _mine: Array = [] # [bone, rotation track, position track, scale track]


func start(c: Animation, root: String) -> void:
	clip = c
	at = 0.0
	_mine.clear()
	var s := get_skeleton()
	var tracks := {}
	for t in c.get_track_count():
		var name := str(c.track_get_path(t).get_concatenated_subnames())
		if not tracks.has(name):
			tracks[name] = [-1, -1, -1]
		var k := [Animation.TYPE_ROTATION_3D, Animation.TYPE_POSITION_3D, Animation.TYPE_SCALE_3D].find(c.track_get_type(t))
		if k >= 0:
			tracks[name][k] = t
	var top := s.find_bone(root)
	for b in s.get_bone_count():
		var up := b
		while up >= 0 and up != top:
			up = s.get_bone_parent(up)
		if up == top:
			_mine.append([b] + tracks.get(s.get_bone_name(b), [-1, -1, -1]))


func stop() -> void:
	if clip != null and at < clip.length - OUT:
		at = maxf(at, clip.length - OUT)


func _process_modification_with_delta(delta: float) -> void:
	if clip == null:
		return
	at += delta
	if at >= clip.length:
		clip = null
		return
	var s := get_skeleton()
	var w := smoothstep(0.0, 1.0, minf(at / IN, (clip.length - at) / OUT))
	for m: Array in _mine:
		var b: int = m[0]
		var rest := s.get_bone_rest(b)
		var r := clip.rotation_track_interpolate(m[1], at) if m[1] >= 0 else rest.basis.get_rotation_quaternion()
		var p := clip.position_track_interpolate(m[2], at) if m[2] >= 0 else rest.origin
		var k := clip.scale_track_interpolate(m[3], at) if m[3] >= 0 else Vector3.ONE
		s.set_bone_pose_rotation(b, s.get_bone_pose_rotation(b).slerp(r, w))
		s.set_bone_pose_position(b, s.get_bone_pose_position(b).lerp(p, w))
		s.set_bone_pose_scale(b, s.get_bone_pose_scale(b).lerp(k, w))
