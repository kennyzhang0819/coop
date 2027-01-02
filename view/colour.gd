extends RefCounted
## How strong all colours are, for the shaders (view/shaders3d/colour.gdshaderinc): `-- colour=now`, `1` moderate, `2` bold.

const USUAL := "now"
## unit: chroma, contrast, depth of its shade (1 as painted), how much of the sun's tan is taken off it. land: chroma, contrast, what is black, how much yellow is taken from the greens.
const ALL := {
	"now": {"unit": Vector4(1.0, 1.0, 1.0, 0.0), "land": Vector4(1.0, 1.0, 0.0, 0.0), "fx": 1.0},
	"1": {"unit": Vector4(1.75, 1.20, 0.80, 0.55), "land": Vector4(1.28, 1.18, 0.015, 0.5), "fx": 1.3},
	"2": {"unit": Vector4(2.50, 1.42, 0.64, 0.85), "land": Vector4(1.55, 1.36, 0.030, 0.9), "fx": 1.65},
}


static func apply() -> void:
	var which := USUAL
	for a in OS.get_cmdline_user_args():
		if a.begins_with("colour=") and ALL.has(a.substr(7)):
			which = a.substr(7)
	var c: Dictionary = ALL[which]
	RenderingServer.global_shader_parameter_set("paint_unit", c.unit)
	RenderingServer.global_shader_parameter_set("paint_land", c.land)
	RenderingServer.global_shader_parameter_set("paint_fx", c.fx)
