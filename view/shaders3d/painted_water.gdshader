shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"

// water in three clear tones: pale where it is shallow, a bright line at its edge, broad slow strokes of light further out
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform sampler2D shore : filter_linear, repeat_disable; // how far from the edge, in 3 m
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform vec3 deep_col : source_color = vec3(0.24, 0.41, 0.47);
uniform vec3 mid_col : source_color = vec3(0.29, 0.52, 0.55);
uniform vec3 shoal_col : source_color = vec3(0.50, 0.68, 0.62);
uniform vec3 foam_col : source_color = vec3(0.82, 0.88, 0.80);
uniform vec3 stones[12]; // what stands in it: x, y, how wide; a pale ring goes round each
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
	float w = texture(clouds, vec2(p.x / 9.0 + TIME * 0.008, p.y / 3.0 + n.x * 0.25)).g;
	c += vec3(0.030, 0.045, 0.045) * smoothstep(0.60, 0.68, w) * smoothstep(1.0, 1.6, e);
	c -= vec3(0.018, 0.022, 0.02) * smoothstep(0.36, 0.28, w) * smoothstep(1.0, 1.6, e);
	for (int i = 0; i < 12; i++) {
		if (stones[i].z > 0.0) {
			float d = length(p - stones[i].xy) + n.y * 1.3 + n.x * 0.9 - stones[i].z;
			c = mix(c, shoal_col, smoothstep(0.55, -0.1, d) * 0.55);
			c = mix(c, foam_col, smoothstep(0.07, 0.03, abs(d - 0.22 - 0.06 * sin(TIME * 0.7 + float(i)))) * smoothstep(-0.10, 0.10, w - 0.45) * 0.5);
		}
	}
	float lap = 0.72 + 0.09 * sin(TIME * 0.6 + p.x * 0.45 + p.y * 0.3);
	c = mix(c, foam_col, smoothstep(0.13, 0.03, abs(e - lap)) * 0.50);
	c = mix(c, foam_col, smoothstep(0.07, 0.03, abs(e - lap - 0.42)) * 0.25);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c, p, 1.0, ALBEDO, EMISSION);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
