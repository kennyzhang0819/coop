extends "res://view/demo/look_plain.gd"
## Baked models on dressed land. Land and light: view/hd/dresser.gd, where data/land/<map>.json is. Units: art3d/units_hd/.

const FxHd := preload("res://view/fx_hd.gd")
const Hd := preload("res://view/hd.gd")
const Kit := preload("res://view/hd/kit.gd")
const Roster := preload("res://view/demo/roster.gd")
const DRESSER := "res://view/hd/dresser.gd"

var smooth := false
var _dress: RefCounted


## Whether a map has such land, and in the smooth paint.
static func has_land(name: String, painted_smooth := false) -> bool:
	var path := "res://data/land/%s.json" % name
	if not FileAccess.file_exists(path):
		return false
	if not painted_smooth:
		return true
	var plan: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	var theme: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/land/themes/%s.json" % plan.theme)) if plan is Dictionary else null
	return theme is Dictionary and theme.ground.values().all(func(t: String) -> bool: return FileAccess.file_exists("res://art3d/hd/smooth/%s.webp" % t))


func build() -> bool:
	if not _own_land():
		_borrow_land()
	var lack: Array = Roster.all().filter(func(k: String) -> bool: return not Hd.has(board.world.Defs.UNITS[k].art))
	if not lack.is_empty():
		missing.append("%d of %d units" % [lack.size(), Roster.all().size()])
	_cams()
	return true


func _own_land() -> bool:
	var name: String = board.name_of
	if not has_land(name):
		missing.append("land")
		return false
	Kit.smooth = smooth
	var script: GDScript = load(DRESSER)
	if script == null or not script.can_instantiate():
		broken.append("land: dresser.gd does not load")
		return false
	look = Looks.ALL.get(name, Looks.ALL[LIKE.get(name, "trains")]).duplicate()
	look["sunk"] = Looks.sunk(look, board.world.map)
	var d: RefCounted = script.of(board.world.map, name, look, board.tell)
	if d.air == null or d.materials.is_empty(): # it stopped half way
		broken.append("land: it stops while it is built")
		if is_instance_valid(d.node):
			d.node.free()
		return false
	_dress = d
	look["painted"] = d.look.get("painted", false)
	if smooth:
		d.land.materials[0].set_shader_parameter("calm", 0.47)
	if not d.builder.missing.is_empty():
		missing.append("%d pieces of the land" % d.builder.missing.size())
	land.add_child(d.node)
	ground = d.ground
	env = d.air.light.env
	sun = d.air.light.sun
	tone = d.look.units
	shade = d.look.void
	land_materials.assign(d.materials)
	return true


func _borrow_land() -> void:
	missing.append("light")
	var plain: RefCounted = board.look_of("plain")
	land.free()
	land = plain.land
	ground = plain.ground
	env = plain.env
	sun = plain.sun
	tone = plain.tone
	shade = plain.shade
	land_materials = plain.land_materials


func reset() -> void:
	super()
	units.dresser = _dress # its ore and vents


func _effects() -> GDScript:
	return Fx if smooth else FxHd


func wake(on: bool) -> void:
	super(on)
	if on:
		Units.hd = not smooth
		Kit.smooth = smooth
