shader_type spatial;
render_mode unshaded;
#include "fog.gdshaderinc"

// slow haze at the bottom of a chasm
uniform sampler2D waves : filter_linear_mipmap, repeat_enable;
uniform vec3 haze : source_color = vec3(0.2);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = at.xz;
	float a = texture(waves, p / 41.0 + TIME * 0.004).a;
	float b = texture(waves, p.yx / 23.0 - TIME * 0.006).a;
	ALBEDO = mix(void_col, fogged(haze, p) + void_col * 0.5, smoothstep(0.75, 1.35, a + b) * 0.8 * edge_at(p));
}
