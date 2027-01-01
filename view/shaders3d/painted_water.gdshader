shader_type spatial;
render_mode specular_disabled;
#include "fog.gdshaderinc"

// water in three clear tones: pale where it is shallow, a bright line at its edge, broad slow strokes of light further out
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform sampler2D shore : filter_linear, repeat_disable; // how far from the edge, in 3 m
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform vec3 deep_col : source_color = vec3(0.20, 0.40, 0.47);
uniform vec3 mid_col : source_color = vec3(0.29, 0.52, 0.55);
uniform vec3 shoal_col : source_color = vec3(0.50, 0.68, 0.62);
uniform vec3 foam_col : source_color = vec3(0.82, 0.88, 0.80);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = at.xz;
	float s = texture(shore, (p - lies_from) / lies_size).r * 3.0;
	vec2 n = texture(clouds, p / 13.0 + vec2(TIME * 0.006, TIME * 0.003)).rg - 0.5;
	float e = s + n.x * 0.55;
	vec3 c = mix(shoal_col, mid_col, smoothstep(0.95, 1.35, e));
	c = mix(c, deep_col, smoothstep(1.9, 2.6, e + n.y * 0.5));
	// strokes that lie flat to the eye
	float w = texture(clouds, vec2(p.x / 15.0 + TIME * 0.008, p.y / 4.2 + n.x * 0.20)).g;
	c += vec3(0.055, 0.075, 0.07) * smoothstep(0.60, 0.68, w) * smoothstep(1.0, 1.6, e);
	c -= vec3(0.03, 0.035, 0.03) * smoothstep(0.36, 0.28, w) * smoothstep(1.0, 1.6, e);
	float lap = 0.72 + 0.09 * sin(TIME * 0.6 + p.x * 0.45 + p.y * 0.3);
	c = mix(c, foam_col, smoothstep(0.11, 0.05, abs(e - lap)) * 0.75);
	c = mix(c, foam_col, smoothstep(0.07, 0.03, abs(e - lap - 0.42)) * 0.25);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALBEDO = fogged(c, p);
	ROUGHNESS = 1.0;
}
