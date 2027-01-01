extends Node3D
## Sun, sky and picture of the 3D board, from a map's look.

const Quality := preload("res://view/quality3d.gd")

var sun := DirectionalLight3D.new()
var env := Environment.new()
var lit := Vector3.ONE # paint_lit and paint_shade by day, for daylight.gd
var shade := Vector3.ONE
var _painted := false
var _open: Texture2D
var _look := {}


func _init(look: Dictionary) -> void:
	_painted = look.get("painted", false)
	sun.light_color = look.sun
	sun.light_energy = look.sun_power
	sun.light_specular = 0.6
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_fade_start = 0.95
	sun.shadow_bias = 0.04
	sun.shadow_normal_bias = 1.0
	sun.shadow_blur = 1.0
	add_child(sun)
	sun.look_at_from_position(look.sun_way, Vector3.ZERO)
	_brush(look)
	var rim := DirectionalLight3D.new() # from behind, so that edges stand out
	rim.light_color = look.fill
	rim.light_energy = look.fill_power
	rim.light_specular = 0.3
	add_child(rim)
	rim.look_at_from_position(Vector3(0.75, 0.5, -0.65), Vector3.ZERO)

	# the sky is never seen: it is the light from above and the bounce from below
	var paint := ProceduralSkyMaterial.new()
	paint.sky_top_color = look.sky
	paint.sky_horizon_color = look.sky.lerp(look.bounce, 0.45)
	paint.ground_horizon_color = look.sky.lerp(look.bounce, 0.6)
	paint.ground_bottom_color = look.bounce
	paint.sun_angle_max = 0.0
	var sky := Sky.new()
	sky.sky_material = paint
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	env.sky = sky
	env.background_mode = Environment.BG_COLOR
	env.background_color = look.void
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 1.0
	env.ambient_light_energy = look.ambient_power
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = look.get("exposure", 1.0)
	env.tonemap_white = 5.0
	env.ssao_radius = 1.1
	env.ssao_intensity = 2.6
	env.ssao_power = 1.4
	env.ssao_light_affect = 0.12
	env.glow_intensity = 0.55
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.15
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	var w := WorldEnvironment.new()
	w.environment = env
	add_child(w)


## The light of all that is painted (view/shaders3d/painted_light.gdshaderinc): "paint" in a map's theme.
func _brush(look: Dictionary) -> void:
	_look = look
	var p: Dictionary = look.get("paint", {})
	var v := func(k: String, other: Vector3) -> Vector3: return Vector3(p[k][0], p[k][1], p[k][2]) if p.has(k) else other
	RenderingServer.global_shader_parameter_set("paint_sun", (look.sun_way as Vector3).normalized())
	lit = v.call("lit", Vector3(0.98, 0.93, 0.82))
	shade = v.call("shade", Vector3(0.36, 0.43, 0.58))
	RenderingServer.global_shader_parameter_set("paint_lit", lit)
	RenderingServer.global_shader_parameter_set("paint_shade", shade)
	RenderingServer.global_shader_parameter_set("paint_how", Vector4(p.get("soft", 0.16), p.get("floor", 0.02), p.get("hollow", 0.5), 0.0))
	var open: Texture2D = look.get("open_map")
	if open == null:
		var white := Image.create(1, 1, false, Image.FORMAT_L8)
		white.fill(Color.WHITE)
		open = ImageTexture.create_from_image(white)
	_open = open # a global value does not hold on to it
	RenderingServer.global_shader_parameter_set("paint_open_map", open)
	RenderingServer.global_shader_parameter_set("paint_open_box", look.get("open_box", Vector4(0, 0, 1, 1)))
	if p.has("blur"):
		sun.shadow_blur = p.blur


## The land's own light again, after a page that had another.
func repaint() -> void:
	_brush(_look)


## Also when the player has chosen another quality.
func again() -> void:
	Quality.apply(get_viewport(), env, sun, _painted)


func _enter_tree() -> void:
	add_to_group("light")
	again()
	get_viewport().size_changed.connect(_fit)


func _exit_tree() -> void:
	get_viewport().size_changed.disconnect(_fit)


func _fit() -> void:
	Quality.fit(get_viewport())


## Shadows only as far as the camera sees land, so that they are as fine as can be.
func _process(delta: float) -> void:
	Quality.follow(get_viewport(), delta)
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.get("dist") != null:
		sun.directional_shadow_max_distance = float(cam.get("dist")) * 1.35 + 8.0
