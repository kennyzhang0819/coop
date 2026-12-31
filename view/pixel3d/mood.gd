extends Node3D
## Light, haze and lens of the pixel style on one map, and what all of its shaders have to be told each frame.

const Units := preload("res://view/pixel3d/units.gd")
const MOODS := {
	"trains": {"sun": Color("ffc487"), "power": 2.0, "way": Vector3(-0.78, 0.74, 0.30), "ambient": Color("7a78a8"), "ambient_power": 0.95},
	"nights": {"sun": Color("b9d4ff"), "power": 1.7, "way": Vector3(-0.78, 0.80, 0.30), "ambient": Color("5f8fae"), "ambient_power": 0.85},
	# dusk over the works, a night with the moon behind clouds, the last hour of sun
	"foundry": {"sun": Color("ffa468"), "power": 2.7, "way": Vector3(-0.86, 0.52, 0.30), "ambient": Color("7678a8"), "ambient_power": 1.25, "haze": Color("6a4a5a"), "thick": 0.26, "weather": "embers", "lamps": 2.2},
	"moor": {"sun": Color("a9c4ff"), "power": 1.7, "way": Vector3(-0.66, 0.80, 0.22), "ambient": Color("5a7ba6"), "ambient_power": 0.80, "haze": Color("5a7a94"), "thick": 0.34, "weather": "motes", "mist": Color("8fb0c4")},
	"mesa": {"sun": Color("ffc070"), "power": 1.55, "way": Vector3(-0.86, 0.55, 0.32), "ambient": Color("8478b8"), "ambient_power": 0.85, "haze": Color("e0a070"), "thick": 0.22, "weather": "sand"},
	"bell": {"sun": Color("ffe0a6"), "power": 1.35, "way": Vector3(-0.74, 0.86, 0.30), "ambient": Color("7f72ac"), "ambient_power": 0.78},
}
const LAMPS := 14 # lit at once, the nearest to where one looks

var soft := true # depth of field
var cam: Camera3D
var board: Object # the board, or the demo's look: name_of, ground, units, fx, play, fogged
var env := Environment.new()

var _look: Dictionary
var _mood: Dictionary
var _lens := CameraAttributesPractical.new()
var _lamps: Array[OmniLight3D] = []
var _places: Array = []
var _told := Vector2.ZERO
var _t := 0.0
var _near := Vector2.INF
var _land: RefCounted
var _air: ShaderMaterial

const WEATHER := { # way, wander, colours, texels, whether it blinks, brightness, how many, how high
	"embers": [Vector3(0.7, 0.9, -0.1), 0.7, Color("ff9a30"), Color("ff5a18"), Vector2(1.4, 1.4), 1.0, 1.5, 130, 8.0],
	"motes": [Vector3(0.10, 0.05, 0.02), 1.4, Color("bfe8a0"), Color("90e8d8"), Vector2(1.2, 1.2), 1.0, 1.4, 120, 3.0],
	"sand": [Vector3(3.6, -0.15, 0.7), 0.5, Color("f0c890"), Color("d8a068"), Vector2(3.4, 1.0), 0.0, 0.85, 200, 5.0],
}


func _init(b: Object, look: Dictionary) -> void:
	board = b
	_look = look
	_mood = look.get("mood", MOODS.get(b.name_of, MOODS.trains))


func start(land: RefCounted, c: Camera3D) -> void:
	cam = c
	_places = land.lamps
	_land = land
	_weather()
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


func _weather() -> void:
	if WEATHER.has(_mood.get("weather", "")):
		var w: Array = WEATHER[_mood.weather]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = QuadMesh.new()
		mm.instance_count = w[7]
		var rng := RandomNumberGenerator.new()
		rng.seed = 3
		for i in mm.instance_count:
			mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
		_air = ShaderMaterial.new()
		_air.shader = load("res://view/pixel3d/weather.gdshader")
		for q: Array in [["way", w[0]], ["wander", w[1]], ["col_a", w[2]], ["col_b", w[3]], ["size", w[4]], ["blinks", w[5]], ["bright", w[6]], ["box", Vector3(44, w[8], 40)]]:
			_air.set_shader_parameter(q[0], q[1])
		_add(mm, _air)
	if _mood.has("mist"):
		var m := ShaderMaterial.new()
		m.shader = load("res://view/pixel3d/mist.gdshader")
		m.set_shader_parameter("tone", _mood.mist)
		m.render_priority = 4
		var p := PlaneMesh.new()
		p.size = Vector2(board.ground.size) + Vector2.ONE * 24.0
		var i := MeshInstance3D.new()
		i.mesh = p
		i.material_override = m
		i.position = Vector3(board.ground.size.x / 2.0, 0.45, board.ground.size.y / 2.0)
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(i)
		board.fogged.append(m)


func _add(mm: MultiMesh, m: ShaderMaterial) -> void:
	var i := MultiMeshInstance3D.new()
	i.multimesh = mm
	i.material_override = m
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.custom_aabb = AABB(Vector3(-60, -20, -60), Vector3(420, 80, 420))
	add_child(i)


## The camera's angle to every shader, and the lens to what one looks at.
func tell() -> void:
	_told = Vector2(cam.pitch, cam.dist)
	var a := deg_to_rad(cam.pitch)
	for m: ShaderMaterial in board.fogged:
		m.set_shader_parameter("pix_sin", sin(a))
		m.set_shader_parameter("pix_cos", cos(a))
		m.set_shader_parameter("pix_sun", _mood.way.normalized())
	if board.play.marks.get("paper") != null:
		board.play.marks.paper.set_shader_parameter("pix_sin", sin(a))
	board.units.up = 1.0 / cos(a)
	var half: float = cam.dist * tan(deg_to_rad(cam.lens / 2.0)) / tan(a)
	env.fog_depth_begin = cam.dist + half * 0.25
	env.fog_depth_end = cam.dist + half * 2.4
	_lens.dof_blur_far_enabled = soft
	_lens.dof_blur_far_distance = cam.dist + half * 0.8
	_lens.dof_blur_far_transition = half * 1.1
	_lens.dof_blur_near_enabled = false # what stands near is what one is about to click
	_lens.dof_blur_near_distance = cam.dist - half * 0.85 - Units.FLY * 1.8
	_lens.dof_blur_near_transition = half * 1.1
	_lens.dof_blur_amount = 0.02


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
	if _air != null:
		_air.set_shader_parameter("middle", Vector3(cam.target.x, cam.height, cam.target.y))
	for s: Dictionary in _land.smokes:
		if absf(s.p.x - cam.target.x) < 24.0 and absf(s.p.z - cam.target.y) < 26.0 and board.fx.luck() < delta * 3.5 * s.n:
			board.fx.smoke(s.p, s.n)
	if cam.target.distance_to(_near) > 2.0:
		_near = cam.target
		_places.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return Vector2(a.p.x, a.p.z).distance_squared_to(_near) / (a.r * a.e) < Vector2(b.p.x, b.p.z).distance_squared_to(_near) / (b.r * b.e))
		for i in _lamps.size():
			_lamps[i].position = _places[i].p
			_lamps[i].light_color = _places[i].c
			_lamps[i].omni_range = _places[i].r
	for i in _lamps.size():
		var p := _lamps[i].position
		_lamps[i].light_energy = _places[i].e * _mood.get("lamps", 1.0) * (1.0 + 0.08 * sin(floorf(_t * 9.0) * 1.7 + p.x) - (0.5 if fposmod(sin(floorf(_t * 11.0) * 3.1 + p.x * 7.0) * 43.7, 1.0) < 0.012 else 0.0))
