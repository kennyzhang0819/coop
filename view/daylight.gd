extends RefCounted
## Day and night on the board: a mission says how dark it is (Mission.dark), this turns the land's light down and toward blue. The light
## itself is light3d.gd's, and by day stays as the map has it.

const SUN := Color(0.56, 0.68, 1.0) # the moon
const LIT := Vector3(0.34, 0.44, 0.74)
const SHADE := Vector3(0.44, 0.50, 0.82)

static var tone := Vector3.ONE
static var night := 0.0 # 0 day to 1 night, for lamps and whoever else wants to know


## `hue`: what the hour does to every colour besides, as red before a storm. `clear`: how much of their daylight units keep, 0 to 1.
static func show(tree: SceneTree, dark: float, hue := Vector3.ONE, clear := 0.0) -> void:
	for l: Node in tree.get_nodes_in_group("light"):
		if l.get_meta("night", 0.0) != dark or l.get_meta("hue", Vector3.ONE) != hue:
			_turn(l, dark, hue, clear)
	if night != dark:
		RenderingServer.global_shader_parameter_set("paint_night", dark) # for the painted ground, which has its light in its picture
	if tone != hue:
		RenderingServer.global_shader_parameter_set("paint_tone", hue)
	tone = hue
	night = dark


static func _turn(l: Node, k: float, hue: Vector3, clear: float) -> void:
	if not l.has_meta("day"):
		l.set_meta("day", [l.sun.light_color, l.sun.light_energy, l.env.ambient_light_energy, l.lit, l.shade])
	l.set_meta("night", k)
	l.set_meta("hue", hue)
	var day: Array = l.get_meta("day")
	l.sun.light_color = day[0].lerp(SUN, k * 0.85)
	l.sun.light_energy = day[1] * lerpf(1.0, 0.55, k)
	l.env.ambient_light_energy = day[2] * lerpf(1.0, 0.60, k)
	RenderingServer.global_shader_parameter_set("paint_lit", day[3] * hue.lerp(Vector3.ONE, clear) * Vector3.ONE.lerp(LIT, k * (1.0 - clear)))
	RenderingServer.global_shader_parameter_set("paint_shade", day[4] * hue.lerp(Vector3.ONE, clear) * Vector3.ONE.lerp(SHADE, k * (1.0 - clear)))
