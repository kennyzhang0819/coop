extends SubViewport
## A commander, alive: the models of art3d/people/ with their own camera and light, on see-through ground. Put it under a SubViewportContainer
## or draw get_texture(). `chosen()` plays his gesture, then he goes on breathing. The pictures in art/hud/people/ are taken from it
## (tools/hud/people.gd). Who is no person brings a `page` in his .json: how he is looked at, his light, and lamps that burn as
## strongly as his bone `ember` is large (the Long Hunger). docs/painted.md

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
var seen := {} # his `page`
var _paint: ShaderMaterial
var _sun := DirectionalLight3D.new()
var _bones: Skeleton3D
var _ember := -1
var _lamps: Array[OmniLight3D] = []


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
	_sun.look_at_from_position(_way(), Vector3.ZERO) # throws no shadow: a mane or a brim would lay a hard one across the face
	add_child(_sun)


## What his .json says of how he is shown; empty for people.
static func page(name: String, from := "res://art3d/people/") -> Dictionary:
	var path := from + name + ".json"
	return JSON.parse_string(FileAccess.get_file_as_string(path)).get("page", {}) if FileAccess.file_exists(path) else {}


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
	seen = page(name, folder)
	_ember = -1
	_lamps.clear()
	if seen.has("eye"):
		yaw = seen.eye[0]
		eye.fov = seen.eye[2]
		look(seen.whole)
		_sun.look_at_from_position(_way(), Vector3.ZERO)
	play = m.find_children("*", "AnimationPlayer", true, false)[0]
	play.deterministic = true
	var mesh: MeshInstance3D = m.find_children("*", "MeshInstance3D", true, false)[0]
	_paint = mesh.get_surface_override_material(0).duplicate()
	_paint.next_pass = _paint.next_pass.duplicate()
	mesh.set_surface_override_material(0, _paint)
	for p: ShaderMaterial in [_paint, _paint.next_pass]:
		p.shader = _own(p.shader)
		p.set_shader_parameter("paint_sun", _way())
		p.set_shader_parameter("paint_lit", _three(seen.lit) if seen.has("lit") else LIT)
		p.set_shader_parameter("paint_shade", _three(seen.shade) if seen.has("shade") else SHADE)
		p.set_shader_parameter("paint_how", Vector4(0.07, seen.get("floor", 0.02), 0.60, 0))
		p.set_shader_parameter("paint_open_box", Vector4(0, 0, 1, 1))
	_paint.next_pass.next_pass = ShaderMaterial.new()
	_paint.next_pass.next_pass.shader = RIM
	add_child(m)
	if seen.has("rim"):
		_paint.next_pass.next_pass.set_shader_parameter("color", Color(seen.rim))
		_paint.next_pass.next_pass.set_shader_parameter("gloss", seen.gloss)
		_paint.next_pass.next_pass.set_shader_parameter("both", 0.7)
	if seen.has("lamps"):
		_light_up(m)
	play.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
	play.play("idle")
	return true


## Lamps in the model's own measure, [x, y, z, how far, how strong]; they hang on his bone `body`.
func _light_up(m: Node3D) -> void:
	_bones = m.find_children("*", "Skeleton3D", true, false)[0]
	_ember = _bones.find_bone("ember")
	var hold := BoneAttachment3D.new()
	hold.bone_name = "body"
	_bones.add_child(hold)
	var still := _bones.get_bone_global_rest(_bones.find_bone("body")).affine_inverse()
	for l: Array in seen.lamps:
		var o := OmniLight3D.new()
		o.position = still * Vector3(l[0], l[2], -l[1])
		o.omni_range = l[3]
		o.light_color = Color(seen.light)
		o.set_meta("full", float(l[4]))
		hold.add_child(o)
		_lamps.append(o)


func _process(_delta: float) -> void:
	if _ember < 0:
		return
	var much := _bones.get_bone_pose_scale(_ember).x
	for o in _lamps:
		o.light_energy = o.get_meta("full") * much
	_paint.set_shader_parameter("glow", 0.95 + 0.30 * (much - 1.0))


static func _three(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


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
	var way := Vector3(1, 0, 0).rotated(Vector3.UP, turn).rotated(Vector3(0, 0, 1).rotated(Vector3.UP, turn), deg_to_rad(seen.eye[1] if seen.has("eye") else 4.0)) # a unit looks along +x
	eye.look_at_from_position(at + way * far, at)


func _way() -> Vector3:
	return (eye.basis * (_three(seen.sun) if seen.has("sun") else SUN)).normalized()


## The units' shader with a light of its own: theirs is the map's, for all that is painted at once.
static func _own(s: Shader) -> Shader:
	if s.resource_path == "":
		return s
	if not _shaders.has(s.resource_path):
		var light := FileAccess.get_file_as_string("res://view/shaders3d/painted_light.gdshaderinc").replace("global uniform", "uniform").replace("#include \"colour", "#include \"res://view/shaders3d/colour") # code without a path finds nothing beside it
		var mine := Shader.new()
		mine.code = _rooted(s.code.replace("#include \"painted_light.gdshaderinc\"", light))
		_shaders[s.resource_path] = mine
	return _shaders[s.resource_path]


## A shader made of text has no folder: what it includes needs the whole path, or it does not compile and he stands there grey.
static func _rooted(code: String) -> String:
	return code.replace("#include \"", "#include \"res://view/shaders3d/").replace("res://view/shaders3d/res://", "res://")
