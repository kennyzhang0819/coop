extends SkeletonModifier3D
## Turns one bone about the upright after the clip has set it: the head of a tower that looks at whom it shoots.

var bone := -1
var angle := 0.0


func _process_modification_with_delta(_delta: float) -> void:
	var s := get_skeleton()
	if s == null or bone < 0:
		return
	var g := s.get_bone_global_pose(bone)
	g.basis = Basis(Vector3.UP, angle) * g.basis
	s.set_bone_global_pose(bone, g)
