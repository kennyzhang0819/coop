extends Node
## Draws the tops of the land once, from above, a pixel a texel, so that land.gdshader only has to look them up. Until that is
## done, without a screen, and at another angle of the camera it works them out itself.

const Ground := preload("res://view/ground.gd")
const T := 1.0 / 24.0

var _face: ShaderMaterial
var _meshes: Array
var _size: Vector2 # metres


func _init(face: ShaderMaterial, meshes: Array, size: Vector2) -> void:
	_face = face
	_meshes = meshes
	_size = size


func _ready() -> void:
	if DisplayServer.get_name() == "headless" or "bake=0" in OS.get_cmdline_user_args():
		return
	await get_tree().process_frame # until the camera has told its angle
	var pix_sin: Variant = _face.get_shader_parameter("pix_sin")
	if pix_sin == null:
		return
	var texel := Vector2(T, T / float(pix_sin))
	var from := (-Vector2.ONE * Ground.PAD / texel).floor()
	var many := Vector2i((_size / texel).ceil()) + Vector2i.ONE * 2
	var seen := _face.shader.code.replace("render_mode specular_disabled;", "render_mode unshaded, cull_disabled;")
	var at := seen.find("void fragment() {")
	var m: ShaderMaterial = _face.duplicate()
	m.shader = Shader.new()
	m.shader.code = seen.substr(0, at).replace("#include \"", "#include \"res://view/pixel3d/") + "void fragment() {\n	if (kind.z > 0.5) {\n		discard;\n	}\n	ALBEDO = top(floor(at.xz / vec2(T, T / pix_sin)));\n}\n"
	var v := SubViewport.new()
	v.size = many
	v.own_world_3d = true
	v.world_3d = World3D.new()
	v.render_target_update_mode = SubViewport.UPDATE_ONCE
	v.msaa_3d = Viewport.MSAA_DISABLED
	v.positional_shadow_atlas_size = 0
	add_child(v)
	for mesh: ArrayMesh in _meshes:
		var i := MeshInstance3D.new()
		i.mesh = mesh
		i.material_override = m
		v.add_child(i)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var cam := Camera3D.new()
	cam.environment = env
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.size = many.x * texel.x
	cam.near = 1.0
	cam.far = 80.0
	v.add_child(cam)
	var mid := (from + Vector2(many) / 2.0) * texel
	# squeezed, so that a texel, longer than wide, is a square pixel
	cam.transform = Transform3D(Basis(Vector3.RIGHT, -PI / 2.0), Vector3(mid.x, 40.0, mid.y))
	cam.scale = Vector3(1, 1, 1)
	for i: Node in v.get_children():
		if i is MeshInstance3D:
			i.scale.z = texel.x / texel.y
			i.position.z = mid.y * (1.0 - texel.x / texel.y)
	cam.current = true
	await RenderingServer.frame_post_draw
	var img := v.get_texture().get_image()
	v.queue_free()
	if img == null or img.is_empty():
		return
	img.convert(Image.FORMAT_RGBA8)
	_face.set_shader_parameter("baked", ImageTexture.create_from_image(img))
	_face.set_shader_parameter("baked_from", from)
	_face.set_shader_parameter("baked_sin", pix_sin)
