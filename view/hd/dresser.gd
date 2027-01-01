extends RefCounted
## Dresses a map in the detailed look. Reads data/land/<map>.json, the plan, and data/land/themes/<theme>.json.
##   var d := Dresser.of(map, name, look); land.add_child(d.node); d.ground is what one walks on; d.materials take the fog.
## See docs/art-maps.md.

const Kept := preload("res://view/cache3d.gd")
const Ground := preload("res://view/ground.gd")
const Land := preload("res://view/hd/land.gd")
const Builder := preload("res://view/hd/builder.gd")
const Air := preload("res://view/hd/air.gd")
const Kit := preload("res://view/hd/kit.gd")
const MapLooks := preload("res://view/looks3d.gd")
const DIR := "res://data/land/"

var node := Node3D.new()
var map := {}
var look := {}
var theme := {}
var ground: Ground
var solid: Ground # without what bridges
var land: RefCounted # these three are a Land, a Builder and an Air, or what a map's own dresser has in their place
var builder: RefCounted
var air: Node3D
var materials: Array[ShaderMaterial] = []
var took := {} # ms a step

var _crystal := ShaderMaterial.new()
var _gas := ShaderMaterial.new()
var _say := Callable()


static func has(name: String) -> bool:
	return FileAccess.file_exists(DIR + name + ".json")


static func read(path: String) -> Dictionary:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	assert(d is Dictionary, "cannot be read: " + path)
	return d


## The plan a map is dressed by: with paint=1 the painted one, where there is one (docs/painted.md).
static func plan_of(name: String) -> String:
	return "painted/" + name if "paint=1" in OS.get_cmdline_user_args() and has("painted/" + name) else name


## The map dressed by this, or by the script its theme names as `dresser`, which extends this.
static func of(m: Dictionary, name: String, old: Dictionary, say := Callable()) -> RefCounted:
	name = plan_of(name)
	var theme_name: String = read(DIR + name + ".json").theme
	var words := FileAccess.get_file_as_string(DIR + "themes/%s.json" % theme_name)
	var own: String = JSON.parse_string(words).get("dresser", "res://view/hd/dresser.gd")
	Kit.begin(theme_name, words)
	var d: RefCounted = (load(own) as GDScript).new(m, name, old, say)
	Kit.end()
	return d


## `say(what, share done)` is told how far it is, for a loading picture.
func _init(m: Dictionary, name: String, old: Dictionary, say := Callable()) -> void:
	map = m
	_say = say
	var plan := read(DIR + name + ".json")
	theme = read(DIR + "themes/%s.json" % plan.theme)
	for k: String in plan.get("edges", {}): # a map may bend the rules of its theme
		theme.edges[k].merge(plan.edges[k], true)
	look = old.duplicate()
	for src: Dictionary in [theme.get("light", {}), plan.get("light", {}), plan]:
		for k: String in src:
			look[k] = _value(k, src[k])
	look["map"] = map
	if not plan.has("sunk"): # worked out here, so that nobody who opens a map can forget it
		look["sunk"] = MapLooks.sunk({"sunk": MapLooks.ALL[name].get("sunk", []) if MapLooks.ALL.has(name) else []}, map)
	look["painted"] = true # see Quality.apply
	look["pads"] = (map.starts + map.expands).map(func(q: Array) -> Vector2: return Vector2(q[0], q[1]))
	if not look.has("rails"):
		look["rails"] = map.get("tracks", []).map(func(t: Array) -> float: return float(t[0][1]))
	var flats: Array = look.get("flats", []).duplicate()
	for s: Dictionary in map.get("scenery", []):
		if s.kind == "ruin" and not s.name in look.get("rugged", []): # built on, so level
			flats.append(s.box)
	look["flats"] = flats
	_steps()
	Kit.tidy()


## Colours are written as "ffcc88", ways as [x, y, z].
static func _value(k: String, v: Variant) -> Variant:
	if k == "sun_way":
		return Vector3(v[0], v[1], v[2])
	if v is String and k in ["sun", "fill", "sky", "bounce", "void"]:
		return Color(v)
	if k in ["tint_low", "tint_high"]:
		return Color(v[0], v[1], v[2])
	return v


func _tell(what: String, share: float) -> void:
	if _say.is_valid():
		_say.call(what, share)


func _steps() -> void:
	_tell("Land", 0.05)
	var t := Time.get_ticks_msec()
	ground = Ground.new(map, look)
	solid = ground
	if not look.get("bridges", []).is_empty():
		var over := map.duplicate()
		var rows: Array = map.rows.duplicate()
		for d: Dictionary in look.bridges:
			var q: Array = d.box
			for y in range(q[1], q[1] + q[3]):
				rows[y] = String(rows[y]).substr(0, int(q[0])) + "0".repeat(int(q[2])) + String(rows[y]).substr(int(q[0] + q[2]))
		over["rows"] = rows
		solid = Ground.new(over, look)
	t = _note("ground", t)
	_tell("Ground", 0.35)
	land = Land.new(ground, solid, look, theme)
	builder = Builder.new(land, theme, int(look.seed))
	var fresh := [false]
	var kept := Kept.keep("hd", built_from(solid.key), func() -> Dictionary:
		fresh[0] = true
		_build()
		return {"land": Kept.state(land), "builder": Kept.state(builder, ["theme"])})
	if not fresh[0]:
		Kept.restore(land, kept.land)
		Kept.restore(builder, kept.builder)
	t = _note("build", t)
	land.build_hd()
	node.add_child(land.node)
	builder.decals()
	builder.flush()
	node.add_child(builder.node)
	t = _note("dress", t)
	_tell("Scenery", 0.8)
	air = Air.new(builder, look, map, theme)
	node.add_child(air)
	_resources()
	materials = land.materials + builder.materials + air.materials
	materials.append_array([_crystal, _gas])
	if look.has("water"):
		_water()
	_note("rest", t)
	if not builder.missing.is_empty():
		push_warning("pieces not made yet: %s" % [builder.missing.keys()])


## All that the look of a built map hangs on, for the key it is kept under. A dresser of its own adds its own folder.
func built_from(key: String, own: Array[String] = []) -> Array:
	var out: Array = [key, ground.key, map, look, theme, Kit.smooth, "res://view/terrain3d.gd", "res://view/lod3d.gd"]
	for dir: String in ["res://view/hd/"] + own:
		out.append_array(Kept.files(dir, [".gd"]))
	for name: String in Kit.sets_of(var_to_str([theme, look])):
		out.append(Kit.DIR + name + ".glb")
	return out


## The slow part: nothing but numbers and meshes, no nodes and no materials.
func _build() -> void:
	land.shape()
	land._weigh()
	_tell("Cliffs", 0.4)
	builder.listed(look.get("listed", []))
	builder.edges()
	for q: Array in look.get("pillars", []): # x, y, foot, height: rock standing up out of a chasm
		for k in 3:
			builder.put(theme.pillar, Transform3D(Basis(Vector3.UP, k * TAU / 3.0 + 0.4).scaled(Vector3(1.0, q[3], 1.0)), Vector3(q[0], q[2], q[1])))
	for q: Dictionary in look.get("runs", []): # nothing lies in the way of what moves
		var a := Vector2(q.from[0], q.from[1])
		for i in ceili(a.distance_to(Vector2(q.to[0], q.to[1])) / 1.5) + 1:
			builder.keep_free(a.move_toward(Vector2(q.to[0], q.to[1]), i * 1.5), 1.0)
	builder.scatter(look.get("scatter", []))
	if theme.has("rails"):
		builder.rails(look.rails, -15.0, map.size[0] + 15.0)
	builder.bridges(look.get("bridges", []))
	for q: Array in map.ore:
		builder.decal(14, Vector2(q[0], q[1]), Vector2(1.7, 1.2), 0.0, 0.8)
	for v: Array in map.vents:
		var p := Vector2(v[0], v[1])
		builder.decal(14, p, Vector2(2.3, 2.3), 0.0, 0.9)
		builder.decal(5, p, Vector2(2.4, 2.4), p.y, 0.6)
	for d: Array in look.get("decals", []):
		builder.decal(int(d[0]), Vector2(d[1], d[2]), Vector2(d[3], d[4]), deg_to_rad(d[5]), d[6] if d.size() > 6 else 1.0)
	if theme.get("treads", false):
		builder.treads()
	builder.litter()
	land.shine(builder.lamps, Air.REACH)


func _note(what: String, since: int) -> int:
	var now := Time.get_ticks_msec()
	took[what] = now - since
	return now


func _water() -> void:
	var g := solid
	var b := PackedByteArray()
	b.resize(g.w * g.h)
	for i in b.size():
		b[i] = int(clampf(-g.rim[i] / 3.0, 0.0, 1.0) * 255.0)
	var m := ShaderMaterial.new()
	m.shader = load(theme.get("water_shader", "res://view/shaders3d/water.gdshader"))
	m.set_shader_parameter("waves", _plain("res://art3d/ground/water_n.webp"))
	m.set_shader_parameter("shore", ImageTexture.create_from_image(Image.create_from_data(g.w, g.h, false, Image.FORMAT_L8, b)))
	m.set_shader_parameter("splat_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("splat_size", Vector2(g.w, g.h) * Ground.STEP)
	for k: String in theme.get("water_look", {}):
		var v: Variant = theme.water_look[k]
		m.set_shader_parameter(k, Color(v) if v is String else v)
	var p := PlaneMesh.new()
	p.size = Vector2(g.size) + Vector2.ONE * Ground.PAD * 2.0
	var i := MeshInstance3D.new()
	i.mesh = p
	i.material_override = m
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.position = Vector3(g.size.x / 2.0, look.water, g.size.y / 2.0)
	node.add_child(i)
	materials.append(m)


static func _plain(path: String) -> ImageTexture:
	var i := Image.new()
	i.load_webp_from_buffer(FileAccess.get_file_as_bytes(path))
	i.convert(Image.FORMAT_RGBA8)
	i.generate_mipmaps()
	return ImageTexture.create_from_image(i)


func _resources() -> void:
	_crystal.shader = load(theme.ore.get("shader", "res://view/shaders3d/hd_ore.gdshader"))
	_crystal.set_shader_parameter("flaws", Kit.texture("ground_rock"))
	for k: String in theme.ore.get("look", {}):
		_crystal.set_shader_parameter(k, Color(theme.ore.look[k]))
	_gas.shader = load("res://view/shaders3d/hd_puff.gdshader")
	_gas.set_shader_parameter("puff", Kit.texture("puff"))


## A heap of ore or a vent, for units3d.gd, which takes it away when it is used up.
func resource(ore: bool, id: int, p: Vector2) -> Node3D:
	var n := Node3D.new()
	n.position = Vector3(p.x, ground.height_at(p), p.y)
	if ore:
		var all: Array = theme.ore.pieces
		_piece(n, all[id * 3 % all.size()], Transform3D(Basis(Vector3.UP, PI * float(id % 2) + sin(id * 2.3) * 0.14), Vector3.ZERO), _crystal)
		return n
	_piece(n, theme.vent.piece, Transform3D(Basis(Vector3.UP, id * 1.3), Vector3.ZERO))
	var crust: Array = theme.vent.get("crust", [])
	for i in 11 if not crust.is_empty() else 0:
		var a := i * TAU / 11.0 + id
		var d := 1.16 + 0.08 * sin(i * 2.7)
		_piece(n, crust[i % crust.size()], Transform3D(Basis(Vector3.UP, a * 3.0).scaled(Vector3.ONE * (0.40 + 0.09 * sin(i * 4.1))), Vector3(cos(a) * d, 0.05, sin(a) * d)))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = 10
	for i in 10:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(0, 0.35, 0)))
		mm.set_instance_custom_data(i, Color(i / 10.0 + id * 0.037, 4.5, 2.8, 1.5))
		mm.set_instance_color(i, Color(theme.vent.gas))
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.material_override = _gas
	g.custom_aabb = AABB(Vector3(-3, 0, -3), Vector3(6, 6, 6))
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(g)
	return n


func _piece(n: Node3D, name: String, at: Transform3D, mat: Material = null) -> void:
	var m := MeshInstance3D.new()
	m.mesh = Kit.mesh(name)
	m.material_override = mat if mat != null else builder.material(name.get_base_dir())
	m.transform = at
	n.add_child(m)
