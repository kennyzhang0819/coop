shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, depth_draw_never;
#include "painted_mist.gdshaderinc"
#include "painted_day.gdshaderinc"

// a picture laid over the ground, under everybody; `there` takes it away from its rim inwards
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float there = 1.0;
varying vec3 at;
varying vec3 light_here;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	light_here = day_at(at);
}

void fragment() {
	vec4 c = texture(skin, UV);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c.rgb * light_here * 1.25, at.xz, 1.0, ALBEDO, EMISSION);
	ALPHA = c.a * smoothstep(0.0, 0.25, there * 1.3 - length(UV - 0.5) * 2.0 * 1.05 + 0.05);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
