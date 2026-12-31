shader_type spatial;
render_mode specular_disabled;
#include "texel.gdshaderinc"

uniform sampler2D shore : filter_linear, repeat_disable;
uniform vec2 splat_from;
uniform vec2 splat_size;
uniform vec3 tone = vec3(1.0);
uniform float glints = 0.80;
uniform float lava = 0.0; // 1: molten iron runs at the bottom
uniform float haze = 0.0; // 1: not water but mist in a chasm
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 texel(vec2 q, float t) {
	vec2 p = (q + 0.5) * vec2(T, T / pix_sin);
	if (haze > 0.5) {
		float m = soft(p * 0.22 + vec2(t * 0.12, 0.0)) * 0.6 + soft(p * 0.6 - vec2(t * 0.1, t * 0.05)) * 0.4;
		vec3 fog = mix(void_col, void_col * 2.4 + vec3(0.012, 0.01, 0.022), steps(smoothstep(0.35, 0.8, m), 5.0));
		if (lava > 0.5) {
			float run = abs(soft(p * vec2(0.07, 0.15) + 31.0) * 0.7 + soft(p * vec2(0.21, 0.4) + 7.0) * 0.3 - 0.5);
			float deep_ = texture(shore, (p - splat_from) / splat_size).r;
			float hot = (1.0 - smoothstep(0.0, 0.05, run)) * smoothstep(0.5, 0.95, deep_);
			float near = (1.0 - smoothstep(0.02, 0.13, run)) * smoothstep(0.4, 0.95, deep_);
			float skin = soft(p * 1.7 + vec2(t * 0.22, 0.0)) * 0.6 + soft(p * 4.1 + vec2(t * 0.3, 1.0)) * 0.4;
			float veil = 1.0 - 0.75 * steps(smoothstep(0.42, 0.75, m), 4.0);
			fog += vec3(0.17, 0.038, 0.010) * floor(near * 3.0 + dither(q)) / 3.0 * floor(veil * 3.0 + dither(q + 2.0)) / 3.0;
			fog = mix(fog, skin > 0.56 ? vec3(0.13, 0.03, 0.015) : (skin > 0.42 ? vec3(0.75, 0.16, 0.02) : vec3(0.98, 0.42, 0.07)), step(0.35, hot) * step(dither(q), veil));
		}
		return fog;
	}
	float s = texture(shore, (p - splat_from) / splat_size).r * 3.0;
	float n = soft(p * 1.1 + vec2(t * 0.25, t * 0.1)) * 0.6 + soft(p * 2.3 - vec2(t * 0.3, 0.0)) * 0.4;
	vec3 c = mix(vec3(0.05, 0.22, 0.25), vec3(0.012, 0.05, 0.09), steps(smoothstep(0.1, 2.2, s + (n - 0.5) * 0.5), 4.0));
	// short glints on the crests, and foam that comes and goes
	float crest = soft(vec2(p.x * 1.6 + t * 0.5, p.y * 5.0));
	c += vec3(0.10, 0.24, 0.26) * step(glints, crest * (0.75 + n * 0.45));
	float edge = s - 0.16 - 0.10 * sin(t * 1.1 + p.x * 0.7);
	c *= tone;
	c = mix(c, vec3(0.42, 0.62, 0.60) * (tone * 0.6 + 0.4), step(abs(edge + (n - 0.5) * 0.2), 0.05));
	return c;
}

void fragment() {
	vec2 u = at.xz / vec2(T, T / pix_sin), first, share;
	texels(u, fwidth(u), first, share);
	float t = floor(TIME * 7.0) / 7.0;
	vec3 c = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		vec2 o = vec2(float(i & 1), float(i >> 1));
		float w = mix(1.0 - share.x, share.x, o.x) * mix(1.0 - share.y, share.y, o.y);
		if (w > 0.01) {
			c += w * texel(first + o, t);
		}
	}
	vec2 mid = (floor(u) + 0.5) * vec2(T, T / pix_sin);
	LIGHT_VERTEX = (VIEW_MATRIX * vec4(mid.x, at.y + 0.05, mid.y, 1.0)).xyz;
	ALBEDO = haze > 0.5 ? vec3(0.0) : fogged(c, mid);
	EMISSION = haze > 0.5 ? c * edge_at(mid) : ALBEDO * 0.6;
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += steps(ATTENUATION, 6.0) * LIGHT_COLOR * clamp(dot(NORMAL, LIGHT) + 0.2, 0.0, 1.0) / PI;
}
