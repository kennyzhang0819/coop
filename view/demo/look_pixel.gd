extends "res://view/demo/look.gd"
## Our sprites, lit, in a world of pixels: view/pixel3d/, docs/art-pixel3d.md.

const Mood := preload("res://view/pixel3d/mood.gd")
const PixelLand := preload("res://view/pixel3d/land.gd")
const PixelUnits := preload("res://view/pixel3d/units.gd")
const PixelFx := preload("res://view/pixel3d/fx.gd")
const PixelMarks := preload("res://view/pixel3d/marks.gd")
const PixelCam := preload("res://view/pixel3d/camera.gd")
const Marks := preload("res://view/marks3d.gd")

var name_of := "" # whose textures it has; this and the next two are for mood.gd
var play: Node
var fogged: Array[ShaderMaterial] = []
var _cam := PixelCam.new()
var _heights: ImageTexture
var _own: PixelLand
var _mood: Mood
var _free := false


func build() -> bool:
	var plain: RefCounted = board.look_of("plain")
	var name: String = board.name_of
	name_of = name if PixelLand.KINDS.has(name) and Mood.MOODS.has(name) and FileAccess.file_exists("res://art3d/pixel3d/%s.webp" % name) else LIKE.get(name, "trains")
	if name_of != name:
		missing.append("land")
	play = board.play
	ground = plain.ground
	shade = plain.shade
	board.tell("Pixel land", 0.65)
	_own = PixelLand.new(ground, plain.look, name_of, board.world.map, plain.terrain.splat)
	land.add_child(_own.node)
	land_materials.assign(_own.materials)
	fogged = land_materials # the mist adds itself
	_heights = ImageTexture.create_from_image(Image.create_from_data(ground.w, ground.h, false, Image.FORMAT_RF, ground.walk.to_byte_array()))
	cam = _cam
	cam.ground = ground
	cam.set_process(false)
	bodies.get_parent().add_child(cam)
	_cam.nearest()
	board.tell("Light and mist", 0.95)
	_mood = Mood.new(self, plain.look)
	land.add_child(_mood)
	_mood.start(_own, _cam)
	env = _mood.env
	return true


func reset() -> void:
	for n in bodies.get_children():
		n.free()
	units = PixelUnits.new(ground, _heights)
	bodies.add_child(units)
	units.covered = _own.covered
	fx = PixelFx.new(ground, units, _cam)
	bodies.add_child(fx)
	units.extra.append(func(b: RefCounted) -> void: _own.draw(b, _cam.target, _cam.wide() * 20.0, Time.get_ticks_msec() / 1000.0))
	materials = land_materials + units.materials + fx.materials
	fogged = materials
	_mood.tell()


func wake(on: bool) -> void:
	super(on)
	var mine: bool = play.marks.get_script() == PixelMarks
	if on:
		if not mine:
			play.restyle(PixelMarks.new(play))
		play.marks.lay(self)
		_mood.tell()
	elif mine:
		play.restyle(Marks.new(play))


## Sprites have no back to walk round to: no yaw.
func eye(e: RefCounted) -> void:
	_free = true
	_cam.loose = true
	_cam.target = e.target
	_cam.height = e.height
	_cam.pitch = clampf(e.pitch, 30.0, 75.0)
	_cam.dist = e.span / (2.0 * tan(deg_to_rad(_cam.lens / 2.0)))
	_cam.want = _cam.dist
	_cam._place()


func eye_off() -> void:
	if _free:
		_free = false
		_cam.loose = false
		_cam.pitch = 48.0
		_cam.nearest()
		_cam._place()


## Whole pixels a texel, whichever is nearest.
func set_span(s: float, whole := false) -> void:
	var z := _cam.high() * _cam.T / s
	_cam.set_zoom(clampf(floorf(z + 0.12) if whole else roundf(z), 1.0, 8.0))
	_cam.dist = _cam.want
