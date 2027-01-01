extends Node3D
## Day over the painted moor: a warm sun and cool light from everywhere, so that flat ground shows as it was painted.

const Light := preload("res://view/light3d.gd")

var materials: Array[ShaderMaterial] = []
var light: Light
var lights := 0


func _init(look: Dictionary) -> void:
	light = Light.new(look)
	var e := light.env
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = look.sky
	e.ambient_light_energy = look.ambient_power
	e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR # colours stay those of the brush
	e.ssao_intensity = 1.2
	add_child(light)
	for d: Node in light.get_children():
		if d is DirectionalLight3D and d != light.sun:
			d.light_cull_mask = 1 # an edge round units only
