shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
#include "fog.gdshaderinc"

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float side = smoothstep(0.0, 0.35, UV.x) * smoothstep(1.0, 0.65, UV.x);
	ALBEDO = fogged(COLOR.rgb, at.xz) * side * pow(clamp(1.0 - UV.y, 0.0, 1.0), 1.6) * (0.92 + 0.08 * sin(TIME * 7.0 + at.x)) * 0.20;
}
