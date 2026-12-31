shader_type spatial;
render_mode specular_schlick_ggx, blend_mix, depth_draw_never;
#include "fog.gdshaderinc"
#include "moor_sky.gdshaderinc"

// black bog water: the night in it, ripples, peat where it is shallow. What stands by it is mirrored under it (moor_mirror)
uniform sampler2D waves : filter_linear_mipmap, repeat_enable;
uniform sampler2D shore : filter_linear, repeat_disable; // how far from the edge, in 3 m
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform vec3 deep_col : source_color = vec3(0.030, 0.050, 0.060);
uniform vec3 peat_col : source_color = vec3(0.21, 0.17, 0.12);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = at.xz;
	float s = texture(shore, (p - lies_from) / lies_size).r * 3.0;
	vec2 n = texture(waves, p / 8.0 + vec2(TIME * 0.010, TIME * 0.007)).rg + texture(waves, p.yx / 4.7 - vec2(TIME * 0.012, TIME * 0.006)).rg - 1.0;
	vec3 sky = night(p, n * 0.045, TIME);
	sky *= 0.86 + 0.5 * n.y; // the slope of a ripple
	float shoal = smoothstep(1.7, 0.45, s + n.x * 0.25);
	// a thin bright line that laps at the edge, and rings that run in
	float lap = smoothstep(0.10, 0.0, abs(s - 0.80 - 0.05 * sin(TIME * 0.7 + p.x * 0.5 + p.y * 0.37) + n.y * 0.10));
	float ring = smoothstep(0.80, 1.0, sin(s * 7.0 + TIME * 0.8 + n.x * 2.0)) * smoothstep(2.2, 0.9, s) * smoothstep(0.7, 1.0, s) * 0.35;
	vec3 c = mix(deep_col, peat_col, shoal * 0.85);
	vec3 light = sky * mix(0.80, 0.45, shoal) + vec3(0.40, 0.50, 0.54) * (lap * 0.13 + ring * 0.14);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(n.x * 0.35, 1.0, n.y * 0.35)), 0.0)).xyz);
	ALBEDO = fogged(c, p);
	EMISSION = fogged(light, p);
	ALPHA = clamp(mix(0.62, 0.90, shoal) + lap * 0.05, 0.0, 1.0);
	ROUGHNESS = 0.18;
	SPECULAR = 0.5 * fog_at(p).r;
}
