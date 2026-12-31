shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
#include "fog.gdshaderinc"

// sheets of warm haze in the abyss; the lowest has a thread of water
uniform sampler2D waves : filter_linear_mipmap, repeat_enable;
uniform vec3 near_col : source_color = vec3(0.50, 0.33, 0.25);
uniform vec3 far_col : source_color = vec3(0.27, 0.16, 0.14);
uniform float strength = 0.5;
uniform float water = 0.0;
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = at.xz;
	float a = texture(waves, p / 46.0 + vec2(TIME * 0.004, 0.0)).a;
	float b = texture(waves, p.yx / 27.0 - vec2(0.0, TIME * 0.006)).a;
	float m = smoothstep(0.25, 1.1, a + b);
	vec3 c = mix(far_col, near_col, m);
	float k = strength * mix(0.45, 1.0, m);
	if (water > 0.5) {
		float mid = land.y - 8.6 + 3.6 * smoothstep(66.0, 80.0, p.x) * smoothstep(114.0, 98.0, p.x) + sin(p.x * 0.23 + 1.0) * 0.7;
		float shoal = texture(waves, p / vec2(13.0, 7.0)).a;
		float d = abs(p.y - mid) + (a - 0.5) * 2.6 + (shoal - 0.5) * 2.4;
		float w = smoothstep(1.0, 0.75, d);
		float glint = smoothstep(0.55, 0.95, texture(waves, vec2(p.x / 17.0 - TIME * 0.05, p.y / 2.6)).a);
		c = mix(c * 0.8, vec3(0.060, 0.062, 0.058) + vec3(0.20, 0.14, 0.09) * glint * glint, w);
		c = mix(c, c * 0.72, smoothstep(2.4, 0.9, d) * (1.0 - w));
		c = mix(c, near_col * 0.55, 0.30 * m);
		k = 1.0;
	}
	ALBEDO = fogged(c, vec2(p.x, min(p.y, land.y - 0.5)));
	ALPHA = k;
}
