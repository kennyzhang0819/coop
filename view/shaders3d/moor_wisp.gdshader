shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled;
#include "fog.gdshaderinc"

// a light that wanders over the bog. INSTANCE_CUSTOM: its turn, size, how far it strays, warmth
varying vec3 at;
varying vec2 q;
varying float beat;
varying flat float warm;

void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float t = TIME * 0.22 + k.x * 60.0;
	at = MODEL_MATRIX[3].xyz + vec3(sin(t) + 0.4 * sin(t * 2.3), 0.28 * sin(t * 1.7), cos(t * 0.8) + 0.3 * sin(t * 1.9)) * k.z;
	beat = 0.72 + 0.28 * sin(TIME * 1.3 + k.x * 40.0);
	q = VERTEX.xy * 2.0;
	vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + (r * VERTEX.x + u * VERTEX.y) * k.y, 1.0);
	warm = k.w;
}

void fragment() {
	float d = length(q);
	float core = smoothstep(0.16, 0.05, d), halo = pow(max(0.0, 1.0 - d), 2.6);
	vec3 c = mix(vec3(0.42, 0.85, 0.66), vec3(1.0, 0.62, 0.28), warm);
	ALBEDO = fogged(mix(c, vec3(1.0), core * 0.6) * (core * 1.6 + halo * 0.42) * beat, at.xz);
}
