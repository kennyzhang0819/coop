shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
#include "fog.gdshaderinc"

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float d = clamp(1.0 - length(UV), 0.0, 1.0);
	ALBEDO = fogged(vec3(1.0, 0.55, 0.2) * d * d * 0.42, at.xz);
}
