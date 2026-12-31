extends "res://view/demo/look_plain.gd"
## Baked models on modelled land. Land: data/art_maps/<map>.look.json, built by land_hd.gd. Units: art3d/units_hd/.

const Hd := preload("res://view/hd.gd")
const Roster := preload("res://view/demo/roster.gd")

var _own: Node3D


func build() -> bool:
	_own = _make(false)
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
		_take_own()
	var lack: Array = Roster.all().filter(func(k: String) -> bool: return not Hd.has(board.world.Defs.UNITS[k].art))
	if not lack.is_empty():
		missing.append("%d of %d units" % [lack.size(), Roster.all().size()])
	_cams()
	return true


func _make(smooth: bool) -> Node3D:
	var script: GDScript = load("res://view/demo/land_hd.gd")
	return script.make(board.name_of, board.world.map, smooth) if script != null and script.can_instantiate() else null


func _take_own() -> void:
	land.add_child(_own)
	ground = _own.ground
	env = _own.env()
	sun = _own.air.light.sun
	tone = _own.look.units
	shade = _own.look.void
	land_materials.assign(_own.materials)


func wake(on: bool) -> void:
	super(on)
	Units.hd = on


func show_all(world: RefCounted, part: float, reveal: bool, delta: float) -> void:
	super(world, part, reveal, delta)
	if _own != null:
		for u: RefCounted in world.units: # its ore and vents stand in the land already
			if u.d.has("resource") and units.by_id.has(u.id):
				units.by_id[u.id].n.visible = false
