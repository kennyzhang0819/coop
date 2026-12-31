extends SubViewport
## The fog of war as every shader reads it: smoothed and faded between two looks of the sim, once a frame and small, so that each of
## them needs one read (fog.gdshaderinc) where it took eight. Give `get_texture()` as `fog_now`.

const FINE := 2 # texels a cell

var _paint := ShaderMaterial.new()


func _init(cells: Vector2i) -> void:
	size = cells * FINE
	disable_3d = true
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
	_paint.shader = load("res://view/shaders3d/fog_layer.gdshader")
	_paint.set_shader_parameter("cells", Vector2(cells))
	var r := ColorRect.new()
	r.size = Vector2(size)
	r.material = _paint
	add_child(r)


func show_two(was: Texture2D, now: Texture2D) -> void:
	_paint.set_shader_parameter("fog_was", was)
	_paint.set_shader_parameter("fog_next", now)


func fade(part: float) -> void:
	_paint.set_shader_parameter("part", part)
