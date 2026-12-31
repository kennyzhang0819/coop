extends "res://view/pixel3d/base.gd"
## Three looks of one battle: A pixel sprites in a lit 3D world, B 3D models turned into pixel art, C the usual 3D.
## godot --path . res://scenes/pixel3d.tscn -- map=nights look=a stress=200    Keys: docs/art-pixel3d.md.

const PixelLand := preload("res://view/pixel3d/land.gd")
const Sprites := preload("res://view/pixel3d/sprites.gd")
const PixelCam := preload("res://view/pixel3d/camera.gd")
const Cells := preload("res://view/pixel3d/cells.gd")
const MOODS := { # the light of look A
	"trains": {"sun": Color("ffc487"), "power": 2.0, "way": Vector3(-0.78, 0.74, 0.30), "ambient": Color("7a78a8"), "ambient_power": 0.95, "warm": Vector3(1.05, 1.0, 0.96)},
	"nights": {"sun": Color("b9d4ff"), "power": 1.7, "way": Vector3(-0.78, 0.80, 0.30), "ambient": Color("5f8fae"), "ambient_power": 0.85, "warm": Vector3(0.97, 1.0, 1.04)},
	"bell": {"sun": Color("ffe0a6"), "power": 1.15, "way": Vector3(-0.74, 0.86, 0.30), "ambient": Color("7566a4"), "ambient_power": 0.72, "warm": Vector3(1.04, 1.0, 0.95)},
}

static var small := RID() # look B's picture, while it shows

var look := "a"
var pixel: Node3D # all of look A
var pixel_land: PixelLand
var sprites: Sprites
var cam_a := PixelCam.new()
var cam_c: Cam
var cells: Cells
var soft := true # depth of field

var _help := Label.new()


func _ready() -> void:
	cam_c = cam
	clock.heard = heard
	for a in OS.get_cmdline_user_args():
		if a.begins_with("look="):
			look = a.substr(5)
		elif a.begins_with("pitch="):
			cam_a.pitch = float(a.substr(6))
		elif a.begins_with("lens="):
			cam_a.lens = float(a.substr(5))
	add_child(cam_a)
	cells = Cells.new()
	add_child(cells)
	super()
	_help.text = "1 sprites  2 models as pixels  3 models    F1 F2 F3 map  F4 fog  F5 cost\nQ E angle  Z X lens  V depth of field  O outlines  R rings  wheel zoom  H hides this"
	_help.position = Vector2(12, 860)
	_help.add_theme_constant_override("outline_size", 5)
	_help.add_theme_color_override("font_outline_color", Color.BLACK)
	_help.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 10)
	add_child(_help)
	get_viewport().size_changed.connect(cam_a.nearest)


func open(name: String) -> void:
	if pixel != null:
		pixel.free()
		pixel = null
	super(name)
	cam_a.ground = ground
	cam_a.look_at_place(cam_c.target)
	show_look(look)


func show_look(l: String) -> void:
	var at := cam.target
	look = l
	if l == "a" and pixel == null:
		_make()
	land.visible = l != "a"
	if pixel != null:
		pixel.visible = l == "a"
	cam = cam_a if l == "a" else cam_c
	for c: Camera3D in [cam_a, cam_c]:
		c.set_process(c == cam)
		c.set_process_unhandled_input(c == cam)
	cam.current = true
	if l == "a" and cam_a.zoom == 0.0:
		cam_a.nearest()
	cam.look_at_place(at)
	cells.use(l == "b", self)
	small = cells.port.get_viewport_rid() if l == "b" else RID()
	if l == "a":
		_sharp()
	else:
		for i in land.get_children():
			if i is Light:
				Light.Quality.apply(get_viewport(), i.env, i.sun)
	_angle()


## Texels need every pixel of the screen: no upscaling, no smoothing over the whole picture.
func _sharp() -> void:
	var v := get_viewport()
	v.msaa_3d = Viewport.MSAA_4X
	v.scaling_3d_scale = 1.0
	v.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	v.use_taa = false


func _make() -> void:
	pixel = Node3D.new()
	add_child(pixel)
	var mood: Dictionary = MOODS[name_of]
	var l: Dictionary = Looks.ALL[name_of]
	pixel_land = PixelLand.new(ground, l, name_of, world.map, terrain.splat)
	pixel.add_child(pixel_land.node)
	var heights := ImageTexture.create_from_image(Image.create_from_data(ground.w, ground.h, false, Image.FORMAT_RF, ground.walk.to_byte_array()))
	sprites = Sprites.new(ground, heights)
	pixel.add_child(sprites)
	var mine: Array[ShaderMaterial] = pixel_land.materials + sprites.materials
	for m in mine:
		m.set_shader_parameter("land", Vector2(ground.size))
		m.set_shader_parameter("void_col", l.void)
		m.set_shader_parameter("pix_sun", mood.way.normalized())
	fogged = fogged + mine
	_set_fog()
	var sun := DirectionalLight3D.new()
	sun.light_color = mood.sun
	sun.light_energy = mood.power
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 100.0
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 0.6
	sun.shadow_blur = 0.4
	pixel.add_child(sun)
	sun.look_at_from_position(mood.way, Vector3.ZERO)
	for p in pixel_land.lamps:
		if absf(fmod(p.x, 16.0)) < 8.0:
			continue
		var o := OmniLight3D.new()
		o.position = p
		o.light_color = Color("ffb45a")
		o.light_energy = 2.2
		o.omni_range = 4.0
		o.distance_fade_enabled = true
		o.distance_fade_begin = 50.0
		pixel.add_child(o)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = l.void
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = mood.ambient
	e.ambient_light_energy = mood.ambient_power
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.glow_enabled = true
	e.glow_intensity = 0.7
	e.glow_strength = 1.0
	e.glow_bloom = 0.0
	e.glow_hdr_threshold = 1.0
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.04
	e.adjustment_saturation = 1.04
	e.fog_enabled = true # haze over what is far
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = mood.ambient.lerp(mood.sun, 0.35)
	e.fog_density = 0.18
	cam_a.environment = e


## Tells everybody how far down the camera looks.
func _angle() -> void:
	if pixel == null:
		return
	for m in fogged:
		m.set_shader_parameter("pix_sin", sin(deg_to_rad(cam_a.pitch)))
		m.set_shader_parameter("pix_cos", cos(deg_to_rad(cam_a.pitch)))
	blur()


## Sharp where one looks, soft at the far and near edges of the picture.
func blur() -> void:
	var a := CameraAttributesPractical.new()
	var half := cam_a.dist * tan(deg_to_rad(cam_a.lens / 2.0)) / tan(deg_to_rad(cam_a.pitch))
	cam_a.environment.fog_depth_begin = cam_a.dist + half * 0.25
	cam_a.environment.fog_depth_end = cam_a.dist + half * 2.4
	a.dof_blur_far_enabled = soft
	a.dof_blur_far_distance = cam_a.dist + half * 0.72
	a.dof_blur_far_transition = half * 1.1
	a.dof_blur_near_enabled = soft
	a.dof_blur_near_distance = cam_a.dist - half * 0.80 - Sprites.FLY * 1.8
	a.dof_blur_near_transition = half * 1.1
	a.dof_blur_amount = 0.045
	cam_a.attributes = a


## Called after every tick.
func heard() -> void:
	if look == "a" and sprites != null:
		sprites.hear(world)


## What is drawn, in look B into its small picture.
static func draws(v: RID) -> int:
	return super(small if small.is_valid() else v)


func _process(delta: float) -> void:
	var ticks := clock.advance(delta)
	var t1 := Time.get_ticks_usec()
	if world.tick / 6 != _fog_tick / 6:
		look_now()
	_fog_at = minf(1.0, _fog_at + delta / LOOK)
	for m in fogged:
		m.set_shader_parameter("fog_mix", _fog_at)
	draw(clock.part(), delta)
	if stress != null:
		stress.note(delta, clock.cost, ticks, (Time.get_ticks_usec() - t1) / 1000.0)
	if cost.visible:
		var v := get_viewport().get_viewport_rid()
		cost.text = "%d fps   %d draws   %d thousand triangles" % [Engine.get_frames_per_second(), draws(v), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000]


func draw(part: float, delta: float) -> void:
	if look == "a":
		if get_viewport().scaling_3d_scale != 1.0:
			_sharp()
		sprites.show_all(world, part, reveal, delta)
	else:
		units.show_all(world, part, reveal, delta)
		cells.step(self, delta)


func _unhandled_input(e: InputEvent) -> void:
	if look == "b" and e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_RIGHT:
		var mine: Array = world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure).map(func(u: RefCounted) -> int: return u.id)
		world.command(0, {"c": "order", "units": mine, "o": {"t": "move", "p": cells.pick(e.position, ground)}})
		return
	super(e)
	if not (e is InputEventKey and e.pressed):
		return
	match e.keycode:
		KEY_1:
			show_look("a")
		KEY_2:
			show_look("b")
		KEY_3:
			show_look("c")
		KEY_Q, KEY_E:
			cam_a.pitch = clampf(cam_a.pitch + (-2.0 if e.keycode == KEY_Q else 2.0), 30.0, 60.0)
			_angle()
		KEY_Z, KEY_X:
			cam_a.lens = clampf(cam_a.lens + (-2.0 if e.keycode == KEY_Z else 2.0), 8.0, 50.0)
			cam_a.set_zoom(cam_a.zoom)
			cam_a.dist = cam_a.want
			_angle()
		KEY_V:
			soft = not soft
			blur()
		KEY_O:
			_flip("line")
		KEY_R:
			_flip("ring")
		KEY_H:
			_help.visible = not _help.visible


func _flip(name: String) -> void:
	for m in sprites.materials if sprites != null else []:
		var on: Variant = m.get_shader_parameter(name)
		m.set_shader_parameter(name, 0.0 if on == null or on > 0.5 else 1.0)
