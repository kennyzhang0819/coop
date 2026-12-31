extends RefCounted
## One style of the demo. It has four pieces: land, units, effects and light; what it lacks comes from the plain look, and
## `missing` says so. board.gd calls: build() once a map, reset() for every new world, wake() when it is switched on or off,
## heard() after a tick, show_all() each frame. A new look is a file look_<name>.gd that extends this.

const Units := preload("res://view/units3d.gd")
const Fx := preload("res://view/fx3d.gd")
const Ground := preload("res://view/ground.gd")
const Light := preload("res://view/light3d.gd")
const Cam := preload("res://view/camera3d.gd")
const Roster := preload("res://view/demo/roster.gd")
const LIKE := {"yard": "trains", "foundry": "trains", "moor": "nights", "mesa": "bell"} # whose textures a new map takes until it has its own

var board: Node3D
var missing: Array[String] = [] # pieces of its own it does not have here
var broken: Array[String] = [] # what is there but does not work
var land := Node3D.new() # ground, cliffs, props and light
var bodies := Node3D.new() # units and effects
var ground: Ground
var env: Environment
var sun: DirectionalLight3D
var cam: Cam
var units: Node3D # units3d.gd, or what stands in for it
var fx: Fx
var tone := 1.0
var shade := Color.BLACK # past the edge of the map
var land_materials: Array[ShaderMaterial] = []
var materials: Array[ShaderMaterial] = []


func _init(b: Node3D) -> void:
	board = b


## False if this look cannot be shown at all.
func build() -> bool:
	return false


## Loads the models of all who may come, behind the loading picture.
func _warm(fine: bool) -> void:
	var arts := {}
	for k: String in Roster.everybody():
		arts[board.world.Defs.UNITS[k].art] = true
	Units.warm(arts.keys(), fine, func(what: String, part: float) -> void: board.tell(what, 0.85 + 0.12 * part))


func reset() -> void:
	for n in bodies.get_children():
		n.free()
	units = Units.new(ground)
	units.tone = tone
	bodies.add_child(units)
	fx = _effects().new(ground, units, cam)
	bodies.add_child(fx)
	materials = land_materials + units.materials + fx.materials


func _effects() -> GDScript:
	return Fx


func wake(on: bool) -> void:
	for n: Node3D in [land, bodies]:
		n.visible = on
		n.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
	if on:
		cam.environment = env
		cam.current = true


func heard(world: RefCounted) -> void:
	fx.take(world)


func show_all(world: RefCounted, part: float, reveal: bool, delta: float) -> void:
	units.show_all(world, part, reveal, delta)
	fx.bars.selected = board.play.select.has
	fx.bars.hold(board.bars_wanted(), false, delta)
	fx.show_all(world, part, reveal, delta)


## Somebody leaves without a death.
func forget(id: int) -> void:
	units.left[id] = true


## Lets the free camera look: `e` has target, span (metres of height in the picture), yaw and pitch in degrees.
func eye(_e: RefCounted) -> void:
	pass


## The game's own camera again.
func eye_off() -> void:
	pass


## The metres from the bottom of the picture to its top, at the place looked at.
func span() -> float:
	return 2.0 * cam.dist * tan(deg_to_rad(cam.fov / 2.0))


## `whole`: rather too much than too little of it.
func set_span(s: float, _whole := false) -> void:
	cam.want = clampf(s / (2.0 * tan(deg_to_rad(cam.LENS / 2.0))), cam.NEAR, cam.FURTHEST)
	cam.dist = cam.want
