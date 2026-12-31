extends "res://view/camera3d.gd"
## The game's camera with its angle and lens free, and steps of zoom at which a texel is a whole number of pixels.

const T := 1.0 / 24.0
const FULL := 16.8 # metres from the top of the view to its bottom, as the game has it

var pitch := 48.0
var lens := 13.0
var whole := true # texels are whole pixels
var zoom := 0.0 # pixels a texel; 0: what is nearest to FULL


func high() -> float:
	return get_viewport().get_visible_rect().size.y if is_inside_tree() else 900.0


## Pixels a texel has at the usual zoom.
static func texel_of(h: float) -> float:
	return maxf(1.0, roundf(h * T / FULL))


## Pixels a texel is wide in the middle of the picture.
func texel() -> float:
	return high() * T / (2.0 * dist * tan(deg_to_rad(lens / 2.0)))


func set_zoom(z: float) -> void:
	zoom = z
	want = high() * T / zoom / (2.0 * tan(deg_to_rad(lens / 2.0)))
	if not is_inside_tree() or not is_processing():
		dist = want


func nearest() -> void:
	set_zoom(texel_of(high()) if whole else high() * T / FULL)
	dist = want


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		var up: bool = e.button_index == MOUSE_BUTTON_WHEEL_UP
		set_zoom(clampf(roundf(zoom) + (1.0 if up else -1.0), 1.0, 6.0) if whole else clampf(zoom * (1.12 if up else 0.89), 1.0, 6.0))
	elif e is InputEventMouseMotion and _drag:
		var per := 2.0 * dist * tan(deg_to_rad(lens / 2.0)) / high()
		target -= Vector2(e.relative.x, e.relative.y / sin(deg_to_rad(pitch))) * per
	elif e is InputEventMouseButton:
		super(e)


func usual() -> void:
	nearest()


func wide() -> float:
	return dist * tan(deg_to_rad(lens / 2.0)) * 2.0 / FULL


func _place() -> void:
	fov = lens
	if not loose:
		var y := dist * tan(deg_to_rad(lens / 2.0))
		var side := Vector2(y * 1.1, y * 0.75).min(Vector2(ground.size) / 2.0)
		target = target.clamp(side, Vector2(ground.size) - side)
	var a := deg_to_rad(pitch)
	position = Vector3(target.x, height, target.y) + Vector3(0, sin(a), cos(a)) * dist
	rotation = Vector3(-a, 0, 0)
	near = maxf(1.0, dist * 0.6)
	far = dist + 80.0
