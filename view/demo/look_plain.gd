extends "res://view/demo/look.gd"
## The sandbox as it is on main.

const Looks := preload("res://view/looks3d.gd")
const EyeCam := preload("res://view/demo/eye_cam.gd")

var terrain: RefCounted
var tiles := "" # whose textures it has
var look := {}
var _game: Cam
var _eye := EyeCam.new()


func build() -> bool:
	_land()
	_cams()
	return true


func _land() -> void:
	var name: String = board.name_of
	tiles = name if Looks.ALL.has(name) else LIKE.get(name, "trains")
	if tiles != name:
		missing.append("land")
	look = Looks.ALL[tiles].duplicate()
	if tiles != name:
		look["sunk"] = board.world.map.get("sunk", [])
	board.land = land
	board.lay(tiles, look)
	ground = board.ground
	terrain = board.terrain
	land_materials.assign(board.fogged)
	var light := Light.new(look)
	env = light.env
	sun = light.sun
	land.add_child(light)
	shade = look.void
	tone = look.units


func _cams() -> void:
	_game = board.game_cam
	cam = _game
	_eye.ground = ground
	_eye.set_process(false)
	_eye.set_process_unhandled_input(false)
	bodies.get_parent().add_child(_eye)


func wake(on: bool) -> void:
	super(on)
	if on:
		_game.ground = ground
		Units.hd = false
		if is_instance_valid(sun):
			Light.Quality.apply(board.get_viewport(), env, sun)


func eye(e: RefCounted) -> void:
	_eye.take(e)
	_swap(_eye)


func eye_off() -> void:
	_swap(_game)


func _swap(c: Cam) -> void:
	if cam != c:
		cam = c
		cam.environment = env
		cam.current = true
		fx.cam = c
