shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"
#include "painted_tiles.gdshaderinc"

// water: its colours are painted into the ground's pictures, in the part that lies under it; here they sway a little, and the
// bright line at the edge and round what stands in it comes and goes
const vec3 DAY = vec3(0.85, 0.92, 0.82); // water has a light of its own, the same everywhere: WATER in tools/hd_map/painted/light.py
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform sampler2D shore : filter_linear, repeat_disable; // how far from the edge, in 3 m
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform vec3 shoal_col : source_color = vec3(0.50, 0.68, 0.62);
uniform vec3 foam_col : source_color = vec3(0.82, 0.88, 0.80);
uniform vec3 stones[32]; // what stands in it: x, y, how wide; a pale ring goes round each
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = at.xz;
	float s = texture(shore, (p - lies_from) / lies_size).r * 3.0;
	vec2 n = texture(clouds, p / 13.0 + vec2(TIME * 0.006, TIME * 0.003)).rg - 0.5;
	float e = s + n.x * 0.55;
	vec2 sway = vec2(sin(TIME * 0.5 + p.y * 1.1 + n.x * 6.0), 0.5 * sin(TIME * 0.37 + p.x * 0.7)) * 0.16 * smoothstep(0.8, 2.0, s);
	vec3 c = as_ground(as_painted(bare_ground(p + sway)) * DAY);
	c *= 1.0 + 0.10 * n.y; // light that wanders over it
	for (int i = 0; i < 32; i++) {
		if (stones[i].z <= 0.0) {
			break;
		}
		float d = length(p - stones[i].xy) + n.y * 1.3 + n.x * 0.9 - stones[i].z;
		c = mix(c, shoal_col * 0.8, smoothstep(0.45, -0.1, d) * 0.40);
		c = mix(c, foam_col, smoothstep(0.07, 0.03, abs(d - 0.22 - 0.06 * sin(TIME * 0.7 + float(i)))) * smoothstep(-0.25, 0.05, n.x + n.y * 0.5) * 0.45);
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
