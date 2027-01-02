extends SceneTree
## godot --headless --path . -s tests/strength_check.gd: how strong the colours are (view/colour.gd) has all its numbers and reaches units, land and effects.

const Colour := preload("res://view/colour.gd")
const DIR := "res://view/shaders3d/"
var bad := 0


func _init() -> void:
	_want(Colour.ALL.has(Colour.USUAL), "the usual strength is one of them")
	for k: String in Colour.ALL:
		var c: Dictionary = Colour.ALL[k]
		_want(c.unit is Vector4 and c.land is Vector4 and c.fx is float, k + " has all its numbers")
		_want(c.unit.x >= c.land.x, k + ": units are at least as colourful as the land")
	for g: String in ["paint_unit", "paint_land", "paint_fx"]:
		_want(ProjectSettings.has_setting("shader_globals/" + g), g + " is in project.godot")
	_want("painted_unit(" in _text("unit_painted.gdshader"), "units go through painted_unit")
	_want("graded(c, paint_land" in _text("painted_mist.gdshaderinc"), "the land goes through graded")
	for f in DirAccess.get_files_at(DIR):
		if f.ends_with(".gdshader") and (f.begins_with("fxhd_") or f.begins_with("spell_")):
			_want("vivid(" in _text(f), f + " goes through vivid")
	print("strength: ", "ok" if bad == 0 else "%d bad" % bad)
	quit(1 if bad else 0)


func _text(f: String) -> String:
	return FileAccess.get_file_as_string(DIR + f)


func _want(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		printerr("not so: ", what)
