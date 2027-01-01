extends SubViewport
## A commander alive on the screen before a game: his figure of art3d/people/, breathing, in the light and frame of tools/hud/people.gd, so
## that he stands exactly where his picture stood. One at a time, and none once the page is closed.

const Hd := preload("res://view/hd.gd")
const Dyes := preload("res://view/dyes.gd")
const DIR := "res://art3d/people/"
const TONE := 0.80 # as in tools/hud/people.gd
const SUN := Vector3(-0.60, 0.46, 0.66)
const LOOKS := 11.0 # seconds from one look about to the next

static var _white: ImageTexture

var who := "" # who stands there
var _n: Node3D
var _play: AnimationPlayer
var _dye := Color.BLACK
var _eye := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _idle := 0.0


func _init() -> void:
	own_world_3d = true
	transparent_bg = true
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	_eye.environment = env
	_eye.fov = 18.0
	add_child(_eye)
	add_child(_sun)
	var way := side()
	var mid := Vector3(0, 1.12, 0)
	_eye.look_at_from_position(mid + way * (2.36 / 2.0 / tan(deg_to_rad(9.0))), mid)
	_sun.look_at_from_position(sunward(), Vector3.ZERO)


## From where he is seen: a unit looks along +x, and one stands a little to his left.
static func side() -> Vector3:
	var turn := deg_to_rad(-20.0)
	return Vector3(1, 0, 0).rotated(Vector3.UP, turn).rotated(Vector3(0, 0, 1).rotated(Vector3.UP, turn), deg_to_rad(4))


## Where the light stands: at the upper left of who looks on.
static func sunward() -> Vector3:
	return (Basis.looking_at(-side()) * SUN).normalized()


static func has(name: String) -> bool:
	return FileAccess.file_exists(DIR + name + ".glb")


func show_him(name: String) -> void:
	if who == name and _dye == Dyes.owner(0):
		return
	away()
	who = name
	_dye = Dyes.owner(0)
	var was := [Hd.DIR, Hd.PAINTED_DIR]
	Hd.DIR = DIR
	Hd.PAINTED_DIR = DIR
	_n = Hd.make(name, _dye, TONE)
	Hd.DIR = was[0]
	Hd.PAINTED_DIR = was[1]
	if _n == null:
		who = ""
		return
	for i: MeshInstance3D in _n.find_children("*", "MeshInstance3D", true, false): # the bright edge, a third pass
		var ink: Material = i.get_surface_override_material(0).next_pass
		if ink.next_pass == null:
			ink.next_pass = ShaderMaterial.new()
			ink.next_pass.shader = load("res://view/shaders3d/people_rim.gdshader")
	add_child(_n)
	_play = _n.find_children("*", "AnimationPlayer", true, false)[0]
	_play.play("idle")
	_idle = 0.0
	render_target_update_mode = SubViewport.UPDATE_ALWAYS


## He answers when he is picked.
func answer() -> void:
	if _play != null and _play.has_animation("chosen"):
		_play.play("chosen", 0.15)


func away() -> void:
	if _n != null:
		_n.queue_free()
	_n = null
	_play = null
	who = ""
	render_target_update_mode = SubViewport.UPDATE_DISABLED


func step(delta: float, wide: Vector2i) -> void:
	if size != wide:
		size = wide
	if _play == null:
		return
	_idle += delta
	if not _play.is_playing():
		_play.play("idle", 0.3)
	elif _idle > LOOKS and _play.current_animation == "idle" and _play.has_animation("look"):
		_idle = 0.0
		_play.play("look", 0.3)


## What is painted takes its light from values all of the game shares: here the light of this page, for him and for the units of parade.gd,
## which are seen from the same side. The land is not drawn meanwhile, and its shade must not fall on them.
static func lights() -> void:
	if _white == null:
		var i := Image.create(1, 1, false, Image.FORMAT_L8)
		i.fill(Color.WHITE)
		_white = ImageTexture.create_from_image(i)
	RenderingServer.global_shader_parameter_set("paint_open_map", _white)
	RenderingServer.global_shader_parameter_set("paint_sun", sunward())
	RenderingServer.global_shader_parameter_set("paint_lit", Vector3(1.20, 1.08, 0.90))
	RenderingServer.global_shader_parameter_set("paint_shade", Vector3(0.335, 0.300, 0.345))
	RenderingServer.global_shader_parameter_set("paint_how", Vector4(0.07, 0.02, 0.60, 0))
