extends "res://view/demo/look_plain.gd"
## Baked models on modelled land. Land: data/art_maps/<map>.look.json, built by land_hd.gd. Units: art3d/units_hd/.

const Hd := preload("res://view/hd.gd")
const Roster := preload("res://view/demo/roster.gd")

var _own: Node3D


func build() -> bool:
	var script: GDScript = load("res://view/demo/land_hd.gd")
	if script != null and script.can_instantiate():
		_own = script.make(board.name_of, board.world.map)
	if _own == null:
		var plain: RefCounted = board.look_of("plain")
		missing.append("land")
		missing.append("light")
		land.free()
		land = plain.land
		ground = plain.ground
		env = plain.env
		sun = plain.sun
		tone = plain.tone
		shade = plain.shade
		land_materials = plain.land_materials
	else:
		land.add_child(_own)
		ground = _own.ground
		env = _own.env()
		sun = _own.air.sun
		tone = _own.look.get("units", 0.86)
		shade = Color("0b0a12")
		land_materials.assign(_own.materials)
	var lack: Array = Roster.all().filter(func(k: String) -> bool: return not Hd.has(board.world.Defs.UNITS[k].art))
	if not lack.is_empty():
		missing.append("%d of %d units" % [lack.size(), Roster.all().size()])
	_cams()
	return true


func wake(on: bool) -> void:
	super(on)
	Units.hd = on


func show_all(world: RefCounted, part: float, reveal: bool, delta: float) -> void:
	super(world, part, reveal, delta)
	if _own != null:
		sun.directional_shadow_max_distance = cam.dist * 1.35 + 8.0
		for u: RefCounted in world.units: # its ore and vents stand in the land already
			if u.d.has("resource") and units.by_id.has(u.id):
				units.by_id[u.id].n.visible = false
