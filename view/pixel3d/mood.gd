extends Node3D
## Light, haze and lens of the pixel style on one map, and what all of its shaders have to be told each frame.

const Units := preload("res://view/pixel3d/units.gd")
const MOODS := {
	"trains": {"sun": Color("ffc487"), "power": 2.0, "way": Vector3(-0.78, 0.74, 0.30), "ambient": Color("7a78a8"), "ambient_power": 0.95, "lamps": Color("ffb45a")},
	"nights": {"sun": Color("b9d4ff"), "power": 1.7, "way": Vector3(-0.78, 0.80, 0.30), "ambient": Color("5f8fae"), "ambient_power": 0.85, "lamps": Color("ffc070")},
	"bell": {"sun": Color("ffe0a6"), "power": 1.35, "way": Vector3(-0.74, 0.86, 0.30), "ambient": Color("7f72ac"), "ambient_power": 0.78, "lamps": Color("ffb45a")},
}
const LAMPS := 10 # lit at once, the nearest to where one looks

var soft := true # depth of field
var cam: Camera3D
var board: Node3D
var env := Environment.new()

var _look: Dictionary
var _mood: Dictionary
var _lens := CameraAttributesPractical.new()
var _lamps: Array[OmniLight3D] = []
var _places: Array[Vector3] = []
var _told := Vector2.ZERO
var _t := 0.0
var _near := Vector2.INF


func _init(b: Node3D, look: Dictionary) -> void:
	board = b
	_look = look
	_mood = look.get("mood", MOODS.get(b.name_of, MOODS.trains))


func start(land: RefCounted, c: Camera3D) -> void:
	cam = c
	_places = land.lamps
	var sun := DirectionalLight3D.new()
	sun.light_color = _mood.sun
	sun.light_energy = _mood.power
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 110.0
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 0.6
	sun.shadow_blur = 0.4
	add_child(sun)
	sun.look_at_from_position(_mood.way, Vector3.ZERO)
	for i in mini(LAMPS, _places.size()):
		var o := OmniLight3D.new()
		o.light_color = _mood.lamps
		o.omni_range = 4.6
		add_child(o)
		_lamps.append(o)
	env.background_mode = Environment.BG_COLOR
	env.background_color = _look.void
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = _mood.ambient
	env.ambient_light_energy = _mood.ambient_power
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.glow_enabled = true
	env.glow_intensity = 0.45
	env.glow_hdr_threshold = 1.05
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.04
	env.adjustment_saturation = 1.04
	env.fog_enabled = true # haze over what is far
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = _mood.get("haze", _mood.ambient.lerp(_mood.sun, 0.35))
	env.fog_density = _mood.get("thick", 0.18)
	cam.environment = env
	cam.attributes = _lens
	for m: ShaderMaterial in board.fogged:
		m.set_shader_parameter("pix_sun", _mood.way.normalized())


## The camera's angle to every shader, and the lens to what one looks at.
func tell() -> void:
	_told = Vector2(cam.pitch, cam.dist)
	var a := deg_to_rad(cam.pitch)
	for m: ShaderMaterial in board.fogged:
		m.set_shader_parameter("pix_sin", sin(a))
		m.set_shader_parameter("pix_cos", cos(a))
	if board.play.marks.get("paper") != null:
		board.play.marks.paper.set_shader_parameter("pix_sin", sin(a))
	board.units.up = 1.0 / cos(a)
	var half: float = cam.dist * tan(deg_to_rad(cam.lens / 2.0)) / tan(a)
	env.fog_depth_begin = cam.dist + half * 0.25
	env.fog_depth_end = cam.dist + half * 2.4
	_lens.dof_blur_far_enabled = soft
	_lens.dof_blur_far_distance = cam.dist + half * 0.8
	_lens.dof_blur_far_transition = half * 1.1
	_lens.dof_blur_near_enabled = soft
	_lens.dof_blur_near_distance = cam.dist - half * 0.85 - Units.FLY * 1.8
	_lens.dof_blur_near_transition = half * 1.1
	_lens.dof_blur_amount = 0.04


func _process(delta: float) -> void:
	frame(delta)


func frame(delta: float) -> void:
	_t += delta
	var v := get_viewport()
	if v.scaling_3d_scale != 1.0 or v.msaa_3d != Viewport.MSAA_4X: # texels need every pixel of the screen
		v.msaa_3d = Viewport.MSAA_4X
		v.scaling_3d_scale = 1.0
		v.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	if absf(cam.dist - _told.y) > 0.01 or cam.pitch != _told.x:
		tell()
	# the grid effects are drawn on moves with the ground under it
	var px: float = maxf(1.0, cam.texel())
	var at: Vector2 = cam.unproject_position(Vector3(floorf(cam.target.x), cam.height, floorf(cam.target.y)))
	board.fx.grid(px, Vector2(fposmod(at.x, px), fposmod(at.y, px)))
	if cam.target.distance_to(_near) > 2.0:
		_near = cam.target
		_places.sort_custom(func(a: Vector3, b: Vector3) -> bool: return Vector2(a.x, a.z).distance_squared_to(_near) < Vector2(b.x, b.z).distance_squared_to(_near))
		for i in _lamps.size():
			_lamps[i].position = _places[i]
	for i in _lamps.size():
		var p := _lamps[i].position
		_lamps[i].light_energy = 1.9 + 0.15 * sin(floorf(_t * 9.0) * 1.7 + p.x) - (0.9 if fposmod(sin(floorf(_t * 11.0) * 3.1 + p.x * 7.0) * 43.7, 1.0) < 0.012 else 0.0)
