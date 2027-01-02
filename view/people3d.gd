extends SubViewport
## A commander, alive: the models of art3d/people/ with their own camera and light, on see-through ground. Put it under a SubViewportContainer
## or draw get_texture(). `chosen()` plays his gesture, then he goes on breathing. The pictures in art/hud/people/ are taken from it
## (tools/hud/people.gd).

const Hd := preload("res://view/hd.gd")
const RIM := preload("res://view/shaders3d/people_rim.gdshader")
const WHOLE := [1.12, 2.36] # the height looked at, and how much is seen from top to bottom, in cells
const HEAD := [1.72, 1.20]
const SUN := Vector3(-0.60, 0.46, 0.66) # seen from the camera: from the viewer's upper left
const LIT := Vector3(1.28, 1.15, 0.96)
const SHADE := Vector3(0.44, 0.39, 0.42)
const TONE := 0.80 # units are painted a step louder than the land; a page has none

static var _shaders := {}

var folder := "res://art3d/people/"
var yaw := 20.0
var body: Node3D
var play: AnimationPlayer
var eye := Camera3D.new()
var _paint: ShaderMaterial


func _init() -> void:
	own_world_3d = true
	transparent_bg = true
	msaa_3d = Viewport.MSAA_4X
	size = Vector2i(550, 700)
	eye.fov = 18.0
	add_child(eye)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	eye.environment = env
	look(WHOLE)
	var sun := DirectionalLight3D.new() # throws no shadow: a mane or a brim would lay a hard one across the face
	sun.look_at_from_position(_way(), Vector3.ZERO)
	add_child(sun)


## Who stands there; false if there is no such model.
func show_one(name: String, owner: Color) -> bool:
	if body != null:
		body.queue_free()
		body = null
	var was := Hd.drafts
	Hd.drafts = folder
	var m := Hd.make(name, owner, TONE)
	Hd.drafts = was
	if m == null:
		return false
	body = m
	play = m.find_children("*", "AnimationPlayer", true, false)[0]
	play.deterministic = true
	var mesh: MeshInstance3D = m.find_children("*", "MeshInstance3D", true, false)[0]
	_paint = mesh.get_surface_override_material(0).duplicate()
	_paint.next_pass = _paint.next_pass.duplicate()
	mesh.set_surface_override_material(0, _paint)
	for p: ShaderMaterial in [_paint, _paint.next_pass]:
		p.shader = _own(p.shader)
		p.set_shader_parameter("paint_sun", _way())
		p.set_shader_parameter("paint_lit", LIT)
		p.set_shader_parameter("paint_shade", SHADE)
		p.set_shader_parameter("paint_how", Vector4(0.07, 0.02, 0.60, 0))
		p.set_shader_parameter("paint_open_box", Vector4(0, 0, 1, 1))
	_paint.next_pass.next_pass = ShaderMaterial.new()
	_paint.next_pass.next_pass.shader = RIM
	add_child(m)
	play.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
	play.play("idle")
	return true


func chosen() -> void:
	play.play("chosen", 0.15)
	play.queue("idle")


func dye(c: Color) -> void:
	_paint.set_shader_parameter("owner", c)
	_paint.next_pass.set_shader_parameter("owner", c)


func look(cut: Array) -> void:
	var far: float = cut[1] / 2.0 / tan(deg_to_rad(eye.fov / 2.0))
	var at := Vector3(0, cut[0], 0)
	var turn := deg_to_rad(-yaw)
	var way := Vector3(1, 0, 0).rotated(Vector3.UP, turn).rotated(Vector3(0, 0, 1).rotated(Vector3.UP, turn), deg_to_rad(4)) # a unit looks along +x
	eye.look_at_from_position(at + way * far, at)


func _way() -> Vector3:
	return (eye.basis * SUN).normalized()


## The units' shader with a light of its own: theirs is the map's, for all that is painted at once.
static func _own(s: Shader) -> Shader:
	if s.resource_path == "":
		return s
	if not _shaders.has(s.resource_path):
		var light := FileAccess.get_file_as_string("res://view/shaders3d/painted_light.gdshaderinc").replace("global uniform", "uniform")
		var mine := Shader.new()
		mine.code = _rooted(s.code.replace("#include \"painted_light.gdshaderinc\"", light))
		_shaders[s.resource_path] = mine
	return _shaders[s.resource_path]


## A shader made of text has no folder: what it includes needs the whole path, or it does not compile and he stands there grey.
static func _rooted(code: String) -> String:
	return code.replace("#include \"", "#include \"res://view/shaders3d/").replace("res://view/shaders3d/res://", "res://")
