extends Node3D
## The sandbox: the land, who stands on it, and one who plays (play3d.gd, docs/controls.md).
## godot --path . -- map=nights me=shepherd ally=gardener ore=5000 oil=5000. stress=200 is a battle that never ends.
## Ctrl+Shift with F1 F2 F3 changes the map, F4 takes the fog away, F5 shows what a frame costs. See docs/3d.md.

const World := preload("res://sim/world.gd")
const Ground := preload("res://view/ground.gd")
const Terrain := preload("res://view/terrain3d.gd")
const Scenery := preload("res://view/scenery.gd")
const Units := preload("res://view/units3d.gd")
const Cam := preload("res://view/camera3d.gd")
const Light := preload("res://view/light3d.gd")
const FogLayer := preload("res://view/fog_layer3d.gd")
const Fog := preload("res://view/fog3d.gd")
const Loading := preload("res://view/loading3d.gd")
const Roads := preload("res://view/roads3d.gd")
const Stress := preload("res://view/stress.gd")
const Fx := preload("res://view/fx3d.gd")
const FxHd := preload("res://view/fx_hd.gd")
const Looks := preload("res://view/looks3d.gd")
const Clock := preload("res://view/clock.gd")
const Pixel := preload("res://view/pixel3d/style.gd")
const Play := preload("res://view/play3d.gd")
const Dresser := preload("res://view/hd/dresser.gd")
const LAYERS: Array[String] = ["low", "high", "patch", "pad", "rock"]
const LOOK := 6.0 * World.DT # seconds between two looks of the sim

var name_of := "trains"
var world: World
var ground: Ground
var terrain: Terrain
var scenery: Scenery
var units: Node3D # units3d.gd, or units.gd of the pixel style
var dresser: Dresser # with hd=1 on a map that has a plan in data/land/; then terrain and scenery are null
var fx: Fx
var cam := Cam.new()
var clock := Clock.new()
var reveal := false
var land: Node3D
var fogged: Array[ShaderMaterial] = []
var cost := Label.new()
var stress: Stress
var play: Play
var pixel := false # the other style, view/pixel3d/style.gd: `style=pixel`, Ctrl+Shift+F6
var setup := {"me": "marshal", "ally": "gardener", "ore": "150", "oil": "0"} # from the command line

var _fog: Array[ImageTexture] = []
var _fog_layer: FogLayer
var _fog_at := 0.0:
	set(v):
		_fog_at = v
		if is_instance_valid(_fog_layer):
			_fog_layer.fade(v)
var _fog_tick := -1


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("map="):
			name_of = a.substr(4)
		elif a == "style=pixel":
			pixel = true
		elif a == "hd=1":
			Units.hd = true
		elif a == "paint=1": # beside hd=1
			Units.Hd.painted = true
		elif setup.has(a.get_slice("=", 0)) and "=" in a:
			setup[a.get_slice("=", 0)] = a.get_slice("=", 1)
	Light.Quality.from_args()
	add_child(cam)
	cost.position = Vector2(12, 8)
	cost.visible = false
	add_child(cost)
	play = Play.new(self)
	add_child(play)
	clock.heard = _heard
	open(name_of)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("stress="):
			stress = Stress.new(self, int(a.substr(7)))
			add_child(stress)
			play.show_all(false)


## Whether something is pressed besides Alt: then it is a ping or a power.
static func _with_alt() -> bool:
	if Input.get_mouse_button_mask() != 0:
		return true
	return [KEY_Q, KEY_W, KEY_E, KEY_R].any(func(k: Key) -> bool: return Input.is_physical_key_pressed(k))


## After every tick.
func _heard() -> void:
	if is_instance_valid(fx): # none while a new map is laid out
		fx.take(world)
	play.heard()


func open(name: String) -> void:
	name_of = name
	cam.target = Vector2.ZERO
	world = World.new()
	world.begin({"mission": name, "commanders": [setup.me, setup.ally], "seed": 1, "ore": float(setup.ore), "oil": float(setup.oil)})
	clock.take(world)
	dress()
	play.begin()
	if stress != null:
		stress.begin()


## Builds all that shows the world as it is now, in the style that is on.
func dress() -> void:
	var name := name_of
	if land != null:
		land.free()
	land = Node3D.new()
	add_child(land)
	var look: Dictionary = Looks.ALL[name].duplicate()
	terrain = null
	scenery = null
	dresser = null
	if pixel:
		lay(name, look, true)
		Pixel.dress(self, look)
	elif Units.hd and Dresser.has(name):
		_open_hd(name, look)
	else:
		lay(name, look)
		_people(look, fogged)
		land.add_child(Light.new(look))
		_start(look)


## Ground, cliffs, props and what is below them, into `land`, with the textures of `name`; `bare`: only the heights.
func lay(name: String, look: Dictionary, bare := false) -> void:
	var wears: String = look.get("skin", name)
	look["sunk"] = Looks.sunk(look, world.map)
	var wait := Loading.over(self, look.get("title", name.capitalize()), world.map, look)
	look["pads"] = (world.map.starts + world.map.expands).map(func(q: Array) -> Vector2: return Vector2(q[0], q[1]))
	look["worn"] = world.map.ore.map(func(q: Array) -> Vector3: return Vector3(q[0], q[1], 2.6)) + world.map.vents.map(func(q: Array) -> Vector3: return Vector3(q[0], q[1], 3.4))
	for t: Array in world.map.get("tracks", []):
		for x in range(-14, ground_width() + 14):
			look.worn.append(Vector3(x, t[0][1], 3.4))
	look.worn.append_array(Roads.of(world))
	wait.say("Land", 0.1)
	look["relief"] = ImageTexture.create_from_image(_image("water_n"))
	ground = Ground.new(world.map, look)
	terrain = Terrain.new(ground, look)
	wait.say("Cliffs", 0.4)
	if bare:
		wait.done()
		return
	var skins: Array[Image] = []
	var bumps: Array[Image] = []
	for l in LAYERS:
		skins.append(_image("%s_%s" % [wears, l]))
		bumps.append(_image("%s_%s_n" % [wears, l]))
	var skin := Texture2DArray.new()
	skin.create_from_images(skins)
	var bump := Texture2DArray.new()
	bump.create_from_images(bumps)
	var wall := ImageTexture.create_from_image(_image(wears + "_wall"))
	terrain.build(skin, bump, wall, ImageTexture.create_from_image(_image(wears + "_wall_n")))
	land.add_child(terrain.node)
	wait.say("Scenery", 0.75)
	scenery = Scenery.new(ground, look, wears, world.map, wall)
	land.add_child(scenery.node)
	fogged = terrain.materials + scenery.materials
	_below(look, wears)
	wait.done()


## The land of view/hd/, which brings its own light, water and mist.
func _open_hd(name: String, look: Dictionary) -> void:
	var wait := Loading.over(self, look.get("title", name.capitalize()), world.map, look)
	dresser = Dresser.of(world.map, name, look, wait.say)
	ground = dresser.ground
	land.add_child(dresser.node)
	wait.say("Units", 0.9)
	_people(dresser.look, dresser.materials)
	units.dresser = dresser
	_start(dresser.look)
	wait.done()


func _people(look: Dictionary, of_land: Array[ShaderMaterial]) -> void:
	units = Units.new(ground)
	units.tone = look.units
	land.add_child(units)
	Pixel.leave(self)
	fx = (FxHd if Units.hd else Fx).new(ground, units, cam)
	land.add_child(fx)
	fogged = of_land + units.materials + fx.materials


func _start(look: Dictionary) -> void:
	_fog.clear()
	for i in 2:
		_fog.append(ImageTexture.create_from_image(_fog_image()))
	for m in fogged:
		m.set_shader_parameter("land", Vector2(ground.size))
		m.set_shader_parameter("void_col", look.void)
	_set_fog()
	cam.ground = ground
	cam.look_at_place(cam.target if cam.target != Vector2.ZERO else look.pads[0])


func ground_width() -> int:
	return int(world.map.size[0])


static func _image(name: String) -> Image:
	var i := Image.new()
	var err := i.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://art3d/ground/%s.webp" % name))
	assert(err == OK, "no texture " + name)
	i.convert(Image.FORMAT_RGBA8)
	i.generate_mipmaps()
	return i


## Water, or haze at the bottom of a chasm.
func _below(look: Dictionary, name: String) -> void:
	var m := ShaderMaterial.new()
	var wet := look.has("water")
	m.shader = load("res://view/shaders3d/%s.gdshader" % ("water" if wet else "abyss"))
	m.set_shader_parameter("waves", ImageTexture.create_from_image(_image("water_n" if wet else name + "_rock")))
	if wet:
		var n := ground.w * ground.h
		var b := PackedByteArray()
		b.resize(n)
		for i in n:
			b[i] = int(clampf(-ground.rim[i] / 3.0, 0.0, 1.0) * 255.0)
		m.set_shader_parameter("shore", ImageTexture.create_from_image(Image.create_from_data(ground.w, ground.h, false, Image.FORMAT_L8, b)))
		m.set_shader_parameter("splat_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
		m.set_shader_parameter("splat_size", Vector2(ground.w, ground.h) * Ground.STEP)
	else:
		m.set_shader_parameter("haze", look.void.lightened(0.16))
	var p := PlaneMesh.new()
	p.size = Vector2(ground.size) + Vector2.ONE * Ground.PAD * 2.0
	var i := MeshInstance3D.new()
	i.mesh = p
	i.material_override = m
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.position = Vector3(ground.size.x / 2.0, look.water if wet else ground.deep + 1.0, ground.size.y / 2.0)
	land.add_child(i)
	fogged.append(m)


func _fog_image() -> Image:
	return Fog.image(world, reveal)


func _set_fog() -> void:
	if not is_instance_valid(_fog_layer) or _fog_layer.size != world.size * FogLayer.FINE:
		if is_instance_valid(_fog_layer):
			_fog_layer.free()
		_fog_layer = FogLayer.new(world.size)
		add_child(_fog_layer)
	_fog_layer.show_two(_fog[0], _fog[1])
	var t := _fog_layer.get_texture()
	for m in fogged:
		m.set_shader_parameter("fog_now", t)


func look_now() -> void:
	_fog_tick = world.tick
	_fog.reverse()
	_fog[1].update(_fog_image())
	_fog_layer.show_two(_fog[0], _fog[1])
	_fog_at = 0.0


func _process(delta: float) -> void:
	var ticks := clock.advance(delta, play.paused)
	var t1 := Time.get_ticks_usec()
	if world.tick / 6 != _fog_tick / 6:
		look_now()
	_fog_at = minf(1.0, _fog_at + delta / LOOK)
	units.show_all(world, clock.part(), reveal, delta)
	fx.bars.selected = play.select.has
	fx.bars.hold(Input.is_key_pressed(KEY_ALT), Input.is_anything_pressed() and _with_alt(), delta)
	fx.show_all(world, clock.part(), reveal, 0.0 if play.paused else delta)
	if stress != null:
		stress.note(delta, clock.cost, ticks, (Time.get_ticks_usec() - t1) / 1000.0)
	if cost.visible:
		var v := get_viewport().get_viewport_rid()
		cost.text = "%d fps   %d draws   %d thousand triangles" % [Engine.get_frames_per_second(), draws(v), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000]


static func draws(v: RID) -> int:
	return RenderingServer.viewport_get_render_info(v, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME) + RenderingServer.viewport_get_render_info(v, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)


func debug_key(code: int) -> void:
	match code:
		KEY_F1:
			open("trains")
		KEY_F2:
			open("nights")
		KEY_F3:
			open("bell")
		KEY_F4:
			reveal = not reveal
			look_now()
		KEY_F5:
			cost.visible = not cost.visible
		KEY_F6:
			pixel = not pixel
			dress()
