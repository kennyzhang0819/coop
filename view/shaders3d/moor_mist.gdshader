shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
#include "fog.gdshaderinc"

// a low sheet of mist that drifts over water and creeps a little way up the shore
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform sampler2D shore : filter_linear, repeat_disable;
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform vec3 tone : source_color = vec3(0.50, 0.60, 0.66);
uniform float strength = 0.42;
uniform float shift = 0.0;
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = at.xz;
	float over = textureLod(shore, (p - lies_from) / lies_size, 0.0).r;
	if (over < 0.02) {
		discard;
	}
	float a = texture(clouds, p / 38.0 + shift + vec2(TIME * 0.0060, TIME * 0.0014)).r;
	float b = texture(clouds, p / 15.0 - shift + vec2(TIME * 0.0100, -TIME * 0.0030)).g;
	ALBEDO = fogged(tone, p);
	ALPHA = strength * smoothstep(0.42, 0.85, a * 0.62 + b * 0.42) * smoothstep(0.02, 0.45, over);
}
