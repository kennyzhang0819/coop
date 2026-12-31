shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
#include "fog.gdshaderinc"

uniform vec3 tone : source_color = vec3(0.35, 0.9, 0.6);
varying vec3 at;
varying float age;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	at = o;
	age = fract(TIME * 0.22 + INSTANCE_CUSTOM.x);
	float s = 0.35 + age * 1.1;
	vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
	vec3 w = o + vec3(sin(age * 3.0 + INSTANCE_CUSTOM.x * 20.0) * 0.25 + age * 0.5, age * 2.6, 0.0) + (r * VERTEX.x + u * VERTEX.y) * s;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float a = smoothstep(1.0, 0.0, d) * smoothstep(0.0, 0.15, age) * (1.0 - age);
	ALBEDO = fogged(tone, at.xz);
	ALPHA = a * 0.5 * max(fog_at(at.xz).g, 0.0);
}
