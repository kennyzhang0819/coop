extends RefCounted
## Where the free camera is, and the tour that flies it from sight to sight.

const HOLD := 4.5 # seconds at a sight
const FLY := 3.5 # and between two

var on := false
var target := Vector2.ZERO
var span := 17.0
var yaw := 0.0
var pitch := 56.0
var height := 0.0
var tour: Array = [] # {name, p, span, yaw, pitch}
var name_now := ""

var _t := 0.0
var _from := {}


func start(cam: Camera3D, s: float) -> void:
	on = true
	tour = []
	name_now = ""
	target = cam.target
	height = cam.height
	span = s
	yaw = 0.0
	pitch = 50.0


func fly(sights: Array, cam: Camera3D, s: float) -> void:
	start(cam, s)
	tour = sights.duplicate()
	_t = 0.0
	_from = {"p": target, "span": span, "yaw": yaw, "pitch": pitch}


## `real` is time as the person has it: the camera moves while the game stands still.
func step(real: float, ground: RefCounted) -> void:
	if not tour.is_empty():
		_t += real
		var to: Dictionary = tour[0]
		var k := smoothstep(0.0, 1.0, clampf(_t / FLY, 0.0, 1.0))
		var far: float = _from.p.distance_to(to.p)
		target = _from.p.lerp(to.p, k)
		span = lerpf(_from.span, to.span, k) + sin(k * PI) * minf(far * 0.18, 14.0)
		yaw = lerpf(_from.yaw, to.yaw, k) + (maxf(0.0, _t - FLY) * 2.0 if to.get("turn", true) else 0.0)
		pitch = lerpf(_from.pitch, to.pitch, k)
		name_now = to.name if k > 0.85 else ""
		if _t >= FLY + HOLD:
			_from = {"p": target, "span": span, "yaw": yaw, "pitch": pitch}
			_t = 0.0
			tour.pop_front()
			if tour.is_empty():
				on = false
				name_now = ""
	else:
		var way := Vector2(_held(KEY_D) - _held(KEY_A) + _held(KEY_RIGHT) - _held(KEY_LEFT), _held(KEY_S) - _held(KEY_W) + _held(KEY_DOWN) - _held(KEY_UP))
		target += way.rotated(-deg_to_rad(yaw)) * span * 0.9 * real
		yaw += (_held(KEY_E) - _held(KEY_Q)) * 70.0 * real
		pitch = clampf(pitch + (_held(KEY_R) - _held(KEY_F)) * 45.0 * real, 8.0, 88.0)
		span = clampf(span * exp((_held(KEY_X) - _held(KEY_Z)) * 1.4 * real), 2.0, 90.0)
	target = target.clamp(Vector2.ZERO, Vector2(ground.size))
	height = lerpf(height, clampf(ground.height_at(target.clamp(Vector2.ZERO, Vector2(ground.size) - Vector2(0.01, 0.01))), 0.0, 2.0) + 0.5, 1.0 - exp(-5.0 * real))


static func _held(k: Key) -> float:
	return float(Input.is_physical_key_pressed(k))


func turn(by: Vector2) -> void:
	yaw -= by.x * 0.25
	pitch = clampf(pitch + by.y * 0.2, 8.0, 88.0)


func zoom(by: float) -> void:
	span = clampf(span * by, 2.0, 90.0)
