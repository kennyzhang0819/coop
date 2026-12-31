extends "res://view/demo/look.gd"
## Our sprites, lit, in a world of pixels: view/pixel3d/. Draws its own effects, rings and health.

const PixelBoard := preload("res://view/pixel3d/board.gd")
const PixelLand := preload("res://view/pixel3d/land.gd")
const Sprites := preload("res://view/pixel3d/sprites.gd")
const PixelCam := preload("res://view/pixel3d/camera.gd")

var sprites: Sprites
var _cam := PixelCam.new()
var _heights: ImageTexture
var _mood := {}
var _free := false


func build() -> bool:
	var plain: RefCounted = board.look_of("plain")
	var name: String = board.name_of
	var tiles: String = name if PixelLand.KINDS.has(name) and PixelBoard.MOODS.has(name) and FileAccess.file_exists("res://art3d/pixel3d/%s.webp" % name) else LIKE.get(name, "trains")
	if tiles != name:
		missing.append("land")
	_mood = PixelBoard.MOODS[tiles]
	ground = plain.ground
	shade = plain.shade
	var own := PixelLand.new(ground, plain.look, tiles, board.world.map, plain.terrain.splat)
	land.add_child(own.node)
	land_materials.assign(own.materials)
	_heights = ImageTexture.create_from_image(Image.create_from_data(ground.w, ground.h, false, Image.FORMAT_RF, ground.walk.to_byte_array()))
	_light(own.lamps)
	cam = _cam
	cam.ground = ground
	cam.set_process(false)
	bodies.get_parent().add_child(cam)
	_cam.nearest()
	return true


## The light of pixel3d/board.gd.
func _light(lamps: Array[Vector3]) -> void:
	sun = DirectionalLight3D.new()
	sun.light_color = _mood.sun
	sun.light_energy = _mood.power
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 100.0
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 0.6
	sun.shadow_blur = 0.4
	land.add_child(sun)
	sun.look_at_from_position(_mood.way, Vector3.ZERO)
	for p in lamps:
		if absf(fmod(p.x, 16.0)) < 8.0:
			continue
		var o := OmniLight3D.new()
		o.position = p
		o.light_color = Color("ffb45a")
		o.light_energy = 2.2
		o.omni_range = 4.0
		o.distance_fade_enabled = true
		o.distance_fade_begin = 50.0
		land.add_child(o)
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = shade
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = _mood.ambient
	env.ambient_light_energy = _mood.ambient_power
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.glow_enabled = true
	env.glow_intensity = 0.7
	env.glow_strength = 1.0
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.0
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.04
	env.adjustment_saturation = 1.04
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = _mood.ambient.lerp(_mood.sun, 0.35)
	env.fog_density = 0.18


func reset() -> void:
	super() # units and effects of the plain look stay empty: the marks and the HUD ask them things
	units.visible = false
	fx.visible = false
	sprites = Sprites.new(ground, _heights)
	bodies.add_child(sprites)
	materials = land_materials + sprites.materials
	for m in materials:
		m.set_shader_parameter("pix_sun", _mood.way.normalized())
	_angle()


func wake(on: bool) -> void:
	super(on)
	if on:
		sharp()
		_angle()


## Texels need every pixel of the screen.
func sharp() -> void:
	var v: Viewport = board.get_viewport()
	v.msaa_3d = Viewport.MSAA_4X
	v.scaling_3d_scale = 1.0
	v.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	v.use_taa = false


func _angle() -> void:
	for m in materials:
		m.set_shader_parameter("pix_sin", sin(deg_to_rad(_cam.pitch)))
		m.set_shader_parameter("pix_cos", cos(deg_to_rad(_cam.pitch)))
	var half := _cam.dist * tan(deg_to_rad(_cam.lens / 2.0)) / tan(deg_to_rad(_cam.pitch))
	env.fog_depth_begin = _cam.dist + half * 0.25
	env.fog_depth_end = _cam.dist + half * 2.4


func heard(world: RefCounted) -> void:
	sprites.hear(world)


func forget(_id: int) -> void:
	pass


func show_all(world: RefCounted, part: float, reveal: bool, delta: float) -> void:
	if board.get_viewport().scaling_3d_scale != 1.0:
		sharp()
	sprites.show_all(world, part, reveal, delta)


## Sprites have one side only: no yaw.
func eye(e: RefCounted) -> void:
	_free = true
	_cam.loose = true
	_cam.target = e.target
	_cam.height = e.height
	_cam.pitch = clampf(e.pitch, 30.0, 75.0)
	_cam.dist = e.span / (2.0 * tan(deg_to_rad(_cam.lens / 2.0)))
	_cam.want = _cam.dist
	_cam._place()
	_angle()


func eye_off() -> void:
	if _free:
		_free = false
		_cam.loose = false
		_cam.pitch = 48.0
		_cam.nearest()
		_cam._place()
		_angle()


## Whole pixels a texel, whichever is nearest.
func set_span(s: float, whole := false) -> void:
	var z := _cam.high() * _cam.T / s
	_cam.set_zoom(clampf(floorf(z + 0.12) if whole else roundf(z), 1.0, 8.0))
	_cam.dist = _cam.want
	_angle()
