extends "res://view/camera3d.gd"
## The free camera of the showcase: round a place on the land, from any side.

var yaw := 0.0 # degrees
var pitch := 56.0


func take(e: RefCounted) -> void:
	target = e.target
	yaw = e.yaw
	pitch = e.pitch
	dist = e.span / (2.0 * tan(deg_to_rad(LENS / 2.0)))
	want = dist
	height = e.height
	_place()


func _place() -> void:
	near = clampf(dist * 0.5 - 4.0, 0.2, 60.0)
	var turn := Basis(Vector3.UP, deg_to_rad(yaw)) * Basis(Vector3.RIGHT, deg_to_rad(-pitch))
	transform = Transform3D(turn, Vector3(target.x, height, target.y) + turn.z * dist)
