shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "painted_mist.gdshaderinc"

// the lens of a signal: dark glass, or lit and blinking
uniform float on = 0.0;
varying vec2 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float k = on * (1.0 - 0.75 * smoothstep(-0.2, 0.2, sin(TIME * 6.0)));
	float rim = smoothstep(0.35, 0.75, NORMAL.z);
	vec3 c = mix(vec3(0.16, 0.10, 0.11), mix(vec3(1.0, 0.25, 0.08), vec3(1.0, 0.85, 0.55), rim), k);
	ALBEDO = mix(fogged(c, at), c, on * 0.85); // lit, it is seen in the fog
	ALBEDO = vivid(ALBEDO);
}
