shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
#include "fog.gdshaderinc"

// a sheet of slow mist lying in a chasm
uniform sampler2D waves : filter_linear_mipmap, repeat_enable;
uniform vec3 tone : source_color = vec3(0.3);
uniform float strength = 0.6;
uniform float span = 26.0;
uniform vec4 glows[4]; // where slag lies below: x, z, reach, strength
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float a = texture(waves, at.xz / span + vec2(TIME * 0.006, TIME * 0.002)).a;
	float b = texture(waves, at.zx / span * 1.7 - vec2(TIME * 0.004, TIME * 0.007)).a;
	vec3 c = tone;
	for (int i = 0; i < 4; i++) {
		float k = clamp(1.0 - distance(at.xz + (a - 0.5) * 5.0, glows[i].xy) / max(0.01, glows[i].z), 0.0, 1.0);
		c = mix(c, vec3(1.0, 0.27, 0.05) * (0.7 + 1.3 * k), k * k * glows[i].w * (0.6 + 0.8 * a) * (0.93 + 0.07 * sin(TIME * 0.9 + float(i))));
	}
	ALBEDO = c;
	ALPHA = strength * mix(0.55, 1.0, smoothstep(0.7, 1.3, a + b)) * fog_at(at.xz).g;
}
