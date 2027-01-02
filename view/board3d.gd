extends Node3D
## The sandbox: the land, who stands on it, and one who plays (play3d.gd, docs/controls.md).
## godot --path . -- mission=freight difficulty=normal me=shepherd plays a mission (data/missions/).
## godot --path . -- map=mesa me=shepherd ally=gardener ore=5000 oil=5000. stress=200 is a battle that never ends.
## Ctrl+Shift with F1 to F3 and F6 to F8 changes the map, F4 takes the fog away, F5 shows what a frame costs. See docs/3d.md.

const World := preload("res://sim/world.gd")
const Ground := preload("res://view/ground.gd")
const Terrain := preload("res://view/terrain3d.gd")
const Scenery := preload("res://view/scenery.gd")
const Units := preload("res://view/units3d.gd")
const Cam := preload("res://view/camera3d.gd")
const Light := preload("res://view/light3d.gd")
const Settings := preload("res://view/settings.gd")
const Profile := preload("res://view/profile.gd")
const FogLayer := preload("res://view/fog_layer3d.gd")
const Fog := preload("res://view/fog3d.gd")
const Loading := preload("res://view/loading3d.gd")
const Roads := preload("res://view/roads3d.gd")
const Stress := preload("res://view/stress.gd")
const Fx := preload("res://view/fx_hd.gd")
const Looks := preload("res://view/looks3d.gd")
const Clock := preload("res://view/clock.gd")
const Play := preload("res://view/play3d.gd")
const Dresser := preload("res://view/hd/dresser.gd")
const MAPS: Array[String] = ["moor", "foundry", "mesa", "trains", "nights", "bell", "foundry_push", "moor_push", "mesa_push", "last_gate"] # _push: to be tried beside the painted ones, tools/maps_push.py
const LAYERS: Array[String] = ["low", "high", "patch", "pad", "rock"]
const LOOK := 6.0 * World.DT # seconds between two looks of the sim

var name_of := "moor"
var world: World
var ground: Ground
var terrain: Terrain
var scenery: Scenery
var units: Units
var dresser: Dresser # on a map that has a plan in data/land/; then terrain and scenery are null
var fx: Fx
var cam := Cam.new()
var clock := Clock.new()
var reveal := false
var land: Node3D
var fogged: Array[ShaderMaterial] = []
var look := {}
var cost := Label.new()
var stress: Stress
var play: Play
var setup := {"mode": "", "yard": "", "me": "marshal", "ally": "", "ore": "", "oil": "", "mission": "", "difficulty": "normal", "seed": "", "ready": "", "nodes": "", "race": "humans", "kit": "", "cap": "", "waves": "", "push": ""} # me=none: nobody in particular, with the base kit alone, of this `race`; kit: pieces of data/kits.json on top; ally: a commander, or nobody; mission: one of data/missions/, without it the sandbox; ore and oil: what data/rules.json says # from the command line

var _of_land: Array[ShaderMaterial] = []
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
		elif setup.has(a.get_slice("=", 0)) and "=" in a:
			setup[a.get_slice("=", 0)] = a.get_slice("=", 1)
	Settings.load_all()
	Light.Quality.level = Settings.quality
	Light.Quality.scale = Settings.scale
	Light.Quality.from_args()
	add_child(cam)
	cost.position = Vector2(12, 8)
	cost.visible = false
	add_child(cost)
	if setup.mode == "hunt": # docs/hunt.md
		setup.mission = "hunt"
		setup.me = "hunger"
	if setup.mode == "stand": # docs/stand.md; yard=1: the three heroes in a yard without a fortress
		setup.mission = "stand" if setup.yard == "" else "yard"
		setup.me = setup.me if World.Defs.HEROES.get("heroes", {}).has(setup.me) or setup.me in ["hunger", "regard", "underneath"] else "hunger"
	play = Play.new(self)
	add_child(play)
	clock.heard = _heard
	open(name_of)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("stress="):
			stress = Stress.new(self, int(a.substr(7)))
			add_child(stress)
			play.show_all(false)
	if get_tree().current_scene == self and OS.get_cmdline_user_args().is_empty(): # a tool, a check or a start with words goes straight in
		play.hud.menu.greet()


## Whether something is pressed besides Alt: then it is a ping or a power.
static func _with_alt() -> bool:
	if Input.get_mouse_button_mask() != 0:
		return true
	return preload("res://view/keys.gd").alt_down()


## After every tick.
func _heard() -> void:
	if is_instance_valid(fx): # none while a new map is laid out
		fx.take(world)
	play.heard()


## What was chosen on the page before the game (view/hud/prepare.gd).
func start(pick: Dictionary) -> void:
	setup.me = pick.me
	setup.difficulty = pick.level
	setup.mission = pick.game
	open(pick.land)


func open(name: String) -> void:
	var ready_for := true
	Units.Dyes.together = false
	if setup.mission != "": # a mission brings its own map
		var d: Dictionary = World.Defs.read("res://data/missions/%s.json" % setup.mission)
		name = d.map
		Units.Dyes.together = d.get("mode", "") == "stand"
		ready_for = d.get("on", {}).has(name + "_push")
	if setup.push != "" and name + "_push" in MAPS: # push=1: the land to push into, where there is one
		if ready_for:
			name += "_push"
		else:
			print("%s has no numbers for %s_push yet" % [setup.mission, name])
	name_of = name if name in MAPS else MAPS[0]
	cam.target = Vector2.ZERO
	world = World.new()
	if setup.me == "none":
		setup.me = setup.race
	var o := {"mission": name_of, "commanders": [setup.me, setup.ally], "seed": int(setup.seed) if setup.seed != "" else 1}
	o["nodes"] = Profile.read(setup.nodes) if setup.nodes != "" else Profile.nodes(setup.me) if World.Defs.COMMANDERS.has(setup.me) else {} # nodes=m_kit,m_y_dig:12 for one start
	o["kit"] = Array(setup.kit.split(",", false))
	o["ready"] = setup.ready != "" # for checks and tools: houses and a squad from the start
	if setup.mission != "":
		o["game"] = setup.mission
		o["land"] = name_of
		o["difficulty"] = setup.difficulty
		if setup.seed == "": # another mix of foes each time
			o.seed = randi() % 1000000
	for k: String in ["ore", "oil", "cap", "waves"]: # cap=150: a smaller army; waves=1.33: a third more foes
		if setup[k] != "":
			o[k] = float(setup[k])
	world.begin(o)
	Units.Dyes.hold(world.mission != null and world.mission.d.get("mode", "") == "stand")
	clock.take(world)
	var wait := Loading.over(self, Looks.of(name_of).get("title", name_of.capitalize()), world.map, Looks.of(name_of), _told_of(setup.mission))
	dress()
	var worn := {}
	for p: RefCounted in world.players:
		for d: Dictionary in World.Defs.UNITS.values():
			if d.scheme != "" and d.scheme == p.commander:
				worn[d.art] = Units.Hd.Schemes.of(d)
	Units.warm(_who_may_come(), wait.say, worn)
	wait.done()
	play.begin()
	if stress != null:
		stress.begin()


## What the loading picture tells of a mission.
static func _told_of(id: String) -> Dictionary:
	for m: Dictionary in preload("res://view/hud/prepare.gd").missions():
		if m.id == id:
			return m
	return {}


## What these look like: the units and buildings of who plays, the foes of a mission, and who stands here already.
func _who_may_come() -> Array:
	var races: Array = world.players.filter(func(p: RefCounted) -> bool: return p.commander != "").map(func(p: RefCounted) -> String: return p.c.race)
	if setup.mission != "":
		races.append("blight")
	var arts := {}
	for d: Dictionary in World.Defs.UNITS.values():
		if d.race in races and not d.has("resource"):
			arts[d.art] = true
	for u: World.Unit in world.units:
		if not u.d.has("resource"):
			arts[u.d.art] = true
	return arts.keys()


## Builds all that shows the world as it is now.
func dress() -> void:
	if land != null:
		land.free()
	land = Node3D.new()
	add_child(land)
	look = Looks.of(name_of)
	terrain = null
	scenery = null
	dresser = null
	if Dresser.has(name_of):
		var wait := Loading.over(self, look.get("title", name_of.capitalize()), world.map, look)
		dresser = Dresser.of(world.map, name_of, look, wait.say)
		look = dresser.look
		ground = dresser.ground
		land.add_child(dresser.node)
		_of_land = dresser.materials
		wait.done()
	else:
		lay(name_of)
		land.add_child(Light.new(look))
		_of_land = fogged
	people()
	cam.ground = ground
	cam.look_at_place(cam.target if cam.target != Vector2.ZERO else look.pads[0])


## Ground, cliffs, props and what is below them, into `land`, with the textures of `name`.
func lay(name: String) -> void:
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
	_below(wears)
	wait.done()


## Units and effects anew, for the world as it is now.
func people() -> void:
	for n: Node in [units, fx]:
		if is_instance_valid(n):
			n.free()
	units = Units.new(ground)
	units.tone = look.units
	units.dresser = dresser
	add_child(units)
	fx = Fx.new(ground, units, cam)
	add_child(fx)
	fogged = _of_land + units.materials + fx.materials
	_fog.clear()
	for i in 2:
		_fog.append(ImageTexture.create_from_image(_fog_image()))
	for m in fogged:
		m.set_shader_parameter("land", Vector2(ground.size))
		m.set_shader_parameter("void_col", look.void)
	_set_fog()


## Ground that was laid after the land was dressed: it lies in the same fog.
func also(more: Array) -> void:
	for m: ShaderMaterial in more:
		m.set_shader_parameter("land", Vector2(ground.size))
		m.set_shader_parameter("void_col", look.void)
		fogged.append(m)
	_set_fog()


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
func _below(name: String) -> void:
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
	if world.mission != null and world.mission.d.get("mode", "") == "stand": # one knows one's own land
		return Fog.home(world, reveal)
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


func show_all(part: float, delta: float) -> void:
	units.show_all(world, part, reveal, delta)
	fx.bars.selected = play.select.has
	fx.bars.hold(Input.is_key_pressed(KEY_ALT), Input.is_anything_pressed() and _with_alt(), delta)
	fx.show_all(world, part, reveal, 0.0 if play.paused else delta)


func _process(delta: float) -> void:
	var ticks := clock.advance(delta, play.paused)
	var t1 := Time.get_ticks_usec()
	if world.tick / 6 != _fog_tick / 6:
		look_now()
	_fog_at = minf(1.0, _fog_at + delta / LOOK)
	show_all(clock.part(), delta)
	if stress != null:
		stress.note(delta, clock.cost, ticks, (Time.get_ticks_usec() - t1) / 1000.0)
	if cost.visible:
		var v := get_viewport().get_viewport_rid()
		cost.text = "%d fps   %d draws   %d thousand triangles" % [Engine.get_frames_per_second(), draws(v), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000]


static func draws(v: RID) -> int:
	return RenderingServer.viewport_get_render_info(v, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME) + RenderingServer.viewport_get_render_info(v, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)


func debug_key(code: int) -> void:
	match code:
		KEY_F1, KEY_F2, KEY_F3:
			open(MAPS[code - KEY_F1])
		KEY_F4:
			reveal = not reveal
			look_now()
		KEY_F5:
			cost.visible = not cost.visible
		KEY_F6, KEY_F7, KEY_F8:
			open(MAPS[3 + code - KEY_F6])
