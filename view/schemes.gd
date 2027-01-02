extends RefCounted
## An experiment (docs/schemes.md): painted units in the two colours and the light of a commander, by view/shaders3d/unit_scheme.gdshader and
## the pictures of tools/scheme_masks.py. Nothing of the game uses it yet.

const Hd := preload("res://view/hd.gd")
const SHADER := preload("res://view/shaders3d/unit_scheme.gdshader")
const OF := {
	"hunger": {"first": Color("17131A"), "second": Color("E01B24"), "light": Color("FF8A5C")},
	"regard": {"first": Color("F4F6F2"), "second": Color("0FA89A"), "light": Color("7FFFF0")}}


## The dark and the light side of a colour: what is dark leans toward the other one, what is light toward the scheme's own light.
static func ramp(c: Color, other: Color, light: Color) -> PackedColorArray:
	var l := c.get_luminance()
	var dark := c.darkened(0.58 if l > 0.1 else 0.45).lerp(other.darkened(0.55), 0.22)
	var bright := c.lerp(Color("70768a"), 0.42) if l < 0.1 else c.lerp(Color.WHITE, 0.6) if l > 0.6 else c.lerp(light, 0.5)
	return PackedColorArray([dark, c, bright])


## What Hd.make has built, coloured anew. mask: the picture, accent: the player's.
static func wear(node: Node3D, mask: Texture2D, scheme: Dictionary, accent: Color, vary := 1.0, tone := 1.0) -> void:
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		var old: ShaderMaterial = m.get_surface_override_material(0)
		var mat: ShaderMaterial = old.duplicate()
		mat.shader = SHADER
		mat.set_shader_parameter("skin", mask)
		mat.set_shader_parameter("first", ramp(scheme.first, scheme.second, scheme.light))
		mat.set_shader_parameter("second", ramp(scheme.second, scheme.first, scheme.light))
		mat.set_shader_parameter("shines", scheme.light)
		mat.set_shader_parameter("owner", accent)
		mat.set_shader_parameter("vary", vary)
		mat.set_shader_parameter("tone", tone)
		m.set_surface_override_material(0, mat)
