shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
#include "fog.gdshaderinc"

// dust and sparks adrift in the light
uniform vec3 tone : source_color = vec3(1.0, 0.74, 0.45);
varying vec3 at;
varying float lit;

void vertex() {
	vec3 k = INSTANCE_CUSTOM.xyz;
	at = MODEL_MATRIX[3].xyz;
	vec2 mid = CAMERA_POSITION_WORLD.xz - vec2(0.0, CAMERA_POSITION_WORLD.y * 0.6);
	at.xz += floor((mid - at.xz) / 48.0 + 0.5) * 48.0;
	at.x += mod(TIME * (0.25 + k.x * 0.35) + k.y * 6.0, 6.0) - 3.0;
	at += vec3(0.0, sin(TIME * 0.5 + k.z * 40.0) * 0.5, sin(TIME * 0.37 + k.x * 30.0) * 0.7);
	float age = mod(TIME * (0.25 + k.x * 0.35) + k.y * 6.0, 6.0) / 6.0;
	lit = sin(age * 3.14159) * (0.5 + 0.5 * k.z);
	vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + (r * VERTEX.x + u * VERTEX.y) * (0.05 + 0.05 * k.y), 1.0);
}

void fragment() {
	float d = max(0.0, 1.0 - length(UV - 0.5) * 2.0);
	ALBEDO = fogged(tone, at.xz) * d * d * lit * 0.55;
}
