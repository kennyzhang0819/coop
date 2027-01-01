shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
#include "painted_mist.gdshaderinc"

// a pool of lamplight on the ground, soft at its rim
uniform vec3 lamp : source_color = vec3(1.0, 0.60, 0.20);
varying vec2 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float k = 0.20 * smoothstep(1.0, 0.35, d) + 0.16 * smoothstep(0.55, 0.15, d);
	ALBEDO = fogged(lamp * k, at);
}
