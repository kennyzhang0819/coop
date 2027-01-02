extends RefCounted
## The two colours and the light of a commander on what is his (docs/schemes.md): a kind with a `scheme` wears that of the commander of this
## name in data/commanders.json, by view/shaders3d/unit_scheme.gdshader and the pictures of tools/scheme_masks.py. Who has none is painted as he is.

const Defs := preload("res://sim/defs.gd")
const SHADER := preload("res://view/shaders3d/unit_scheme.gdshader")
const INK := preload("res://view/shaders3d/unit_scheme_ink.gdshader")

static var _of := {}


## {id, first, second, light} of a kind, or {}.
static func of(d: Dictionary) -> Dictionary:
	var id: String = d.get("scheme", "")
	if id == "":
		return {}
	if not _of.has(id):
		var s: Dictionary = Defs.COMMANDERS.get(id, {}).get("scheme", {})
		_of[id] = {"id": id, "first": Color(s.first), "second": Color(s.second), "light": Color(s.light)} if not s.is_empty() else {}
	return _of[id]


## The dark and the light side of a colour: what is dark leans toward the other one, what is light toward the scheme's own light.
static func ramp(c: Color, other: Color, light: Color) -> PackedColorArray:
	var l := c.get_luminance()
	var dark := c.darkened(0.66 if l > 0.1 else 0.45).lerp(other.darkened(0.55), 0.22)
	var bright := c.lerp(Color("70768a"), 0.42) if l < 0.1 else c.lerp(Color.WHITE, 0.6) if l > 0.6 else c.lerp(light, 0.30)
	return PackedColorArray([dark, c, bright])


## Turns the paint of a body (hd.gd) into a scheme's. mask: its <art>_s.
static func wear(mat: ShaderMaterial, mask: Texture2D, scheme: Dictionary) -> void:
	mat.shader = SHADER
	mat.set_shader_parameter("skin", mask)
	mat.set_shader_parameter("first", ramp(scheme.first, scheme.second, scheme.light))
	mat.set_shader_parameter("second", ramp(scheme.second, scheme.first, scheme.light))
	mat.set_shader_parameter("shines", scheme.light)
	var dark: float = smoothstep(0.16, 0.04, scheme.first.get_luminance())
	mat.set_shader_parameter("rim", dark)
	var ink := mat.next_pass as ShaderMaterial
	ink.shader = INK
	ink.set_shader_parameter("skin", mask)
	ink.set_shader_parameter("line", scheme.first.darkened(0.5).lerp(scheme.second, 0.62 * dark)) # black would be lost on dark ground: an edge like an ember's
