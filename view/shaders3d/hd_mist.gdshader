shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
#include "fog.gdshaderinc"

// a sheet of slow mist lying in a chasm
uniform sampler2D waves : filter_linear_mipmap, repeat_enable;
uniform vec3 tone : source_color = vec3(0.3);
uniform float strength = 0.6;
uniform float span = 26.0;
uniform sampler2D glows : filter_linear, repeat_disable; // where slag lies below
uniform vec2 glow_size = vec2(1.0);
uniform vec3 slag : source_color = vec3(1.0, 0.35, 0.12);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float a = texture(waves, at.xz / span + vec2(TIME * 0.006, TIME * 0.002)).a;
	float b = texture(waves, at.zx / span * 1.7 - vec2(TIME * 0.004, TIME * 0.007)).a;
	vec3 c = tone;
	float k = texture(glows, (at.xz + (a - 0.5) * 5.0 + 20.0) / glow_size).r;
	c = mix(c, slag * (0.25 + 1.5 * k * smoothstep(0.35, 0.8, a)), k * k * (0.6 + 0.8 * a) * (0.93 + 0.07 * sin(TIME * 0.9 + at.x * 0.1)));
	ALBEDO = fogged(c, at.xz);
	ALPHA = strength * mix(0.55, 1.0, smoothstep(0.7, 1.3, a + b)) * edge_at(at.xz);
}
