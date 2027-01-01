extends SubViewport
## Where bodies are on the screen, a pixel a texel: lines and rings ask it whether the ground beside them is open
## (`open_at` in sprite.gdshaderinc). It sees the same batch through a copy of the camera that shows.

const Batch := preload("res://view/pixel3d/batch.gd")

var _eye := Camera3D.new()
var _body := ShaderMaterial.new()


func _init(mm: MultiMesh) -> void:
	world_3d = World3D.new()
	own_world_3d = true
	size = Vector2i(640, 360)
	msaa_3d = Viewport.MSAA_DISABLED
	positional_shadow_atlas_size = 0
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_body.shader = Batch.shader("sprite", "", {"PART": 4})
	for map: String in Batch.Atlas.maps:
		_body.set_shader_parameter(map, Batch.Atlas.maps[map])
	var i := MultiMeshInstance3D.new()
	i.multimesh = mm
	i.material_override = _body
	i.custom_aabb = AABB(Vector3(-50, -10, -50), Vector3(400, 40, 400))
	add_child(i)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_eye.environment = env
	add_child(_eye)
	_eye.current = true


func _enter_tree() -> void:
	RenderingServer.frame_pre_draw.connect(_look)


func _exit_tree() -> void:
	RenderingServer.frame_pre_draw.disconnect(_look)


## Just before it is drawn, when everybody has moved and the camera too.
func _look() -> void:
	var cam := get_parent().get_viewport().get_camera_3d()
	if cam == null or not get_parent().is_visible_in_tree():
		render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_eye.global_transform = cam.global_transform
	_eye.fov = cam.fov
	_eye.near = cam.near
	_eye.far = cam.far
	_eye.h_offset = cam.h_offset
	_eye.v_offset = cam.v_offset
	var whole := get_parent().get_viewport().get_visible_rect().size
	var texel: float = maxf(1.0, cam.texel()) if cam.has_method("texel") else 2.0
	var want := Vector2i((whole / texel).ceil())
	if size != want:
		size = want
	var a := deg_to_rad(-cam.global_rotation_degrees.x)
	_body.set_shader_parameter("pix_sin", sin(a))
	_body.set_shader_parameter("pix_cos", cos(a))
