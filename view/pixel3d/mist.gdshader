shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "texel.gdshaderinc"
// Mist that lies on the low ground, in few tones; everybody wades through it.

uniform vec3 tone : source_color = vec3(0.5, 0.6, 0.7);
uniform float much = 0.30;
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 q = floor(at.xz / vec2(T, T / pix_sin) / 2.0);
	vec2 p = (q + 0.5) * 2.0 * vec2(T, T / pix_sin);
	float t = floor(TIME * 8.0) / 8.0;
	float n = soft(p * 0.16 + vec2(t * 0.05, t * 0.02)) * 0.55 + soft(p * 0.42 - vec2(t * 0.07, 0.0)) * 0.3 + soft(p * 1.1 + vec2(t * 0.11, t * 0.03)) * 0.15;
	float dots = mod(q.x + q.y, 2.0) * 0.5 + mod(q.x, 2.0) * 0.25;
	float a = floor(smoothstep(0.50, 0.85, n) * 4.0 + dots * 0.9) / 4.0 * much;
	if (a < 0.02) {
		discard;
	}
	ALBEDO = fogged(tone, p);
	ALPHA = a * edge_at(p);
}
