shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

uniform sampler2D waves : filter_linear_mipmap, repeat_enable;
uniform sampler2D shore : filter_linear, repeat_disable; // how far from the edge
uniform vec2 splat_from;
uniform vec2 splat_size;
uniform vec3 deep_col : source_color = vec3(0.02, 0.09, 0.11);
uniform vec3 shoal_col : source_color = vec3(0.12, 0.34, 0.34);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = at.xz;
	vec4 a = texture(waves, p / 9.0 + vec2(TIME * 0.012, TIME * 0.009));
	vec4 b = texture(waves, p.yx / 6.0 - vec2(TIME * 0.014, TIME * 0.007));
	vec2 n = (a.rg + b.rg - 1.0);
	float s = texture(shore, (p - splat_from) / splat_size).r;
	vec3 c = mix(shoal_col, deep_col, smoothstep(0.0, 0.8, s + n.x * 0.15));
	float foam = smoothstep(0.055, 0.0, abs(s - 0.10 - 0.03 * sin(TIME * 0.8 + p.x * 0.6 + p.y * 0.4) + n.y * 0.05));
	c = mix(c, vec3(0.55, 0.72, 0.7), foam * 0.45);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(n.x * 0.5, 1.0, n.y * 0.5)), 0.0)).xyz);
	ALBEDO = fogged(c, p);
	ROUGHNESS = 0.12;
	SPECULAR = 0.6 * fog_at(p).r;
}
