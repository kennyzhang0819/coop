extends RefCounted
## The pixel style of the board: sprites, lit, in a world of pixel textures. docs/art-pixel3d.md. `dress` builds it for a
## board, `leave` gives the board back its own camera and marks. The sim, the HUD and the controls do not know of it.

const Cache := preload("res://view/cache3d.gd")
const Land := preload("res://view/pixel3d/land.gd")
const Units := preload("res://view/pixel3d/units.gd")
const Fx := preload("res://view/pixel3d/fx.gd")
const Marks := preload("res://view/pixel3d/marks.gd")
const Cam := preload("res://view/pixel3d/camera.gd")
const Cam3 := preload("res://view/camera3d.gd")
const Marks3 := preload("res://view/marks3d.gd")
const Mood := preload("res://view/pixel3d/mood.gd")


static func dress(board: Node3D, look: Dictionary) -> void:
	board.terrain.splat = Cache.keep("pixel_splat", [board.ground.key, look.pads, look.worn, look.seed, "res://view/terrain3d.gd"], func() -> Dictionary:
		board.terrain._paint()
		return {"splat": board.terrain.splat}).splat
	var mood := Mood.new(board, look)
	var land := Land.new(board.ground, look, board.name_of, board.world.map, board.terrain.splat)
	board.land.add_child(land.node)
	board.scenery = null
	var g: RefCounted = board.ground
	var heights := ImageTexture.create_from_image(Image.create_from_data(g.w, g.h, false, Image.FORMAT_RF, g.walk.to_byte_array()))
	var units := Units.new(g, heights)
	board.units = units
	board.land.add_child(units)
	var cam := _camera(board, func() -> Cam3: return Cam.new(), true)
	board.fx = Fx.new(g, units, cam)
	board.land.add_child(board.fx)
	units.extra.append(func(b: RefCounted) -> void: land.draw(b, cam.target, cam.wide() * 20.0, Time.get_ticks_msec() / 1000.0))
	board.fogged = land.materials + units.materials + board.fx.materials
	board.land.add_child(mood)
	mood.start(land, cam)
	board.lift_fog(look)
	cam.ground = g
	if cam.zoom == 0.0:
		cam.nearest()
	cam.look_at_place(cam.target if cam.target != Vector2.ZERO else look.pads[0])
	if board.play.marks.get_script() != Marks:
		board.play.restyle(Marks.new(board.play))
	board.play.marks.lay(board)
	mood.tell()


static func leave(board: Node3D) -> void:
	_camera(board, func() -> Cam3: return Cam3.new(), false)
	if board.play.marks.get_script() == Marks:
		board.play.restyle(Marks3.new(board.play))


static func _camera(board: Node3D, make: Callable, mine: bool) -> Camera3D:
	if (board.cam is Cam) == mine:
		return board.cam
	var was: Cam3 = board.cam
	var cam: Cam3 = make.call()
	cam.target = was.target
	board.cam = cam
	board.add_child(cam)
	cam.set_process(was.is_processing())
	cam.current = true
	was.queue_free()
	return cam
