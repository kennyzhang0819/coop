extends RefCounted
## The moor in the detailed look: all that stands and lies there, as one node for the board. See docs/art-maps.md, The moor.

const Ground := preload("res://view/ground.gd")
const Kit := preload("res://view/hd/kit.gd")
const Land := preload("res://view/hd_moor/land.gd")
const Builder := preload("res://view/hd_moor/builder.gd")
const Air := preload("res://view/hd_moor/air.gd")
const LOOK := "res://data/art_maps/moor.look.json"

var node := Node3D.new()
var materials: Array[ShaderMaterial] = []
var land: Land
var builder: Builder
var air: Air
var brings := {} # ore and vents, which the board stands up as the sim has them
var count := 0 # pieces
var times := {} # milliseconds each part took

var _t := 0


## What the ground is made with, before anything else.
static func dress(look: Dictionary, map: Dictionary) -> void:
	look.merge(JSON.parse_string(FileAccess.get_file_as_string(LOOK)), true)
	look["scenery"] = map.scenery
	for k: String in ["sun", "fill", "sky", "bounce", "void", "tint_low", "tint_high"]:
		if look[k] is String:
			look[k] = Color(String(look[k]))
	if look.sun_way is Array:
		look["sun_way"] = Vector3(look.sun_way[0], look.sun_way[1], look.sun_way[2])


func _init(ground: Ground, look: Dictionary, map: Dictionary) -> void:
	_t = Time.get_ticks_msec()
	Kit.smooth = false
	land = Land.new(ground, ground, look)
	_note("heap")
	land.build_hd()
	land.ground_mat.set_shader_parameter("clouds", Kit.texture("moor_clouds"))
	land.ground_mat.set_shader_parameter("tint_low", look.tint_low)
	land.ground_mat.set_shader_parameter("tint_high", look.tint_high)
	land.ground_mat.set_shader_parameter("calm", look.calm)
	node.add_child(land.node)
	_note("land")
	land.way = land._ways()
	land.follow()
	for q: Array in map.ore:
		land.worn.append(Vector3(q[0], q[1], 2.4))
	for q: Array in map.vents:
		land.worn.append(Vector3(q[0], q[1], 3.0))
	for q: Array in map.starts + map.expands:
		land.worn.append(Vector3(q[0], q[1], 7.5))
	_note("ways")
	builder = Builder.new(land, int(look.seed))
	for q: Array in look.held:
		builder.held.append(Vector3(q[0], q[1], q[2]))
	builder.listed(look.listed)
	_round_resources(ground, map)
	builder.edges()
	_note("edges")
	builder.lanterns()
	builder.cliffs()
	_note("rock and trees")
	builder.reeds()
	builder.litter()
	builder.ruts()
	for d: Array in look.get("decals", []):
		builder.mark(d[0], Vector2(d[1], d[2]), Vector2(d[3], d[4]), deg_to_rad(d[5]), d[6])
	builder.decals()
	builder.flush()
	_note("growth")
	node.add_child(builder.node)
	land.groves = builder.groves
	land.weigh(builder.lamps, Air.REACH)
	_note("what lies where")
	_water(ground, look)
	_resources()
	air = Air.new(builder.lamps, look.get("wisps", []), look, land)
	node.add_child(air)
	count = builder.placed.size()
	materials = land.materials + builder.materials + air.materials + materials
	_note("air")


func _note(what: String) -> void:
	times[what] = Time.get_ticks_msec() - _t
	_t = Time.get_ticks_msec()


## Ore breaks out of slate, vents out of a mound of it.
func _round_resources(ground: Ground, map: Dictionary) -> void:
	for i in map.ore.size():
		var p := Vector2(map.ore[i][0], map.ore[i][1])
		for k in 2:
			var a: float = i * 2.1 + k * 3.3
			var q := p + Vector2(cos(a) * 0.72, sin(a) * 0.34)
			if k == 0:
				builder.mark("shade", p, Vector2(1.6, 1.0), 0.0, 0.8)
				builder.mark("stones", p, Vector2(1.5, 0.9), a, 0.8)
			builder.put("moor_rocks", ["slab", "boulder_c"][k], Transform3D(Basis(Vector3.UP, a * 3.0).scaled(Vector3.ONE * (0.30 + 0.08 * sin(i * 4.0 + k))), Vector3(q.x, ground.height_at(q) + 0.02, q.y)), Color(0.9, 0.95, 1.0, 0.5))
	for v: Array in map.vents:
		var p := Vector2(v[0], v[1])
		builder.mark("shade", p, Vector2.ONE * 2.4, 0.0, 0.9)
		builder.mark("puddle", p + Vector2(0.4, 0.5), Vector2.ONE * 2.1, p.y, 0.8)
		for i in 7:
			var a: float = i * TAU / 7.0 + p.y
			var d := 1.30 + 0.10 * sin(i * 2.7)
			builder.put("moor_rocks", ["boulder_a", "slab", "boulder_b", "boulder_c"][i % 4], Transform3D(Basis(Vector3.UP, a * 3.0).scaled(Vector3.ONE * (0.24 + 0.07 * sin(i * 4.1))), Vector3(p.x + cos(a) * d, ground.height_at(p) + 0.05, p.y + sin(a) * d)), Color(0.9, 0.95, 1.0, 0.6))


func _resources() -> void:
	var ore := ShaderMaterial.new()
	ore.shader = load("res://view/shaders3d/hd_ore.gdshader")
	ore.set_shader_parameter("flaws", Kit.texture("ground_moor_rock"))
	var pool := ShaderMaterial.new()
	pool.shader = load("res://view/shaders3d/moor_pool.gdshader")
	pool.set_shader_parameter("clouds", Kit.texture("moor_clouds"))
	var disc := PlaneMesh.new()
	disc.size = Vector2(1.7, 1.7)
	disc.center_offset = Vector3(0, 0.52, 0)
	brings["ore"] = ["a", "b", "c", "d"].map(func(k: String) -> Mesh: return Kit.mesh("ore", "ore_" + k))
	brings["ore"] = [brings.ore, ore]
	brings["vent"] = [[Kit.mesh("moor_rocks", "vent")], builder.material("moor_rocks"), disc, pool]
	materials.append_array([ore, pool])


func _water(ground: Ground, look: Dictionary) -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/moor_water.gdshader")
	m.set_shader_parameter("waves", ImageTexture.create_from_image(_waves()))
	m.set_shader_parameter("clouds", Kit.texture("moor_clouds"))
	m.set_shader_parameter("shore", land.shore)
	m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("lies_size", Vector2(ground.w, ground.h) * Ground.STEP)
	var p := PlaneMesh.new()
	p.size = Vector2(ground.size) + Vector2.ONE * Ground.PAD * 2.0
	var i := MeshInstance3D.new()
	i.mesh = p
	i.name = "water"
	i.material_override = m
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.position = Vector3(ground.size.x / 2.0, look.water, ground.size.y / 2.0)
	node.add_child(i)
	materials.append(m)


static func _waves() -> Image:
	var i := Image.new()
	i.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://art3d/ground/water_n.webp"))
	i.convert(Image.FORMAT_RGBA8)
	i.generate_mipmaps()
	return i
