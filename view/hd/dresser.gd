extends RefCounted
## Dresses a map: what view/hd_painted/painted.gd stands on. Reads data/land/<map>.json, the plan, and data/land/themes/<theme>.json.
##   var d := Dresser.of(map, name, look); land.add_child(d.node); d.ground is what one walks on; d.materials take the fog.
## See docs/land.md.

const Kept := preload("res://view/cache3d.gd")
const Ground := preload("res://view/ground.gd")
const Kit := preload("res://view/hd/kit.gd")
const MapLooks := preload("res://view/looks3d.gd")
const DIR := "res://data/land/"

var node := Node3D.new()
var map := {}
var look := {}
var theme := {}
var ground: Ground
var solid: Ground # without what bridges
var land: RefCounted 
var builder: RefCounted
var air: Node3D
var materials: Array[ShaderMaterial] = []
var took := {} # ms a step

var _gas := ShaderMaterial.new()
var _say := Callable()


static func has(name: String) -> bool:
	return FileAccess.file_exists(DIR + plan_of(name) + ".json")


static func read(path: String) -> Dictionary:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	assert(d is Dictionary, "cannot be read: " + path)
	return d


## The plan a map is dressed by: the painted one, where there is one (docs/painted.md).
static func plan_of(name: String) -> String:
	return "painted/" + name if FileAccess.file_exists(DIR + "painted/" + name + ".json") else name


## The map dressed by this, or by the script its theme names as `dresser`, which extends this.
static func of(m: Dictionary, name: String, old: Dictionary, say := Callable()) -> RefCounted:
	name = plan_of(name)
	var theme_name: String = read(DIR + name + ".json").theme
	var words := FileAccess.get_file_as_string(DIR + "themes/%s.json" % theme_name)
	var own: String = JSON.parse_string(words).get("dresser", "res://view/hd_painted/painted.gd")
	Kit.begin(theme_name, words, str(read(DIR + name + ".json").get("ground", "")))
	var d: RefCounted = (load(own) as GDScript).new(m, name, old, say)
	Kit.end()
	return d


## `say(what, share done)` is told how far it is, for a loading picture.
func _init(m: Dictionary, name: String, old: Dictionary, say := Callable()) -> void:
	map = m
	_say = say
	var plan := read(DIR + name + ".json")
	theme = read(DIR + "themes/%s.json" % plan.theme)
	if plan.has("ground"): # its own pictures of the ground, and the light on it beside them
		theme["day"] = plan.ground + "light"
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


## All that the look of a built map hangs on, for the key it is kept under. A dresser of its own adds its own folder.
func built_from(key: String, own: Array[String] = []) -> Array:
	var out: Array = [key, ground.key, map, look, theme, "res://view/terrain3d.gd", "res://view/lod3d.gd"]
	for dir: String in ["res://view/hd/"] + own:
		out.append_array(Kept.files(dir, [".gd"]))
	for name: String in Kit.sets_of(var_to_str([theme, look])):
		out.append(Kit.DIR + name + ".glb")
	return out


## Puts it all together: view/hd_painted/painted.gd.
func _steps() -> void:
	pass


func _note(what: String, since: int) -> int:
	var now := Time.get_ticks_msec()
	took[what] = now - since
	return now


func _resources() -> void:
	_gas.shader = load("res://view/shaders3d/hd_puff.gdshader")
	_gas.set_shader_parameter("puff", Kit.texture("puff"))


## A heap of ore or a vent, for units3d.gd, which takes it away when it is used up.
func resource(ore: bool, id: int, p: Vector2) -> Node3D:
	var n := Node3D.new()
	n.position = Vector3(p.x, ground.height_at(p), p.y)
	if ore: # a painted land has its own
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
