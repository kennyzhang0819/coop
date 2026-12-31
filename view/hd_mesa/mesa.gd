extends Node3D
## The mesa in the detailed style: Mesa.make(map, look, say) gives a node with ground, materials, light and fires, for
## board3d.gd or whoever else shows it. Pieces: art3d/hd/mesa_*, written by tools/hd_mesa/build.py. See docs/art-maps.md.

const Kit := preload("res://view/hd/kit.gd")
const Ground := preload("res://view/ground.gd")
const Land := preload("res://view/hd_mesa/land.gd")
const Builder := preload("res://view/hd_mesa/builder.gd")
const Air := preload("res://view/hd_mesa/air.gd")
const Cache := preload("res://view/cache3d.gd")
const Looks := preload("res://view/looks3d.gd")
const Lod := preload("res://view/lod3d.gd")
const LOOK := "res://data/art_maps/mesa.look.json"
const SCRIPTS: Array[String] = ["res://view/hd_mesa/land.gd", "res://view/hd_mesa/builder.gd", "res://view/terrain3d.gd", LOOK]
const SETS: Array[String] = ["cliffs", "ledges", "stones", "walls", "temple", "bones", "yard", "cloth", "green"]
const LIGHT := {"seed": 15, "units": 1.0, "exposure": 1.0, "void": Color("2a1712"), "deep": -11.0, "tall": 2.7, "wall": "beds",
	"sun": Color("ffe0bc"), "sun_power": 2.8, "sun_way": Vector3(-0.78, 0.76, 0.42), "fill": Color("7f9ae8"), "fill_power": 0.5,
	"sky": Color("8ea6e0"), "bounce": Color("8c6a52"), "ambient_power": 1.15, "calm": 0.58}

var look := {}
var ground: Ground
var land: Land
var air: Air
var materials: Array[ShaderMaterial] = []
var placed: Array = [] # {set, piece, at}, for tests
var fires: Array = []

var _crystal := ShaderMaterial.new()
var _yard: ShaderMaterial


static func make(map: Dictionary, say := Callable()) -> Node3D:
	var n: Node3D = new()
	n._build(map, say)
	return n


func env() -> Environment:
	return air.light.env


func _build(map: Dictionary, say: Callable) -> void:
	look = JSON.parse_string(FileAccess.get_file_as_string(LOOK))
	look.merge(LIGHT)
	look["sunk"] = Looks.sunk(look, map)
	look["pads"] = (map.starts + map.expands).map(func(q: Array) -> Vector2: return Vector2(q[0], q[1]))
	ground = Ground.new(map, look)
	land = Land.new(ground, look)
	if say.is_valid():
		say.call("Rock", 0.3)
	var of: Array = [ground.key]
	of.append_array(SCRIPTS)
	var kept := Cache.keep("mesa_land", of, land.work)
	land.take(kept)
	if say.is_valid():
		say.call("Cliffs", 0.5)
	for s in SETS:
		of.append("res://art3d/hd/mesa_%s.glb" % s)
	var stood := Cache.keep("mesa_pieces", of, _stand)
	placed = stood.placed
	fires = stood.fires
	land.shine(fires, 4.6)
	if say.is_valid():
		say.call("Light", 0.85)
	_show_land(kept.meshes)
	_show_pieces(stood)
	var brink: Array = []
	for l: Dictionary in land.lines.rim:
		for i in range(0, l.line.size(), 9):
			if Rect2(0, 0, map.size[0], map.size[1]).has_point(l.line[i]):
				brink.append(l.line[i])
	air = Air.new(look, map, fires, brink)
	add_child(air)
	air.sun.shadow_opacity = 0.86
	env().adjustment_enabled = true
	env().adjustment_saturation = 0.86
	materials.append_array(air.materials)


func _stand() -> Dictionary:
	var b := Builder.new(land, int(look.seed))
	b.listed(look.listed)
	b.edges()
	b.cliffs()
	for d: Array in look.get("decals", []):
		b.decal(int(d[0]), Vector2(d[1], d[2]), Vector2(d[3], d[4]), deg_to_rad(d[5]), d[6] if d.size() > 6 else 1.0)
	b.strew()
	return {"meshes": b.meshes(), "placed": b.placed, "fires": b.fires, "decals": b.decals_}


func _show_land(meshes: Dictionary) -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/mesa_ground.gdshader")
	var skins: Array[Image] = []
	var bumps: Array[Image] = []
	for s in Land.SKINS:
		skins.append(Kit.image("ground_mesa_" + s))
		bumps.append(Kit.image("ground_mesa_%s_n" % s))
	var skin := Texture2DArray.new()
	skin.create_from_images(skins)
	var bump := Texture2DArray.new()
	bump.create_from_images(bumps)
	m.set_shader_parameter("skin", skin)
	m.set_shader_parameter("bump", bump)
	for i in 3:
		m.set_shader_parameter("lies_%d" % i, ImageTexture.create_from_image(land.weights[i]))
	m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("lies_size", Vector2(ground.w, ground.h) * Ground.STEP)
	m.set_shader_parameter("calm", look.calm)
	m.set_shader_parameter("fine", Air.Light.Quality.level != "low")
	materials.append(m)
	for key: Vector2i in meshes:
		var i := MeshInstance3D.new()
		i.mesh = meshes[key]
		i.material_override = m
		i.name = "land_%d_%d" % [key.x, key.y]
		i.layers = 2
		add_child(i)


func _show_pieces(stood: Dictionary) -> void:
	var heights := land.height_picture()
	var skins := {}
	for key: String in stood.meshes:
		var s := key.get_slice("|", 0)
		if not skins.has(s):
			var m := ShaderMaterial.new()
			m.shader = load("res://view/shaders3d/mesa_%s.gdshader" % ("leaf" if s in Builder.FLAT else "piece"))
			m.set_shader_parameter("skin", Kit.texture(s))
			m.set_shader_parameter("bump", Kit.texture(s + "_n"))
			m.set_shader_parameter("sand", Kit.texture("ground_mesa_pan"))
			m.set_shader_parameter("calm", look.calm)
			m.set_shader_parameter("heights", heights)
			m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
			m.set_shader_parameter("lies_size", Vector2(ground.w, ground.h) * Ground.STEP)
			m.set_shader_parameter("cloth", float(s == "mesa_cloth"))
			skins[s] = m
			materials.append(m)
		var i := MeshInstance3D.new()
		i.mesh = stood.meshes[key]
		i.material_override = skins[s]
		i.name = key.validate_node_name()
		if key.ends_with("low"):
			Lod.reach(i, 110.0)
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(i)
	_yard = skins["mesa_yard"]
	_crystal.shader = load("res://view/shaders3d/mesa_ore.gdshader")
	_crystal.set_shader_parameter("flaws", Kit.texture("ground_mesa_rock"))
	materials.append(_crystal)
	var b := Builder.new(land, 1)
	b.decals_ = stood.decals
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/mesa_decal.gdshader")
	mat.set_shader_parameter("skin", Kit.texture("decals_mesa"))
	mat.set_shader_parameter("bump", Kit.texture("decals_mesa_n"))
	materials.append(mat)
	for m in b.decal_nodes(mat):
		add_child(m)


## Ore and vents of the sim's, as they look here: what units3d.gd stands up instead of its own.
func resource(ore: bool, id: int) -> Node3D:
	var m := MeshInstance3D.new()
	if ore:
		m.mesh = Kit.mesh("ore", "ore_" + "abcd"[id % 4])
		m.material_override = _crystal
		m.rotation.y = PI * float(id % 2) + sin(id * 2.3) * 0.14
		return m
	m.mesh = Kit.mesh("mesa_yard", "collar")
	m.material_override = _yard
	m.rotation.y = id * 1.3
	return m
