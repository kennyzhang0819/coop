extends CanvasLayer
## Look B: the 3D board seen by a second camera into a small picture on a grid that stands still in the world, then enlarged.

const PIXEL := 3 # of the screen to one of ours
const POSES := 10.0 # a second
const WAYS := 16 # a unit can face
const PITCH := 56.0
const LAYER := 1 << 19

var port := SubViewport.new()
var eye := Camera3D.new()
var texel := 0.05 # metres

var _show := TextureRect.new()
var _ink := ShaderMaterial.new()
var _due := 0.0
var _was := {} # materials as they were


func _init() -> void:
	layer = -1
	port.render_target_update_mode = SubViewport.UPDATE_DISABLED
	port.texture_mipmap_bias = 1.6 # calmer ground
	port.msaa_3d = Viewport.MSAA_DISABLED
	add_child(port)
	eye.projection = Camera3D.PROJECTION_ORTHOGONAL
	eye.near = 1.0
	eye.far = 140.0
	port.add_child(eye)
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	var m := MeshInstance3D.new()
	m.mesh = q
	_ink.shader = load("res://view/pixel3d/ink.gdshader")
	_ink.render_priority = -100
	m.material_override = _ink
	m.layers = LAYER
	m.position.z = -3.0
	m.extra_cull_margin = 16000.0
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	eye.add_child(m)
	_show.texture = port.get_texture()
	_show.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_show.stretch_mode = TextureRect.STRETCH_SCALE
	_show.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_show.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_show)


func use(on: bool, board: Node) -> void:
	visible = on
	port.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	board.get_viewport().disable_3d = on
	board.cam_c.cull_mask = 0xfffff & ~LAYER
	if on:
		eye.current = true
	else:
		for o: Dictionary in board.units.by_id.values():
			if o.play != null:
				o.play.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE


## Where on the land a point of the screen lies.
func pick(screen: Vector2, ground: RefCounted) -> Vector2:
	var p := (screen - _show.position) / PIXEL
	var o := eye.project_ray_origin(p)
	var d := eye.project_ray_normal(p)
	var t := (o.y - 12.0) / -d.y
	while t < 200.0:
		var q := o + d * t
		if q.y <= maxf(ground.height_at(Vector2(q.x, q.z)), ground.deep):
			return Vector2(q.x, q.z)
		t += 0.05
	return Vector2(o.x, o.z)


func step(board: Node, delta: float) -> void:
	if not visible:
		return
	var size := Vector2i(board.get_viewport().get_visible_rect().size)
	var small := size / PIXEL + Vector2i(3, 3)
	if port.size != small:
		port.size = small
		_show.size = Vector2(small * PIXEL)
	var cam: Camera3D = board.cam
	var tall: float = 2.0 * cam.dist * tan(deg_to_rad(cam.LENS / 2.0))
	texel = tall / (size.y / float(PIXEL))
	eye.size = texel * small.y
	# the camera moves by whole texels, and the picture by what is left
	var b := Basis(Vector3.RIGHT, deg_to_rad(-PITCH))
	var at := Vector3(cam.target.x, cam.height, cam.target.y)
	var x := at.dot(b.x)
	var y := at.dot(b.y)
	var on := Vector2(floorf(x / texel), floorf(y / texel))
	var left := Vector2(x / texel, y / texel) - on
	eye.global_transform = Transform3D(b, b.x * on.x * texel + b.y * on.y * texel + b.z * (at.dot(b.z) + 60.0))
	_show.position = (Vector2(size) - Vector2(small * PIXEL)) * 0.5 + Vector2(-left.x, left.y) * PIXEL
	_due += delta
	var turns := int(_due * POSES)
	_due -= turns / POSES
	for o: Dictionary in board.units.by_id.values():
		if o.play != null:
			o.play.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			if turns > 0:
				o.play.advance(turns / POSES)
		var n: Node3D = o.n
		if o.get("sprite") != null:
			continue
		n.rotation.y = roundf(n.rotation.y / TAU * WAYS) * TAU / WAYS
		var p := n.position
		p += b.x * (roundf(p.dot(b.x) / texel) * texel - p.dot(b.x))
		p += b.y * (roundf(p.dot(b.y) / texel) * texel - p.dot(b.y))
		n.position = p
	for m: Material in board.units._paints.values(): # hard edges of light
		if m.diffuse_mode != BaseMaterial3D.DIFFUSE_TOON:
			m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
			m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
			m.roughness = 0.15
