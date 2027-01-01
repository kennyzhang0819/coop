extends MultiMeshInstance3D
## Many of one small thing in one draw call. `ring` pools are written once per thing and moved by their shader from the
## time it was born, round and round, so nothing has to be put away; `held` pools are filled anew each frame.
## The four columns of the transform are not a transform but numbers for the shader: see view/shaders3d/fx_*.gdshader.

const EVERYWHERE := AABB(Vector3(-60, -20, -60), Vector3(420, 80, 420))

var cap := 0
var at := 0 # next to write
var held := false
var mat: ShaderMaterial
var ever := 0 # how many were put in since the start
var ends := 0.0 # when the last of a ring is over
var trails := false ## `more` is (from, to, life after that, seed)
static var lately := 0 # ring things of all pools since the last frame, for whoever thins them out
var dropped := 0 # held things that found no room


func _init(mesh: Mesh, shader: String, many: int, each_frame := false, order := 0) -> void:
	cap = many
	held = each_frame
	mat = ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/%s.gdshader" % shader)
	mat.render_priority = order
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.custom_aabb = EVERYWHERE
	multimesh.mesh = mesh
	multimesh.instance_count = many
	multimesh.visible_instance_count = 0
	custom_aabb = EVERYWHERE
	material_override = mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visible = false


## `more` for a ring is (born, life, shape, seed).
func put(t: Transform3D, more: Color, tint: Color) -> void:
	if at >= cap:
		if held:
			dropped += 1
			return
		at = 0
	multimesh.set_instance_transform(at, t)
	multimesh.set_instance_custom_data(at, more)
	multimesh.set_instance_color(at, tint)
	at += 1
	ever += 1
	if not held:
		lately += 1
		ends = maxf(ends, more.g + more.b if trails else more.r + more.g)
		if at > multimesh.visible_instance_count:
			multimesh.visible_instance_count = at


## Before a frame's things are put in.
func start() -> void:
	at = 0
	dropped = 0


## Once a frame: shows what there is, and costs nothing when there is nothing.
func show_now(now: float) -> void:
	if held:
		multimesh.visible_instance_count = at
		visible = at > 0
	else:
		visible = now < ends
		if not visible and at > 0:
			at = 0
			multimesh.visible_instance_count = 0
	if not visible:
		return
	mat.set_shader_parameter("now", now)
