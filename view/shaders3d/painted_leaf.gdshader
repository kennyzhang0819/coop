shader_type spatial;
render_mode cull_disabled, specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"
#include "painted_day.gdshaderinc"

// shingles of painted leaves: their light is in the picture, the sun lies on them as on flat ground. COLOR tints
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 at;
varying vec3 light_here;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	light_here = day_at(at);
	float s = 0.014 * clamp(VERTEX.y, 0.0, 5.0);
	VERTEX.x += s * sin(TIME * 0.9 + at.x * 0.6 + at.z * 0.4);
}

void fragment() {
	vec4 c = texture(skin, UV);
	ALPHA = clamp(c.a * (1.0 + max(0.0, textureQueryLod(skin, UV).x) * 0.28), 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.46;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c.rgb * COLOR.rgb * light_here, at.xz, 1.0, ALBEDO, EMISSION);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
