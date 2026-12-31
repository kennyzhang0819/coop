shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
#include "fog.gdshaderinc"

// dust adrift in low sun
varying vec3 at;
varying float lit;

void vertex() {
	vec3 k = INSTANCE_CUSTOM.xyz;
	float age = fract(TIME * (0.06 + k.x * 0.07) + k.y * 6.0);
	at = MODEL_MATRIX[3].xyz + vec3((age - 0.5) * 7.0, sin(TIME * 0.5 + k.z * 40.0) * 0.4, (age - 0.5) * 2.2 + sin(TIME * 0.37 + k.x * 30.0) * 0.5);
	lit = sin(age * 3.14159) * (0.4 + 0.6 * k.z);
	vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + (r * VERTEX.x + u * VERTEX.y) * (0.05 + 0.05 * k.y), 1.0);
}

void fragment() {
	float d = max(0.0, 1.0 - length(UV - 0.5) * 2.0);
	ALBEDO = fogged(vec3(1.0, 0.80, 0.55), at.xz) * d * d * lit * 0.35;
}
