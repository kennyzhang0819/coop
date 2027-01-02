shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
#include "painted_mist.gdshaderinc"

// a pool of lamplight on the ground, soft at its rim
uniform vec3 lamp : source_color = vec3(1.0, 0.60, 0.20);
uniform float beat = 0.0; // a signal blinks
uniform float flicker = 0.0; // a flame
varying vec2 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float k = 0.15 * smoothstep(1.0, 0.35, d) + 0.12 * smoothstep(0.55, 0.15, d);
	k *= 1.0 + 1.5 * paint_night;
	k *= mix(1.0, 0.45, smoothstep(50.0, 120.0, length(VERTEX))); // from afar a lamp is a point, no spot
	k *= 1.0 - beat * 0.75 * smoothstep(-0.2, 0.2, sin(TIME * 6.0));
	k *= 1.0 - flicker * 0.14 * (sin(TIME * 7.3 + at.x * 0.05) + sin(TIME * 11.7 + at.y * 0.05)) * 0.5;
	ALBEDO = mix(fogged(lamp * k, at), lamp * k, beat * 0.75); // and is seen in the fog
	ALBEDO = vivid(ALBEDO);
}
