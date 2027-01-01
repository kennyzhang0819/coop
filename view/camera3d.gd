extends Camera3D
## StarCraft II's camera: 56 degrees down through a long lens, flatter when close.

const Keys := preload("res://view/keys.gd")
const Settings := preload("res://view/settings.gd")
const Ground := preload("res://view/ground.gd")
const PITCH := 56.0
const LENS := 27.8 # degrees from top to bottom
const DIST := 34.0
const NEAR := 15.0
const FURTHEST := 60.0
const SPEED := 32.0
const EDGE := 6.0 # pixels

var ground: Ground
var target := Vector2.ZERO
var dist := DIST
var want := DIST
var height := 0.0
var loose := false # for pictures: anywhere, any distance
var edges := DisplayServer.get_name() != "headless" # there the pointer is always in the corner
var _drag := false


func _init() -> void:
	fov = LENS
	near = 1.0
	far = 260.0


func look_at_place(p: Vector2) -> void:
	target = p
	height = _level()
	_place()


func _process(delta: float) -> void:
	if ground == null:
		return
	var way := (Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down") + Keys.way()).limit_length(1.0)
	var win := get_window()
	if edges and Settings.edges and way == Vector2.ZERO and win.has_focus() and not _drag:
		var full := win.mode in [Window.MODE_FULLSCREEN, Window.MODE_EXCLUSIVE_FULLSCREEN]
		# in full screen the pointer may stand beyond the window, as beside a Mac's notch, where the window is told nothing
		way = edge_way(Vector2(DisplayServer.mouse_get_position() - win.position) if full else win.get_mouse_position(), Vector2(win.size), full)
	target += way * SPEED * Settings.camera * delta * dist / DIST
	dist = lerpf(dist, want, 1.0 - exp(-14.0 * delta))
	height = lerpf(height, _level(), 1.0 - exp(-4.0 * delta))
	_place()


## Where a pointer at the edge moves the view. In a window one beyond it means nothing, in full screen it is at the edge.
static func edge_way(m: Vector2, s: Vector2, full: bool) -> Vector2:
	if not full and not (m.x >= 0.0 and m.y >= 0.0 and m.x <= s.x and m.y <= s.y):
		return Vector2.ZERO
	return Vector2(float(m.x > s.x - EDGE) - float(m.x < EDGE), float(m.y > s.y - EDGE) - float(m.y < EDGE))


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_MIDDLE:
			_drag = e.pressed
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			zoom(0.89 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.12)
	elif e is InputEventPanGesture: # two fingers on a trackpad, which is no wheel on a Mac
		zoom(1.0 + clampf(e.delta.y * 0.04, -0.2, 0.2))
	elif e is InputEventMagnifyGesture:
		zoom(1.0 / clampf(e.factor, 0.5, 2.0))
	elif e is InputEventMouseMotion and _drag:
		var per := 2.0 * dist * tan(deg_to_rad(LENS / 2.0)) / get_viewport().get_visible_rect().size.y
		target -= Vector2(e.relative.x, e.relative.y / sin(deg_to_rad(PITCH))) * per


func zoom(by: float) -> void:
	want = clampf(want * by, NEAR, FURTHEST)


## How much further away than usual, for what goes by how much one sees.
func wide() -> float:
	return dist / DIST


func usual() -> void:
	want = DIST
	dist = DIST


func _level() -> float:
	return clampf(ground.sample(ground.walk, target), 0.0, Ground.HIGH) if ground.sample(ground.open, target) < 0.5 else height


func _place() -> void:
	var tilt := PITCH
	if not loose:
		tilt = lerpf(40.0, PITCH, smoothstep(NEAR, 26.0, dist))
		# as far as the map's edge may come to the middle
		var y := dist * tan(deg_to_rad(LENS / 2.0))
		var side := Vector2(y * 1.1, y * 0.75).min(Vector2(ground.size) / 2.0)
		target = target.clamp(side, Vector2(ground.size) - side)
	far = maxf(260.0, dist * 1.7)
	near = maxf(1.0, dist * 0.5 - 4.0) # shadows are spread from here on
	var a := deg_to_rad(tilt)
	var at := Vector3(target.x, height, target.y)
	position = at + Vector3(0, sin(a), cos(a)) * dist
	rotation = Vector3(-a, 0, 0)


## Where on the land a point of the screen lies.
func pick(screen: Vector2) -> Vector2:
	var o := project_ray_origin(screen)
	var d := project_ray_normal(screen)
	var t := maxf(0.0, (o.y - 12.0) / -d.y)
	var last := t
	while t < 400.0:
		var p := o + d * t
		if p.y <= ground.height_at(Vector2(p.x, p.z)) or p.y <= ground.deep:
			for i in 12:
				var mid := (last + t) / 2.0
				var q := o + d * mid
				if q.y <= ground.height_at(Vector2(q.x, q.z)):
					t = mid
				else:
					last = mid
			break
		last = t
		t += 0.25
	var hit := o + d * t
	return Vector2(hit.x, hit.z)
