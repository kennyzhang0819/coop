shader_type spatial;
render_mode specular_schlick_ggx, cull_back;
#include "colour.gdshaderinc"
// Shots with a body. The transform is one. COLOR of a corner: its colour, and in alpha how much it glows.
// custom: the light's colour, how strong

varying flat vec4 lamp;
varying vec4 paint;

void vertex() {
	paint = COLOR;
	lamp = INSTANCE_CUSTOM;
}

void fragment() {
	vec3 c = paint.rgb * paint.rgb;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	ALBEDO = c * (1.0 - paint.a);
	ROUGHNESS = 0.42;
	METALLIC = 0.25;
	EMISSION = lamp.rgb * lamp.a * (paint.a * 2.0 + rim * 0.35) + vec3(1.0) * paint.a * paint.a * 0.7 + c * 0.18;
	ALBEDO = vivid(ALBEDO);
	EMISSION = vivid(EMISSION);
}
