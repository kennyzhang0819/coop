shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"

// where the land ends: haze far below, in three tones with soft borders, its banks drifting slowly
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform vec3 deep_col : source_color = vec3(0.40, 0.33, 0.50);
uniform vec3 haze_col : source_color = vec3(0.57, 0.47, 0.62);
uniform vec3 lit_col : source_color = vec3(0.82, 0.65, 0.68);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = at.xz;
	float a = texture(clouds, vec2(p.x / 46.0 + TIME * 0.0022, p.y / 21.0)).r;
	float b = texture(clouds, vec2(p.x / 19.0 - TIME * 0.0035, p.y / 9.0 + 0.3)).g;
	float n = a * 0.65 + b * 0.35;
	vec3 c = mix(deep_col, haze_col, smoothstep(0.34, 0.54, n));
	c = mix(c, lit_col, smoothstep(0.52, 0.72, n) * 0.7);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c, p, 1.0, ALBEDO, EMISSION);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, 1.0, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
