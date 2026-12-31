extends Node3D
## One piece of land as good as it gets, with some units standing about: godot --path . res://scenes/art_map.tscn
## Arrows or a middle drag pan, the wheel zooms, F5 shows what a frame costs, F6 changes the look (look=smooth|detailed).
## crowd=200 reads the time as stress= does on the board, with seconds=30 it prints that and quits; cost=1 prints what each
## part of the picture takes. quality= and scale= as on the board. plain=1 draws it with the land of the other maps instead.
## See docs/art-maps.md.

const Ground := preload("res://view/ground.gd")
const Land := preload("res://view/hd/land.gd")
const Builder := preload("res://view/hd/builder.gd")
const Air := preload("res://view/hd/air.gd")
const Kit := preload("res://view/hd/kit.gd")
const Units := preload("res://view/units3d.gd")
const Cam := preload("res://view/camera3d.gd")
const Hd := preload("res://view/hd.gd")
const Meter := preload("res://view/hd/meter.gd")
const Looks := preload("res://view/looks3d.gd")
const TONES := {
	"smooth": {"calm": 0.47, "tint_low": Color(0.90, 0.94, 0.98), "tint_high": Color(0.86, 0.94, 1.02)},
	"detailed": {"calm": 0.66, "tint_low": Color(0.86, 0.93, 0.98), "tint_high": Color(0.84, 0.93, 1.02)},
}
const CROWD := [ # art, x, y, owner, where it looks
	["howitzer", 22.0, 30.6, 0, 20], ["howitzer", 25.2, 31.2, 0, 10], ["archer", 28.2, 28.6, 0, -10], ["archer", 29.6, 29.6, 0, 0], ["archer", 28.6, 30.8, 0, 5], ["archer", 30.0, 27.4, 0, -20],
	["rhino", 19.4, 29.6, 1, 0], ["wolf", 17.4, 31.0, 1, 20], ["wolf", 16.0, 29.9, 1, 0], ["quillback", 15.0, 31.0, 1, 10], ["ironbark", 13.2, 29.0, 1, 0], ["thornblade", 11.4, 30.6, 1, -15],
	["archer", 21.2, 16.6, 0, 60], ["archer", 22.8, 17.0, 0, 60], ["howitzer", 24.2, 14.4, 0, 0], ["dew_lens", 37.5, 20.0, 1, 200], ["thornblade", 40.0, 20.8, 1, 180], ["skyhawk", 40.5, 12.5, 0, 160], ["wolf", 47.0, 21.5, 2, 180], ["rhino", 50.5, 19.0, 2, 190], ["quillback", 49.0, 11.6, 2, 180], ["ironbark", 52.0, 13.5, 2, 170],
]

var map := {}
var look := {}
var ground: Ground
var solid: Ground # without what bridges
var land: Land
var builder: Builder
var air: Air
var cam := Cam.new()
var stage: Node3D # all of one look
var plain := false
var materials: Array[ShaderMaterial] = []


static func read(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))


func _ready() -> void:
	Air.Light.Quality.from_args()
	Kit.smooth = true
	for a in OS.get_cmdline_user_args():
		if a.begins_with("look="):
			Kit.smooth = a.substr(5) != "detailed"
		plain = plain or a == "plain=1"
	add_child(cam)
	begin()
	cam.look_at_place(Vector2(22, 18))
	add_child(Meter.new(self))


func begin() -> void:
	if stage != null:
		stage.free()
	stage = Node3D.new()
	add_child(stage)
	map = read("res://data/art_maps/foundry.json")
	look = read("res://data/art_maps/foundry.look.json")
	look.merge(Looks.ALL.trains)
	look.merge(TONES["smooth" if Kit.smooth else "detailed"], true)
	look.merge({"deep": -11.0, "tall": 2.4, "wall": "beds", "paths": map.paths, "worn": [], "units": 1.0,
		"pads": map.starts.map(func(q: Array) -> Vector2: return Vector2(q[0], q[1]))}, true)
	ground = Ground.new(map, look)
	if plain:
		_plain()
	else:
		_build()
	_crowd()
	_clear_fog()
	cam.ground = ground


func _build() -> void:
	var over := map.duplicate(true)
	for q: Array in map.bridge:
		for y in range(q[1], q[1] + q[3]):
			over.rows[y] = String(over.rows[y]).substr(0, int(q[0])) + "0".repeat(int(q[2])) + String(over.rows[y]).substr(int(q[0] + q[2]))
	solid = Ground.new(over, look)
	land = Land.new(ground, solid, look)
	land.build_hd()
	stage.add_child(land.node)
	builder = Builder.new(land, int(look.seed))
	builder.walls()
	builder.cliffs()
	for q: Array in look.pillars:
		for k in 3:
			builder.put("rocks", "cliff_tall", Transform3D(Basis(Vector3.UP, k * TAU / 3.0 + 0.4).scaled(Vector3(1.0, q[3], 1.0)), Vector3(q[0], q[2], q[1])))
	builder.listed(look.listed)
	builder.rails(look.rails[0], -15.0, map.size[0] + 14.0, map.bridge)
	_ore()
	for d: Array in look.decals:
		builder.decal(int(d[0]), Vector2(d[1], d[2]), Vector2(d[3], d[4]), deg_to_rad(d[5]))
	builder.litter()
	builder.decals()
	builder.flush()
	stage.add_child(builder.node)
	land.shine(builder.lamps, Air.REACH)
	air = Air.new(builder, look, map)
	stage.add_child(air)
	materials = land.materials + builder.materials + air.materials


func _ore() -> void:
	var crystal := ShaderMaterial.new()
	crystal.shader = load("res://view/shaders3d/hd_ore.gdshader")
	crystal.set_shader_parameter("flaws", Kit.texture("ground_rock"))
	builder._skins["ore"] = crystal
	builder.materials.append(crystal)
	for i in map.ore.size():
		var p := Vector2(map.ore[i][0], map.ore[i][1])
		builder.put("ore", "ore_" + "abcd"[i * 3 % 4], Transform3D(Basis(Vector3.UP, PI * float(i % 2) + sin(i * 2.3) * 0.14), Vector3(p.x, ground.height_at(p), p.y)))
		builder.decal(14, p, Vector2(1.7, 1.2), 0.0, 0.8)
	for v: Array in map.vents:
		var p := Vector2(v[0], v[1])
		builder.put("yard", "collar", Transform3D(Basis(Vector3.UP, p.y), Vector3(p.x, ground.height_at(p), p.y)), Color(1, 1, 1, 0.4))
		for i in 11: # a crust of stone round it
			var a := i * TAU / 11.0 + p.y
			var d := 1.16 + 0.08 * sin(i * 2.7)
			builder.put("rocks", "boulder_" + "abc"[i % 3], Transform3D(Basis(Vector3.UP, a * 3.0).scaled(Vector3.ONE * (0.40 + 0.09 * sin(i * 4.1))), Vector3(p.x + cos(a) * d, ground.height_at(p) + 0.05, p.y + sin(a) * d)), Color(0.95, 0.95, 1.0, 0.2))
		builder.decal(14, p, Vector2(2.3, 2.3), 0.0, 0.9)
		builder.decal(1, p, Vector2(2.6, 2.6), p.y, 0.0 if Kit.smooth else 0.7)
		builder.decal(5, p, Vector2(2.4, 2.4), p.y, 0.6)


## The same cells with the land the game has today.
func _plain() -> void:
	var Terrain: GDScript = load("res://view/terrain3d.gd")
	var Board: GDScript = load("res://view/board3d.gd")
	var Looks: GDScript = load("res://view/looks3d.gd")
	var l: Dictionary = Looks.ALL.trains.duplicate()
	l["pads"] = look.pads
	l["relief"] = ImageTexture.create_from_image(Board._image("water_n"))
	l["sunk"] = look.sunk
	l["worn"] = map.ore.map(func(q: Array) -> Vector3: return Vector3(q[0], q[1], 2.6))
	for x in range(-14, int(map.size[0]) + 14):
		l.worn.append(Vector3(x, 33.5, 3.4))
	ground = Ground.new(map, l)
	var t: RefCounted = Terrain.new(ground, l)
	var skins: Array[Image] = []
	var bumps: Array[Image] = []
	for s: String in Board.LAYERS:
		skins.append(Board._image("trains_" + s))
		bumps.append(Board._image("trains_%s_n" % s))
	var skin := Texture2DArray.new()
	skin.create_from_images(skins)
	var bump := Texture2DArray.new()
	bump.create_from_images(bumps)
	var wall := ImageTexture.create_from_image(Board._image("trains_wall"))
	t.build(skin, bump, wall, ImageTexture.create_from_image(Board._image("trains_wall_n")))
	stage.add_child(t.node)
	var s: RefCounted = load("res://view/scenery.gd").new(ground, l, "trains", map, wall)
	stage.add_child(s.node)
	materials = t.materials + s.materials
	stage.add_child((load("res://view/light3d.gd") as GDScript).new(l))
	look["units"] = l.units
	var props: GDScript = load("res://view/props3d.gd")
	for q: Array in map.ore + map.vents:
		var m := MeshInstance3D.new()
		var ore: bool = q in map.ore
		m.mesh = props.make("ore" if ore else "vent", int(q[1]) % 4)
		var mat := ShaderMaterial.new()
		mat.shader = load("res://view/shaders3d/%s.gdshader" % ("crystal" if ore else "prop"))
		m.material_override = mat
		materials.append(mat)
		m.position = Vector3(q[0], ground.height_at(Vector2(q[0], q[1])), q[1])
		stage.add_child(m)


func _crowd() -> void:
	var dress := Units.new(ground)
	dress.tone = look.get("units", 0.86)
	stage.add_child(dress)
	dress._rings.multimesh.visible_instance_count = CROWD.size()
	for i in CROWD.size():
		var q: Array = CROWD[i]
		if not Kit.smooth and not Hd.has(q[0]): # only what has been made in that style stands on the detailed land
			q = ["archer" if i % 3 else "howitzer", q[1], q[2], q[3], q[4]]
		_stand(dress, q[0], Vector2(q[1], q[2]), q[3], deg_to_rad(q[4]), i)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("crowd="): # to count what an army costs on top
			for i in int(a.substr(6)):
				var p := Vector2(7.0 + i % 20 * 1.6, 25.0 + i / 20 * 1.25)
				if ground.cell(int(p.x), int(p.y)) != 0:
					_stand(dress, CROWD[i % CROWD.size()][0] if Kit.smooth else ("archer" if i % 3 else "howitzer"), p, i % 3, i * 0.3, -1)
	_stand(dress, "citadel", Vector2(map.starts[0][0], map.starts[0][1]), 0, 0.0, -1)


func _stand(dress: Node3D, art: String, p: Vector2, owner_: int, turn: float, i: int) -> void:
	var m: Node3D
	if not Kit.smooth and Hd.has(art):
		m = Hd.make(art, Units.OWNERS[owner_])
	else:
		m = Units._model(art).duplicate()
		dress._dress(m, owner_)
	var y := ground.height_at(p)
	m.position = Vector3(p.x, y + (Units.FLY if art == "skyhawk" else 0.0), p.y)
	m.rotation.y = -turn
	dress.add_child(m)
	for a: AnimationPlayer in m.find_children("*", "AnimationPlayer", true, false):
		a.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
		a.play("idle")
		a.seek(fmod(i * 0.37, 1.0))
	if i >= 0:
		var r: float = {"howitzer": 1.0, "rhino": 1.1, "ironbark": 1.05, "dew_lens": 0.9, "quillback": 0.75, "thornblade": 0.75}.get(art, 0.55)
		dress._rings.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * r), Vector3(p.x, y + 0.05, p.y)))
		dress._rings.multimesh.set_instance_color(i, Units.OWNERS[owner_])


func _clear_fog() -> void:
	var i := Image.create(4, 4, false, Image.FORMAT_RG8)
	i.fill(Color.WHITE)
	var t := ImageTexture.create_from_image(i)
	for m in materials:
		m.set_shader_parameter("fog_was", t)
		m.set_shader_parameter("fog_now", t)
		m.set_shader_parameter("land", Vector2(map.size[0], map.size[1]))
		m.set_shader_parameter("void_col", Color("0b0a12"))


static func load_draws(v: RID) -> int:
	return (load("res://view/board3d.gd") as GDScript).draws(v)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F6:
		Kit.smooth = not Kit.smooth
		begin()
